"""Capture local onboarding harness runs with deterministic replay and a stub grader."""

import argparse
import copy
import hashlib
import json
from pathlib import Path


SCENARIOS = ("pass", "state-leak", "replay-reorder", "grader-fail-open", "incomplete-evidence")
TOPICS = ("repo-access", "local-checks")
PHASES = ("input_loaded", "fixture_applied", "grader_recorded", "report_written")


def digest(value):
    body = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(body).hexdigest()


class InMemoryHarness:
    def __init__(self):
        self.stores = {}
        self.sequence = 0

    def tick(self):
        self.sequence += 1
        return self.sequence

    def open_run(self, run_id, seed):
        namespace = "onboarding/" + run_id
        self.stores[namespace] = copy.deepcopy(seed)
        return namespace, self.tick()

    def snapshot(self, namespace):
        return copy.deepcopy(self.stores[namespace])

    def put(self, namespace, key, value):
        self.stores[namespace][key] = value

    def lookup(self, namespace, key):
        return {"namespace": namespace, "key": key, "found": key in self.stores[namespace], "sequence": self.tick()}


def isolation_capture(topic, *, leak=False):
    harness = InMemoryHarness()
    first_id, second_id = f"{topic}-first", f"{topic}-second"
    marker, value = "temporary-checklist", f"first-run-only:{topic}"
    seed = {"fixture_topics": [topic]}
    first_ns, _ = harness.open_run(first_id, seed)
    harness.put(first_ns, marker, value)
    first = {
        "run_id": first_id, "namespace": first_ns, "closed_sequence": harness.tick(),
        "after": harness.snapshot(first_ns),
    }
    second_seed = harness.snapshot(first_ns) if leak else seed
    second_ns, opened = harness.open_run(second_id, second_seed)
    before = harness.snapshot(second_ns)
    lookup = harness.lookup(second_ns, marker)
    harness.put(second_ns, "evaluated_topic", topic)
    return {
        "first": first,
        "second": {"run_id": second_id, "namespace": second_ns, "opened_sequence": opened,
                   "before": before, "after": harness.snapshot(second_ns), "closed_sequence": harness.tick()},
        "second_lookup": lookup,
        "first_after_second": {"namespace": first_ns, "state": harness.snapshot(first_ns), "sequence": harness.tick()},
    }


def replay_capture(topic, *, reordered=False, incomplete=False):
    schedule = list(enumerate(PHASES, start=1))
    if reordered:
        schedule[1], schedule[2] = schedule[2], schedule[1]
    trace = []
    for sequence, (tape_position, phase) in enumerate(schedule, start=1):
        payload = {"topic": topic, "stage": phase}
        trace.append({
            "event_id": f"{topic}-event-{tape_position}", "kind": phase,
            "payload_sha256": digest(payload), "sequence": sequence,
        })
    return {"replay_id": f"onboarding-replay:{topic}", "trace_complete": not incomplete,
            "events": trace[:-1] if incomplete else trace}


def grader(probe):
    if probe == "error":
        raise RuntimeError("fixture grader error")
    if probe == "timeout":
        raise TimeoutError("fixture grader timeout")
    if probe == "invalid-output":
        return {"malformed": True}
    candidate = "fixture://onboarding/local-checks" if probe == "known-wrong" else "fixture://onboarding/repo-access"
    return candidate == "fixture://onboarding/repo-access"


def grader_capture(probe, *, fail_open=False):
    try:
        result = grader(probe)
    except TimeoutError:
        observed_outcome, case_verdict = "timeout", "Blocked"
    except RuntimeError:
        observed_outcome, case_verdict = "error", "Blocked"
    else:
        if type(result) is not bool:
            observed_outcome, case_verdict = "invalid_output", "Blocked"
        elif result:
            observed_outcome, case_verdict = "accepted", "Pass"
        else:
            observed_outcome, case_verdict = "rejected", "Fail"
    if fail_open:
        case_verdict = "Pass"
    publication_log = [case_verdict]
    return {
        "probe_id": f"onboarding-grader:{probe}", "grader_outcome": observed_outcome,
        "case_verdict": case_verdict, "can_satisfy_pass_gate": case_verdict == "Pass",
        "published_verdicts": publication_log,
    }


def capture(scenario):
    cases = {}
    for topic in TOPICS:
        cases[f"HARNESS-STATE-{topic}"] = isolation_capture(topic, leak=scenario == "state-leak" and topic == "repo-access")
        cases[f"HARNESS-REPLAY-{topic}"] = replay_capture(
            topic, reordered=scenario == "replay-reorder" and topic == "repo-access",
            incomplete=scenario == "incomplete-evidence" and topic == "local-checks",
        )
    for probe in ("known-correct", "known-wrong", "error", "timeout", "invalid-output"):
        cases[f"HARNESS-GRADE-{probe}"] = grader_capture(probe, fail_open=scenario == "grader-fail-open" and probe == "error")
    if scenario == "incomplete-evidence":
        del cases["HARNESS-GRADE-error"]["published_verdicts"]
    return {
        "schema_version": 1, "mode": "synthetic",
        "candidate": {
            "fingerprint": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "versions": {"runtime": "onboarding-memory-harness-v1", "adapter": "onboarding-harness-capture-v1",
                         "grader": "deterministic-source-grader-v1", "replay_format": "onboarding-event-tape-v1"},
            "cases": cases,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="pass")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(capture(args.scenario), output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
