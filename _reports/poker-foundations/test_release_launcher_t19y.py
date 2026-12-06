"""Native Git transport and real receipt tests; synthetic site build commands."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('launcher', HERE / 'poker_foundations_release_launcher_t19y.py')
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)
REBUILD = HERE.parents[1] / '_scripts' / 'rebuild_release_candidate.py'


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.STDOUT, text=True).strip()


class HistoryTransportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo = self.root / 'source repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-q')
        git(self.repo, 'config', 'user.name', 'Fixture')
        git(self.repo, 'config', 'user.email', 'fixture@example.invalid')
        scripts = self.repo / '_scripts'
        scripts.mkdir()
        (scripts / 'rebuild_release_candidate.py').write_bytes(REBUILD.read_bytes())
        (scripts / 'build_books.py').write_text('print("synthetic books")\n')
        (scripts / 'build.py').write_text('print("synthetic build")\n')
        (self.repo / 'archive.txt').write_text('historical bytes\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'historical ancestor')
        self.ancestor = git(self.repo, 'rev-parse', 'HEAD')
        (self.repo / 'archive.txt').unlink()
        (scripts / 'prepare_local_release.py').write_text(
            'import subprocess\nassert subprocess.check_output(["git", "show", '+
            repr(self.ancestor+':archive.txt')+']) == b"historical bytes\\n"\n')
        git(self.repo, 'add', '-A')
        git(self.repo, 'commit', '-qm', 'reviewed release')
        self.pin = git(self.repo, 'rev-parse', 'HEAD')
        self.work = self.root / 'release'

    def invoke(self, repo=None, local=None):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = launcher.launch(self.work, repo=repo or self.repo.as_uri(), pin=self.pin, local_repo=local)
        return result, json.loads((self.work / 'launcher-status.json').read_text())

    def assert_history_pass(self, result, state):
        self.assertEqual(result, 0, state)
        self.assertEqual(state['status'], 'technical-pass')
        self.assertFalse(state['deploymentPerformed'])
        candidate = self.work / 'candidate'
        self.assertEqual(git(candidate, 'rev-parse', 'HEAD^'), self.ancestor)
        self.assertEqual(git(candidate, 'rev-parse', '--is-shallow-repository'), 'false')
        self.assertFalse((candidate / 'archive.txt').exists())
        self.assertEqual(git(candidate, 'show', self.ancestor+':archive.txt'), 'historical bytes')
        self.assertEqual(state['receiptStepsVerified'], 4)

    def test_remote_transport_preserves_history_for_real_rebuild(self):
        self.assert_history_pass(*self.invoke())

    def test_local_transport_preserves_history_for_real_rebuild(self):
        self.assert_history_pass(*self.invoke(local=self.repo))

    def test_shallow_remote_is_blocked_before_rebuild(self):
        shallow = self.root / 'shallow'
        git(self.root, 'clone', '--depth=1', self.repo.as_uri(), str(shallow))
        rc, state = self.invoke(repo=shallow.as_uri())
        self.assertEqual(rc, 1, state)
        self.assertEqual(state['status'], 'blocked')
        self.assertIn(state['step'], ('fetch reviewed commit', 'verify copied history', 'checkout reviewed commit'))
        self.assertFalse((self.work / 'release-receipt.jsonl').exists())
        self.assertFalse((self.work / 'candidate').exists())


if __name__ == '__main__':
    unittest.main()
