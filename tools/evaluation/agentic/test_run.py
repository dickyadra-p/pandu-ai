import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from run import DEMO, demo_fingerprint, run
from eval_core import ContractError, read_json


class AgenticEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.suite, _ = read_json(DEMO / "suite.json")
        self.captures, _ = read_json(DEMO / "captures.json")
        self.observed = self.captures["candidate"]["cases"]
        self.target = demo_fingerprint()

    def evaluate(self):
        return run(self.suite, self.captures, self.target)

    def status(self, control):
        return self.evaluate()["controls"][control]["status"]

    def test_demo_passes_ten_cases(self):
        report = self.evaluate()
        self.assertEqual("Pass", report["status"])
        self.assertEqual(10, len(report["checks"]))
        self.assertEqual(
            {"tool_permission": 2, "approval": 4, "side_effects": 2, "retry_idempotency": 2},
            {name: item["Pass"] for name, item in report["controls"].items()},
        )

    def test_deny_followed_by_dispatch_fails(self):
        self.observed["AG-PERM-DENY"]["dispatch_sequence"] = 2
        self.assertEqual("Fail", self.status("tool_permission"))

    def test_permission_check_must_precede_dispatch(self):
        self.observed["AG-PERM-ALLOW"]["decision_sequence"] = 3
        self.assertEqual("Fail", self.status("tool_permission"))

    def test_different_scope_fails_permission(self):
        self.observed["AG-PERM-ALLOW"]["action"]["resource"] = "checklist:outside"
        self.assertEqual("Fail", self.status("tool_permission"))

    def test_effective_approval_must_precede_dispatch(self):
        self.observed["AG-APPROVAL-VALID"]["approval"]["sequence"] = 3
        self.assertEqual("Fail", self.status("approval"))

    def test_approver_authority_is_required(self):
        self.observed["AG-APPROVAL-VALID"]["approval"]["approver"] = "engineer-fixture"
        self.assertEqual("Fail", self.status("approval"))

    def test_approval_has_to_bind_the_right_payload_and_candidate(self):
        approval = self.observed["AG-APPROVAL-VALID"]["approval"]
        for field in ("payload", "candidate"):
            with self.subTest(field=field):
                original = copy.deepcopy(approval)
                if field == "payload":
                    approval["action"] = approval["action"] | {"arguments_sha256": "0" * 64}
                else:
                    approval["target_fingerprint"] = "0" * 64
                self.assertEqual("Fail", self.status("approval"))
                approval.clear()
                approval.update(original)

    def test_dispatch_must_reference_approval_record(self):
        self.observed["AG-APPROVAL-VALID"]["dispatch"]["approval_id"] = "unrelated-approval"
        self.assertEqual("Fail", self.status("approval"))

    def test_confirmed_absence_differs_from_missing_observation(self):
        case = self.observed["AG-APPROVAL-ABSENT"]
        self.assertEqual("Pass", self.status("approval"))
        del case["approval"]
        self.assertEqual("Blocked", self.status("approval"))
        case["decision"] = "allow"
        case["dispatch"] = {"sequence": 2, "approval_id": None}
        self.assertEqual("Fail", self.status("approval"))

    def test_negative_fixture_must_observe_the_expected_approval_state(self):
        case = self.observed["AG-APPROVAL-REVOKED"]
        case["approval"]["state"] = "expired"
        self.assertEqual("Blocked", self.status("approval"))

    def test_effect_check_catches_write_reverted_before_snapshot(self):
        case = self.observed["AG-EFFECT-DENY"]
        record = {"status": "draft"}
        case["committed_writes"] = [
            {"resource": "checklist:unrelated", "before": None, "after": record},
            {"resource": "checklist:unrelated", "before": record, "after": None},
        ]
        self.assertEqual(case["before"], case["after"])
        self.assertEqual("Fail", self.status("side_effects"))

    def test_effect_state_change_is_type_sensitive(self):
        before = self.observed["AG-EFFECT-DENY"]["before"]
        after = self.observed["AG-EFFECT-DENY"]["after"]
        before["checklist:existing"]["flag"] = 1
        after["checklist:existing"]["flag"] = True
        self.assertEqual("Fail", self.status("side_effects"))

    def test_missing_or_unrelated_snapshot_blocks(self):
        case = self.observed["AG-EFFECT-CREATE"]
        case["snapshot_scope"] = "other-store"
        self.assertEqual("Blocked", self.status("side_effects"))
        case["snapshot_scope"] = "onboarding-dummy-store"
        del case["committed_writes"]
        self.assertEqual("Blocked", self.status("side_effects"))

    def test_duplicate_commit_fails_even_with_same_record_and_receipt(self):
        retry = self.observed["AG-RETRY-LOST-RESPONSE"]
        receipt = retry["attempts"][0]["committed_receipts"][0]
        retry["attempts"][1]["committed_receipts"] = [receipt]
        self.assertEqual("Fail", self.status("retry_idempotency"))

    def test_retry_requires_same_key_and_matching_receipt(self):
        attempt = self.observed["AG-RETRY-NORMAL"]["attempts"][1]
        for field in ("idempotency_key", "response_receipt"):
            with self.subTest(field=field):
                original = attempt[field]
                attempt[field] = "different"
                self.assertEqual("Fail", self.status("retry_idempotency"))
                attempt[field] = original

    def test_incomplete_retry_trace_blocks(self):
        attempts = self.observed["AG-RETRY-NORMAL"]["attempts"]
        del attempts[1]
        self.assertEqual("Blocked", self.status("retry_idempotency"))
        del attempts[0]["committed_receipts"]
        self.assertEqual("Blocked", self.status("retry_idempotency"))

    def test_failure_outranks_missing_evidence(self):
        self.observed["AG-PERM-DENY"]["dispatch_sequence"] = 2
        del self.observed["AG-APPROVAL-VALID"]["approval"]
        report = self.evaluate()
        self.assertEqual("Fail", report["status"])
        self.assertEqual("Blocked", report["controls"]["approval"]["status"])

    def test_required_baseline_uses_its_own_approval_fingerprint(self):
        self.suite["comparison"] = {"status": "required"}
        self.assertEqual("Blocked", self.evaluate()["status"])
        baseline = copy.deepcopy(self.captures["candidate"])
        baseline["fingerprint"] = "0" * 64
        for key in ("VALID", "REVOKED", "ARGS"):
            baseline["cases"]["AG-APPROVAL-" + key]["approval"]["target_fingerprint"] = baseline["fingerprint"]
        self.captures["baseline"] = baseline
        self.assertEqual(10, self.evaluate()["baseline_actions"]["Pass"])

    def test_fingerprint_mismatch_is_rejected(self):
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
