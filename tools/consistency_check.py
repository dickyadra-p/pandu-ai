"""Offline cross-reference checks plus the existing gate validator.

Manifest schema: {schema_version: 1, requirements: [{id, source, tests:
[{id, source}]}], reports: [{path, revision, mode}]}. Paths are relative to
--root, which must be the project checkout. Source IDs must occur literally.
Reports are JSON objects with target_revision and mode fields. This is a
structural check only; it does not validate correctness, authority or provenance.
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

import gate_check


def local_file(root, path):
    if not isinstance(path, str) or not path or Path(path).is_absolute():
        raise ValueError('source path must be relative to root')
    resolved = (root / path).resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError('source must be a file inside root')
    return resolved


def contains_id(root, item):
    ident = item.get('id')
    if not isinstance(ident, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', ident):
        raise ValueError('invalid ID')
    text = local_file(root, item.get('source')).read_text(encoding='utf-8')
    return bool(re.search(r'(?<![A-Za-z0-9_.-])' + re.escape(ident) + r'(?![A-Za-z0-9_.-])', text))


def applicability_issues(items, mode, target, now):
    """Check declared applicability metadata, not its completeness or authority."""
    if not isinstance(items, list) or not items:
        return ['applicability must be a nonempty list']
    problems, seen = [], set()
    minimum = {f'CTRL-{i:02}' for i in range(1, 7)}
    for item in items:
        if not isinstance(item, dict):
            problems.append('invalid applicability record')
            continue
        ident = item.get('id')
        if not isinstance(ident, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', ident):
            problems.append('invalid applicability ID')
            continue
        if ident in seen:
            problems.append(f'duplicate applicability: {ident}')
        seen.add(ident)
        status = item.get('status')
        if status == 'Applicable':
            continue
        if status != 'N/A':
            problems.append(f'applicability unresolved: {ident}')
            continue
        if item.get('kind') != 'conditional' or ident.upper() in minimum:
            problems.append(f'minimum or non-conditional check cannot be N/A: {ident}')
        for field in ('rationale', 'limitations', 'reassess_on'):
            if not isinstance(item.get(field), str) or not item[field].strip():
                problems.append(f'N/A {ident}: missing {field}')
        refs = item.get('evidence_refs')
        if not isinstance(refs, list) or not refs or any(not isinstance(x, str) or not x.strip() for x in refs):
            problems.append(f'N/A {ident}: missing evidence refs')
        decision = item.get('decision')
        if not isinstance(decision, dict):
            problems.append(f'N/A {ident}: missing human decision')
            continue
        for field in ('actor', 'role', 'source_ref'):
            if not isinstance(decision.get(field), str) or not decision[field].strip():
                problems.append(f'N/A {ident}: missing decision {field}')
        if decision.get('actor_type') != 'human' or decision.get('status') != 'Approved' or decision.get('state') != 'current':
            problems.append(f'N/A {ident}: human approval not current')
        if decision.get('mode') != mode or decision.get('target') != target:
            problems.append(f'N/A {ident}: decision mode/target mismatch')
        try:
            observed = gate_check.instant(decision.get('observed_at'))
            expires = gate_check.instant(decision.get('expires_at'))
            if not observed <= now < expires:
                problems.append(f'N/A {ident}: decision not current at review time')
        except (ValueError, TypeError, AttributeError):
            problems.append(f'N/A {ident}: invalid decision times')
    return problems


def assess(root, manifest, action, mode, target, evidence, now, require_applicability=False):
    root = root.resolve(strict=True)
    if not isinstance(manifest, dict) or type(manifest.get('schema_version')) is not int or manifest['schema_version'] != 1:
        raise ValueError('unsupported manifest schema')
    requirements, reports = manifest.get('requirements'), manifest.get('reports')
    if not isinstance(requirements, list) or not requirements or not isinstance(reports, list) or not reports:
        raise ValueError('nonempty requirements and reports required')
    gate = gate_check.assess(action, mode, target, evidence, now)
    issues = []
    seen = set()
    for req in requirements:
        if not isinstance(req, dict):
            raise ValueError('invalid requirement')
        rid = req.get('id')
        if not isinstance(rid, str):
            raise ValueError('invalid requirement ID')
        if rid in seen:
            issues.append(f'duplicate requirement: {rid}')
        seen.add(rid)
        try:
            if not contains_id(root, req):
                issues.append(f'requirement ID not found: {rid}')
            tests = req.get('tests')
            if not isinstance(tests, list) or not tests:
                issues.append(f'no linked tests: {rid}')
                continue
            for test in tests:
                if not isinstance(test, dict) or not contains_id(root, test):
                    issues.append(f'test reference invalid: {rid}')
        except (OSError, UnicodeError, ValueError) as e:
            issues.append(f'requirement {rid}: {e}')
    for report in reports:
        try:
            if not isinstance(report, dict):
                raise ValueError('invalid report')
            data = gate_check.load(local_file(root, report.get('path')))
            if not isinstance(data, dict):
                raise ValueError('report must be object')
            if report.get('revision') != target.get('revision') or data.get('target_revision') != target.get('revision'):
                issues.append('report fingerprint mismatch: ' + report['path'])
            if report.get('mode') != mode or data.get('mode') != mode:
                issues.append('report mode mismatch: ' + report['path'])
        except (OSError, UnicodeError, ValueError) as e:
            issues.append(f'report: {e}')
    if 'applicability' in manifest:
        issues.extend(applicability_issues(manifest['applicability'], mode, target, now))
    elif require_applicability:
        issues.append('applicability record missing')
    verdict = gate['verdict']
    if issues and verdict == 'Ready for review':
        verdict = 'Hold'
    return {'verdict': verdict, 'gate': gate, 'consistency_issues': issues,
            'limitation': 'Structural local checks only; source authority, semantic correctness and approvals require human verification.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--target', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--action', choices=gate_check.POLICIES, required=True)
    parser.add_argument('--mode', choices=('synthetic', 'live'), required=True)
    parser.add_argument('--at', help='fixed clock for synthetic runs only')
    parser.add_argument('--require-applicability', action='store_true', help='hold when applicability is missing')
    args = parser.parse_args()
    try:
        if args.at and args.mode != 'synthetic':
            raise ValueError('fixed clock only allowed for synthetic')
        now = gate_check.instant(args.at) if args.at else datetime.now(timezone.utc)
        result = assess(args.root, gate_check.load(args.manifest), args.action, args.mode,
                        gate_check.load(args.target), gate_check.load(args.evidence), now, args.require_applicability)
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        result = {'verdict': 'Hold', 'error': str(exc)}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return {'Ready for review': 0, 'Hold': 2, 'No-Go': 3}[result['verdict']]


if __name__ == '__main__':
    sys.exit(main())
