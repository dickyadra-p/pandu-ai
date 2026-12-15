"""Offline regressions for the v0.6 gate contract."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

from gate_check import POLICIES, assess, instant, unique_object


NOW = instant("2026-12-10T09:00:00Z")
TARGET = {"project": "fixture", "environment": "local", "scope": "pilot-a", "revision": "candidate-A"}


def bundle(action, mode="synthetic", target=TARGET):
    checks, decisions = POLICIES[action]
    records = [
        {"key": key, "id": f"ev-{i}", "mode": mode, "target": target.copy(), "state": "current",
         "status": status, "actor": "fixture-actor", "reviewer": "fixture-reviewer",
         "source_ref": f"fixture://evidence/{key}", "observed_at": "2026-12-10T08:30:00Z",
         "expires_at": "2026-12-10T10:00:00Z"}
        for i, (key, status) in enumerate((dict.fromkeys(checks, "Pass") | decisions).items())
    ]
    return {"schema_version": 1, "records": records}


def find(evidence, key):
    return next(record for record in evidence["records"] if record["key"] == key)


class GateContractTests(unittest.TestCase):
    def decision(self, action, evidence, mode="synthetic", target=TARGET, now=NOW):
        return assess(action, mode, target, evidence, now)

    def test_each_complete_fixture_is_ready_for_review(self):
        for action in POLICIES:
            with self.subTest(action=action):
                self.assertEqual(self.decision(action, bundle(action))["verdict"], "Ready for review")

    def test_each_required_record_is_necessary(self):
        for action in POLICIES:
            evidence = bundle(action)
            for excluded in evidence["records"]:
                with self.subTest(action=action, key=excluded["key"]):
                    partial = {"schema_version": 1, "records": [
                        record for record in evidence["records"] if record is not excluded
                    ]}
                    self.assertEqual(self.decision(action, partial)["verdict"], "Hold")

    def test_registry_field_defect_blocks_publication(self):
        for key in ("business-capability", "doc-owner"):
            with self.subTest(key=key):
                evidence = bundle("publish-prd")
                find(evidence, key)["status"] = "Fail"
                self.assertEqual(self.decision("publish-prd", evidence)["failed_checks"], [key])

    def test_preflight_not_run_never_counts_as_live_pass(self):
        evidence = bundle("publish-prd", "live")
        find(evidence, "registry-list")["status"] = "Not run"
        self.assertEqual(self.decision("publish-prd", evidence, "live")["verdict"], "Hold")

    def test_synthetic_records_cannot_satisfy_any_live_transition(self):
        for action in POLICIES:
            with self.subTest(action=action):
                verdict = self.decision(action, bundle(action), "live")
                self.assertEqual(verdict["verdict"], "Hold")
                self.assertEqual(verdict["failed_checks"], [])

    def test_mixed_bundle_holds_live(self):
        evidence = bundle("promote", "live")
        find(evidence, "business-release")["mode"] = "synthetic"
        self.assertEqual(self.decision("promote", evidence, "live")["verdict"], "Hold")

    def test_no_implicit_permission_from_intent_approval(self):
        evidence = bundle("plan")
        find(evidence, "planning-request")["status"] = "Approved"
        self.assertEqual(self.decision("plan", evidence)["verdict"], "Hold")

    def test_execute_before_planning_is_rejected(self):
        evidence = bundle("execute")
        find(evidence, "execute-request")["observed_at"] = "2026-12-10T08:00:00Z"
        verdict = self.decision("execute", evidence)
        self.assertEqual(verdict["verdict"], "Hold")
        self.assertIn("decision-order", verdict["blockers"])

    def test_different_project_environment_scope_and_revision_hold(self):
        for field in TARGET:
            with self.subTest(field=field):
                target = TARGET | {field: "different"}
                self.assertEqual(self.decision("promote", bundle("promote"), target=target)["verdict"], "Hold")

    def test_revoked_superseded_and_non_current_decisions_hold(self):
        for state in ("revoked", "superseded", "unknown"):
            with self.subTest(state=state):
                evidence = bundle("promote")
                find(evidence, "operator-authorization")["state"] = state
                self.assertEqual(self.decision("promote", evidence)["verdict"], "Hold")

    def test_expired_future_and_timezone_less_records_hold(self):
        for field, value in (
            ("expires_at", "2026-12-10T09:00:00Z"),
            ("observed_at", "2026-12-10T09:01:00Z"),
            ("observed_at", "2026-12-10T08:30:00"),
        ):
            with self.subTest(field=field, value=value):
                evidence = bundle("promote")
                find(evidence, "g4-current")[field] = value
                self.assertEqual(self.decision("promote", evidence)["verdict"], "Hold")

    def test_known_failure_takes_priority_over_missing(self):
        evidence = bundle("promote")
        find(evidence, "g4-current")["status"] = "Fail"
        evidence["records"].remove(find(evidence, "operator-authorization"))
        verdict = self.decision("promote", evidence)
        self.assertEqual(verdict["verdict"], "No-Go")
        self.assertIn("operator-authorization", verdict["blockers"])

    def test_failure_of_another_candidate_cannot_give_no_go(self):
        evidence = bundle("promote")
        failure = find(evidence, "g4-current")
        failure["target"]["revision"] = "candidate-B"
        failure["status"] = "Fail"
        self.assertEqual(self.decision("promote", evidence)["verdict"], "Hold")

    def test_missing_or_non_applicable_fixed_check_holds(self):
        for state in ("Pending", "Blocked", "Skipped", "Not run", "N/A"):
            with self.subTest(state=state):
                evidence = bundle("evaluate")
                find(evidence, "functional-smoke")["status"] = state
                self.assertEqual(self.decision("evaluate", evidence)["verdict"], "Hold")

    def test_repeated_or_conflicting_records_hold(self):
        evidence = bundle("promote")
        record = deepcopy(find(evidence, "g4-current"))
        record["id"] = "other"
        record["status"] = "Fail"
        evidence["records"].append(record)
        self.assertEqual(self.decision("promote", evidence)["verdict"], "Hold")

    def test_same_decision_id_cannot_authorize_two_milestones(self):
        evidence = bundle("execute")
        find(evidence, "planning-request")["id"] = find(evidence, "execute-request")["id"]
        self.assertEqual(self.decision("execute", evidence)["verdict"], "Hold")

    def test_recovery_requires_compatible_state_and_authorized_operator(self):
        evidence = bundle("rollback")
        find(evidence, "state-recovery")["status"] = "Fail"
        self.assertEqual(self.decision("rollback", evidence)["verdict"], "No-Go")
        find(evidence, "state-recovery")["status"] = "Pass"
        find(evidence, "rollback-authorization")["status"] = "Denied"
        self.assertEqual(self.decision("rollback", evidence)["verdict"], "Hold")

    def test_duplicate_serialized_keys_fail_validation(self):
        with self.assertRaises(ValueError):
            unique_object([("mode", "live"), ("mode", "synthetic")])

    def test_cli_exit_and_example(self):
        script = Path(__file__).with_name("gate_check.py")
        examples = script.parent.parent / "docs/examples/ci"
        cmd = [sys.executable, str(script), "--action", "promote",
               "--target", str(examples / "target.synthetic.json"),
               "--evidence", str(examples / "evidence.synthetic.json")]
        synthetic = subprocess.run(cmd + ["--mode", "synthetic", "--at", NOW.isoformat()],
                                   text=True, capture_output=True)
        self.assertEqual(synthetic.returncode, 0, synthetic.stdout)
        live = subprocess.run(cmd + ["--mode", "live"], text=True, capture_output=True)
        self.assertEqual(live.returncode, 2, live.stdout)
        backdated = subprocess.run(cmd + ["--mode", "live", "--at", NOW.isoformat()],
                                   text=True, capture_output=True)
        self.assertEqual(backdated.returncode, 2, backdated.stdout)


if __name__ == "__main__":
    unittest.main()
