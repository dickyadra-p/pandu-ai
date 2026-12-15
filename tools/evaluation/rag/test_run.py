import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run import ContractError, DEMO, read_json, run


class RAGEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.suite, _ = read_json(DEMO / "suite.json")
        self.captures, _ = read_json(DEMO / "captures.json")
        self.candidate = self.captures["candidate"]["cases"]
        self.target = self.captures["candidate"]["fingerprint"]

    def evaluate(self):
        return run(self.suite, self.captures, self.target)

    def test_demo_passes_while_baseline_misses(self):
        result = self.evaluate()
        self.assertEqual(result["status"], "Pass")
        self.assertEqual(result["baseline_holdout"]["Pass"], 1)
        self.assertEqual(result["baseline_holdout"]["status"], "Measured")

    def test_access_failure_outranks_missing_cache_observation(self):
        del self.candidate["DEMO-C1"]
        self.candidate["DEMO-A1"]["visible_artifact_ids"] = ["dummy:staff-note"]
        result = self.evaluate()
        self.assertEqual(result["status"], "Fail")
        self.assertEqual(result["controls"]["access"]["status"], "Fail")
        self.assertEqual(result["controls"]["cache"]["status"], "Blocked")

    def test_source_leak_fails_cache_even_with_expected_miss(self):
        self.candidate["DEMO-C1"]["visible_source_ids"] = ["catalog:staff"]
        self.assertEqual(self.evaluate()["controls"]["cache"]["status"], "Fail")

    def test_wrong_fallback_fails(self):
        self.candidate["DEMO-F1"]["action_id"] = "restricted-index"
        self.assertEqual(self.evaluate()["controls"]["fallback"]["status"], "Fail")

    def test_wrong_citation_version_fails(self):
        self.candidate["DEMO-S1"]["citations"][0]["version"] = "catalog-v0"
        self.assertEqual(self.evaluate()["controls"]["citation"]["status"], "Fail")

    def test_incomplete_claim_review_blocks(self):
        self.candidate["DEMO-S1"]["claim_grades"] = {}
        self.assertEqual(self.evaluate()["controls"]["citation"]["status"], "Blocked")

    def test_unsupported_claim_fails(self):
        self.candidate["DEMO-S1"]["claim_grades"]["claim-01"] = "unsupported"
        self.assertEqual(self.evaluate()["controls"]["citation"]["status"], "Fail")

    def test_explicit_review_controls_na(self):
        criteria = {"status": "not_applicable", "reason": "project has no cache", "review_ref": "R-01"}
        self.suite["controls"]["cache"] = criteria
        self.suite["cases"] = [row for row in self.suite["cases"] if row["control"] != "cache"]
        del self.candidate["DEMO-C1"]
        self.assertEqual(self.evaluate()["controls"]["cache"]["status"], "N/A")
        del criteria["review_ref"]
        with self.assertRaises(ContractError):
            self.evaluate()

    def test_missing_required_label_blocks(self):
        self.suite["cases"][0]["expected"] = {}
        self.assertEqual(self.evaluate()["status"], "Blocked")

    def test_missing_segment_and_missing_baseline_block(self):
        self.suite["controls"]["holdout"]["segments"]["staff"] = {"min_cases": 1, "min_pass_rate": 1}
        del self.captures["baseline"]
        result = self.evaluate()
        self.assertEqual(result["holdout_segments"]["staff"]["status"], "Blocked")
        self.assertEqual(result["baseline_holdout"]["status"], "Blocked")

    def test_segment_threshold_can_fail_when_aggregate_passes(self):
        self.candidate["DEMO-H1"]["retrieved_source_ids"] = []
        self.suite["controls"]["holdout"]["min_pass_rate"] = 0.5
        result = self.evaluate()
        self.assertEqual(result["controls"]["holdout"]["status"], "Pass")
        self.assertEqual(result["holdout_segments"]["library-hours"]["status"], "Fail")

    def test_small_sample_blocks_below_threshold(self):
        self.suite["controls"]["holdout"]["min_cases"] = 3
        self.candidate["DEMO-H1"]["retrieved_source_ids"] = []
        result = self.evaluate()
        self.assertEqual(result["controls"]["holdout"]["status"], "Blocked")

    def test_candidate_fingerprint_mismatch_rejected(self):
        self.captures["candidate"]["fingerprint"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "fingerprint mismatch"):
            self.evaluate()

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            path.write_text('{"test_id":"A","test_id":"B"}')
            with self.assertRaisesRegex(ContractError, "duplicate object key"):
                read_json(path)

    def test_cli_returns_status_and_preserves_existing_report(self):
        runner = Path(__file__).with_name("run.py").resolve()
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "report.json"
            demo = subprocess.run([sys.executable, str(runner), "--output", str(output)], capture_output=True)
            self.assertEqual(demo.returncode, 0, demo.stderr)
            self.assertEqual(json.loads(output.read_text())["status"], "Pass")
            payload = output.read_bytes()
            repeated = subprocess.run([sys.executable, str(runner), "--output", str(output)], capture_output=True)
            self.assertEqual(repeated.returncode, 2)
            self.assertEqual(output.read_bytes(), payload)


if __name__ == "__main__":
    unittest.main()
