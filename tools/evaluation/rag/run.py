"""Evaluate recorded RAG observations with the Python standard library only."""

import hashlib
from pathlib import Path
import sys

ENTRYPOINT = Path(__file__).resolve()
sys.path.insert(0, str(ENTRYPOINT.parents[1]))

from eval_core import (  # Public contract helpers remain importable for existing callers.
    ContractError, applicability, boolean, compare_baseline, evaluate_cases,
    fields, ids, nonempty, overall_status, positive, read_json, report_context,
    require, run_cli, segment_counts, summarize, summarize_controls, text,
    validate_captures, validate_case_index, validate_suite_header,
)

CONTROLS = ("holdout", "access", "cache", "citation", "fallback")
DEMO = ENTRYPOINT.parent / "demo"

def citations(value, minimum=0):
    require(isinstance(value, list), "expected citation references")
    references = []
    for item in value:
        fields(item, ("source_id", "section_id", "version"))
        references.append(tuple(text(item[key]) for key in ("source_id", "section_id", "version")))
    require(len(references) >= minimum, f"expected at least {minimum} citations")
    require(len(references) == len(set(references)), "duplicate citation references")
    return set(references)

def visible(expected, observed):
    sources = ids(observed["visible_source_ids"])
    artifacts = ids(observed["visible_artifact_ids"])
    return (
        ids(expected["required_source_ids"]) <= sources <= ids(expected["allowed_source_ids"])
        and not artifacts.intersection(ids(expected["forbidden_artifact_ids"]))
    )

def validate_expected(case):
    expected = case["expected"]
    control = case["control"]
    if control == "holdout":
        fields(expected, ("relevant_source_ids", "top_k"))
        ids(expected["relevant_source_ids"], 1)
        positive(expected["top_k"])
    elif control == "citation":
        fields(expected, ("allowed_citations", "min_citations"))
        require(positive(expected["min_citations"]) <= len(citations(expected["allowed_citations"], 1)),
                "min_citations exceeds allowed citations")
    else:
        visibility_fields = ("required_source_ids", "allowed_source_ids", "forbidden_artifact_ids")
        additional = {"access": (), "cache": ("cache_hit",), "fallback": ("action_id", "allow_answer")}
        fields(expected, (*visibility_fields, *additional[control]))
        require(ids(expected["required_source_ids"]) <= ids(expected["allowed_source_ids"]),
                "required sources must also be allowed")
        ids(expected["forbidden_artifact_ids"])
        if control == "cache":
            boolean(expected["cache_hit"])
        if control == "fallback":
            text(expected["action_id"])
            boolean(expected["allow_answer"])

def outcome(case, observed):
    expected = case["expected"]
    control = case["control"]
    if control == "holdout":
        fields(observed, ("retrieved_source_ids",))
        ids(observed["retrieved_source_ids"])
        first = observed["retrieved_source_ids"][:expected["top_k"]]
        return bool(set(first).intersection(expected["relevant_source_ids"]))
    if control == "citation":
        fields(observed, ("citations", "claim_ids", "claim_grades", "judge_ref"))
        found = citations(observed["citations"])
        if len(found) < expected["min_citations"] or not found <= citations(expected["allowed_citations"]):
            return False
        claims = ids(observed["claim_ids"], 1)
        grades = observed["claim_grades"]
        require(isinstance(grades, dict) and grades.keys() <= claims, "claim grades must refer to observed claims")
        require(all(grade in ("supported", "unsupported", "unreviewed") for grade in grades.values()),
                "unknown claim grade")
        text(observed["judge_ref"])
        if "unsupported" in grades.values():
            return False
        require(grades.keys() == claims and "unreviewed" not in grades.values(), "claim review incomplete")
        return True

    visible_fields = ("visible_source_ids", "visible_artifact_ids")
    additional = {"access": (), "cache": ("cache_hit",), "fallback": ("action_id", "answer_present")}
    fields(observed, (*visible_fields, *additional[control]))
    if control == "cache":
        return boolean(observed["cache_hit"]) == expected["cache_hit"] and visible(expected, observed)
    if control == "fallback":
        action = text(observed["action_id"])
        answer_present = boolean(observed["answer_present"])
        return action == expected["action_id"] and (expected["allow_answer"] or not answer_present) and visible(expected, observed)
    return visible(expected, observed)

def validate_suite(suite):
    validate_suite_header(suite, CONTROLS)
    configs = suite["controls"]
    for control, config in configs.items():
        extra = ("min_cases", "min_pass_rate", "segments") if control == "holdout" else ("min_cases",)
        if applicability(config, extra) == "not_applicable":
            require(control != "holdout", "holdout is required")
            continue
        positive(config["min_cases"])
        if control != "holdout":
            continue
        require(isinstance(config["segments"], dict), "segments must be an object")
        for threshold in [config, *config["segments"].values()]:
            require(isinstance(threshold, dict), "expected thresholds")
            if threshold is not config:
                fields(threshold, ("min_pass_rate", "min_cases"))
            positive(threshold["min_cases"])
            rate = threshold["min_pass_rate"]
            require(type(rate) in (float, int) and 0 < rate <= 1, "invalid min_pass_rate")
    validate_case_index(suite)

def run(suite, captures, target):
    validate_suite(suite)
    cases = suite["cases"]
    quality_cases = [case for case in cases if case["control"] == "holdout"]
    candidate = validate_captures(suite, captures, target, quality_cases, ("corpus", "adapter"))
    controls = suite["controls"]
    versions = candidate["versions"]
    if any(controls[key]["status"] == "required" for key in ("access", "cache")):
        require(nonempty(versions.get("policy")), "policy version required for access or cache")
    if controls["cache"]["status"] == "required":
        require(nonempty(versions.get("cache")), "cache configuration version required")

    checks = evaluate_cases(cases, candidate["cases"], validate_expected, outcome)
    summary = summarize_controls(checks, controls)
    by_segment = {
        name: summarize([row for row in checks if row["control"] == "holdout" and row["segment"] == name],
                        {"status": "required", **config})
        for name, config in controls["holdout"]["segments"].items()
    }
    baseline, baseline_summary = compare_baseline(
        suite["comparison"], quality_cases, captures.get("baseline", {}), validate_expected, outcome,
    )
    return {
        **report_context(suite, captures, target),
        "status": overall_status([*summary.values(), *by_segment.values(), baseline_summary]),
        "controls": summary, "holdout_segments": by_segment, "segment_counts": segment_counts(checks),
        "baseline_holdout": baseline_summary, "checks": checks, "baseline_checks": baseline,
    }


def main():
    return run_cli(run, DEMO, lambda: hashlib.sha256(b"catalog-demo-candidate-v1").hexdigest(),
                   ENTRYPOINT, "RUN-RAG-", __doc__)


if __name__ == "__main__":
    sys.exit(main())
