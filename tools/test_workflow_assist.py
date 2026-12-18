import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import workflow_assist as w


class WorkflowAssistTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.repo = self.base / 'repo'
        self.repo.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        (self.repo / 'tracked.txt').write_text('committed')
        subprocess.run(['git', '-C', str(self.repo), 'add', 'tracked.txt'], check=True)
        subprocess.run(['git', '-C', str(self.repo), '-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture'], check=True)
        (self.repo / 'tracked.txt').write_text('dirty content')
        (self.repo / 'untracked.txt').write_text('excluded')

    def tearDown(self):
        self.tmp.cleanup()

    def test_preview_snapshot_restore_and_exclusions(self):
        cp = self.base / 'checkpoint'
        preview = w.checkpoint(self.repo, cp)
        self.assertFalse(cp.exists())
        self.assertEqual([x['path'] for x in preview['files']], ['tracked.txt'])
        w.checkpoint(self.repo, cp, True)
        dest = self.base / 'restored'
        self.assertTrue(w.restore(self.repo, cp, dest)['verified'])
        self.assertFalse(dest.exists())
        w.restore(self.repo, cp, dest, True)
        self.assertEqual((dest / 'tracked.txt').read_text(), 'dirty content')
        self.assertFalse((dest / 'untracked.txt').exists())
        self.assertEqual((self.repo / 'tracked.txt').read_text(), 'dirty content')
        with self.assertRaises(ValueError):
            w.restore(self.repo, cp, dest, True)

    def test_integrity_traversal_and_symlink_rejected(self):
        cp = self.base / 'checkpoint'
        w.checkpoint(self.repo, cp, True)
        (cp / 'files' / 'tracked.txt').write_text('tamper')
        with self.assertRaisesRegex(ValueError, 'integrity'):
            w.restore(self.repo, cp, self.base / 'out', True)
        self.assertFalse((self.base / 'out').exists())
        manifest = json.loads((cp / 'manifest.json').read_text())
        manifest['files'][0]['path'] = '../escape'
        (cp / 'manifest.json').write_text(json.dumps(manifest))
        with self.assertRaises(ValueError):
            w.restore(self.repo, cp, self.base / 'out', True)
        (self.repo / 'tracked.txt').unlink()
        (self.repo / 'tracked.txt').symlink_to(self.base / 'outside')
        with self.assertRaises(ValueError):
            w.checkpoint(self.repo, self.base / 'other', True)

    def test_reject_output_inside_checkout(self):
        with self.assertRaises(ValueError):
            w.checkpoint(self.repo, self.repo / 'output', True)

    def test_overlap_dependencies_and_cycles(self):
        data = {'tasks': [
            {'id': 'a', 'paths': ['app'], 'worktree': '/tmp/w', 'depends_on': ['b']},
            {'id': 'b', 'paths': ['app/main.py'], 'worktree': '/tmp/w', 'depends_on': ['a']},
            {'id': 'c', 'paths': ['docs/readme.md'], 'depends_on': ['missing']},
        ]}
        result = w.coordination(data)
        kinds = {x['type'] for x in result['issues']}
        self.assertEqual(kinds, {'path_overlap', 'shared_worktree', 'dependency_cycle', 'invalid_dependency'})
        self.assertTrue(result['advisory_only'])
        with self.assertRaises(ValueError):
            w.coordination({'tasks': [{'id': 'x', 'paths': ['../bad']}]})


if __name__ == '__main__':
    unittest.main()
