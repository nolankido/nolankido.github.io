#!/usr/bin/env python3
"""Exercise the read-only preflight CLI on synthetic files, never the live site."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('release-preflight.py')


def h(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.staged = root / 'staged'
        self.checkout = root / 'checkout'
        self.staged.mkdir()
        self.checkout.mkdir()
        self.manifest = root / 'manifest.json'
        (self.staged / 'candidate').write_bytes(b'new')
        (self.staged / 'asset').write_bytes(b'asset')
        (self.checkout / 'page').write_bytes(b'old')
        self.spec = {'schema_version': 1, 'replace_targets': [
            {'target': 'page', 'variants': [{'expected_destination_blob': h(b'old'),
             'candidate_blob': h(b'new'), 'candidate': 'candidate'}]}],
            'new_assets': [{'target': 'style', 'blob': h(b'asset'), 'source': 'asset'}],
            'manual_work': [], 'gates': []}

    def snapshot(self):
        return {str(p): ('link', str(p.readlink())) if p.is_symlink() else ('file', p.read_bytes())
                for d in (self.staged, self.checkout) for p in d.iterdir()}

    def check_cli(self, expected, code):
        self.manifest.write_text(json.dumps(self.spec), encoding='utf-8')
        before = self.snapshot()
        result = subprocess.run([sys.executable, str(SCRIPT), '--manifest', str(self.manifest),
                                 '--staged-root', str(self.staged), '--checkout', str(self.checkout)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        self.assertEqual(before, self.snapshot())
        if expected is not None:
            report = json.loads(result.stdout)
            self.assertFalse(report['release_qualified'])
            self.assertEqual([r['status'] for r in report['rows']], expected)
        else:
            self.assertIn('Preflight blocked:', result.stderr)

    def test_exact_variant(self):
        self.check_cli(['exact_variant_review', 'new_asset_review'], 0)

    def test_already_applied(self):
        (self.checkout / 'page').write_bytes(b'new')
        (self.checkout / 'style').write_bytes(b'asset')
        self.check_cli(['already_candidate_review', 'identical_asset_review'], 0)

    def test_stale_source(self):
        (self.checkout / 'page').write_bytes(b'other')
        self.check_cli(['destination_drift', 'new_asset_review'], 1)

    def test_missing_destination(self):
        (self.checkout / 'page').unlink()
        self.check_cli(['destination_missing', 'new_asset_review'], 1)

    def test_changed_candidate(self):
        (self.staged / 'candidate').write_bytes(b'other')
        self.check_cli(['candidate_missing_or_changed', 'new_asset_review'], 1)

    def test_missing_asset(self):
        (self.staged / 'asset').unlink()
        self.check_cli(['exact_variant_review', 'candidate_missing_or_changed'], 1)

    def test_asset_collision(self):
        (self.checkout / 'style').write_bytes(b'other')
        self.check_cli(['exact_variant_review', 'asset_collision'], 1)

    def test_ambiguous_variant(self):
        self.spec['replace_targets'][0]['variants'] *= 2
        self.check_cli(['ambiguous_variant', 'new_asset_review'], 1)

    def test_duplicate_target(self):
        self.spec['new_assets'][0]['target'] = 'page'
        self.check_cli(None, 1)

    def test_parent_path(self):
        self.spec['replace_targets'][0]['target'] = '../page'
        self.check_cli(None, 1)

    def test_absolute_path(self):
        self.spec['new_assets'][0]['source'] = '/example/asset'
        self.check_cli(None, 1)

    def test_symlink(self):
        try:
            (self.checkout / 'style').symlink_to(self.staged / 'asset')
        except OSError as exc:
            self.skipTest('Symlinks unavailable: ' + str(exc))
        self.check_cli(None, 1)

    def test_wrong_schema(self):
        self.spec['schema_version'] = 2
        self.check_cli(None, 1)


if __name__ == '__main__':
    unittest.main()
