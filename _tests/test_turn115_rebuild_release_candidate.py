"""Real local Git worktree controls using synthetic build/release subprocesses."""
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


class RebuildTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.repo = self.parent / 'source'
        self.repo.mkdir()
        self.target = self.parent / 'candidate'
        gate.git(self.repo, 'init', '-q')
        (self.repo / '_scripts').mkdir()
        (self.repo / '_reports').mkdir()
        (self.repo / '_reports/search-audit.json').write_text('original audit', encoding='utf-8')
        (self.repo / 'source.txt').write_text('reviewed source', encoding='utf-8')
        self.script('build_books.py', 'from pathlib import Path\nPath("book.html").write_text("built book")\n')
        self.script('build.py', 'from pathlib import Path\nassert Path("book.html").read_text() == "built book"\nPath("site.html").write_text(Path("source.txt").read_text())\n')
        self.script('prepare_local_release.py', 'from pathlib import Path\nimport sys\nif sys.argv[1:] != ["--apply"] or Path("site.html").read_text() != "reviewed source":\n    raise SystemExit(9)\nPath("_reports/search-audit.json").write_text("fixture audit")\n')
        self.commit()

    def script(self, name, source):
        (self.repo / '_scripts' / name).write_text(source, encoding='utf-8')

    def commit(self):
        gate.git(self.repo, 'add', '.')
        gate.git(self.repo, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                 'commit', '-qm', 'fixture')

    def test_real_detached_worktree_builds_and_preserves_local_edits(self):
        head = gate.git(self.repo, 'rev-parse', 'HEAD', capture=True)
        (self.repo / 'source.txt').write_text('uncommitted edit', encoding='utf-8')
        status = gate.git(self.repo, 'status', '--porcelain', capture=True)
        self.assertEqual(gate.rebuild(self.repo, self.target), self.target)
        self.assertEqual(gate.git(self.target, 'rev-parse', 'HEAD', capture=True), head)
        self.assertEqual((self.target / 'site.html').read_text(), 'reviewed source')
        self.assertEqual((self.target / '_reports/search-audit.json').read_text(), 'fixture audit')
        self.assertEqual((self.repo / 'source.txt').read_text(), 'uncommitted edit')
        self.assertEqual(gate.git(self.repo, 'status', '--porcelain', capture=True), status)
        self.assertFalse((self.repo / 'book.html').exists())
        self.assertEqual((self.repo / '_reports/search-audit.json').read_text(), 'original audit')
        self.assertNotEqual(subprocess.run(['git', '-C', str(self.target), 'symbolic-ref', '-q', 'HEAD'], check=False).returncode, 0)

    def test_receipt_binds_completed_worktree_tree_without_staging(self):
        receipt = self.parent / 'validation.jsonl'
        head = gate.git(self.repo, 'rev-parse', 'HEAD', capture=True)
        gate.rebuild(self.repo, self.target, expected_head=head, receipt=receipt)
        rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(rows[0]['version'], 2)
        self.assertEqual(rows[-1]['status'], 'pass')
        self.assertFalse(rows[-1]['deployment_verified'])
        baselines = [r['tree'] for r in rows if r['event'] == 'acceptance_baseline']
        self.assertEqual(baselines, [rows[-1]['pre_acceptance_tree']])
        tree = rows[-1]['validated_tree']
        self.assertNotEqual(baselines[0], tree)
        self.assertEqual(gate.git(self.target, 'write-tree', capture=True),
                         gate.git(self.repo, 'rev-parse', 'HEAD^{tree}', capture=True))
        self.assertEqual(gate.git(self.target, 'diff', '--cached', '--name-only', capture=True), '')
        gate.git(self.target, 'add', '-A')
        self.assertEqual(gate.git(self.target, 'write-tree', capture=True), tree)
        self.assertEqual(gate.git(self.target, 'rev-parse', 'HEAD', capture=True), head)
        (self.target / 'site.html').write_text('different bytes', encoding='utf-8')
        self.assertNotEqual(gate.snapshot_tree(self.target, head), tree)
        self.assertEqual(gate.git(self.target, 'write-tree', capture=True), tree)

    def test_snapshot_includes_tracked_edits_and_unignored_new_files_only(self):
        (self.repo / '.gitignore').write_text('ignored.txt\n', encoding='utf-8')
        self.commit()
        head = gate.git(self.repo, 'rev-parse', 'HEAD', capture=True)
        original = gate.snapshot_tree(self.repo, head)
        (self.repo / 'ignored.txt').write_text('local cache', encoding='utf-8')
        self.assertEqual(gate.snapshot_tree(self.repo, head), original)
        (self.repo / 'new.txt').write_text('generated output', encoding='utf-8')
        added = gate.snapshot_tree(self.repo, head)
        self.assertNotEqual(added, original)
        (self.repo / 'source.txt').write_text('changed tracked file', encoding='utf-8')
        changed = gate.snapshot_tree(self.repo, head)
        self.assertNotEqual(changed, added)
        (self.repo / 'source.txt').unlink()
        self.assertNotEqual(gate.snapshot_tree(self.repo, head), changed)
        self.assertEqual(gate.git(self.repo, 'write-tree', capture=True), original)

    def test_snapshot_failure_prevents_passing_receipt(self):
        receipt = self.parent / 'validation.jsonl'
        with patch.object(gate, 'snapshot_tree', side_effect=gate.RebuildError('snapshot failed')):
            with self.assertRaisesRegex(gate.RebuildError, 'snapshot failed'):
                gate.rebuild(self.repo, self.target, receipt=receipt)
        rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(rows[-1]['status'], 'blocked')
        self.assertEqual(rows[-1]['step'], 'record pre-acceptance tree')
        self.assertNotIn('validated_tree', rows[-1])

    def assert_acceptance_mutation_is_blocked(self, mutation):
        original = (self.repo / '_scripts/prepare_local_release.py').read_text(encoding='utf-8')
        self.script('prepare_local_release.py', original + mutation + '\n')
        self.commit()
        receipt = self.parent / 'validation.jsonl'
        with self.assertRaisesRegex(gate.RebuildError, 'Acceptance changed candidate files'):
            gate.rebuild(self.repo, self.target, receipt=receipt)
        rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(rows[-1]['status'], 'blocked')
        self.assertNotIn('validated_tree', rows[-1])
        self.assertEqual((self.repo / '_reports/search-audit.json').read_text(), 'original audit')

    def test_acceptance_cannot_replace_a_generated_page(self):
        self.assert_acceptance_mutation_is_blocked('Path("site.html").write_text("unchecked replacement")')
        self.assertEqual((self.target / 'site.html').read_text(), 'unchecked replacement')

    def test_acceptance_cannot_add_a_publishable_file(self):
        self.assert_acceptance_mutation_is_blocked('Path("extra.html").write_text("unreviewed new file")')

    def test_acceptance_cannot_remove_a_generated_page(self):
        self.assert_acceptance_mutation_is_blocked('Path("site.html").unlink()')

    def test_acceptance_cannot_delete_the_search_audit(self):
        self.assert_acceptance_mutation_is_blocked('Path("_reports/search-audit.json").unlink()')

    def test_final_snapshot_failure_prevents_passing_receipt(self):
        receipt = self.parent / 'validation.jsonl'
        snapshot = gate.snapshot_tree

        def fail_after_baseline(root, head):
            if (root / '_reports/search-audit.json').read_text() == 'fixture audit':
                raise gate.RebuildError('snapshot failed')
            return snapshot(root, head)

        with patch.object(gate, 'snapshot_tree', side_effect=fail_after_baseline):
            with self.assertRaisesRegex(gate.RebuildError, 'snapshot failed'):
                gate.rebuild(self.repo, self.target, receipt=receipt)
        rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(rows[-1]['status'], 'blocked')
        self.assertEqual(rows[-1]['step'], 'record validated tree')
        self.assertNotIn('validated_tree', rows[-1])

    def test_acceptance_ignored_test_artifacts_do_not_change_candidate_tree(self):
        (self.repo / '.gitignore').write_text('ignored-test-cache.txt\n', encoding='utf-8')
        original = (self.repo / '_scripts/prepare_local_release.py').read_text(encoding='utf-8')
        self.script('prepare_local_release.py', original + 'Path("ignored-test-cache.txt").write_text("cache")\n')
        self.commit()
        receipt = self.parent / 'validation.jsonl'
        self.assertEqual(gate.rebuild(self.repo, self.target, receipt=receipt), self.target)
        self.assertTrue((self.target / 'ignored-test-cache.txt').is_file())
        rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
        self.assertEqual(rows[-1]['status'], 'pass')

    def test_failed_builder_leaves_candidate_and_never_runs_release(self):
        self.script('build.py', 'raise SystemExit(7)\n')
        self.commit()
        with self.assertRaisesRegex(gate.RebuildError, 'build.py'):
            gate.rebuild(self.repo, self.target)
        self.assertTrue((self.target / 'book.html').exists())
        self.assertEqual((self.target / '_reports/search-audit.json').read_text(), 'original audit')
        self.assertEqual(gate.git(self.repo, 'status', '--porcelain', capture=True), '')

    def test_failed_release_retains_generated_evidence(self):
        self.script('prepare_local_release.py', 'raise SystemExit(8)\n')
        self.commit()
        with self.assertRaisesRegex(gate.RebuildError, 'prepare_local_release.py'):
            gate.rebuild(self.repo, self.target)
        self.assertTrue((self.target / 'site.html').exists())
        self.assertFalse((self.repo / 'site.html').exists())

    def test_existing_destination_is_never_overwritten(self):
        self.target.mkdir()
        marker = self.target / 'keep.txt'
        marker.write_text('keep')
        with self.assertRaisesRegex(gate.RebuildError, 'must not exist'):
            gate.rebuild(self.repo, self.target)
        self.assertEqual(marker.read_text(), 'keep')

    def test_nested_checkout_is_rejected(self):
        with self.assertRaisesRegex(gate.RebuildError, 'outside'):
            gate.rebuild(self.repo, self.repo / 'candidate')
        self.assertFalse((self.repo / 'candidate').exists())

    def test_missing_parent_is_rejected(self):
        with self.assertRaisesRegex(gate.RebuildError, 'parent directory'):
            gate.rebuild(self.repo, self.parent / 'missing' / 'candidate')

    def test_wrong_repository_root_is_rejected(self):
        with self.assertRaisesRegex(gate.RebuildError, 'repository root'):
            gate.rebuild(self.repo / '_scripts', self.target)
        self.assertFalse(self.target.exists())


if __name__ == '__main__':
    unittest.main()
