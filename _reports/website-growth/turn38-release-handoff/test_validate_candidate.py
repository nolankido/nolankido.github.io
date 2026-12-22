"""Real local Git fixture and receipt negative controls; no network."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import validate_candidate as gate


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name)
        self.root = self.parent / 'repo'
        self.root.mkdir()
        gate.git(self.root, 'init', '-q')
        gate.git(self.root, 'config', 'core.autocrlf', 'false')
        (self.root / 'page.html').write_bytes(b'<p>Exact bytes</p>\n')
        (self.root / 'nested').mkdir()
        (self.root / 'nested/data.txt').write_bytes(b'\x00\xff\n')
        gate.git(self.root, 'add', '.')
        gate.git(self.root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture')
        self.pin = gate.git(self.root, 'rev-parse', 'HEAD').decode().strip()
        self.tree = gate.git(self.root, 'rev-parse', 'HEAD^{tree}').decode().strip()

    def verify(self, **overrides):
        return gate.verify_checkout(self.root, **({'pin': self.pin, 'tree': self.tree, 'count': 2} | overrides))

    def test_exact_complete_tree_and_binary_bytes(self):
        self.assertEqual(self.verify(), {'head': self.pin, 'tree': self.tree, 'tracked_blobs': 2})

    def test_wrong_commit(self):
        with self.assertRaisesRegex(gate.Blocked, 'HEAD'):
            self.verify(pin='0' * 40)

    def test_wrong_tree(self):
        with self.assertRaisesRegex(gate.Blocked, 'reviewed tree'):
            self.verify(tree='0' * 40)

    def test_wrong_inventory_count(self):
        with self.assertRaisesRegex(gate.Blocked, 'inventory mismatch'):
            self.verify(count=3)

    def test_exact_line_endings(self):
        (self.root / 'page.html').write_bytes(b'<p>Exact bytes</p>\r\n')
        with self.assertRaisesRegex(gate.Blocked, 'Tracked bytes disagree'):
            self.verify()

    def test_missing_tracked_file(self):
        (self.root / 'nested/data.txt').unlink()
        with self.assertRaisesRegex(gate.Blocked, 'Missing or nonregular'):
            self.verify()

    def test_untracked_file(self):
        (self.root / 'unexpected.html').write_text('extra')
        with self.assertRaisesRegex(gate.Blocked, 'local changes'):
            self.verify()

    def test_symlinked_ancestor(self):
        original = self.root / 'nested'
        target = self.parent / 'other'
        original.rename(target)
        try:
            original.symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest('Symlinks unavailable on this host')
        with self.assertRaisesRegex(gate.Blocked, 'Missing or nonregular'):
            self.verify()

    def test_partial_clone_config(self):
        gate.git(self.root, 'config', 'remote.origin.promisor', 'true')
        with self.assertRaisesRegex(gate.Blocked, 'Partial/promisor'):
            self.verify()

    def test_shallow_clone(self):
        shallow = self.parent / 'shallow'
        gate.git(self.parent, 'clone', '-q', '--depth=1', self.root.as_uri(), str(shallow))
        with self.assertRaisesRegex(gate.Blocked, 'Shallow clone'):
            gate.verify_checkout(shallow, self.pin, self.tree, 2)


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.receipt = self.root / 'acceptance.jsonl'
        self.rows = [{'event': 'started', 'version': 2, 'head': gate.PIN}]
        self.rows += [{'event': 'step_pass', 'step': s} for s in ('create detached worktree', '_scripts/build_books.py', '_scripts/build.py')]
        self.rows += [{'event': 'acceptance_baseline', 'tree': 'a' * 40}, {'event': 'step_pass', 'step': '_scripts/prepare_local_release.py --apply'}, {'event': 'finished', 'status': 'pass', 'head': gate.PIN, 'deployment_verified': False, 'pre_acceptance_tree': 'a' * 40, 'validated_tree': 'b' * 40}]

    def verify(self):
        self.receipt.write_text(''.join(json.dumps(r) + '\n' for r in self.rows), encoding='utf-8')
        return gate.verify_receipt(self.receipt)

    def test_complete_receipt(self):
        self.assertEqual(self.verify(), 'b' * 40)

    def test_interrupted_receipt(self):
        self.rows.pop()
        with self.assertRaises(gate.Blocked): self.verify()

    def test_missing_builder_receipt(self):
        del self.rows[2]
        with self.assertRaises(gate.Blocked): self.verify()

    def test_wrong_tree_baseline(self):
        self.rows[-1]['pre_acceptance_tree'] = 'c' * 40
        with self.assertRaises(gate.Blocked): self.verify()

    def test_no_deployment_claim(self):
        self.rows[-1]['deployment_verified'] = True
        with self.assertRaises(gate.Blocked): self.verify()

    def test_dependency_failure_stops_before_git(self):
        workspace = self.root / 'blocked'
        with patch.object(gate, 'dependencies', side_effect=gate.Blocked('missing dependency')), patch.object(gate, 'git') as git, patch.object(gate, 'python') as python:
            with self.assertRaisesRegex(gate.Blocked, 'missing dependency'):
                gate.validate(workspace)
        git.assert_not_called()
        python.assert_not_called()
        receipt = json.loads((workspace / 'preflight.jsonl').read_text())
        self.assertEqual(receipt['stage'], 'dependencies')
        self.assertEqual(receipt['status'], 'blocked')

    def test_browser_failure_stops_before_rebuild(self):
        workspace = self.root / 'blocked-browser'
        source = self.root / 'source'
        source.mkdir()
        with patch.object(gate, 'dependencies'), patch.object(gate, 'verify_checkout', return_value={'head': gate.PIN, 'tree': gate.TREE, 'tracked_blobs': gate.BLOB_COUNT}), patch.object(gate, 'python', side_effect=gate.Blocked('browser failed')) as python:
            with self.assertRaisesRegex(gate.Blocked, 'browser failed'):
                gate.validate(workspace, source)
        python.assert_called_once_with(source, '_scripts/release_browser_gate.py')
        rows = [json.loads(s) for s in (workspace / 'preflight.jsonl').read_text().splitlines()]
        self.assertEqual(rows[-1]['stage'], 'browser preflight')
        self.assertEqual(rows[-1]['status'], 'blocked')

    def test_existing_workspace_preserved(self):
        marker = self.root / 'keep'
        marker.write_text('preserved')
        with self.assertRaisesRegex(gate.Blocked, 'new directory'):
            gate.validate(self.root)
        self.assertEqual(marker.read_text(), 'preserved')


class BuildOnlyReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.receipt = self.root / 'build-only.jsonl'
        self.rows = [{'event': 'started', 'version': 2, 'head': gate.PIN,
                      'scope': 'local deterministic build only; no release acceptance'}]
        self.rows += [{'event': 'step_pass', 'step': step} for step in (
            'create detached worktree', '_scripts/build_books.py', '_scripts/build.py',
            '_scripts/build_books.py --check', '_scripts/build.py --check')]
        self.rows += [{'event': 'finished', 'status': 'built_not_qualified', 'head': gate.PIN,
                       'generated_tree': 'c' * 40, 'release_qualified': False, 'deployment_verified': False}]

    def write_receipt(self, path=None):
        target = path or self.receipt
        target.write_text(''.join(json.dumps(r) + '\n' for r in self.rows), encoding='utf-8')
        return target

    def test_build_only_cannot_be_acceptance(self):
        path = self.write_receipt()
        self.assertEqual(gate.verify_build_receipt(path), 'c' * 40)
        with self.assertRaises(gate.Blocked):
            gate.verify_receipt(path)

    def test_missing_check_step_blocks(self):
        self.rows.pop(-2)
        with self.assertRaises(gate.Blocked):
            gate.verify_build_receipt(self.write_receipt())

    def test_incomplete_receipt_blocks(self):
        self.rows.pop()
        with self.assertRaises(gate.Blocked):
            gate.verify_build_receipt(self.write_receipt())

    def test_false_acceptance_or_deployment_claim_blocks(self):
        for key, value in (('release_qualified', True), ('deployment_verified', True),
                           ('validated_tree', 'd' * 40), ('status', 'pass')):
            with self.subTest(key=key):
                original = self.rows[-1].copy()
                self.rows[-1][key] = value
                with self.assertRaises(gate.Blocked):
                    gate.verify_build_receipt(self.write_receipt())
                self.rows[-1] = original

    def test_build_only_skips_only_test_dependencies_and_browser(self):
        workspace = self.root / 'workspace'
        source = self.root / 'source'
        source.mkdir()
        def run(root, *args, expected_exit=0):
            self.assertEqual(root, source)
            self.assertEqual(args[0], '_scripts/rebuild_release_candidate.py')
            self.assertEqual(args[-1], '--build-only')
            self.assertEqual(expected_exit, 2)
            self.write_receipt(workspace / 'build-only.jsonl')
        with patch.object(gate, 'dependencies') as deps, \
                patch.object(gate, 'verify_checkout', return_value={'head': gate.PIN, 'tree': gate.TREE, 'tracked_blobs': gate.BLOB_COUNT}) as checkout, \
                patch.object(gate, 'python', side_effect=run) as python:
            self.assertEqual(gate.validate(workspace, source, build_only=True), 'c' * 40)
        deps.assert_not_called()
        checkout.assert_called_once_with(source)
        self.assertEqual(python.call_count, 1)
        rows = [json.loads(line) for line in (workspace / 'preflight.jsonl').read_text().splitlines()]
        self.assertEqual(rows[-1]['status'], 'built_not_qualified')
        self.assertFalse(rows[-1]['release_qualified'])
        self.assertFalse((workspace / 'acceptance.jsonl').exists())

    def test_build_only_checkout_failure_blocks_before_rebuild(self):
        workspace = self.root / 'workspace'
        source = self.root / 'source'
        source.mkdir()
        with patch.object(gate, 'verify_checkout', side_effect=gate.Blocked('wrong tree')), \
                patch.object(gate, 'python') as python:
            with self.assertRaisesRegex(gate.Blocked, 'wrong tree'):
                gate.validate(workspace, source, build_only=True)
        python.assert_not_called()
        self.assertEqual(json.loads((workspace / 'preflight.jsonl').read_text())['status'], 'blocked')


if __name__ == '__main__':
    unittest.main()
