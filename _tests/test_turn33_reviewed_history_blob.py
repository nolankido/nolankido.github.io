"""Local Git and negative controls for the historical fixture loader."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from reviewed_history_blob import read_blob


class ReviewedHistoryBlobTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git('init', '-q')
        self.old = b'first historical record\r\n\xc3\xa9\x00\n'
        self.current = b'new record\n'
        self.file = self.root / 'record.txt'
        self.file.write_bytes(self.old)
        self.pin = self.git('hash-object', '-w', '--stdin', input=self.old).decode().strip()
        self.file.write_bytes(self.current)
        self.new_pin = self.git('hash-object', '-w', '--stdin', input=self.current).decode().strip()

    def git(self, *args, input=None):
        return subprocess.run(['git', '-C', str(self.root), *args], input=input,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout

    def test_exact_binary_bytes_and_no_checkout_mutation(self):
        self.assertEqual(read_blob(self.root, self.pin), self.old)
        self.assertEqual(read_blob(self.root, self.new_pin), self.current)
        self.assertEqual(self.file.read_bytes(), self.current)

    def test_no_symbolic_short_or_malformed_identifiers(self):
        for value in ('HEAD', self.pin[:12], self.pin.upper(), '../record.txt', '-p', None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'full lowercase'):
                read_blob(self.root, value)

    def test_missing_object_fails_without_fallback(self):
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            read_blob(self.root, '0' * 40)

    def test_non_blob_object_fails(self):
        tree = self.git('mktree', input=b'').decode().strip()
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            read_blob(self.root, tree)

    def test_unexpected_bytes_are_rejected(self):
        with patch('reviewed_history_blob.subprocess.check_output', return_value=self.current):
            with self.assertRaisesRegex(ValueError, 'mismatch'):
                read_blob(self.root, self.pin)

    def test_git_failure_is_not_a_success(self):
        with patch('reviewed_history_blob.subprocess.check_output', side_effect=OSError('git missing')):
            with self.assertRaisesRegex(ValueError, 'unavailable'):
                read_blob(self.root, self.pin)


if __name__ == '__main__':
    unittest.main()
