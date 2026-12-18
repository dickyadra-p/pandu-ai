"""Combine profile evaluation and required applicability checks in a local CI job.

This does not authenticate sources or approve a release. Input scope and the
applicability list must be reviewed independently by project owners.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import consistency_check
import gate_check
from eval_core import read_json
from run_selected import sha256, write_json


def verify_inventory(inventory, manifest, release, target):
    if not isinstance(inventory, dict) or inventory.get('schema_version') != 1:
        raise ValueError('invalid applicability inventory')
    if inventory.get('target') != target or inventory.get('mode') != release.get('mode'):
        raise ValueError('applicability inventory target or mode mismatch')
    if inventory.get('active_profiles') != release.get('active_profiles'):
        raise ValueError('applicability inventory profiles mismatch')
    if not isinstance(inventory.get('source_ref'), str) or not inventory['source_ref'].strip():
        raise ValueError('applicability inventory source_ref missing')
    ids = inventory.get('required_check_ids')
    if not isinstance(ids, list) or not all(isinstance(x, str) and x for x in ids) or len(ids) != len(set(ids)):
        raise ValueError('invalid required applicability check IDs')
    if not {f'CTRL-{i:02}' for i in range(1, 7)}.issubset(ids):
        raise ValueError('applicability inventory missing minimum control IDs')
    records = manifest.get('applicability')
    if not isinstance(records, list) or not all(isinstance(x, dict) and isinstance(x.get('id'), str) for x in records):
        raise ValueError('applicability records missing or malformed')
    actual = [x['id'] for x in records]
    if len(actual) != len(set(actual)) or set(actual) != set(ids):
        raise ValueError('applicability inventory and records do not match')


def run_ci(root, project, manifest, inventory_path, output, reviewed_at=None):
    root = root.resolve()
    if output.exists():
        raise ValueError('output directory must be new')
    profile = {'exit': 2, 'reason': 'project manifest missing or runner not started'}
    applicability = {'verdict': 'Hold', 'error': 'applicability review not run'}
    input_hash = None
    inventory_hash = None
    target = None
    mode = None
    if project:
        cmd = [sys.executable, '-B', str(HERE / 'run_selected.py'), '--project', project, '--output', str(output)]
        if reviewed_at:
            cmd.extend(['--at', reviewed_at])
        completed = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
        profile = {'exit': completed.returncode if completed.returncode in (0, 2, 3) else 2,
                   'reason': 'profile runner completed' if completed.returncode in (0, 2, 3) else 'unexpected runner exit'}
    output.mkdir(parents=True, exist_ok=True)
    try:
        if not manifest or not inventory_path:
            raise ValueError('consistency manifest and applicability inventory are required')
        doc, input_hash = read_json(root / manifest)
        report, _ = read_json(output / 'review.json')
        release, _ = read_json(output / 'release-target.json')
        target, _ = read_json(output / 'gate-target.json')
        packet, _ = read_json(output / 'input-gate-evidence.json')
        mode = release.get('mode')
        if mode != 'synthetic':
            raise ValueError('offline CI cannot verify live source or approval; separate official review required')
        if report.get('target') != target:
            raise ValueError('profile and applicability targets do not match')
        inventory, inventory_hash = read_json(root / inventory_path)
        verify_inventory(inventory, doc, release, target)
        now = gate_check.instant(reviewed_at) if reviewed_at else datetime.now(timezone.utc)
        applicability = consistency_check.assess(root, doc, 'evaluate', mode, target, packet, now, True)
    except (OSError, ValueError, TypeError, RecursionError) as error:
        applicability = {'verdict': 'Hold', 'error': str(error)}
    write_json(output / 'applicability-review.json', applicability)
    no_go = profile['exit'] == 3 or applicability['verdict'] == 'No-Go'
    ready = profile['exit'] == 0 and applicability['verdict'] == 'Ready for review'
    verdict = 'No-Go' if no_go else 'Pass' if ready else 'Hold'
    summary = {'schema_version': 1, 'verdict': verdict, 'profile_exit': profile['exit'],
               'profile_reason': profile['reason'], 'applicability_verdict': applicability['verdict'],
               'applicability_manifest_sha256': input_hash, 'applicability_inventory_sha256': inventory_hash, 'target': target, 'mode': mode,
               'profile_report_sha256': sha256((output / 'review.json').read_bytes()) if (output / 'review.json').exists() else None,
               'applicability_report_sha256': sha256((output / 'applicability-review.json').read_bytes()),
               'ci_runner_sha256': sha256(Path(__file__).read_bytes()),
               'consistency_validator_sha256': sha256(Path(consistency_check.__file__).read_bytes()),
               'actual_release_approval': 'Not run',
               'limitation': 'Structural review only; verify applicability completeness, source provenance and human authority independently.'}
    write_json(output / 'ci-review.json', summary)
    review_path = output / 'REVIEW.md'
    prior = review_path.read_text(encoding='utf-8') if review_path.exists() else 'Profil belum dapat dievaluasi.\n'
    review_path.write_text(f'# Review CI gabungan\n\n**{verdict}** · Applicability: {applicability["verdict"]}.\n\nHasil profil di bawah adalah bagian dari review; keputusan CI adalah hasil gabungan di atas. Approval rilis aktual Not run.\n\n' + prior, encoding='utf-8')
    return {'Pass': 0, 'Hold': 2, 'No-Go': 3}[verdict]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--project', default='')
    parser.add_argument('--manifest', default='')
    parser.add_argument('--inventory', default='')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--at', help='fixed clock for synthetic fixtures only')
    args = parser.parse_args()
    try:
        return run_ci(args.root, args.project, args.manifest, args.inventory, args.output, args.at)
    except (OSError, ValueError, TypeError) as exc:
        print('CI review Hold:', exc, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
