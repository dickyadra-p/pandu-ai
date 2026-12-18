import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import unittest

import consistency_check as check

REPO = Path(__file__).resolve().parent.parent


class ConsistencyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'prd.md').write_text('REQ-01', encoding='utf-8')
        (self.root / 'test.md').write_text('TEST-01', encoding='utf-8')
        self.target = json.loads((REPO / 'docs/examples/ci/target.synthetic.json').read_text())
        self.evidence = json.loads((REPO / 'docs/examples/ci/evidence.synthetic.json').read_text())
        self.now = datetime.fromisoformat('2026-12-10T09:00:00+00:00')
        self.report = {'target_revision': self.target['revision'], 'mode': 'synthetic'}
        (self.root / 'report.json').write_text(json.dumps(self.report))
        self.manifest = {'schema_version': 1, 'requirements': [{'id': 'REQ-01', 'source': 'prd.md', 'tests': [{'id': 'TEST-01', 'source': 'test.md'}]}], 'reports': [{'path': 'report.json', 'revision': self.target['revision'], 'mode': 'synthetic'}]}

    def run_check(self, mode='synthetic'):
        return check.assess(self.root, self.manifest, 'promote', mode, self.target, self.evidence, self.now)

    def test_valid_fixture_is_only_ready_for_review(self):
        self.assertEqual(self.run_check()['verdict'], 'Ready for review')

    def test_missing_reference_and_missing_approval_hold(self):
        self.manifest['requirements'][0]['tests'][0]['id'] = 'TEST-02'
        self.evidence['records'] = [r for r in self.evidence['records'] if r['key'] != 'business-release']
        result = self.run_check()
        self.assertEqual(result['verdict'], 'Hold')
        self.assertIn('business-release', result['gate']['blockers'])
        self.assertTrue(result['consistency_issues'])

    def test_fingerprint_and_live_mode_mismatch_hold(self):
        self.manifest['reports'][0]['revision'] = 'other'
        self.assertEqual(self.run_check()['verdict'], 'Hold')
        self.manifest['reports'][0]['revision'] = self.target['revision']
        self.assertEqual(self.run_check('live')['verdict'], 'Hold')

    def test_current_mandatory_failure_beats_missing_evidence(self):
        self.evidence['records'] = [r for r in self.evidence['records'] if r['key'] != 'business-release']
        next(r for r in self.evidence['records'] if r['key'] == 'required-controls')['status'] = 'Fail'
        self.assertEqual(self.run_check()['verdict'], 'No-Go')

    def applicability(self):
        return {'id': 'RAG-CACHE', 'kind': 'conditional', 'status': 'N/A',
                'rationale': 'Cache disabled for this candidate', 'limitations': 'No other scope reviewed',
                'reassess_on': 'cache or configuration changes', 'evidence_refs': ['fixture://design@v1'],
                'decision': {'actor_type': 'human', 'actor': 'fixture-owner', 'role': 'domain-owner',
                             'status': 'Approved', 'state': 'current', 'source_ref': 'fixture://approval',
                             'mode': 'synthetic', 'target': copy.deepcopy(self.target),
                             'observed_at': '2026-12-10T08:45:00Z', 'expires_at': '2026-12-10T10:00:00Z'}}

    def test_conditional_na_requires_human_and_evidence(self):
        item = self.applicability()
        self.manifest['applicability'] = [item]
        self.assertEqual(self.run_check()['verdict'], 'Ready for review')
        item['decision']['actor_type'] = 'agent'
        self.assertEqual(self.run_check()['verdict'], 'Hold')
        item['decision']['actor_type'] = 'human'
        item['evidence_refs'] = []
        self.assertEqual(self.run_check()['verdict'], 'Hold')

    def test_na_scope_mode_expiry_and_minimum_fail_closed(self):
        item = self.applicability()
        self.manifest['applicability'] = [item]
        for field, value in [('mode', 'live'), ('state', 'revoked'), ('expires_at', '2026-12-10T08:50:00Z')]:
            old = item['decision'][field]
            item['decision'][field] = value
            self.assertEqual(self.run_check()['verdict'], 'Hold', field)
            item['decision'][field] = old
        item['decision']['target']['revision'] = 'other'
        self.assertEqual(self.run_check()['verdict'], 'Hold')
        item['decision']['target'] = copy.deepcopy(self.target)
        for ident in ('CTRL-01', 'ctrl-01'):
            item['id'] = ident
            self.assertEqual(self.run_check()['verdict'], 'Hold')

    def test_na_unresolved_and_failure_precedence(self):
        item = self.applicability()
        item['status'] = 'TBD'
        self.manifest['applicability'] = [item]
        self.assertEqual(self.run_check()['verdict'], 'Hold')
        next(r for r in self.evidence['records'] if r['key'] == 'required-controls')['status'] = 'Fail'
        self.assertEqual(self.run_check()['verdict'], 'No-Go')

    def test_required_applicability_absent_holds(self):
        result = check.assess(self.root, self.manifest, 'promote', 'synthetic', self.target, self.evidence, self.now, True)
        self.assertEqual(result['verdict'], 'Hold')
        self.assertIn('applicability record missing', result['consistency_issues'])

    def test_source_outside_root_blocked(self):
        self.manifest['requirements'][0]['source'] = '../outside.md'
        self.assertEqual(self.run_check()['verdict'], 'Hold')


if __name__ == '__main__':
    unittest.main()
