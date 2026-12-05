"""Native Git integration tests; synthetic build commands, never a site release."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('launcher', HERE / 'poker_foundations_release_launcher_t19t.py')
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)
REBUILD = HERE.parents[1] / '_scripts' / 'rebuild_release_candidate.py'


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.STDOUT, text=True).strip()


class LocalLauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / 'original checkout'
        self.repo.mkdir()
        git(self.repo, 'init', '-q')
        git(self.repo, 'config', 'user.name', 'Fixture')
        git(self.repo, 'config', 'user.email', 'fixture@example.invalid')
        self.scripts = self.repo / '_scripts'
        self.scripts.mkdir()
        (self.scripts / 'rebuild_release_candidate.py').write_bytes(REBUILD.read_bytes())
        (self.scripts / 'build_books.py').write_text('print("synthetic books")\n', encoding='utf-8')
        (self.scripts / 'build.py').write_text('from pathlib import Path\nPath("generated.txt").write_text("fixture output")\n', encoding='utf-8')
        (self.scripts / 'prepare_local_release.py').write_text('print("synthetic release checks")\n', encoding='utf-8')
        (self.repo / 'source.txt').write_text('first', encoding='utf-8')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'first')
        self.ancestor = git(self.repo, 'rev-parse', 'HEAD')
        (self.repo / 'source.txt').write_text('reviewed', encoding='utf-8')
        git(self.repo, 'commit', '-qam', 'reviewed')
        self.pin = git(self.repo, 'rev-parse', 'HEAD')
        self.workspace = self.root / 'release output'

    def invoke(self, local=None, pin=None, workspace=None):
        work = workspace or self.workspace
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = launcher.launch(work, pin=pin or self.pin, local_repo=local or self.repo)
        return rc, json.loads((work / 'launcher-status.json').read_text())

    def assert_blocked(self, rc, status, step):
        self.assertEqual(rc, 1)
        self.assertEqual(status['status'], 'blocked')
        self.assertEqual(status['step'], step)
        self.assertFalse(status['deploymentPerformed'])

    def test_pin_not_head_dirty_source_and_full_history(self):
        (self.repo / 'source.txt').write_text('later commit', encoding='utf-8')
        git(self.repo, 'commit', '-qam', 'later')
        head = git(self.repo, 'rev-parse', 'HEAD')
        (self.repo / 'source.txt').write_text('uncommitted', encoding='utf-8')
        (self.repo / 'private.txt').write_text('not committed', encoding='utf-8')
        before = git(self.repo, 'status', '--porcelain=v1')
        branch = git(self.repo, 'symbolic-ref', 'HEAD')
        refs = git(self.repo, 'show-ref')
        rc, status = self.invoke()
        self.assertEqual((rc, status['status'], status['sourceMode']), (0, 'technical-pass', 'local-repo'))
        self.assertFalse(status['deploymentPerformed'])
        self.assertEqual(status['observedHead'], self.pin)
        self.assertEqual(status['receiptStepsVerified'], 4)
        candidate = self.workspace / 'candidate'
        self.assertEqual(git(candidate, 'rev-parse', 'HEAD'), self.pin)
        self.assertEqual(git(candidate, 'rev-parse', 'HEAD^'), self.ancestor)
        self.assertEqual(git(candidate, 'rev-parse', '--is-shallow-repository'), 'false')
        self.assertEqual((candidate / 'source.txt').read_text(), 'reviewed')
        self.assertFalse((candidate / 'private.txt').exists())
        self.assertEqual((candidate / 'generated.txt').read_text(), 'fixture output')
        self.assertEqual(git(self.repo, 'rev-parse', 'HEAD'), head)
        self.assertEqual(git(self.repo, 'symbolic-ref', 'HEAD'), branch)
        self.assertEqual(git(self.repo, 'show-ref'), refs)
        self.assertEqual(git(self.repo, 'status', '--porcelain=v1'), before)
        self.assertEqual((self.repo / 'source.txt').read_text(), 'uncommitted')
        self.assertFalse((self.repo / 'generated.txt').exists())

    def test_full_bare_repository(self):
        bare = self.root / 'bare.git'
        git(self.root, 'clone', '--bare', str(self.repo), str(bare))
        rc, status = self.invoke(local=bare)
        self.assertEqual((rc, status['status']), (0, 'technical-pass'))
        self.assertEqual(git(self.workspace / 'candidate', 'rev-parse', 'HEAD^'), self.ancestor)

    def test_missing_pin(self):
        self.assert_blocked(*self.invoke(pin='0'*40), 'verify local reviewed commit')
        self.assertFalse((self.workspace / 'candidate').exists())
        self.assertFalse((self.workspace / 'release-receipt.jsonl').exists())

    def test_shallow_repository(self):
        shallow = self.root / 'shallow'
        git(self.root, 'clone', '--depth=1', self.repo.as_uri(), str(shallow))
        self.assert_blocked(*self.invoke(local=shallow), 'verify local history')
        self.assertFalse((self.workspace / 'candidate').exists())

    def test_subdirectory_is_not_repository_root(self):
        self.assert_blocked(*self.invoke(local=self.scripts), 'verify local repository root')

    def test_nested_workspace_refused_before_creation(self):
        nested = self.repo / 'nested'
        with self.assertRaisesRegex(ValueError, 'outside'):
            self.invoke(workspace=nested)
        self.assertFalse(nested.exists())

    def test_non_repository(self):
        empty = self.root / 'empty'
        empty.mkdir()
        self.assert_blocked(*self.invoke(local=empty), 'verify local repository')

    def test_failed_real_rebuild_not_technical_pass(self):
        (self.scripts / 'build.py').write_text('raise SystemExit(7)\n', encoding='utf-8')
        git(self.repo, 'commit', '-qam', 'broken fixture')
        self.pin = git(self.repo, 'rev-parse', 'HEAD')
        self.assert_blocked(*self.invoke(), 'isolated rebuild')
        rows = [json.loads(x) for x in (self.workspace / 'release-receipt.jsonl').read_text().splitlines()]
        self.assertEqual(rows[-1]['status'], 'blocked')
        self.assertEqual(rows[-1]['step'], '_scripts/build.py')
        self.assertFalse(rows[-1]['deployment_verified'])


if __name__ == '__main__':
    unittest.main()
