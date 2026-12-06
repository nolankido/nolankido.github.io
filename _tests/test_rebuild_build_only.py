"""Local Git worktree controls for build-only receipts; no live site or network."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import rebuild_release_candidate as gate


class BuildOnlyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.parent = Path(tmp.name)
        self.root = self.parent / 'source'
        self.root.mkdir()
        self.destination = self.parent / 'candidate'
        self.receipt = self.parent / 'build.jsonl'
        gate.git(self.root, 'init', '-q')
        for folder in ('_scripts', '_reports', '_source'):
            (self.root / folder).mkdir()
        (self.root / '_source/body.txt').write_text('reviewed body')
        (self.root / '_reports/search-audit.json').write_text('old audit')
        self.write('build_books.py', 'from pathlib import Path\nimport sys\np=Path("book.html")\nif "--check" in sys.argv:\n    assert p.read_text()=="book"\nelse:\n    p.write_text("book")\n')
        self.write('build.py', 'from pathlib import Path\nimport sys\np=Path("site.html")\nassert Path("book.html").read_text()=="book"\nbody=Path("_source/body.txt").read_text()\nif "--check" in sys.argv:\n    assert p.read_text()==body\nelse:\n    p.write_text(body)\n')
        self.write('prepare_local_release.py', 'raise SystemExit("acceptance must not run")\n')
        self.commit()

    def write(self, name, content):
        (self.root / '_scripts' / name).write_text(content, encoding='utf-8')

    def commit(self):
        gate.git(self.root, 'add', '.')
        gate.git(self.root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture')
        self.head = gate.git(self.root, 'rev-parse', 'HEAD', capture=True)

    def build(self):
        return gate.rebuild(self.root, self.destination, expected_head=self.head,
                            receipt=self.receipt, build_only=True)

    def rows(self):
        return [json.loads(line) for line in self.receipt.read_text().splitlines()]

    def assert_blocked(self, reason):
        with self.assertRaisesRegex(gate.RebuildError, reason):
            self.build()
        last = self.rows()[-1]
        self.assertEqual(last['status'], 'blocked')
        self.assertNotIn('validated_tree', last)
        self.assertNotIn('generated_tree', last)

    def test_build_only_runs_real_worktree_and_both_checks(self):
        self.assertEqual(self.build(), self.destination)
        rows = self.rows()
        self.assertEqual([r['step'] for r in rows if r['event']=='step_pass'], [
            'create detached worktree', '_scripts/build_books.py', '_scripts/build.py',
            '_scripts/build_books.py --check', '_scripts/build.py --check'])
        last = rows[-1]
        self.assertEqual(last['status'], 'built_not_qualified')
        self.assertIs(last['release_qualified'], False)
        self.assertIs(last['deployment_verified'], False)
        self.assertNotIn('validated_tree', last)
        self.assertNotIn('pre_acceptance_tree', last)
        self.assertEqual(last['generated_tree'], gate.snapshot_tree(self.destination, self.head))
        self.assertEqual((self.destination / 'site.html').read_text(), 'reviewed body')
        self.assertEqual((self.destination / '_reports/search-audit.json').read_text(), 'old audit')
        self.assertEqual(gate.git(self.root, 'status', '--porcelain', capture=True), '')
        self.assertEqual(gate.git(self.destination, 'diff', '--cached', '--name-only', capture=True), '')
        self.assertFalse((self.root / 'site.html').exists())

    def test_missing_receipt_blocks_before_worktree(self):
        with self.assertRaisesRegex(gate.RebuildError, 'requires a new receipt'):
            gate.rebuild(self.root, self.destination, build_only=True)
        self.assertFalse(self.destination.exists())

    def test_build_failure_blocks(self):
        self.write('build.py', 'raise SystemExit(7)\n')
        self.commit()
        self.assert_blocked('build.py')
        self.assertTrue((self.destination / 'book.html').exists())

    def test_check_failure_blocks(self):
        source = (self.root / '_scripts/build.py').read_text()
        self.write('build.py', source + '\nif "--check" in sys.argv: raise SystemExit(8)\n')
        self.commit()
        self.assert_blocked('build.py --check')

    def test_check_mutation_blocks(self):
        source = (self.root / '_scripts/build.py').read_text()
        self.write('build.py', source + '\nif "--check" in sys.argv: p.write_text("mutation")\n')
        self.commit()
        self.assert_blocked('Deterministic check changed generated tree')

    def test_build_cannot_change_audit_snapshot(self):
        source = (self.root / '_scripts/build.py').read_text()
        self.write('build.py', source + '\nPath("_reports/search-audit.json").write_text("fake audit")\n')
        self.commit()
        self.assert_blocked('protected inputs or reports')
        self.assertEqual((self.root / '_reports/search-audit.json').read_text(), 'old audit')

    def test_build_cannot_change_authored_source(self):
        source = (self.root / '_scripts/build.py').read_text()
        self.write('build.py', source + '\nPath("_source/body.txt").write_text("mutation")\n')
        self.commit()
        self.assert_blocked('protected inputs or reports')

    def test_cli_build_only_returns_distinct_exit(self):
        # Execute the exact real launcher entry point against our synthetic repo.
        (self.root / '_scripts/rebuild_release_candidate.py').write_bytes(
            (ROOT / '_scripts/rebuild_release_candidate.py').read_bytes())
        self.commit()
        result = subprocess.run([sys.executable, str(self.root / '_scripts/rebuild_release_candidate.py'),
                                 '--worktree', str(self.destination), '--expected-head', self.head,
                                 '--receipt', str(self.receipt), '--build-only'], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(self.rows()[-1]['status'], 'built_not_qualified')

    def test_default_mode_still_requires_acceptance(self):
        with self.assertRaisesRegex(gate.RebuildError, 'prepare_local_release.py'):
            gate.rebuild(self.root, self.destination, expected_head=self.head, receipt=self.receipt)
        self.assertEqual(self.rows()[-1]['status'], 'blocked')
        self.assertNotIn('validated_tree', self.rows()[-1])

    def test_full_mode_receipt_is_unchanged(self):
        self.write('prepare_local_release.py', 'from pathlib import Path\nPath("_reports/search-audit.json").write_text("fixture audit")\n')
        self.commit()
        gate.rebuild(self.root, self.destination, expected_head=self.head, receipt=self.receipt)
        last = self.rows()[-1]
        self.assertEqual(last['status'], 'pass')
        self.assertEqual(last['validated_tree'], gate.snapshot_tree(self.destination, self.head))
        self.assertNotIn('generated_tree', last)


if __name__ == '__main__':
    unittest.main()
