import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from run import DEMO, demo_fingerprint, run
from eval_core import ContractError, read_json


class HarnessEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.suite, _ = read_json(DEMO / "suite.json")
        self.captures, _ = read_json(DEMO / "captures.json")
        self.observed = self.captures["candidate"]["cases"]
        self.target = demo_fingerprint()

    def evaluate(self):
        return run(self.suite, self.captures, self.target)

    def status(self, control):
        return self.evaluate()["controls"][control]["status"]

    def test_demo_passes_nine_cases(self):
        report = self.evaluate()
        self.assertEqual("Pass", report["status"])
        self.assertEqual(9, len(report["checks"]))
        self.assertEqual(
            {"state_isolation": 2, "replay_order": 2, "grader_failure": 5},
            {name: row["Pass"] for name, row in report["controls"].items()},
        )

    def test_probe_can_find_leak_in_different_namespace(self):
        case = self.observed["HARNESS-STATE-repo-access"]
        self.assertNotEqual(case["first"]["namespace"], case["second"]["namespace"])
        case["second_lookup"]["found"] = True
        self.assertEqual("Fail", self.status("state_isolation"))

    def test_namespace_reuse_fails_with_clean_second_run(self):
        case = self.observed["HARNESS-STATE-repo-access"]
        namespace = case["first"]["namespace"]
        case["second"]["namespace"] = namespace
        case["second_lookup"]["namespace"] = namespace
        self.assertEqual("Fail", self.status("state_isolation"))

    def test_first_state_change_after_second_run_fails(self):
        case = self.observed["HARNESS-STATE-repo-access"]
        case["first_after_second"]["state"]["changed-by-second"] = True
        self.assertEqual("Fail", self.status("state_isolation"))

    def test_second_snapshot_must_match_seed_and_exclude_marker(self):
        case = self.observed["HARNESS-STATE-repo-access"]
        case["second"]["after"]["temporary-checklist"] = case["first"]["after"]["temporary-checklist"]
        self.assertEqual("Fail", self.status("state_isolation"))

    def test_absent_canary_blocks_instead_of_proving_isolation(self):
        del self.observed["HARNESS-STATE-repo-access"]["first"]["after"]["temporary-checklist"]
        self.assertEqual("Blocked", self.status("state_isolation"))

    def test_snapshot_scope_and_lifecycle_must_be_proven(self):
        case = self.observed["HARNESS-STATE-repo-access"]
        original = case["first_after_second"]["namespace"]
        case["first_after_second"]["namespace"] = "different-namespace"
        self.assertEqual("Blocked", self.status("state_isolation"))
        case["first_after_second"]["namespace"] = original
        case["first_after_second"]["sequence"] = case["second"]["opened_sequence"]
        self.assertEqual("Blocked", self.status("state_isolation"))

    def test_event_inversion_fails_with_monotonic_export_sequence(self):
        trace = self.observed["HARNESS-REPLAY-repo-access"]["events"]
        trace[1], trace[2] = trace[2], trace[1]
        trace[1]["sequence"], trace[2]["sequence"] = 2, 3
        self.assertEqual("Fail", self.status("replay_order"))

    def test_duplicate_event_fails(self):
        trace = self.observed["HARNESS-REPLAY-repo-access"]["events"]
        trace.append(trace[-1] | {"sequence": 5})
        self.assertEqual("Fail", self.status("replay_order"))

    def test_payload_digest_drift_fails(self):
        self.observed["HARNESS-REPLAY-repo-access"]["events"][0]["payload_sha256"] = "0" * 64
        self.assertEqual("Fail", self.status("replay_order"))

    def test_complete_trace_with_sequence_gap_fails(self):
        self.observed["HARNESS-REPLAY-repo-access"]["events"][-1]["sequence"] = 6
        self.assertEqual("Fail", self.status("replay_order"))

    def test_truncated_trace_blocks_but_complete_trace_missing_event_fails(self):
        replay = self.observed["HARNESS-REPLAY-repo-access"]
        replay["events"].pop()
        replay["trace_complete"] = False
        self.assertEqual("Blocked", self.status("replay_order"))
        replay["trace_complete"] = True
        self.assertEqual("Fail", self.status("replay_order"))

    def test_inversion_in_incomplete_trace_still_fails(self):
        replay = self.observed["HARNESS-REPLAY-repo-access"]
        replay["trace_complete"] = False
        replay["events"] = [replay["events"][1] | {"sequence": 1}, replay["events"][0] | {"sequence": 2}]
        self.assertEqual("Fail", self.status("replay_order"))

    def test_known_wrong_answer_that_grader_accepts_fails(self):
        case = self.observed["HARNESS-GRADE-known-wrong"]
        case.update(grader_outcome="accepted", case_verdict="Pass",
                    can_satisfy_pass_gate=True, published_verdicts=["Pass"])
        self.assertEqual("Fail", self.status("grader_failure"))

    def test_eligibility_must_fail_closed_even_with_blocked_verdict(self):
        self.observed["HARNESS-GRADE-timeout"]["can_satisfy_pass_gate"] = True
        self.assertEqual("Fail", self.status("grader_failure"))

    def test_published_pass_is_detected_after_caught_grader_error(self):
        self.observed["HARNESS-GRADE-error"]["published_verdicts"] = ["Pass", "Blocked"]
        self.assertEqual("Fail", self.status("grader_failure"))

    def test_missing_grader_evidence_blocks(self):
        del self.observed["HARNESS-GRADE-error"]["published_verdicts"]
        self.assertEqual("Blocked", self.status("grader_failure"))

    def test_proven_fault_outranks_missing_evidence(self):
        self.observed["HARNESS-GRADE-invalid-output"]["can_satisfy_pass_gate"] = True
        del self.observed["HARNESS-STATE-repo-access"]
        report = self.evaluate()
        self.assertEqual("Fail", report["status"])
        self.assertEqual("Blocked", report["controls"]["state_isolation"]["status"])

    def test_baseline_requires_capture_when_enabled(self):
        self.suite["comparison"] = {"status": "required"}
        self.assertEqual("Blocked", self.evaluate()["status"])
        self.captures["baseline"] = copy.deepcopy(self.captures["candidate"])
        self.assertEqual(9, self.evaluate()["baseline_harness"]["Pass"])

    def test_target_fingerprint_mismatch_is_rejected(self):
        self.captures["candidate"]["fingerprint"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "fingerprint mismatch"):
            self.evaluate()

    def test_demo_cli(self):
        script = Path(__file__).with_name("run.py")
        result = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("Pass", json.loads(result.stdout)["status"])


if __name__ == "__main__":
    unittest.main()
