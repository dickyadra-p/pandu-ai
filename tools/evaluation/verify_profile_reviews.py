"""Exercise scripted engineer reviews of synthetic proposals; not a gate validator."""
import argparse
import json
from pathlib import Path
import sys

from eval_core import read_json
from profile_mapper import propose
from run_selected import sha256, write_json

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / 'docs/examples/profile-review/cases.synthetic.json'


def simulate(case):
    if not isinstance(case, dict) or case.get('release', {}).get('mode') != 'synthetic':
        raise ValueError('only synthetic review fixtures are supported')
    proposal = propose(case['release'], case['assessment'])
    ids = {row['id'] for row in proposal['proposed_checks']}
    overrides = case['observation_overrides']
    pending, failed = set(overrides['pending']), set(overrides['fail'])
    if (pending | failed) - ids or pending & failed:
        raise ValueError('fixture observations must refer to distinct proposed checks')
    observations = [{'check': ident,
                     'status': 'Fail' if ident in failed else 'Pending' if ident in pending else 'Pass',
                     'source_ref': f'fixture://{case["id"]}/{ident}',
                     'target_revision': proposal['target']['revision']}
                    for ident in sorted(ids)]
    verdict = ('No-Go' if failed else 'Hold' if pending or proposal['status'] == 'Hold'
               else 'Ready for review')
    return {'case': case['id'], 'mode': 'synthetic', 'target': proposal['target'],
            'mapper_status': proposal['status'], 'review_verdict': verdict,
            'observations': observations, 'mapper_issues': proposal['issues'],
            'actual_human_approval': 'Not run', 'ci_eligibility': 'Not evaluated',
            'limitation': 'Scripted fixture observations only; no engineer or source authority verified.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cases', type=Path, default=DEFAULT)
    p.add_argument('--output', type=Path, required=True, help='new output file')
    args = p.parse_args()
    try:
        data, case_hash = read_json(args.cases)
        if data.get('schema_version') != 1 or data.get('mode') != 'synthetic':
            raise ValueError('fixture must be synthetic and use schema 1')
        cases = data.get('cases')
        if not isinstance(cases, list) or len({c['id'] for c in cases}) != len(cases):
            raise ValueError('duplicate or invalid cases')
        results = [simulate(case) for case in cases]
        for case, result in zip(cases, results):
            if result['mapper_status'] != case['expected_mapper'] or result['review_verdict'] != case['expected_review']:
                raise ValueError('fixture expectation mismatch: ' + case['id'])
        write_json(args.output, {'schema_version': 1, 'mode': 'synthetic',
                   'cases_sha256': case_hash, 'review_runner_sha256': sha256(Path(__file__).read_bytes()),
                   'mapper_sha256': sha256((Path(__file__).parent / 'profile_mapper.py').read_bytes()),
                   'results': results})
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print('Fixture error:', exc, file=sys.stderr)
        return 2
    for row in results:
        print(row['case'], '· mapping', row['mapper_status'], '· simulated review', row['review_verdict'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
