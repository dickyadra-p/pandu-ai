"""Evaluate recorded ML/DL lineage, split integrity, and classification metrics locally."""

from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

ENTRYPOINT = Path(__file__).resolve()
sys.path.insert(0, str(ENTRYPOINT.parents[1]))

from eval_core import (
    applicability, compare_baseline, evaluate_cases, fields, fingerprint, ids, overall_status,
    positive, report_context, require, run_cli, segment_counts, summarize_controls,
    text, validate_captures, validate_case_index, validate_suite_header,
)

CONTROLS = ("lineage", "split_integrity", "class_metrics")
DEMO = ENTRYPOINT.parent / "demo"
VERSION_KEYS = (
    "runtime", "adapter", "dataset_id", "dataset_sha256", "split_sha256",
    "config_sha256", "training_revision", "fit_records_sha256",
)
METRICS = ("precision", "recall", "f1")


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def probability(value):
    require(type(value) in (int, float) and 0 <= value <= 1, "metric threshold must be between 0 and 1")
    return Fraction(str(value))


def text_map(value):
    require(isinstance(value, dict), "expected a record-to-label object")
    for key, item in value.items():
        text(key)
        text(item)


def validate_expected(case):
    expected = case["expected"]
    control = case["control"]
    if control == "lineage":
        fields(expected, ("dataset_id", "dataset_sha256", "config_sha256", "training_revision"))
        text(expected["dataset_id"])
        text(expected["training_revision"])
        fingerprint(expected["dataset_sha256"])
        fingerprint(expected["config_sha256"])
    elif control == "split_integrity":
        fields(expected, ("min_per_partition", "fit_partitions", "evaluation_partition"))
        partitions = expected["min_per_partition"]
        require(isinstance(partitions, dict) and len(partitions) >= 2, "specify at least two split partitions")
        for partition, minimum in partitions.items():
            text(partition)
            positive(minimum)
        fit = ids(expected["fit_partitions"], minimum=1)
        held_out = text(expected["evaluation_partition"])
        require(held_out in partitions and fit <= partitions.keys() and held_out not in fit,
                "evaluation partition must be declared and separate from fit partitions")
    else:
        fields(expected, ("split_test_id", "holdout_partition", "labels", "thresholds"))
        text(expected["split_test_id"])
        text(expected["holdout_partition"])
        text_map(expected["labels"])
        thresholds = expected["thresholds"]
        require(isinstance(thresholds, dict) and len(thresholds) >= 2, "specify at least two class thresholds")
        for name, limits in thresholds.items():
            text(name)
            fields(limits, ("min_support", *(f"min_{metric}" for metric in METRICS)))
            positive(limits["min_support"])
            for metric in METRICS:
                probability(limits[f"min_{metric}"])
        require(set(expected["labels"].values()) <= thresholds.keys(), "label without an explicit class threshold")


def check_lineage(expected, observed, versions, target):
    fields(observed, ("dataset", "split", "training", "checkpoint"))
    dataset, split = observed["dataset"], observed["split"]
    training, checkpoint = observed["training"], observed["checkpoint"]
    fields(dataset, ("id", "sha256"))
    fields(split, ("sha256", "dataset_sha256"))
    fields(training, ("revision", "config_sha256", "dataset_sha256", "split_sha256", "fit_records_sha256"))
    fields(checkpoint, ("sha256", "training_sha256"))
    text(dataset["id"])
    text(training["revision"])
    for node in (dataset, split, training, checkpoint):
        for key, value in node.items():
            if key.endswith("sha256"):
                fingerprint(value)
    require(checkpoint["sha256"] == target, "lineage checkpoint does not match the evaluation target")
    return (
        dataset["id"] == expected["dataset_id"] == versions["dataset_id"]
        and dataset["sha256"] == expected["dataset_sha256"] == versions["dataset_sha256"]
        and dataset["sha256"] == split["dataset_sha256"] == training["dataset_sha256"]
        and split["sha256"] == training["split_sha256"] == versions["split_sha256"]
        and training["config_sha256"] == expected["config_sha256"] == versions["config_sha256"]
        and training["revision"] == expected["training_revision"] == versions["training_revision"]
        and training["fit_records_sha256"] == fingerprint(versions["fit_records_sha256"])
        and checkpoint["training_sha256"] == digest(training)
    )


def read_split(observed, versions):
    fields(observed, ("records", "assignments"), ("fit_record_ids",))
    records, assignments = observed["records"], observed["assignments"]
    require(isinstance(records, list) and isinstance(assignments, list), "split manifests must be arrays")
    by_id = {}
    for record in records:
        fields(record, ("record_id", "group_id", "content_sha256", "label_sha256"))
        record_id = text(record["record_id"])
        text(record["group_id"])
        fingerprint(record["content_sha256"])
        fingerprint(record["label_sha256"])
        require(record_id not in by_id, "duplicate record in the dataset manifest")
        by_id[record_id] = record
    for assignment in assignments:
        fields(assignment, ("record_id", "partition"))
        require(text(assignment["record_id"]) in by_id, "assignment references a record outside the dataset manifest")
        text(assignment["partition"])
    require(digest(sorted(records, key=lambda row: row["record_id"])) == versions["dataset_sha256"],
            "dataset manifest hash differs from capture provenance")
    require(digest(sorted(assignments, key=lambda row: (row["record_id"], row["partition"]))) == versions["split_sha256"],
            "split manifest hash differs from capture provenance")
    return by_id, assignments


def check_split(expected, observed, versions):
    records, assignments = read_split(observed, versions)
    minima = expected["min_per_partition"]
    if any(row["partition"] not in minima for row in assignments):
        return False
    record_ids = [row["record_id"] for row in assignments]
    if len(record_ids) != len(set(record_ids)):
        return False
    for key in ("group_id", "content_sha256"):
        partitions = {}
        for row in assignments:
            value, partition = records[row["record_id"]][key], row["partition"]
            previous = partitions.setdefault(value, partition)
            if previous != partition:
                return False
    require(records.keys() == set(record_ids), "split manifest lacks assignments for dataset records")
    require("fit_record_ids" in observed, "actual fit input manifest is missing")
    actual_fit = ids(observed["fit_record_ids"], minimum=1)
    require(digest(sorted(actual_fit)) == fingerprint(versions["fit_records_sha256"]),
            "fit input manifest hash differs from capture provenance")
    allowed_fit = {row["record_id"] for row in assignments if row["partition"] in expected["fit_partitions"]}
    if actual_fit - allowed_fit:
        return False
    require(actual_fit == allowed_fit, "actual fit input manifest is incomplete")
    totals = Counter(row["partition"] for row in assignments)
    require(all(totals[name] >= minimum for name, minimum in minima.items()), "partition sample below minimum")
    return True


def per_class(labels, predictions, classes):
    support = Counter(labels.values())
    predicted = Counter(predictions.values())
    true_positives = Counter(gold for key, gold in labels.items() if predictions[key] == gold)
    values = {}
    for name in sorted(classes):
        tp, actual, emitted = true_positives[name], support[name], predicted[name]
        values[name] = {
            "support": actual, "predicted": emitted, "tp": tp, "fp": emitted - tp, "fn": actual - tp,
            "precision": Fraction(tp, emitted) if emitted else Fraction(0),
            "recall": Fraction(tp, actual) if actual else Fraction(0),
            "f1": Fraction(2 * tp, actual + emitted) if actual + emitted else Fraction(0),
        }
    return values


def metric_outcome(expected, observed, target, versions, splits, split_partitions, diagnostics):
    fields(observed, ("checkpoint_sha256", "split_sha256", "predictions"))
    require(fingerprint(observed["checkpoint_sha256"]) == target, "prediction checkpoint differs from evaluation target")
    require(fingerprint(observed["split_sha256"]) == versions["split_sha256"], "predictions refer to an unrelated split")
    split_test = expected["split_test_id"]
    contract = split_partitions.get(split_test)
    require(isinstance(contract, dict), "class metrics must reference a split integrity case")
    partition = expected["holdout_partition"]
    require(partition == contract.get("evaluation_partition"), "metrics must use the held-out evaluation partition")
    require(split_test in splits, "holdout membership evidence is missing")
    records, assignments = read_split(splits[split_test], versions)
    members = {row["record_id"] for row in assignments if row["partition"] == partition}
    labels, predictions, classes = expected["labels"], observed["predictions"], expected["thresholds"]
    require(bool(members) and members == labels.keys(), "frozen labels do not cover exactly the declared holdout")
    require(all(digest(label) == records[key]["label_sha256"] for key, label in labels.items()),
            "frozen holdout labels do not match the dataset manifest")
    text_map(predictions)
    if predictions.keys() - members or set(predictions.values()) - classes.keys():
        return False
    require(predictions.keys() == members, "holdout predictions are incomplete")

    values = per_class(labels, predictions, classes)
    diagnostics.update(
        classes={name: {metric: float(value) if isinstance(value, Fraction) else value for metric, value in row.items()}
                 for name, row in values.items()},
        macro={metric: float(sum(row[metric] for row in values.values()) / len(values)) for metric in METRICS},
        samples=len(labels),
    )
    sufficient = {name for name, row in values.items() if row["support"] >= classes[name]["min_support"]}
    if any(values[name][metric] < probability(classes[name][f"min_{metric}"])
           for name in sufficient for metric in METRICS):
        return False
    require(sufficient == classes.keys(), "class support below minimum")
    return True


def validate_suite(suite):
    validate_suite_header(suite, CONTROLS)
    for config in suite["controls"].values():
        require(applicability(config, ("min_cases",)) == "required", "all classification smoke controls are required")
        positive(config["min_cases"])
    validate_case_index(suite)


def run(suite, captures, target):
    validate_suite(suite)
    cases = suite["cases"]
    metrics = [case for case in cases if case["control"] == "class_metrics"]
    candidate = validate_captures(suite, captures, target, metrics, VERSION_KEYS)
    splits = candidate["cases"]
    partitions = {case["test_id"]: case["expected"] for case in cases if case["control"] == "split_integrity"}
    candidate_scores = {}
    baseline_scores = {}

    def check(case, observed):
        control, expected = case["control"], case["expected"]
        if control == "lineage":
            return check_lineage(expected, observed, candidate["versions"], target)
        if control == "split_integrity":
            return check_split(expected, observed, candidate["versions"])
        scores = candidate_scores.setdefault(case["test_id"], {})
        return metric_outcome(expected, observed, target, candidate["versions"], splits, partitions, scores)

    checks = evaluate_cases(cases, candidate["cases"], validate_expected, check)
    summary = summarize_controls(checks, suite["controls"])
    baseline_capture = captures.get("baseline", {})

    def check_baseline(case, observed):
        scores = baseline_scores.setdefault(case["test_id"], {})
        return metric_outcome(case["expected"], observed, baseline_capture["fingerprint"],
                              baseline_capture["versions"], splits, partitions, scores)

    baseline, baseline_summary = compare_baseline(
        suite["comparison"], metrics, baseline_capture, validate_expected, check_baseline,
    )
    return {
        **report_context(suite, captures, target),
        "status": overall_status([*summary.values(), baseline_summary]),
        "controls": summary, "segment_counts": segment_counts(checks), "checks": checks,
        "class_metrics": {key: row for key, row in candidate_scores.items() if row},
        "baseline_class_metrics": {key: row for key, row in baseline_scores.items() if row},
        "baseline_metrics": baseline_summary, "baseline_checks": baseline,
    }


def demo_fingerprint():
    return hashlib.sha256((DEMO / "checkpoint.json").read_bytes()).hexdigest()


def main():
    return run_cli(run, DEMO, demo_fingerprint, ENTRYPOINT, "RUN-ML-DL-", __doc__)


if __name__ == "__main__":
    sys.exit(main())
