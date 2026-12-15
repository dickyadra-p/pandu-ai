"""Local stand-in for a staging job. All paths are under the dry run directory."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(state, manifest):
    for key in ("artifact", "corpus", "config"):
        assert digest(state / manifest[key]["path"]) == manifest[key]["sha256"], key


def switch(state, manifest):
    verify(state, manifest)
    temp = state / "active.next"
    temp.write_text(json.dumps(manifest, indent=2) + "\n")
    temp.replace(state / "active.json")
    print(json.dumps({"active": manifest["release"], "commit": manifest["commit"],
                      "fingerprint": manifest["fingerprint"]}))


def run_query(state, manifest, *args):
    return json.loads(subprocess.check_output([
        state / manifest["artifact"]["path"],
        "-corpus", state / manifest["corpus"]["path"],
        *args,
    ], text=True))


def main():
    state = Path(os.environ["FIXTURE_STATE"])
    job = sys.argv[1]
    if job in ("deploy", "rollback"):
        assert os.environ["FIXTURE_OPERATOR"] == "operator-fixture"
        assert os.environ["FIXTURE_ENVIRONMENT"] == "local-dry-run"
        release = "A" if job == "rollback" else os.environ["FIXTURE_RELEASE"]
        switch(state, json.loads((state / release / "manifest.json").read_text()))
        return 0
    assert job == "smoke"
    active = json.loads((state / "active.json").read_text())
    verify(state, active)
    ready = run_query(state, active, "-ready")
    assert ready == {"status": "ready", "commit": active["commit"]}
    answer = run_query(state, active, "-query", "akses repo")
    expected = {"title": "Akses repositori", "source": "fixture://onboarding/repo-access"}
    passed = answer == expected
    print(json.dumps({"release": active["release"], "readiness": "Pass",
                      "smoke": "Pass" if passed else "Fail",
                      "expected": expected, "observed": answer}))
    return 0 if passed else 42


if __name__ == "__main__":
    raise SystemExit(main())
