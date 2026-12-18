"""Propose a profile-based checklist; never creates an approved CI inventory."""
import argparse
from pathlib import Path
import sys

from eval_core import read_json
from run_selected import PROFILES, SUITES, scoped_target, sha256, write_json

# Seed topics from CONTROL_PROFILES.md; projects may need further checks.
CHECKS = {
    'PROF-DATA': [('DATA-LINEAGE-QUALITY', 'Lineage, quality and freshness'),
                  ('DATA-ACCESS', 'Role-based data access'),
                  ('DATA-SPLIT-DRIFT', 'Training split, leakage and drift when relevant'),
                  ('DATA-RERUN', 'Idempotent reruns when relevant')],
    'PROF-GEN': [('GEN-RUBRIC', 'Rubric, segment coverage and critical cases'),
                 ('GEN-SCHEMA', 'Output schema and validation'),
                 ('GEN-FALLBACK', 'Abstain or fallback and accepted-result cost')],
    'PROF-RAG': [('RAG-HOLDOUT', 'Representative labeled holdout and rubric'),
                 ('RAG-ACCESS', 'Source-to-output authorization'),
                 ('RAG-ISOLATION', 'Tenant and cache isolation when relevant'),
                 ('RAG-CITATION', 'Source support and citation version'),
                 ('RAG-FALLBACK', 'Unsupported or missing source fallback'),
                 ('RAG-INDEX', 'Index version and deletion propagation when relevant')],
    'PROF-ACTION': [('ACTION-PERMISSION', 'Tool and action permission'),
                    ('ACTION-APPROVAL', 'Human approval when impact requires'),
                    ('ACTION-EFFECT', 'Side effects, idempotency and stop'),
                    ('ACTION-AUDIT', 'Action audit and parameter validation')],
    'PROF-SENSITIVE': [('SENSITIVE-DATA', 'Data minimization and retention'),
                       ('SENSITIVE-VENDOR', 'Third-party processing when applicable'),
                       ('SENSITIVE-REVIEW', 'Data owner and Security or Privacy review')],
    'PROF-EXPOSURE': [('EXPOSURE-UAT', 'Representative UAT and accessibility when applicable'),
                      ('EXPOSURE-CAPACITY', 'Capacity, cohort monitoring and limits'),
                      ('EXPOSURE-RECOVERY', 'Canary and recovery appropriate to impact')],
}

# Technical overlays are selected suites, not additional governance profiles.
OVERLAYS = {
    'inference': [('INF-VERSION', 'Effective model version'), ('INF-SCHEMA', 'Request and response schema'),
                  ('INF-TOLERANCE', 'Output tolerance')],
    'harness': [('HARNESS-ISOLATION', 'State isolation between runs'), ('HARNESS-REPLAY', 'Replay order'),
                ('HARNESS-GRADER', 'Grader failure handling')],
    'ml_dl': [('ML-LINEAGE', 'Dataset and model lineage'), ('ML-SPLIT', 'Leakage-safe split'),
              ('ML-METRICS', 'Per-class metrics where applicable')],
}



def propose(release, assessment):
    if not isinstance(release, dict) or not isinstance(assessment, dict):
        raise ValueError('release and assessment must be objects')
    active = release.get('active_profiles')
    if not isinstance(active, list) or any(not isinstance(x, str) for x in active) or len(active) != len(set(active)) or set(active) - set(PROFILES):
        raise ValueError('invalid active profiles')
    if release.get('mode') not in ('synthetic', 'offline-replay'):
        raise ValueError('unsupported release mode')
    for key in ('project', 'environment', 'scope'):
        if not isinstance(release.get(key), str) or not release[key].strip():
            raise ValueError('invalid release target')
    if type(release.get('schema_version')) is not int or release['schema_version'] != 1:
        raise ValueError('unsupported release schema')
    if type(assessment.get('schema_version')) is not int or assessment['schema_version'] != 1 or not isinstance(assessment.get('profiles'), dict):
        raise ValueError('invalid assessment')
    provided = assessment['profiles']
    suites = release.get('required_suites')
    if not isinstance(suites, dict) or not suites or set(suites) - set(SUITES):
        raise ValueError('required suites missing or unknown')
    if set(provided) - set(PROFILES):
        raise ValueError('unknown assessed profile')
    checks = [{'id': f'CTRL-{i:02}', 'profile': 'minimum', 'status': 'Applicable',
               'basis': 'minimum control for every project'} for i in range(1, 7)]
    issues = []
    for profile in PROFILES:
        record = provided.get(profile)
        if not isinstance(record, dict):
            issues.append(f'{profile}: assessment missing')
            continue
        state = record.get('state')
        refs = record.get('source_refs')
        if state not in ('triggered', 'not_triggered', 'unknown'):
            issues.append(f'{profile}: invalid state')
            continue
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            issues.append(f'{profile}: source references missing')
        if not isinstance(record.get('reason'), str) or not record['reason'].strip():
            issues.append(f'{profile}: reason missing')
        if state == 'unknown':
            issues.append(f'{profile}: trigger unknown')
        if state == 'triggered' and profile not in active:
            issues.append(f'{profile}: triggered but absent from target')
        if state == 'not_triggered' and profile in active:
            issues.append(f'{profile}: target lists profile marked not triggered')
        # Never skip possible checks on an unresolved trigger.
        if state in ('triggered', 'unknown') or profile in active:
            checks.extend({'id': ident, 'profile': profile, 'status': 'TBD',
                           'basis': text, 'source_refs': refs if isinstance(refs, list) else []}
                          for ident, text in CHECKS[profile])
    for suite, topics in OVERLAYS.items():
        if suite in suites:
            checks.extend({'id': ident, 'profile': 'suite:' + suite, 'status': 'TBD',
                           'basis': text, 'source_refs': []} for ident, text in topics)
    return {'schema_version': 1, 'mode': release['mode'], 'target': scoped_target(release),
            'active_profiles': active, 'status': 'Hold' if issues else 'Review required',
            'issues': issues, 'proposed_checks': checks,
            'approval': 'Not run', 'inventory_status': 'Proposal only; not approved or usable as CI inventory',
            'limitations': ['Profile triggers and source truth require human verification',
                            'Seed topics are not an exhaustive policy or test catalogue',
                            'N/A and approvals require authorized human review']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', type=Path, required=True)
    p.add_argument('--assessment', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True, help='new file')
    args = p.parse_args()
    try:
        release, target_hash = read_json(args.target)
        assessment, assessment_hash = read_json(args.assessment)
        result = propose(release, assessment)
        result['input_sha256'] = {'target': target_hash, 'assessment': assessment_hash,
                                  'mapper': sha256(Path(__file__).read_bytes())}
        write_json(args.output, result)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as exc:
        print('Hold:', exc, file=sys.stderr)
        return 2
    print(result['status'], '·', len(result['proposed_checks']), 'proposed checks ·', args.output)
    return 2 if result['status'] == 'Hold' else 0


if __name__ == '__main__':
    sys.exit(main())
