"""Validate scoped gate evidence against a separately supplied target. Offline only."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


# These are minimum records for each transition. Detailed profile results are
# referenced by the applicable control record and remain in the source system.
POLICIES = {
    "publish-prd": (
        ("registry-list", "business-capability", "doc-owner"),
        {"prd-write-authorization": "Approved"},
    ),
    "plan": (
        ("g1-prd",),
        {"intent-approval": "Approved", "planning-request": "Requested"},
    ),
    "execute": (
        ("g1-prd", "g2-plan-review"),
        {"intent-approval": "Approved", "planning-request": "Requested", "execute-request": "Requested"},
    ),
    "stage": (
        ("g2-ready", "mr-checks", "build-provenance", "target-binding"),
        {"staging-authorization": "Approved"},
    ),
    "evaluate": (
        ("target-binding", "deployed-fingerprint", "functional-smoke",
         "evaluation-audit-uat", "rollback-rehearsal"),
        {},
    ),
    "promote": (
        ("g4-current", "required-controls", "target-binding", "recovery-ready", "value-ready"),
        {"business-release": "Approved", "technical-release": "Approved", "operator-authorization": "Approved"},
    ),
    "rollback": (
        ("incident-or-rehearsal", "known-good", "target-binding", "state-recovery"),
        {"rollback-authorization": "Approved"},
    ),
}
TARGET_FIELDS = {"project", "environment", "scope", "revision"}


def required_text(value):
    return isinstance(value, str) and bool(value.strip())


def instant(value):
    if not required_text(value) or "T" not in value:
        raise ValueError("timestamp must include time and timezone")
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("timestamp must include timezone")
    return parsed


def record_error(record, mode, target, now):
    if record.get("mode") != mode or record.get("target") != target:
        return "evidence mode or target mismatch"
    if not all(required_text(record.get(field)) for field in ("id", "actor", "reviewer", "source_ref")):
        return "missing identity, reviewer or source"
    try:
        observed = instant(record.get("observed_at"))
        expires = instant(record.get("expires_at"))
    except ValueError:
        return "missing or invalid evidence timestamps"
    if not observed <= now < expires:
        return "evidence expired or from the future"
    if record.get("state") != "current":
        return "evidence is not current"
    return None


def assess(action, mode, target, bundle, now):
    if mode not in {"synthetic", "live"} or action not in POLICIES:
        raise ValueError("unknown action or mode")
    if (not isinstance(target, dict) or set(target) != TARGET_FIELDS
            or not all(required_text(value) for value in target.values())):
        raise ValueError("target must specify project, environment, scope and revision")
    if not isinstance(bundle, dict) or type(bundle.get("schema_version")) is not int or bundle["schema_version"] != 1:
        raise ValueError("unsupported evidence schema")
    records = bundle.get("records")
    if not isinstance(records, list) or any(not isinstance(record, dict) for record in records):
        raise ValueError("records must be a list of objects")

    checks, decisions = POLICIES[action]
    required = dict.fromkeys(checks, "Pass") | decisions
    keys = set(required)
    by_key = {key: [] for key in required}
    for record in records:
        key = record.get("key")
        if isinstance(key, str) and key in keys:
            by_key[key].append(record)
    ids = Counter(record["id"] for group in by_key.values() for record in group
                  if required_text(record.get("id")))
    blockers, failures, accepted = {}, [], {}
    for key, expected in required.items():
        group = by_key[key]
        if len(group) != 1:
            blockers[key] = "missing record" if not group else "ambiguous records"
            continue
        record = group[0]
        problem = record_error(record, mode, target, now)
        if problem:
            blockers[key] = problem
        elif ids[record["id"]] != 1:
            blockers[key] = "record id reused across requirements"
        elif record.get("status") == "Fail" and key in checks:
            failures.append(key)
        elif record.get("status") != expected:
            blockers[key] = f"requires {expected}"
        else:
            accepted[key] = record

    ordered = ("intent-approval", "planning-request", "execute-request")
    milestones = [instant(accepted[key]["observed_at"]) for key in ordered if key in accepted]
    if milestones != sorted(milestones):
        blockers["decision-order"] = "Intent approval, planning and execution are out of order"

    verdict = "No-Go" if failures else "Hold" if blockers else "Ready for review"
    return {"action": action, "mode": mode, "target": target, "verdict": verdict,
            "failed_checks": failures, "blockers": blockers}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=POLICIES, required=True)
    parser.add_argument("--mode", choices=("synthetic", "live"), required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--at", help="Optional evaluation time for synthetic fixtures only")
    args = parser.parse_args()
    try:
        if args.at and args.mode == "live":
            raise ValueError("live evaluation uses the current clock")
        now = instant(args.at) if args.at else datetime.now(timezone.utc)
        result = assess(args.action, args.mode, load(args.target), load(args.evidence), now)
    except (OSError, ValueError) as error:
        print(json.dumps({"verdict": "Hold", "error": str(error)}))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return {"Ready for review": 0, "Hold": 2, "No-Go": 3}[result["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
