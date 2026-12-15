"""Generate inference captures using a deterministic onboarding fixture."""

import argparse
import hashlib
import json
from pathlib import Path


SCENARIOS = ("pass", "version-mismatch", "schema-mismatch", "numeric-drift", "missing-version")
REQUESTS = (
    ("repo-access", {"query": "Panduan akses repositori GitLab"}),
    ("local-checks", {"query": "Panduan unit test dan linter"}),
)


def fixture_inference(request, scenario):
    features = ("repositori", "linter", "toolchain")
    embedding = [0.752 if term in request["query"].lower() else 0.25 for term in features]
    response = {"embedding": embedding, "dtype": "float32"}
    effective = {"name": "onboarding-embed", "version": "1.0.0"}
    if scenario == "version-mismatch":
        effective["version"] = "2.0.0"
    elif scenario == "schema-mismatch":
        response["dtype"] = 32
    elif scenario == "numeric-drift":
        embedding[0] += 0.1
    elif scenario == "missing-version":
        effective.pop("version")
    return response, effective


def capture(scenario):
    cases = {}
    for ref, request in REQUESTS:
        response, effective_model = fixture_inference(request, scenario)
        cases[f"INF-VERSION-{ref}"] = {"effective_model": effective_model}
        cases[f"INF-SCHEMA-{ref}"] = {"request": request, "response": response}
        cases[f"INF-NUMERIC-{ref}"] = {"response": response}
    return {
        "schema_version": 1, "mode": "synthetic",
        "candidate": {
            "fingerprint": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "versions": {"adapter": "onboarding-capture-v1", "runtime": "deterministic-embedding-stub-v1"},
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
