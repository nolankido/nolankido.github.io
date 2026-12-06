"""Historical workflow data is read from Git, never restored or executed."""
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import archived_poker_workflow as archive
import reviewed_release


class ArchivedWorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.workflow = self.root / archive.WORKFLOW
        self.workflow.parent.mkdir(parents=True)
        self.raw = b'Inert historical test bytes. Never executed.\n'
        self.workflow.write_bytes(self.raw)
        (self.root / 'ordinary.txt').write_bytes(b'ordinary')
        self.git('add', '.')
        self.git('commit', '-qm', 'historical fixture')
        self.pin = self.git('rev-parse', 'HEAD')
        self.blob = self.git('rev-parse', 'HEAD:'+archive.WORKFLOW)
        self.workflow.unlink()
        self.git('add', '-A')
        self.git('commit', '-qm', 'remove historical fixture')
        for obj, name, value in [(reviewed_release, 'ROOT', self.root),
                                 (archive, 'BLOBS', {self.pin:self.blob})]:
            p = patch.object(obj, name, value)
            p.start()
            self.addCleanup(p.stop)
        reviewed_release.read.cache_clear()
        self.addCleanup(reviewed_release.read.cache_clear)

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args],
                                       stderr=subprocess.STDOUT).decode().strip()

    def read(self, pin=None, root=None):
        def unexpected(*args):
            self.fail('Archive must not pass through unrelated reversal')
        return archive.before(root or self.root, archive.WORKFLOW,
                              pin or self.pin, unexpected)

    def test_exact_archive_bytes_without_restoring_file(self):
        self.assertEqual(sha256(self.read()).hexdigest(), sha256(self.raw).hexdigest())
        self.assertFalse(self.workflow.exists())
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_normal_source_path_still_uses_current_bytes_and_reversal(self):
        path = self.root / 'ordinary.txt'
        path.write_bytes(b'unreviewed current edit')
        self.assertEqual(archive.before(self.root, 'ordinary.txt', self.pin,
                         lambda p, b: p.encode()+b':'+b),
                         b'ordinary.txt:unreviewed current edit')

    def test_restored_workflow_is_rejected_even_with_exact_bytes(self):
        self.workflow.write_bytes(self.raw)
        with self.assertRaisesRegex(AssertionError, 'must remain absent'):
            self.read()

    def test_dangling_workflow_symlink_is_rejected(self):
        self.workflow.symlink_to(self.root / 'absent')
        with self.assertRaisesRegex(AssertionError, 'must remain absent'):
            self.read()

    def test_wrong_archive_pin_and_blob_fail_closed(self):
        with self.assertRaisesRegex(ValueError, 'Unreviewed'):
            self.read('0'*40)
        with patch.object(archive, 'BLOBS', {self.pin:'0'*40}):
            with self.assertRaisesRegex(AssertionError, 'differs'):
                self.read()

    def test_wrong_repository_root_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'matching repository root'):
            self.read(root=self.root / 'wrong')


if __name__ == '__main__':
    unittest.main()
