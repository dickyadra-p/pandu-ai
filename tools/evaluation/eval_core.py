"""Shared contract, aggregation and offline reporting for evaluation suites."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import sys


SHA256 = re.compile(r"[0-9a-f]{64}")

class ContractError(ValueError):
    """A record is missing or incompatible with the evaluation contract."""


def require(condition, message):
    if not condition:
        raise ContractError(message)


def fields(value, required, optional=()):
    require(isinstance(value, dict), "expected an object")
    missing = set(required) - value.keys()
    unknown = value.keys() - set(required) - set(optional)
    require(not missing, f"missing fields: {', '.join(sorted(missing))}")
    require(not unknown, f"unexpected fields: {', '.join(sorted(unknown))}")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def text(value):
    require(nonempty(value), "expected a nonempty string")
    return value


def ids(value, minimum=0):
    require(isinstance(value, list) and all(nonempty(item) for item in value), "expected a string array")
    require(len(value) >= minimum, f"expected at least {minimum} IDs")
    require(len(set(value)) == len(value), "duplicate IDs")
    return set(value)


def positive(value):
    require(type(value) is int and value > 0, "expected a positive integer")
    return value


def boolean(value):
    require(type(value) is bool, "expected a boolean")
    return value


def fingerprint(value):
    require(isinstance(value, str) and SHA256.fullmatch(value), "expected lowercase SHA-256")
    return value


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate object key: {key}")
        result[key] = value
    return result


def read_json(path):
    data = path.read_bytes()
    def finite_float(token):
        number = float(token)
        require(math.isfinite(number), "JSON number must be finite")
        return number

    decoded = json.loads(
        data, object_pairs_hook=unique_object,
        parse_float=finite_float, parse_constant=finite_float,
    )
    return decoded, hashlib.sha256(data).hexdigest()


def applicability(value, extra=()):
    require(isinstance(value, dict), "missing applicability decision")
    status = value.get("status")
    if status == "not_applicable":
        fields(value, ("status", "reason", "review_ref"))
        text(value["reason"])
        text(value["review_ref"])
    else:
        require(status == "required", "applicability must be required or not_applicable")
        fields(value, ("status", *extra))
    return status

def validate_suite_header(suite, controls):
    fields(suite, ("schema_version", "suite_id", "dataset_version", "rubric_version", "controls", "comparison", "cases"))
    require(type(suite["schema_version"]) is int and suite["schema_version"] == 1, "unsupported suite schema")
    for key in ("suite_id", "dataset_version", "rubric_version"):
        text(suite[key])
    applicability(suite["comparison"])
    fields(suite["controls"], controls)


def validate_case_index(suite):
    require(isinstance(suite["cases"], list), "cases must be an array")
    case_ids = set()
    for case in suite["cases"]:
        fields(case, ("test_id", "control", "segment", "scenario", "expected"), ("refs",))
        for key in ("test_id", "control", "segment", "scenario"):
            text(case[key])
        ids(case.get("refs", []))
        control = case["control"]
        require(control in suite["controls"], "unknown control")
        require(suite["controls"][control]["status"] == "required", "case for non-applicable control")
        case_id = case["test_id"]
        require(case_id not in case_ids, f"duplicate test ID: {case_id}")
        case_ids.add(case_id)


def validate_capture(capture, cases, version_keys):
    fields(capture, ("fingerprint", "versions", "cases"))
    fingerprint(capture["fingerprint"])
    versions = capture["versions"]
    require(isinstance(versions, dict) and all(nonempty(versions.get(key)) for key in version_keys),
            f"capture requires {' and '.join(version_keys)} versions")
    for key, value in versions.items():
        text(key)
        text(value)
    require(isinstance(capture["cases"], dict) and capture["cases"].keys() <= cases,
            "capture contains unknown test IDs or an invalid cases object")


def validate_captures(suite, captures, target, baseline_cases, version_keys):
    fields(captures, ("schema_version", "mode", "candidate"), ("baseline",))
    require(type(captures["schema_version"]) is int and captures["schema_version"] == 1, "unsupported capture schema")
    require(captures["mode"] in ("synthetic", "offline-replay"), "capture mode is not eligible for offline evaluation")
    candidate = captures["candidate"]
    validate_capture(candidate, {case["test_id"] for case in suite["cases"]}, version_keys)
    require(fingerprint(target) == candidate["fingerprint"], "candidate fingerprint mismatch")
    if "baseline" in captures:
        validate_capture(captures["baseline"], {case["test_id"] for case in baseline_cases}, version_keys)
    return candidate


def summarize_controls(checks, controls):
    return {
        control: summarize([row for row in checks if row["control"] == control], config)
        for control, config in controls.items()
    }


def segment_counts(checks):
    return {
        segment: {
            control: counts([row for row in checks if row["segment"] == segment and row["control"] == control])
            for control in sorted({row["control"] for row in checks if row["segment"] == segment})
        }
        for segment in sorted({row["segment"] for row in checks})
    }


def compare_baseline(policy, cases, capture, validate_expected, outcome):
    if policy["status"] == "not_applicable":
        return [], summarize([], policy)
    baseline = evaluate_cases(cases, capture.get("cases", {}), validate_expected, outcome)
    status = "Blocked" if not baseline or any(row["status"] == "Blocked" for row in baseline) else "Measured"
    return baseline, counts(baseline) | {"status": status}


def overall_status(summaries):
    statuses = {row["status"] for row in summaries}
    if "Fail" in statuses:
        return "Fail"
    return "Blocked" if "Blocked" in statuses else "Pass"


def report_context(suite, captures, target):
    def metadata(name):
        value = captures.get(name)
        return {key: value[key] for key in ("versions", "fingerprint")} if value else None

    return {
        "suite_id": suite["suite_id"], "mode": captures["mode"], "target_fingerprint": target,
        "dataset_version": suite["dataset_version"], "rubric_version": suite["rubric_version"],
        "candidate": metadata("candidate"), "baseline": metadata("baseline"),
    }

def evaluate_cases(cases, observations, validate_expected, outcome):
    checks = []
    for case in cases:
        observed = observations.get(case["test_id"])
        row = {**case}
        try:
            validate_expected(case)
            require(observed is not None, "observation missing")
            matched = outcome(case, observed)
            row.update(status="Pass" if matched else "Fail", observed=observed)
        except ContractError as error:
            row.update(status="Blocked", reason=str(error))
        checks.append(row)
    return checks

def counts(rows):
    results = Counter(row["status"] for row in rows)
    return {key: results.get(key, 0) for key in ("Pass", "Fail", "Blocked")} | {"total": len(rows)}

def summarize(rows, config):
    if config["status"] == "not_applicable":
        return {"status": "N/A", "reason": config["reason"], "review_ref": config["review_ref"]}
    summary = counts(rows)
    total = summary["total"]
    threshold = config.get("min_pass_rate", 1)
    needed = math.ceil(total * Fraction(str(threshold)))
    proven_failure = summary["Pass"] + summary["Blocked"] < needed
    if (config.get("min_pass_rate") is None and summary["Fail"]) or (total >= config["min_cases"] and proven_failure):
        status = "Fail"
    elif total < config["min_cases"] or summary["Blocked"]:
        status = "Blocked"
    else:
        status = "Pass"
    return summary | {"status": status, "min_cases": config["min_cases"], "min_pass_rate": threshold}

def run_cli(evaluate, demo, demo_fingerprint, entrypoint, run_prefix, description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--suite", type=Path)
    parser.add_argument("--captures", type=Path)
    parser.add_argument("--target-fingerprint", help="candidate SHA-256 from the independent build or run manifest")
    parser.add_argument("--output", type=Path, help="new JSON report path (stdout if omitted)")
    args = parser.parse_args()
    custom = (args.suite, args.captures, args.target_fingerprint)
    if any(value is not None for value in custom) and not all(custom):
        parser.error("supply --suite, --captures and --target-fingerprint together")
    now = datetime.now(timezone.utc)
    hashes = {"runner": hashlib.sha256(entrypoint.read_bytes()).hexdigest(),
              "core": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    try:
        suite, hashes["suite"] = read_json(args.suite or demo / "suite.json")
        captures, hashes["captures"] = read_json(args.captures or demo / "captures.json")
        target = args.target_fingerprint or demo_fingerprint()
        report = evaluate(suite, captures, target)
    except (OSError, ValueError, RecursionError) as error:
        report = {"status": "Blocked", "error": str(error)}
    report.update(schema_version=1, run_id=run_prefix + now.strftime("%Y%m%dT%H%M%S.%fZ"),
                  generated_at=now.isoformat(), input_sha256=hashes)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        try:
            with args.output.open("x", encoding="utf-8") as output:
                output.write(payload)
        except OSError as error:
            print(error, file=sys.stderr)
            return 2
        print(f"{report['run_id']} {report['status']} · {args.output}", file=sys.stderr)
    else:
        print(payload, end="")
    return {"Pass": 0, "Fail": 1, "Blocked": 2}[report["status"]]
