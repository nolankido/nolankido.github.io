"""Exercise the read-only inventory with real local Git commits, not a site build."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import history_inventory_t19u as audit


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.put('_source/a.html', 'historical source')
        self.put('_source/b.html', 'preserved source')
        self.put('poker/index.html', 'historical output')
        self.put('.github/workflows/site-checks.yml', 'historical workflow fixture')
        self.old = self.commit('baseline')
        self.put('_source/a.html', 'main source')
        self.put('poker/index.html', 'main output')
        (self.root / '.github/workflows/site-checks.yml').unlink()
        self.main = self.commit('main')
        self.put('_source/a.html', 'candidate source')
        self.put('_scripts/new.py', 'candidate addition')
        self.record = {'commit': self.old, 'files': {'_source/a.html': 'old digest', '_source/b.html': 'old digest'},
                       'extras': {'.github/workflows/site-checks.yml': 'old digest'},
                       'outputs': {'poker/index.html': 'old digest'}}
        self.put(audit.BASELINE_PATH, json.dumps(self.record))
        self.candidate = self.commit('candidate')

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args], stderr=subprocess.STDOUT).decode().strip()

    def put(self, path, content):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def report(self):
        return audit.inventory(self.root, self.old, self.main, self.candidate)

    def test_exact_historical_and_course_delta(self):
        r = self.report()
        self.assertEqual(r['baselineToMain']['files']['counts']['changed'], 1)
        self.assertEqual(r['baselineToMain']['extras']['differences'][0]['status'], 'missing')
        self.assertEqual(r['baselineToMain']['outputs']['counts']['changed'], 1)
        self.assertEqual(r['mainToCandidate']['outputs']['counts']['same'], 1)
        self.assertEqual(r['courseBranchSource']['counts'], {'same': 1, 'changed': 1, 'missing': 0, 'added': 1, 'absent': 0})
        self.assertEqual(r['courseBranchIndexHtml']['counts']['same'], 1)
        self.assertFalse(r['publicationApproved'])
        self.assertEqual(r['frozenInventoryBlob'], self.git('rev-parse', 'HEAD:' + audit.BASELINE_PATH))
        self.assertEqual(r['trees']['candidate']['sha'], self.git('rev-parse', 'HEAD^{tree}'))

    def test_dirty_checkout_does_not_change_committed_evidence(self):
        original = self.report()
        self.put('_source/a.html', 'dirty changes')
        self.put('private.txt', 'untracked fixture')
        self.put(audit.BASELINE_PATH, '{}')
        before = self.git('status', '--porcelain')
        self.assertEqual(self.report(), original)
        self.assertEqual(self.git('status', '--porcelain'), before)

    def test_mode_only_change_is_detected(self):
        self.git('update-index', '--chmod=+x', '_source/b.html')
        self.git('commit', '-qm', 'mode')
        self.candidate = self.git('rev-parse', 'HEAD')
        changes = self.report()['courseBranchSource']['differences']
        item = next(x for x in changes if x['path'] == '_source/b.html')
        self.assertEqual(item['status'], 'changed')
        self.assertEqual(item['before'].split(':')[-1], item['after'].split(':')[-1])
        self.assertNotEqual(item['before'], item['after'])

    def test_unknown_commit_rejected(self):
        self.candidate = '0' * 40
        with self.assertRaises(ValueError):
            self.report()

    def test_wrong_frozen_pin_rejected(self):
        self.record['commit'] = self.main
        self.put(audit.BASELINE_PATH, json.dumps(self.record))
        self.candidate = self.commit('bad pin')
        with self.assertRaisesRegex(ValueError, 'different predecessor'):
            self.report()

    def test_frozen_missing_path_rejected(self):
        self.record['files']['_source/never-there'] = 'bad'
        self.put(audit.BASELINE_PATH, json.dumps(self.record))
        self.candidate = self.commit('bad path')
        with self.assertRaisesRegex(ValueError, 'Missing path'):
            self.report()

    def test_duplicate_pins_rejected(self):
        self.main = self.old
        with self.assertRaisesRegex(ValueError, 'distinct'):
            self.report()

    def test_delta_all_five_statuses(self):
        result = audit.delta({'a':'1','b':'1','c':'1'}, {'a':'1','b':'2','d':'3'}, 'abcde')
        self.assertEqual(set(result['counts'].values()), {1})
        self.assertEqual([x['status'] for x in result['differences']], ['changed','missing','added','absent'])


if __name__ == '__main__':
    unittest.main()
