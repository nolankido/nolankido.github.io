"""Offline adapter regression on the authored full HTML tools and negative controls."""
import shutil
import tempfile
import unittest
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import ai_investment_tools as registry


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / registry.SOURCE
        shutil.copytree(ROOT / registry.SOURCE, self.source)

    def edit(self, name, old, new):
        path = self.source / name
        data = path.read_bytes().decode('utf-8')
        self.assertIn(old, data)
        path.write_bytes(data.replace(old, new, 1).encode('utf-8'))

    def test_exact_output_inventory(self):
        baseline = {Path('index.html'): 'existing'}
        outputs = registry.merge_outputs(baseline, self.root)
        self.assertEqual(len(outputs), 5)
        self.assertEqual(baseline, {Path('index.html'): 'existing'})
        for name in registry.NAMES:
            self.assertEqual(outputs[registry.DESTINATION / name].encode(), (self.source / name).read_bytes())

    def test_readback(self):
        for relative, text in registry.merge_outputs({}, self.root).items():
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode())
        self.assertEqual(registry.public_assets(self.root), [(registry.DESTINATION / n).as_posix() for n in registry.NAMES])
        (self.root / registry.DESTINATION / 'risk.html').write_text('stale')
        with self.assertRaises(ValueError): registry.public_assets(self.root)

    def test_missing_output(self):
        with self.assertRaises(OSError): registry.public_assets(self.root)

    def test_collision(self):
        baseline = {registry.DESTINATION / 'risk.html': 'other owner'}
        with self.assertRaises(ValueError): registry.merge_outputs(baseline, self.root)
        self.assertEqual(baseline[registry.DESTINATION / 'risk.html'], 'other owner')

    def test_missing_source(self):
        (self.source / 'risk.html').unlink()
        with self.assertRaises(ValueError): registry.merge_outputs({}, self.root)

    def test_extra_source(self):
        (self.source / 'extra.html').write_text('unexpected')
        with self.assertRaises(ValueError): registry.merge_outputs({}, self.root)

    def test_missing_noindex(self):
        self.edit('risk.html', 'content="noindex"', 'content="index"')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_duplicate_noindex(self):
        self.edit('risk.html', '</head>', '<meta name="robots" content="noindex"></head>')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_missing_fragment(self):
        self.edit('economics.html', 'decision-worksheet.html#cost', 'decision-worksheet.html#missing')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_unregistered_relative_link(self):
        self.edit('economics.html', 'scenarios.html', '../scenarios.html')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_unreviewed_external_link(self):
        self.edit('risk.html', 'https://nolankido.com/technology/ai-workflow-pilot/', 'https://example.com/')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_resource_request_attribute(self):
        self.edit('risk.html', '</head>', '<script src="https://example.com/x.js"></script></head>')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_duplicate_id(self):
        self.edit('risk.html', '</main>', '<p id="main">Duplicate</p></main>')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_base_element(self):
        self.edit('risk.html', '</head>', '<base href="https://example.com/"></head>')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_unexpected_destination_file(self):
        folder = self.root / registry.DESTINATION
        folder.mkdir(parents=True)
        (folder / 'unrelated.html').write_text('other owner')
        with self.assertRaisesRegex(ValueError, 'Unexpected investment tool output'):
            registry.merge_outputs({}, self.root)
        with self.assertRaisesRegex(ValueError, 'Unexpected investment tool output'):
            registry.public_assets(self.root)

    def test_destination_is_not_directory(self):
        folder = self.root / registry.DESTINATION
        folder.parent.mkdir(parents=True)
        folder.write_text('unrelated file')
        with self.assertRaisesRegex(ValueError, 'Unexpected investment tool output'):
            registry.merge_outputs({}, self.root)

    def test_source_symlink(self):
        original = self.source / 'risk.html'
        target = self.root / 'outside.html'
        original.rename(target)
        try:
            original.symlink_to(target)
        except OSError:
            self.skipTest('Symlinks unavailable on this host')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_existing_known_outputs_can_be_regenerated(self):
        folder = self.root / registry.DESTINATION
        folder.mkdir(parents=True)
        (folder / 'risk.html').write_text('stale')
        outputs = registry.merge_outputs({}, self.root)
        self.assertEqual(outputs[registry.DESTINATION / 'risk.html'].encode(),
                         (self.source / 'risk.html').read_bytes())


    def policy_meta(self):
        return '<meta http-equiv="Content-Security-Policy" content="' + registry.CSP + '">'

    def test_missing_policy(self):
        self.edit('risk.html', self.policy_meta(), '')
        with self.assertRaisesRegex(ValueError, 'Content Security Policy'):
            registry.merge_outputs({}, self.root)

    def test_weakened_policy(self):
        self.edit('risk.html', "connect-src 'none'", 'connect-src *')
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_duplicate_policy(self):
        self.edit('risk.html', self.policy_meta(), self.policy_meta() * 2)
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_late_policy(self):
        self.edit('risk.html', self.policy_meta(), '')
        self.edit('risk.html', '</head>', self.policy_meta() + '</head>')
        with self.assertRaisesRegex(ValueError, 'precede active content'):
            registry.reviewed(self.root)

    def test_policy_outside_head(self):
        self.edit('risk.html', self.policy_meta(), '')
        self.edit('risk.html', '<body>', '<body>' + self.policy_meta())
        with self.assertRaises(ValueError): registry.reviewed(self.root)

    def test_other_http_equiv(self):
        self.edit('risk.html', '</head>', '<meta http-equiv="refresh" content="0;url=https://example.invalid/"></head>')
        with self.assertRaises(ValueError): registry.reviewed(self.root)


if __name__ == '__main__':
    unittest.main()
