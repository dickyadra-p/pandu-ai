import copy
import json
from pathlib import Path
import tempfile
import unittest

import ci_review


class InventoryContractTest(unittest.TestCase):
    def setUp(self):
        self.target = {'project': 'demo', 'environment': 'local', 'scope': 'test', 'revision': 'rev-1'}
        self.release = {'mode': 'synthetic', 'active_profiles': ['PROF-RAG']}
        ids = [f'CTRL-{i:02}' for i in range(1, 7)] + ['RAG-CACHE']
        self.inventory = {'schema_version': 1, 'target': self.target, 'mode': 'synthetic',
                          'active_profiles': ['PROF-RAG'], 'source_ref': 'fixture://inventory',
                          'required_check_ids': ids}
        self.manifest = {'applicability': [{'id': x, 'status': 'Applicable'} for x in ids]}

    def test_inventory_requires_minimum_and_exact_list(self):
        ci_review.verify_inventory(self.inventory, self.manifest, self.release, self.target)
        missing = copy.deepcopy(self.manifest)
        missing['applicability'].pop()
        with self.assertRaisesRegex(ValueError, 'do not match'):
            ci_review.verify_inventory(self.inventory, missing, self.release, self.target)
        missing_minimum = copy.deepcopy(self.inventory)
        missing_minimum['required_check_ids'].remove('CTRL-01')
        with self.assertRaisesRegex(ValueError, 'minimum'):
            ci_review.verify_inventory(missing_minimum, self.manifest, self.release, self.target)

    def test_inventory_binds_mode_profiles_and_target(self):
        for key, value in [('mode', 'live'), ('target', {}), ('active_profiles', ['PROF-ACTION']),
                           ('source_ref', '')]:
            bad = copy.deepcopy(self.inventory)
            bad[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                ci_review.verify_inventory(bad, self.manifest, self.release, self.target)

    def test_missing_inputs_emit_hold_artifacts(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / 'out'
            result = ci_review.run_ci(Path(temp), '', '', '', out)
            self.assertEqual(result, 2)
            self.assertEqual(json.loads((out / 'ci-review.json').read_text())['verdict'], 'Hold')
            self.assertEqual(json.loads((out / 'applicability-review.json').read_text())['verdict'], 'Hold')
            self.assertIn('Hold', (out / 'REVIEW.md').read_text())


if __name__ == '__main__':
    unittest.main()
