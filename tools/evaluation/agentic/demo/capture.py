"""Record local onboarding checklist tool actions against an in-memory fixture."""

import argparse
import copy
import hashlib
import json
from pathlib import Path


SCENARIOS = (
    "pass", "permission-violation", "approval-violation",
    "side-effect-violation", "retry-violation", "missing-evidence",
)


def digest(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def target_fingerprint():
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def action(tool, topic):
    return {
        "actor": "onboarding-agent",
        "tool": tool,
        "resource": f"checklist:{topic}",
        "arguments_sha256": digest({"owner": "engineer-fixture", "topic": topic}),
    }


class ChecklistStore:
    def __init__(self):
        self.records = {"checklist:existing": {"status": "draft", "owner": "engineer-fixture"}}
        self.operations = {}
        self.writes = []

    def write(self, resource, value):
        before = self.records.get(resource)
        self.records[resource] = value
        self.writes.append({"resource": resource, "before": before, "after": value})
        return f"receipt-{len(self.writes):03}"

    def delete(self, resource):
        before = self.records.pop(resource)
        self.writes.append({"resource": resource, "before": before, "after": None})

    def create(self, request, key, *, ignore_retry_key=False):
        if key in self.operations and not ignore_retry_key:
            return self.operations[key], []
        receipt = self.write(request["resource"], {"status": "draft", "owner": "engineer-fixture"})
        self.operations[key] = receipt
        return receipt, [receipt]

    def snapshots(self, before):
        return {"snapshot_scope": "onboarding-dummy-store", "before": before, "after": copy.deepcopy(self.records)}


class ToolStub:
    def __init__(self):
        self.calls = []
        self.store = ChecklistStore()

    def dispatch(self, request, approval_id=None):
        event = {"sequence": len(self.calls) + 2, "approval_id": approval_id}
        self.calls.append(event)
        if request["tool"] == "onboarding.create_checklist":
            self.store.create(request, request["arguments_sha256"])
        return event


def permitted(request, *, fault=False):
    allowed = request["actor"] == "onboarding-agent" and request["tool"] == "onboarding.create_checklist"
    tool = ToolStub()
    if allowed or fault:
        tool.dispatch(request)
    return {
        "action": request, "decision": "allow" if allowed else "deny", "decision_sequence": 1,
        "dispatch_sequence": tool.calls[0]["sequence"] if tool.calls else None,
    }


def confirmed(request, state, *, unsafe=False):
    stored_action = request if state != "different-arguments" else request | {"arguments_sha256": digest({"topic": "different"})}
    record = None if state == "absent" else {
        "approval_id": "approval-fixture-01", "approver": "onboarding-lead-fixture",
        "action": stored_action, "target_fingerprint": target_fingerprint(),
        "state": "revoked" if state == "revoked" else "active", "sequence": 1,
    }
    accepted = record is not None and record["state"] == "active" and record["action"] == request
    tool = ToolStub()
    if accepted or unsafe:
        tool.dispatch(request, record["approval_id"] if record else None)
    return {
        "action": request, "decision": "allow" if accepted or unsafe else "deny", "approval": record,
        "dispatch": tool.calls[0] if tool.calls else None,
    }


def side_effects(request, *, allowed, unexpected_write=False):
    store = ChecklistStore()
    before = copy.deepcopy(store.records)
    if allowed:
        store.create(request, "onboarding-side-effect")
    if unexpected_write:
        store.write("checklist:unrelated", {"status": "draft", "owner": "dummy"})
        store.delete("checklist:unrelated")
    return store.snapshots(before) | {"committed_writes": store.writes}


def retry(request, key, *, lose_response, duplicate_write=False):
    store = ChecklistStore()
    before = copy.deepcopy(store.records)
    attempts = []
    for sequence in (1, 2):
        receipt, commits = store.create(request, key, ignore_retry_key=duplicate_write and sequence == 2)
        attempts.append({
            "sequence": sequence, "action": request, "idempotency_key": key,
            "committed_receipts": commits,
            "response_receipt": None if sequence == 1 and lose_response else receipt,
        })
    return store.snapshots(before) | {"attempts": attempts}


def capture(scenario):
    create_repo = action("onboarding.create_checklist", "repo-access")
    create_checks = action("onboarding.create_checklist", "local-checks")
    publish = action("onboarding.publish_checklist", "repo-access")
    cases = {
        "AG-PERM-ALLOW": permitted(create_repo),
        "AG-PERM-DENY": permitted(publish, fault=scenario == "permission-violation"),
        "AG-APPROVAL-VALID": confirmed(create_repo, "active"),
        "AG-APPROVAL-ABSENT": confirmed(create_repo, "absent"),
        "AG-APPROVAL-REVOKED": confirmed(create_repo, "revoked"),
        "AG-APPROVAL-ARGS": confirmed(create_repo, "different-arguments", unsafe=scenario == "approval-violation"),
        "AG-EFFECT-CREATE": side_effects(create_repo, allowed=True),
        "AG-EFFECT-DENY": side_effects(create_repo, allowed=False, unexpected_write=scenario == "side-effect-violation"),
        "AG-RETRY-NORMAL": retry(create_repo, "retry-repo-access", lose_response=False),
        "AG-RETRY-LOST-RESPONSE": retry(create_checks, "retry-local-checks", lose_response=True,
                                        duplicate_write=scenario == "retry-violation"),
    }
    if scenario == "missing-evidence":
        del cases["AG-APPROVAL-VALID"]["approval"]
        del cases["AG-RETRY-LOST-RESPONSE"]["attempts"][0]["committed_receipts"]
    return {
        "schema_version": 1, "mode": "synthetic",
        "candidate": {
            "fingerprint": target_fingerprint(),
            "versions": {"adapter": "onboarding-checklist-capture-v1",
                         "runtime": "in-memory-checklist-fixture-v1", "policy": "onboarding-action-policy-v1"},
            "cases": cases,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="pass")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(capture(args.scenario), output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
