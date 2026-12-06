"""Local exact-byte writer tests; no checkout fixtures or external requests."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
from generated_output_bytes import synchronize


class GeneratedOutputBytesTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.first = Path('technology/one/index.html')
        self.second = Path('downloads/tool.html')
        self.outputs = {self.first: 'Café\nsecond line\n', self.second: '<p>Tool</p>\n'}

    def write(self, relative, data):
        target = self.root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return target

    def sync(self, *, check=False, outputs=None):
        return synchronize(self.root, self.outputs if outputs is None else outputs, check=check)

    def test_missing_outputs_check_is_read_only(self):
        self.assertEqual(self.sync(check=True), list(map(str, self.outputs)))
        self.assertEqual(list(self.root.iterdir()), [])

    def test_build_then_exact_check_is_idempotent(self):
        self.assertEqual(self.sync(), list(map(str, self.outputs)))
        for relative, content in self.outputs.items():
            self.assertEqual((self.root / relative).read_bytes(), content.encode('utf-8'))
        self.assertEqual(self.sync(check=True), [])
        self.assertEqual(self.sync(), [])

    def test_crlf_drift_detected_and_repaired(self):
        self.sync()
        path = self.root / self.first
        crlf = self.outputs[self.first].replace('\n', '\r\n').encode('utf-8')
        path.write_bytes(crlf)
        self.assertEqual(path.read_text(encoding='utf-8'), self.outputs[self.first])
        self.assertEqual(self.sync(check=True), [str(self.first)])
        self.assertEqual(path.read_bytes(), crlf)
        self.assertEqual(self.sync(), [str(self.first)])
        self.assertEqual(path.read_bytes(), self.outputs[self.first].encode('utf-8'))

    def test_invalid_utf8_output_is_stale_not_a_decode_failure(self):
        self.sync()
        path = self.write(self.second, b'\xff\xfe')
        self.assertEqual(self.sync(check=True), [str(self.second)])
        self.assertEqual(path.read_bytes(), b'\xff\xfe')
        self.assertEqual(self.sync(), [str(self.second)])
        self.assertEqual(path.read_bytes(), self.outputs[self.second].encode('utf-8'))

    def test_intended_crlf_source_bytes_are_preserved(self):
        candidate = {self.first: 'one\r\ntwo\r\n'}
        self.assertEqual(self.sync(outputs=candidate), [str(self.first)])
        self.assertEqual((self.root / self.first).read_bytes(), b'one\r\ntwo\r\n')
        self.assertEqual(self.sync(check=True, outputs=candidate), [])

    def test_exact_unchanged_output_not_rewritten(self):
        self.sync()
        path = self.root / self.first
        os.utime(path, ns=(1000000000, 1000000000))
        before = path.stat().st_mtime_ns
        self.write(self.second, b'stale')
        self.assertEqual(self.sync(), [str(self.second)])
        self.assertEqual(path.stat().st_mtime_ns, before)

    def test_later_invalid_path_does_not_change_earlier_output(self):
        path = self.write(self.first, b'old')
        for bad in (Path('../escape.html'), self.root / 'absolute.html', Path('.')):
            with self.subTest(path=bad), self.assertRaisesRegex(ValueError, 'Invalid generated output path'):
                self.sync(outputs={self.first: 'new', bad: 'invalid'})
            self.assertEqual(path.read_bytes(), b'old')

    def test_new_output_cannot_also_be_an_ancestor(self):
        path = self.write(self.first, b'old')
        with self.assertRaisesRegex(ValueError, 'also an ancestor'):
            self.sync(outputs={self.first: 'new', Path('conflict'): 'file',
                               Path('conflict/child.html'): 'child'})
        self.assertEqual(path.read_bytes(), b'old')
        self.assertFalse((self.root / 'conflict').exists())

    def test_later_encoding_failure_does_not_change_earlier_output(self):
        path = self.write(self.first, b'old')
        with self.assertRaises(UnicodeEncodeError):
            self.sync(outputs={self.first: 'new', self.second: '\ud800'})
        self.assertEqual(path.read_bytes(), b'old')

    def test_symlink_target_and_ancestor_refused_in_both_modes(self):
        path = self.write(self.first, b'old')
        other = self.write(Path('other/real.html'), b'unchanged')
        link = self.root / self.second
        link.parent.mkdir()
        try:
            link.symlink_to(other)
        except OSError:
            self.skipTest('Symlinks unavailable')
        for check in (True, False):
            with self.subTest(check=check), self.assertRaisesRegex(ValueError, 'Symlink'):
                self.sync(check=check)
        self.assertEqual(path.read_bytes(), b'old')
        self.assertEqual(other.read_bytes(), b'unchanged')
        link.unlink()
        link.parent.rmdir()
        link.parent.symlink_to(other.parent, target_is_directory=True)
        for check in (True, False):
            with self.subTest(check=check), self.assertRaisesRegex(ValueError, 'Symlink'):
                self.sync(check=check)
        self.assertEqual(path.read_bytes(), b'old')
        self.assertFalse((other.parent / 'tool.html').exists())

    def test_dangling_symlink_refused(self):
        link = self.root / self.second
        link.parent.mkdir()
        try:
            link.symlink_to(self.root / 'missing')
        except OSError:
            self.skipTest('Symlinks unavailable')
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            self.sync()
        self.assertFalse((self.root / self.first).exists())

    def test_hardlink_refused(self):
        other = self.write(Path('other.html'), b'untouched')
        link = self.root / self.second
        link.parent.mkdir()
        try:
            os.link(other, link)
        except OSError:
            self.skipTest('Hardlinks unavailable')
        with self.assertRaisesRegex(ValueError, 'shared generated output'):
            self.sync()
        self.assertEqual(other.read_bytes(), b'untouched')
        self.assertFalse((self.root / self.first).exists())

    def test_directory_at_output_or_file_at_ancestor_refused(self):
        target = self.root / self.second
        target.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'Nonregular'):
            self.sync()
        target.rmdir()
        target.parent.rmdir()
        target.parent.write_bytes(b'not a folder')
        with self.assertRaisesRegex(ValueError, 'Non-directory'):
            self.sync()
        self.assertFalse((self.root / self.first).exists())


if __name__ == '__main__':
    unittest.main()
