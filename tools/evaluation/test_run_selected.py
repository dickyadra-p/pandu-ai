from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run_selected import DEFAULT_PROJECT, HERE, run_project, scoped_target, sha256
from eval_core import read_json
from gate_check import POLICIES


class SelectedRunTests(unittest.TestCase):
    def setUp(self):
        storage = tempfile.TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        self.root = Path(storage.name)
        self.project, _ = read_json(DEFAULT_PROJECT)
        self.target, _ = read_json(DEFAULT_PROJECT.parent / self.project["target"])
        self.project["target"] = "target.json"
        for entry in self.project["inputs"].values():
            for key in ("suite", "captures"):
                entry[key] = str((DEFAULT_PROJECT.parent / entry[key]).resolve())

    def write(self, file, data):
        path = self.root / file
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path

    def execute(self, output_name="out"):
        self.write("target.json", self.target)
        path = self.write("project.json", self.project)
        output = self.root / output_name
        output.mkdir()
        return run_project(path, output)

    def change_capture(self, name, change):
        entry = self.project["inputs"][name]
        capture, _ = read_json(Path(entry["captures"]))
        change(capture)
        path = self.write(name + "-edited.json", capture)
        entry["captures"] = str(path)
        entry["captures_sha256"] = sha256(path.read_bytes())

    def lock(self):
        self.project["target_revision"] = scoped_target(self.target)["revision"]

    def synthetic_packet(self, *, omit=(), fail=(), mismatch=()):
        now = datetime.now(timezone.utc)
        required = {}
        for action in ("evaluate", "promote"):
            checks, decisions = POLICIES[action]
            required.update(dict.fromkeys(checks, "Pass") | decisions)
        records = []
        for i, (key, status) in enumerate(required.items()):
            if key in omit:
                continue
            target = scoped_target(self.target)
            if key in mismatch:
                target = target | {"revision": "other-target"}
            records.append({
                "key": key, "id": f"fixture-{i}", "mode": "synthetic", "target": target, "state": "current",
                "status": "Fail" if key in fail else status, "actor": "fixture-actor", "reviewer": "fixture-reviewer",
                "source_ref": f"fixture://{key}", "observed_at": (now - timedelta(hours=1)).isoformat(),
                "expires_at": (now + timedelta(hours=1)).isoformat(),
            })
        self.project["gate_evidence"] = self.write("gates.json", {"schema_version": 1, "records": records}).name

    def test_default_runs_only_three_selected_suites_and_holds_for_other_g4_evidence(self):
        report = self.execute()
        self.assertEqual(["harness", "inference", "rag"], [row["suite"] for row in report["suites"]])
        self.assertEqual(68, sum(row["checks"] for row in report["suites"]))
        self.assertEqual("Pass", report["g4_review"]["suite_verdict"])
        self.assertEqual("Hold", report["g4_review"]["verdict"])
        self.assertEqual("Hold", report["go_no_go"]["recommendation"])
        self.assertTrue((self.root / "out/replay-project.json").is_file())

    def test_missing_selected_input_blocks_even_when_remaining_suites_pass(self):
        del self.project["inputs"]["harness"]
        report = self.execute()
        self.assertEqual(["harness"], report["g4_review"]["blocked_suites"])
        self.assertEqual("Hold", report["go_no_go"]["recommendation"])

    def test_bound_failure_outranks_missing_evidence(self):
        del self.project["inputs"]["harness"]
        def wrong_version(capture):
            observation = capture["candidate"]["cases"]["INF-VERSION-repo-access"]
            observation["effective_model"]["version"] = "wrong"
        self.change_capture("inference", wrong_version)
        report = self.execute()
        self.assertEqual(["harness"], report["g4_review"]["blocked_suites"])
        self.assertEqual(["inference"], report["g4_review"]["failed_suites"])
        self.assertEqual("No-Go", report["go_no_go"]["recommendation"])

    def test_wrong_fingerprint_is_blocked(self):
        self.change_capture("inference", lambda cap: cap["candidate"].update(fingerprint="0" * 64))
        report = self.execute()
        self.assertEqual(["inference"], report["g4_review"]["blocked_suites"])
        self.assertEqual([], report["g4_review"]["failed_suites"])

    def test_dirty_capture_mode_is_blocked(self):
        self.change_capture("inference", lambda cap: cap.update(mode="offline-replay"))
        report = self.execute()
        self.assertEqual(["inference"], report["g4_review"]["blocked_suites"])

    def test_suite_and_capture_hashes_are_pinned(self):
        suite, _ = read_json(Path(self.project["inputs"]["rag"]["suite"]))
        suite["rubric_version"] = "changed"
        self.project["inputs"]["rag"]["suite"] = str(self.write("weaker.json", suite))
        self.project["inputs"]["inference"]["captures_sha256"] = "0" * 64
        report = self.execute()
        self.assertEqual(["inference", "rag"], report["g4_review"]["blocked_suites"])

    def test_required_profile_cannot_drop_its_suite(self):
        del self.target["required_suites"]["rag"]
        del self.project["inputs"]["rag"]
        self.lock()
        with self.assertRaisesRegex(ValueError, "PROF-RAG requires"):
            self.execute()

    def test_target_selection_revision_is_pinned(self):
        self.target["scope"] = "other-scope"
        with self.assertRaisesRegex(ValueError, "target revision differ"):
            self.execute()

    def test_complete_synthetic_packet_can_recommend_pilot_only(self):
        self.synthetic_packet()
        report = self.execute()
        self.assertEqual("Ready for review", report["g4_review"]["verdict"])
        self.assertEqual("Go untuk pilot terbatas", report["go_no_go"]["recommendation"])
        self.assertFalse(report["go_no_go"]["applies_to_actual_release"])
        self.assertEqual("Not run", report["go_no_go"]["actual_release_approval"])

    def test_recommendation_can_precede_release_approval_but_promotion_holds(self):
        decisions = tuple(POLICIES["promote"][1])
        self.synthetic_packet(omit=decisions)
        report = self.execute()
        result = report["go_no_go"]
        self.assertEqual("Go untuk pilot terbatas", result["recommendation"])
        self.assertEqual("Hold", result["gate_records"]["verdict"])
        self.assertEqual(list(decisions), result["missing_decisions"])

    def test_existing_approval_record_with_wrong_target_holds_recommendation(self):
        self.synthetic_packet(mismatch=("business-release",))
        report = self.execute()
        self.assertEqual("Hold", report["go_no_go"]["recommendation"])
        self.assertIn("business-release", report["go_no_go"]["recommendation_blockers"])

    def test_g4_can_be_ready_while_roi_value_ready_evidence_is_missing(self):
        self.synthetic_packet(omit=("value-ready",))
        report = self.execute()
        self.assertEqual("Ready for review", report["g4_review"]["verdict"])
        self.assertEqual("Hold", report["go_no_go"]["recommendation"])
        self.assertIn("value-ready", report["go_no_go"]["gate_records"]["blockers"])

    def test_proven_value_failure_can_require_no_go(self):
        self.synthetic_packet(fail=("value-ready",))
        report = self.execute()
        self.assertEqual("No-Go", report["go_no_go"]["recommendation"])

    def test_wrong_scope_gate_failure_cannot_require_no_go(self):
        self.synthetic_packet(fail=("value-ready",), mismatch=("value-ready",))
        report = self.execute()
        self.assertEqual("Hold", report["go_no_go"]["recommendation"])

    def test_all_five_suites_can_be_selected_for_a_different_project_scope(self):
        self.target["scope"] = "extended-onboarding-fixture"
        self.target["active_profiles"] += ["PROF-ACTION", "PROF-DATA"]
        for name, artifact in (("agentic", "capture.py"), ("ml_dl", "checkpoint.json")):
            base = HERE / name / "demo"
            suite, captures = base / "suite.json", base / "captures.json"
            self.target["required_suites"][name] = {
                "fingerprint": sha256((base / artifact).read_bytes()), "suite_sha256": sha256(suite.read_bytes()),
                "reason": "extended synthetic use case",
            }
            self.project["inputs"][name] = {
                "suite": str(suite), "captures": str(captures), "captures_sha256": sha256(captures.read_bytes()),
            }
        self.lock()
        report = self.execute()
        self.assertEqual(5, len(report["suites"]))
        self.assertEqual(81, sum(row["checks"] for row in report["suites"]))
        self.assertEqual("Pass", report["g4_review"]["suite_verdict"])

    def test_replay_manifest_is_portable_to_another_output_directory(self):
        report = self.execute()
        output = self.root / "second"
        output.mkdir()
        replay = run_project(self.root / "out/replay-project.json", output)
        self.assertEqual(report["target"], replay["target"])
        self.assertEqual(report["g4_review"], replay["g4_review"])

    def test_cli_writes_both_review_formats_and_preserves_existing_directory(self):
        output = self.root / "cli"
        command = [sys.executable, "-B", str(HERE / "run_selected.py"), "--output", str(output)]
        self.assertEqual(2, subprocess.run(command, capture_output=True).returncode)
        review = (output / "REVIEW.md").read_bytes()
        self.assertIn(b"G4 Hold", review)
        self.assertTrue((output / "review.json").is_file())
        self.assertEqual(2, subprocess.run(command, capture_output=True).returncode)
        self.assertEqual(review, (output / "REVIEW.md").read_bytes())


if __name__ == "__main__":
    unittest.main()
