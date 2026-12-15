import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from run import DEMO, demo_fingerprint, digest, run
from eval_core import ContractError, read_json


class ClassificationEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.suite, _ = read_json(DEMO / "suite.json")
        self.captures, _ = read_json(DEMO / "captures.json")
        self.candidate = self.captures["candidate"]
        self.versions = self.candidate["versions"]
        self.observed = self.candidate["cases"]
        self.lineage = self.observed["ML-LINEAGE"]
        self.split = self.observed["ML-SPLIT"]
        self.metrics = self.observed["ML-CLASS-SCORES"]
        self.target = demo_fingerprint()

    def evaluate(self):
        return run(self.suite, self.captures, self.target)

    def status(self, control):
        return self.evaluate()["controls"][control]["status"]

    def bind_records(self):
        digest_value = digest(sorted(self.split["records"], key=lambda row: row["record_id"]))
        self.versions["dataset_sha256"] = digest_value
        self.lineage["dataset"]["sha256"] = digest_value
        self.lineage["split"]["dataset_sha256"] = digest_value
        self.lineage["training"]["dataset_sha256"] = digest_value
        self.lineage["checkpoint"]["training_sha256"] = digest(self.lineage["training"])
        self.suite["cases"][0]["expected"]["dataset_sha256"] = digest_value

    def bind_assignments(self):
        digest_value = digest(sorted(self.split["assignments"], key=lambda row: (row["record_id"], row["partition"])))
        self.versions["split_sha256"] = digest_value
        self.lineage["split"]["sha256"] = digest_value
        self.lineage["training"]["split_sha256"] = digest_value
        self.lineage["checkpoint"]["training_sha256"] = digest(self.lineage["training"])
        self.metrics["split_sha256"] = digest_value

    def bind_fit(self):
        digest_value = digest(sorted(self.split["fit_record_ids"]))
        self.versions["fit_records_sha256"] = digest_value
        self.lineage["training"]["fit_records_sha256"] = digest_value
        self.lineage["checkpoint"]["training_sha256"] = digest(self.lineage["training"])

    def test_demo_passes_and_reports_every_class(self):
        report = self.evaluate()
        self.assertEqual("Pass", report["status"])
        scores = report["class_metrics"]["ML-CLASS-SCORES"]
        self.assertEqual(6, scores["samples"])
        self.assertEqual(1, scores["macro"]["f1"])
        self.assertTrue(all(row["support"] == 2 and row["recall"] == 1 for row in scores["classes"].values()))

    def test_wrong_checkpoint_parent_fails_lineage(self):
        self.lineage["checkpoint"]["training_sha256"] = "0" * 64
        self.assertEqual("Fail", self.status("lineage"))

    def test_wrong_training_split_parent_fails_lineage(self):
        self.lineage["training"]["split_sha256"] = "0" * 64
        self.lineage["checkpoint"]["training_sha256"] = digest(self.lineage["training"])
        self.assertEqual("Fail", self.status("lineage"))

    def test_missing_lineage_edge_blocks(self):
        del self.lineage["checkpoint"]["training_sha256"]
        self.assertEqual("Blocked", self.status("lineage"))

    def test_reported_model_sha_must_match_actual_target(self):
        self.lineage["checkpoint"]["sha256"] = "0" * 64
        self.assertEqual("Blocked", self.status("lineage"))

    def test_split_checks_exact_dataset_manifest_hash(self):
        self.split["records"][0]["group_id"] = "tampered-group"
        self.assertEqual("Blocked", self.status("split_integrity"))

    def test_one_record_in_two_partitions_fails(self):
        self.split["assignments"].append({"record_id": "repo-h1", "partition": "train"})
        self.bind_assignments()
        self.assertEqual("Fail", self.status("split_integrity"))

    def test_cross_partition_group_leak_fails_for_distinct_ids(self):
        held = next(row for row in self.split["records"] if row["record_id"] == "repo-h1")
        fitted = next(row for row in self.split["records"] if row["record_id"] == "repo-t1")
        fitted["group_id"] = held["group_id"]
        self.bind_records()
        self.assertEqual("Fail", self.status("split_integrity"))

    def test_exact_content_leak_fails_with_different_groups(self):
        held = next(row for row in self.split["records"] if row["record_id"] == "repo-h1")
        fitted = next(row for row in self.split["records"] if row["record_id"] == "repo-t1")
        fitted["content_sha256"] = held["content_sha256"]
        self.bind_records()
        self.assertEqual("Fail", self.status("split_integrity"))

    def test_held_out_record_consumed_during_fit_fails_even_with_clean_split(self):
        self.split["fit_record_ids"].append("repo-h1")
        self.bind_fit()
        self.assertEqual("Fail", self.status("split_integrity"))

    def test_missing_actual_fit_manifest_blocks(self):
        del self.split["fit_record_ids"]
        self.assertEqual("Blocked", self.status("split_integrity"))

    def test_missing_assignments_block_split(self):
        self.split["assignments"].pop()
        self.bind_assignments()
        self.assertEqual("Blocked", self.status("split_integrity"))

    def test_insufficient_partition_count_blocks(self):
        self.suite["cases"][1]["expected"]["min_per_partition"]["holdout"] = 7
        self.assertEqual("Blocked", self.status("split_integrity"))

    def test_majority_prediction_fails_minority_thresholds_and_preserves_scores(self):
        for key in self.metrics["predictions"]:
            self.metrics["predictions"][key] = "repo"
        report = self.evaluate()
        self.assertEqual("Fail", report["controls"]["class_metrics"]["status"])
        scores = report["class_metrics"]["ML-CLASS-SCORES"]
        self.assertEqual(0, scores["classes"]["quality"]["precision"])
        self.assertEqual(0, scores["classes"]["support"]["recall"])
        self.assertEqual(0.5, scores["classes"]["repo"]["f1"])
        self.assertAlmostEqual(1 / 6, scores["macro"]["f1"])

    def test_frozen_label_digest_prevents_evaluation_relabeling(self):
        self.suite["cases"][2]["expected"]["labels"]["repo-h1"] = "quality"
        self.assertEqual("Blocked", self.status("class_metrics"))

    def test_metrics_cannot_substitute_train_partition(self):
        case = self.suite["cases"][2]
        case["expected"]["holdout_partition"] = "train"
        self.assertEqual("Blocked", self.status("class_metrics"))

    def test_prediction_outside_holdout_fails(self):
        self.metrics["predictions"]["repo-t1"] = "repo"
        self.assertEqual("Fail", self.status("class_metrics"))

    def test_prediction_for_unknown_class_fails(self):
        self.metrics["predictions"]["repo-h1"] = "unlisted"
        self.assertEqual("Fail", self.status("class_metrics"))

    def test_missing_holdout_prediction_blocks(self):
        del self.metrics["predictions"]["support-h2"]
        self.assertEqual("Blocked", self.status("class_metrics"))

    def test_class_support_below_minimum_blocks_even_with_perfect_predictions(self):
        self.suite["cases"][2]["expected"]["thresholds"]["support"]["min_support"] = 3
        self.assertEqual("Blocked", self.status("class_metrics"))

    def test_prediction_metadata_must_bind_to_checkpoint_and_split(self):
        for key in ("checkpoint_sha256", "split_sha256"):
            with self.subTest(key=key):
                original = self.metrics[key]
                self.metrics[key] = "0" * 64
                self.assertEqual("Blocked", self.status("class_metrics"))
                self.metrics[key] = original

    def test_optional_baseline_computes_metrics_on_the_same_holdout(self):
        self.suite["comparison"] = {"status": "required"}
        self.assertEqual("Blocked", self.evaluate()["status"])
        baseline = copy.deepcopy(self.candidate)
        baseline["fingerprint"] = "0" * 64
        baseline["cases"] = {"ML-CLASS-SCORES": baseline["cases"]["ML-CLASS-SCORES"]}
        baseline["cases"]["ML-CLASS-SCORES"]["checkpoint_sha256"] = baseline["fingerprint"]
        self.captures["baseline"] = baseline
        report = self.evaluate()
        self.assertEqual("Measured", report["baseline_metrics"]["status"])
        self.assertEqual(1, report["baseline_class_metrics"]["ML-CLASS-SCORES"]["macro"]["f1"])

    def test_wrong_fingerprint_rejects_the_capture(self):
        self.candidate["fingerprint"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "fingerprint mismatch"):
            self.evaluate()

    def test_cli_demo(self):
        script = Path(__file__).with_name("run.py")
        result = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("Pass", json.loads(result.stdout)["status"])


if __name__ == "__main__":
    unittest.main()
