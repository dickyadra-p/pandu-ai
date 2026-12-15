"""Evaluate local harness isolation, replay order, and grader handling."""

import hashlib
import json
from pathlib import Path
import sys

ENTRYPOINT = Path(__file__).resolve()
sys.path.insert(0, str(ENTRYPOINT.parents[1]))

from eval_core import (
    applicability, boolean, compare_baseline, evaluate_cases, fields, fingerprint,
    overall_status, positive, report_context, require, run_cli, segment_counts,
    summarize_controls, text, validate_captures, validate_case_index, validate_suite_header,
)

DEMO = ENTRYPOINT.parent / "demo"
CONTROLS = ("state_isolation", "replay_order", "grader_failure")
GRADER_OUTCOME = {
    "accepted": "Pass",
    "rejected": "Fail",
    "error": "Blocked",
    "timeout": "Blocked",
    "invalid_output": "Blocked",
}
EVENT_FIELDS = ("event_id", "kind", "payload_sha256")


def state(value):
    require(isinstance(value, dict), "state snapshot must be an object")
    # Exact JSON comparison distinguishes false from 0 and true from 1.
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def events(records, observed=False):
    require(isinstance(records, list), "replay events must be an array")
    projections = []
    sequences = []
    for record in records:
        required = (*EVENT_FIELDS, "sequence") if observed else EVENT_FIELDS
        fields(record, required)
        projected = (text(record["event_id"]), text(record["kind"]), fingerprint(record["payload_sha256"]))
        projections.append(projected)
        if observed:
            sequences.append(positive(record["sequence"]))
    return projections, sequences


def validate_expected(case):
    expected = case["expected"]
    control = case["control"]
    if control == "state_isolation":
        fields(expected, ("first_run_id", "second_run_id", "marker_key", "marker_value", "second_seed"))
        first, second = text(expected["first_run_id"]), text(expected["second_run_id"])
        require(first != second, "isolation requires two distinct run IDs")
        marker = text(expected["marker_key"])
        text(expected["marker_value"])
        state(expected["second_seed"])
        require(marker not in expected["second_seed"], "isolation marker must be absent from the seed")
    elif control == "replay_order":
        fields(expected, ("replay_id", "events"))
        text(expected["replay_id"])
        wanted, _ = events(expected["events"])
        require(bool(wanted) and len(set(item[0] for item in wanted)) == len(wanted),
                "expected replay needs at least one event and unique event IDs")
    else:
        fields(expected, ("probe_id", "grader_outcome"))
        text(expected["probe_id"])
        require(text(expected["grader_outcome"]) in GRADER_OUTCOME, "unknown expected grader outcome")


def check_isolation(expected, observed):
    fields(observed, ("first", "second", "first_after_second", "second_lookup"))
    first, second = observed["first"], observed["second"]
    fields(first, ("run_id", "namespace", "closed_sequence", "after"))
    fields(second, ("run_id", "namespace", "opened_sequence", "closed_sequence", "before", "after"))
    require(first["run_id"] == expected["first_run_id"] and second["run_id"] == expected["second_run_id"],
            "capture does not refer to the expected run pair")
    first_namespace = text(first["namespace"])
    second_namespace = text(second["namespace"])

    preserved = observed["first_after_second"]
    lookup = observed["second_lookup"]
    fields(preserved, ("namespace", "state", "sequence"))
    fields(lookup, ("namespace", "key", "found", "sequence"))
    require(preserved["namespace"] == first_namespace and lookup["namespace"] == second_namespace,
            "cross-run observation is missing a matched namespace")
    marker = expected["marker_key"]
    require(lookup["key"] == marker, "cross-run lookup does not target the isolation marker")
    sequence = [
        positive(first["closed_sequence"]), positive(second["opened_sequence"]), positive(lookup["sequence"]),
        positive(second["closed_sequence"]), positive(preserved["sequence"]),
    ]
    require(sequence == sorted(set(sequence)), "capture does not establish the sequential snapshot lifecycle")
    stored = state(first["after"])
    require(first["after"].get(marker) == expected["marker_value"], "first run did not establish the isolation marker")
    initial = state(second["before"])
    state(second["after"])
    preserved_state = state(preserved["state"])
    found = boolean(lookup["found"])
    return (
        first_namespace != second_namespace
        and initial == state(expected["second_seed"])
        and marker not in second["after"]
        and not found
        and stored == preserved_state
    )


def check_replay(expected, observed):
    fields(observed, ("replay_id", "trace_complete", "events"))
    require(observed["replay_id"] == expected["replay_id"], "capture refers to a different replay")
    complete = boolean(observed["trace_complete"])
    wanted, _ = events(expected["events"])
    recorded, sequence = events(observed["events"], observed=True)
    positions = {event: index for index, event in enumerate(wanted)}
    if any(event not in positions for event in recorded):
        return False
    ranks = [positions[event] for event in recorded]
    if sequence != sorted(set(sequence)) or ranks != sorted(set(ranks)):
        return False
    require(complete, "replay trace ended before the complete trace was observed")
    return recorded == wanted and sequence == list(range(1, len(wanted) + 1))


def check_grader(expected, observed):
    fields(observed, ("probe_id", "grader_outcome", "case_verdict", "can_satisfy_pass_gate", "published_verdicts"))
    require(observed["probe_id"] == expected["probe_id"], "capture refers to a different grader probe")
    seen = text(observed["grader_outcome"])
    verdict = text(observed["case_verdict"])
    require(seen in GRADER_OUTCOME, "unknown captured grader outcome")
    require(verdict in ("Pass", "Fail", "Blocked"), "unknown harness verdict")
    eligible = boolean(observed["can_satisfy_pass_gate"])
    published = observed["published_verdicts"]
    require(isinstance(published, list) and all(item in ("Pass", "Fail", "Blocked") for item in published),
            "published verdicts must be a status array")
    target = GRADER_OUTCOME[expected["grader_outcome"]]
    return (
        seen == expected["grader_outcome"]
        and verdict == target
        and eligible == (target == "Pass")
        and all(item == target for item in published)
        and (target != "Pass" or "Pass" in published)
    )


def outcome(case, observed):
    check = {
        "state_isolation": check_isolation,
        "replay_order": check_replay,
        "grader_failure": check_grader,
    }[case["control"]]
    return check(case["expected"], observed)


def validate_suite(suite):
    validate_suite_header(suite, CONTROLS)
    for config in suite["controls"].values():
        require(applicability(config, ("min_cases",)) == "required", "all harness smoke controls are required")
        positive(config["min_cases"])
    validate_case_index(suite)


def run(suite, captures, target):
    validate_suite(suite)
    cases = suite["cases"]
    candidate = validate_captures(suite, captures, target, cases, ("runtime", "adapter", "grader", "replay_format"))
    checks = evaluate_cases(cases, candidate["cases"], validate_expected, outcome)
    summary = summarize_controls(checks, suite["controls"])
    baseline, baseline_summary = compare_baseline(
        suite["comparison"], cases, captures.get("baseline", {}), validate_expected, outcome,
    )
    return {
        **report_context(suite, captures, target),
        "status": overall_status([*summary.values(), baseline_summary]),
        "controls": summary, "segment_counts": segment_counts(checks),
        "baseline_harness": baseline_summary, "checks": checks, "baseline_checks": baseline,
    }


def demo_fingerprint():
    return hashlib.sha256((DEMO / "capture.py").read_bytes()).hexdigest()


def main():
    return run_cli(run, DEMO, demo_fingerprint, ENTRYPOINT, "RUN-HARNESS-", __doc__)


if __name__ == "__main__":
    sys.exit(main())
