"""Evaluate recorded inference contracts without calling a model or endpoint."""

from fractions import Fraction
import hashlib
import math
from pathlib import Path
import sys

ENTRYPOINT = Path(__file__).resolve()
sys.path.insert(0, str(ENTRYPOINT.parents[1]))

from eval_core import (
    applicability, boolean, compare_baseline, evaluate_cases, fields, ids,
    overall_status, positive, report_context, require, run_cli, segment_counts,
    summarize_controls, text, validate_captures, validate_case_index,
    validate_suite_header,
)

CONTROLS = ("model_version", "schema", "output_tolerance")
DEMO = ENTRYPOINT.parent / "demo"
MISSING = object()


def is_number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def is_nonnegative_int(value):
    return type(value) is int and value >= 0


def validate_schema(schema):
    """Validate the supported subset before matching an actual payload."""
    require(isinstance(schema, dict), "expected a schema object")
    kind = schema.get("type")
    if kind == "object":
        fields(schema, ("type", "properties", "required"), ("additionalProperties",))
        properties = schema["properties"]
        require(isinstance(properties, dict), "properties must be an object")
        require(ids(schema["required"]) <= properties.keys(), "required property has no schema")
        boolean(schema.get("additionalProperties", True))
        for subschema in properties.values():
            validate_schema(subschema)
    elif kind == "array":
        fields(schema, ("type", "items"), ("minItems", "maxItems"))
        minimum = schema.get("minItems", 0)
        maximum = schema.get("maxItems", minimum)
        require(is_nonnegative_int(minimum) and is_nonnegative_int(maximum) and maximum >= minimum,
                "invalid array size constraints")
        validate_schema(schema["items"])
    else:
        fields(schema, ("type",))
        require(kind in ("number", "integer", "string", "boolean", "null"), "unsupported schema type")


def matches_schema(schema, value):
    kind = schema["type"]
    if kind == "object":
        if not isinstance(value, dict) or not set(schema["required"]) <= value.keys():
            return False
        properties = schema["properties"]
        if not schema.get("additionalProperties", True) and value.keys() - properties.keys():
            return False
        return all(matches_schema(subschema, value[name])
                   for name, subschema in properties.items() if name in value)
    if kind == "array":
        return (
            isinstance(value, list)
            and schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value))
            and all(matches_schema(schema["items"], item) for item in value)
        )
    if kind == "number":
        return is_number(value)
    kind_types = {"integer": int, "string": str, "boolean": bool, "null": type(None)}
    return type(value) is kind_types[kind]


def validate_model(model):
    fields(model, ("name", "version"))
    text(model["name"])
    text(model["version"])


def validate_expected(case):
    expected = case["expected"]
    control = case["control"]
    if control == "model_version":
        fields(expected, ("effective_model",))
        validate_model(expected["effective_model"])
    elif control == "schema":
        fields(expected, ("request_schema", "response_schema"))
        validate_schema(expected["request_schema"])
        validate_schema(expected["response_schema"])
    else:
        fields(expected, ("response_path", "reference", "atol", "rtol"))
        path = expected["response_path"]
        require(isinstance(path, list) and all(isinstance(key, str) or is_nonnegative_int(key) for key in path),
                "response_path must contain property names or nonnegative indexes")
        reference = expected["reference"]
        require(is_number(reference) or (
            isinstance(reference, list) and reference and all(is_number(number) for number in reference)
        ), "reference must be a number or a nonempty numeric vector")
        require(all(is_number(expected[key]) and expected[key] >= 0 for key in ("atol", "rtol")),
                "atol and rtol must be finite nonnegative numbers")


def at_path(value, path):
    for key in path:
        if isinstance(key, str) and isinstance(value, dict) and key in value:
            value = value[key]
        elif type(key) is int and isinstance(value, list) and key < len(value):
            value = value[key]
        else:
            return MISSING
    return value


def in_tolerance(observed, reference, atol, rtol):
    if isinstance(reference, list):
        if not isinstance(observed, list) or len(observed) != len(reference):
            return False
        pairs = zip(observed, reference)
    else:
        pairs = [(observed, reference)]
    absolute, relative = Fraction(str(atol)), Fraction(str(rtol))
    for actual, golden in pairs:
        if not is_number(actual):
            return False
        current, target = Fraction(str(actual)), Fraction(str(golden))
        if abs(current - target) > absolute + relative * abs(target):
            return False
    return True


def outcome(case, observed):
    expected = case["expected"]
    control = case["control"]
    if control == "model_version":
        fields(observed, ("effective_model",))
        validate_model(observed["effective_model"])
        return observed["effective_model"] == expected["effective_model"]
    if control == "schema":
        fields(observed, ("request", "response"))
        return (matches_schema(expected["request_schema"], observed["request"])
                and matches_schema(expected["response_schema"], observed["response"]))
    fields(observed, ("response",))
    value = at_path(observed["response"], expected["response_path"])
    return in_tolerance(value, expected["reference"], expected["atol"], expected["rtol"])


def validate_suite(suite):
    validate_suite_header(suite, CONTROLS)
    for config in suite["controls"].values():
        require(applicability(config, ("min_cases",)) == "required", "all inference smoke controls are required")
        positive(config["min_cases"])
    validate_case_index(suite)


def run(suite, captures, target):
    validate_suite(suite)
    cases = suite["cases"]
    numeric_cases = [case for case in cases if case["control"] == "output_tolerance"]
    candidate = validate_captures(suite, captures, target, numeric_cases, ("runtime", "adapter"))
    checks = evaluate_cases(cases, candidate["cases"], validate_expected, outcome)
    summary = summarize_controls(checks, suite["controls"])
    baseline, baseline_summary = compare_baseline(
        suite["comparison"], numeric_cases, captures.get("baseline", {}), validate_expected, outcome,
    )
    return {
        **report_context(suite, captures, target),
        "status": overall_status([*summary.values(), baseline_summary]),
        "controls": summary, "segment_counts": segment_counts(checks),
        "baseline_tolerance": baseline_summary, "checks": checks, "baseline_checks": baseline,
    }


def demo_fingerprint():
    return hashlib.sha256((DEMO / "capture.py").read_bytes()).hexdigest()


def main():
    return run_cli(run, DEMO, demo_fingerprint, ENTRYPOINT, "RUN-INFERENCE-", __doc__)


if __name__ == "__main__":
    sys.exit(main())
