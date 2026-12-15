"""Train and replay a tiny token classifier over dummy onboarding documents."""

import argparse
from hashlib import sha256
import json
from pathlib import Path


SCENARIOS = ("pass", "lineage-mismatch", "split-leak", "fit-leak", "metric-collapse", "missing-evidence")
DATASET_ID = "onboarding-topics-synthetic-v1"
TRAINING_REVISION = "synthetic-token-trainer-v1"
CONFIG = {"trainer": TRAINING_REVISION, "tokenizer": "lowercase-whitespace", "tie_break": "class-name"}
# ID, group, orientation topic, partition, text. The label is never used for holdout scoring by the trainer.
ROWS = (
    ("repo-t1", "repo-train", "repo", "train", "akses repositori gitlab"),
    ("repo-t2", "repo-train", "repo", "train", "akun gitlab repositori"),
    ("quality-t1", "quality-train", "quality", "train", "unit test linter"),
    ("quality-t2", "quality-train", "quality", "train", "pemeriksaan linter lokal"),
    ("support-t1", "support-train", "support", "train", "buddy onboarding bantuan"),
    ("support-t2", "support-train", "support", "train", "hubungi buddy channel"),
    ("repo-h1", "repo-holdout", "repo", "holdout", "repositori baru gitlab"),
    ("repo-h2", "repo-holdout", "repo", "holdout", "akun untuk akses gitlab"),
    ("quality-h1", "quality-holdout", "quality", "holdout", "jalankan unit test lokal"),
    ("quality-h2", "quality-holdout", "quality", "holdout", "pemeriksaan kode memakai linter"),
    ("support-h1", "support-holdout", "support", "holdout", "cari buddy untuk bantuan"),
    ("support-h2", "support-holdout", "support", "holdout", "hubungi channel buddy"),
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value):
    return sha256(canonical(value)).hexdigest()


def train(rows, fit_record_ids):
    by_id = {row[0]: row for row in rows}
    vocabulary = {}
    for record_id in fit_record_ids:
        _, _, label, _, value = by_id[record_id]
        vocabulary.setdefault(label, set()).update(value.lower().split())
    return {name: sorted(words) for name, words in vocabulary.items()}


def predict(text, checkpoint):
    if checkpoint["fixed_prediction"] is not None:
        return checkpoint["fixed_prediction"]
    terms = set(text.lower().split())
    return min(checkpoint["vocabulary"], key=lambda name: (-len(terms.intersection(checkpoint["vocabulary"][name])), name))


def capture(scenario):
    records = sorted(
        [{"record_id": key, "group_id": group, "content_sha256": sha256(value.encode("utf-8")).hexdigest(),
          "label_sha256": digest(label)}
         for key, group, label, _, value in ROWS], key=lambda row: row["record_id"],
    )
    assignments = [{"record_id": key, "partition": partition} for key, _, _, partition, _ in ROWS]
    if scenario == "split-leak":
        assignments.append({"record_id": "repo-h1", "partition": "train"})
    assignments.sort(key=lambda row: (row["record_id"], row["partition"]))
    fit_record_ids = sorted({row["record_id"] for row in assignments if row["partition"] == "train"})
    if scenario == "fit-leak":
        fit_record_ids = sorted([*fit_record_ids, "repo-h1"])
    training = {
        "revision": TRAINING_REVISION, "config_sha256": digest(CONFIG),
        "dataset_sha256": digest(records), "split_sha256": digest(assignments),
        "fit_records_sha256": digest(fit_record_ids),
    }
    checkpoint = {
        "format": "synthetic-token-checkpoint-v1",
        "training_sha256": digest(training),
        "vocabulary": train(ROWS, fit_record_ids),
        "fixed_prediction": "repo" if scenario == "metric-collapse" else None,
    }
    blob = canonical(checkpoint) + b"\n"
    target = sha256(blob).hexdigest()
    restored = json.loads(blob)
    lineage = {
        "dataset": {"id": DATASET_ID, "sha256": training["dataset_sha256"]},
        "split": {"sha256": training["split_sha256"], "dataset_sha256": training["dataset_sha256"]},
        "training": training,
        "checkpoint": {"sha256": target, "training_sha256": restored["training_sha256"]},
    }
    predictions = {key: predict(value, restored) for key, _, _, partition, value in ROWS if partition == "holdout"}
    if scenario == "lineage-mismatch":
        lineage["checkpoint"]["training_sha256"] = "0" * 64
    elif scenario == "missing-evidence":
        del lineage["checkpoint"]["training_sha256"]
        del predictions["support-h2"]

    return blob, {
        "schema_version": 1, "mode": "synthetic",
        "candidate": {
            "fingerprint": target,
            "versions": {"runtime": "local-token-classifier-v1", "adapter": "onboarding-classifier-capture-v1",
                         "dataset_id": DATASET_ID, "dataset_sha256": training["dataset_sha256"],
                         "split_sha256": training["split_sha256"], "config_sha256": training["config_sha256"],
                         "training_revision": TRAINING_REVISION, "fit_records_sha256": training["fit_records_sha256"]},
            "cases": {
                "ML-LINEAGE": lineage,
                "ML-SPLIT": {"records": records, "assignments": assignments, "fit_record_ids": fit_record_ids},
                "ML-CLASS-SCORES": {
                    "checkpoint_sha256": target, "split_sha256": training["split_sha256"], "predictions": predictions,
                },
            },
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=SCENARIOS, default="pass")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--checkpoint-output", type=Path, required=True)
    args = parser.parse_args()
    blob, observed = capture(args.scenario)
    if args.checkpoint_output.resolve() == args.output.resolve():
        parser.error("capture and checkpoint paths must differ")
    if args.checkpoint_output.exists() or args.output.exists():
        parser.error("capture and checkpoint outputs must be new files")
    with args.checkpoint_output.open("xb") as output:
        output.write(blob)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(observed, output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
