"""Execute the GitLab profile evaluation job locally and archive its declared artifacts."""

import argparse
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
from string import Template
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

from eval_core import read_json
from run_selected import DEFAULT_PROJECT, HERE, scoped_target, sha256, write_json
from gate_check import POLICIES


JOB = ".scaffold_evaluate_profiles"
ROOT = HERE.parents[1]
CONFIG = ROOT / "docs/examples/ci/gitlab-ci.example.yml"
EXPECTED = {
    "pass": (0, "Ready for review", "Go untuk pilot terbatas"),
    "hold": (2, "Hold", "Hold"),
    "no-go": (3, "No-Go", "No-Go"),
}
ARTIFACTS = (
    "REVIEW.md", "review.json", "gate-target.json", "release-target.json", "reports/",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_job():
    parsed = subprocess.check_output(
        ["ruby", "-ryaml", "-rjson", "-e", 'puts JSON.generate(YAML.safe_load(File.read(ARGV[0])).fetch(ARGV[1]))',
         str(CONFIG), JOB],
        text=True,
    )
    job = json.loads(parsed)
    require(job.get("stage") == "test" and job.get("allow_failure") is False and "environment" not in job,
            "profile evaluation must be a required test job with no environment")
    artifacts = job["artifacts"]
    expected_paths = [f"out/profile-evaluation/$CI_JOB_ID/{name}" for name in ARTIFACTS]
    require(artifacts.get("when") == "always" and artifacts.get("paths") == expected_paths,
            "review artifacts must be uploaded for all verdicts without raw inputs")
    script = "\n".join(job["script"])
    subprocess.run(["sh", "-n", "-c", script], check=True)
    return job, script


def synthetic_packet(release, now):
    checks = {}
    for action in ("evaluate", "promote"):
        checks.update(dict.fromkeys(POLICIES[action][0], "Pass"))
    target = scoped_target(release)
    return {
        "schema_version": 1,
        "records": [
            {"key": key, "id": f"SYN-CI-GATE-{index:02}", "mode": "synthetic", "target": target,
             "status": status, "state": "current", "actor": "fixture-ci-actor", "reviewer": "fixture-ci-reviewer",
             "source_ref": f"fixture://onboarding-ci-simulation/{key}",
             "observed_at": (now - timedelta(minutes=1)).isoformat(),
             "expires_at": (now + timedelta(hours=1)).isoformat()}
            for index, (key, status) in enumerate(checks.items())
        ],
    }


def plans(checkout):
    demo = checkout / DEFAULT_PROJECT.relative_to(ROOT)
    project, _ = read_json(demo)
    release, _ = read_json(demo.parent / project["target"])
    variants = checkout / "onboarding ci fixture"
    variants.mkdir()
    project["target"] = str((demo.parent / project["target"]).relative_to(checkout))
    for entry in project["inputs"].values():
        for key in ("suite", "captures"):
            entry[key] = "../" + (demo.parent / entry[key]).resolve().relative_to(checkout).as_posix()
    project["target"] = "../" + project["target"]
    hold = variants / "hold.json"
    write_json(hold, project)

    passing = deepcopy(project)
    passing["gate_evidence"] = "synthetic-gates.json"
    write_json(variants / passing["gate_evidence"], synthetic_packet(release, datetime.now(timezone.utc)))
    passed = variants / "pass.json"
    write_json(passed, passing)

    rejected = deepcopy(project)
    captures_path = variants / "wrong-inference.json"
    input_ref = rejected["inputs"]["inference"]
    original, _ = read_json(variants / input_ref["captures"])
    observed = original["candidate"]["cases"]["INF-VERSION-repo-access"]
    observed["effective_model"]["version"] = "synthetic-wrong-version"
    write_json(captures_path, original)
    input_ref.update(captures=captures_path.name, captures_sha256=sha256(captures_path.read_bytes()))
    no_go = variants / "no-go.json"
    write_json(no_go, rejected)
    return {"pass": passed, "hold": hold, "no-go": no_go}


def archive_artifacts(job, checkout, variables, destination):
    paths = []
    for item in job["artifacts"]["paths"]:
        path = checkout / Template(item).substitute(variables)
        require(path.exists(), f"expected artifact output missing: {path.name}")
        paths.extend(sorted(file for file in path.rglob("*") if file.is_file()) if path.is_dir() else [path])
    names = [path.relative_to(checkout).as_posix() for path in paths]
    with ZipFile(destination, "x", ZIP_DEFLATED) as archive:
        for path, name in zip(paths, names):
            archive.write(path, name)
    with ZipFile(destination) as archive:
        require(archive.testzip() is None, "artifact archive is corrupt")
        require(set(archive.namelist()) == set(names), "artifact archive does not match declared paths")
        require(all("/inputs/" not in name and "input-gate-evidence" not in name and "replay-project" not in name
                    for name in names), "raw captures or gate packet were archived")
        review = json.loads(archive.read(f"out/profile-evaluation/{variables['CI_JOB_ID']}/review.json"))
    return review, names


def verify(output):
    job, script = read_job()
    output.mkdir()
    results = {}
    with tempfile.TemporaryDirectory(prefix="scaffold-gitlab-profile-") as temp:
        checkout = Path(temp).resolve()
        shutil.copytree(ROOT / "tools", checkout / "tools")
        projects = plans(checkout)
        for index, (name, (code, g4, recommendation)) in enumerate(EXPECTED.items(), start=90101):
            job_id = str(index)
            variables = {"CI_JOB_ID": job_id,
                         "SCAFFOLD_EVAL_PROJECT": projects[name].relative_to(checkout).as_posix()}
            # Preserve tool lookup for the local shell and avoid passing CI credentials into the fixture.
            env = {"PATH": os.environ.get("PATH", os.defpath), **variables}
            run = subprocess.run(["sh", "-c", script], cwd=checkout, env=env, capture_output=True, text=True)
            (output / f"{name}.log").write_text(run.stdout + run.stderr, encoding="utf-8")
            require(run.returncode == code, f"{name}: expected exit {code}, got {run.returncode}")
            archive = output / f"{name}-artifacts.zip"
            review, files = archive_artifacts(job, checkout, variables, archive)
            require(review["g4_review"]["verdict"] == g4, f"{name}: G4 verdict differs")
            require(review["go_no_go"]["recommendation"] == recommendation, f"{name}: recommendation differs")
            require([item["suite"] for item in review["suites"]] == ["harness", "inference", "rag"],
                    "unexpected suite selection")
            require(review["go_no_go"]["actual_release_approval"] == "Not run", "unexpected release approval")
            if name == "pass":
                require(review["go_no_go"]["gate_records"]["verdict"] == "Hold", "promotion should require approvals")
            if name == "no-go":
                require(review["g4_review"]["failed_suites"] == ["inference"], "failure must be on bound inference")
            results[name] = {
                "job_id": job_id, "exit": run.returncode, "g4": g4, "recommendation": recommendation,
                "required_suites": {row["suite"]: row["status"] for row in review["suites"]},
                "target_revision": review["target"]["revision"], "run_id": review["run_id"],
                "artifact": archive.name, "artifact_sha256": sha256(archive.read_bytes()), "artifact_paths": files,
            }
        unset = subprocess.run(["sh", "-c", script], cwd=checkout,
                               env={"PATH": os.environ.get("PATH", os.defpath), "CI_JOB_ID": "90104"},
                               capture_output=True, text=True)
        require(unset.returncode != 0 and "SCAFFOLD_EVAL_PROJECT" in unset.stderr, "missing project must stop the job")
        require(not (checkout / "out/profile-evaluation/90104").exists(), "job fell back to the demo")
    write_json(output / "job-verification.json", {
        "mode": "local-shell-and-yaml", "gitlab_runner_execution": "Not run", "gitlab_artifact_upload": "Not run",
        "job": JOB, "yaml_sha256": sha256(CONFIG.read_bytes()), "artifact_when": job["artifacts"]["when"],
        "missing_project_rejected": True, "scenarios": results,
    })
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    results = verify(args.output)
    for name, result in results.items():
        print(f"{name} · exit {result['exit']} · G4 {result['g4']} · {result['recommendation']} · {result['artifact']}")


if __name__ == "__main__":
    main()
