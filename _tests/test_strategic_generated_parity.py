"""Negative controls for the read-only generated artifact gate, using synthetic files."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_scripts"))
from strategic_generated_parity import BOOK_PAIRS, LINKS, Elements, META, inspect


class GeneratedParityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.description = "New description."
        for source, published in BOOK_PAIRS:
            self.write(source, "BOOK CONTENT")
            self.write(published, "BOOK CONTENT")
        self.write('_source/person-schema.jsonld', '{"@graph": []}\n')
        self.write('assets/nolan-kido-identity.jsonld', '{\n  "@graph": []\n}\n')
        anchors = {}
        for source, published, href in LINKS:
            for path in (source, published):
                anchors.setdefault(path, []).append(href)
        for path, urls in anchors.items():
            self.write(path, ''.join(f'<a href="{url}">Continue</a>' for url in urls))
        pages = '[{"id":"home","description":"New description."},' \
                '{"id":"bio","description":"New description."}]'
        self.write('_source/pages.json', pages)
        for _, target in META:
            body = '<meta name="description" content="New description.">' \
                   '<meta property="og:description" content="New description.">' \
                   '<meta name="twitter:description" content="New description.">' \
                   '<script type="application/ld+json">{"description":"New description."}</script>'
            self.write(target, self.read(target) + body)
        self.write('find/index.html', '<a href="/bio/">Bio</a><p>New description.</p>')

    def write(self, path, content):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')

    def read(self, path):
        return (self.root / path).read_text(encoding='utf-8')

    def assert_blocked(self, check):
        result = inspect(self.root)
        self.assertEqual(result['status'], 'blocked')
        self.assertGreater(result['blocked'], 0)
        self.assertFalse(result['release_qualified'])
        self.assertTrue(any(f['check'] == check and f['status'] == 'blocked'
                            for f in result['findings']))

    def test_valid_synthetic_fixture_is_only_focused_parity(self):
        result = inspect(self.root)
        self.assertEqual(result['checked'], len(BOOK_PAIRS) + 1 + len(LINKS) + len(META) + 1)
        self.assertEqual(result['blocked'], 0, result)
        self.assertEqual(result['status'], 'focused_parity_only')
        self.assertFalse(result['release_qualified'])

    def test_book_drift_is_blocked(self):
        self.write('books/index.html', 'STALE')
        self.assert_blocked('standalone_byte_parity')

    def test_missing_book_file_is_blocked(self):
        (self.root / 'books/ai/index.html').unlink()
        self.assert_blocked('standalone_byte_parity')

    def test_identity_drift_is_blocked(self):
        self.write('assets/nolan-kido-identity.jsonld', '{}\n')
        self.assert_blocked('identity_projection')

    def test_duplicate_json_key_is_blocked(self):
        self.write('_source/person-schema.jsonld', '{"id":1,"id":2}')
        self.assert_blocked('identity_projection')

    def test_nonfinite_json_constant_is_blocked(self):
        self.write('_source/person-schema.jsonld', '{"id":NaN}')
        self.assert_blocked('identity_projection')

    def test_nonfinite_float_overflow_is_blocked(self):
        self.write('_source/person-schema.jsonld', '{"id":1e309}')
        self.assert_blocked('identity_projection')

    def test_source_only_link_is_blocked(self):
        source, public, href = LINKS[0]
        self.write(public, self.read(public).replace(f'<a href="{href}">Continue</a>', ''))
        self.assert_blocked('reviewed_link_projection')

    def test_missing_source_link_is_blocked(self):
        source, public, href = LINKS[0]
        self.write(source, self.read(source).replace(f'<a href="{href}">Continue</a>', ''))
        self.assert_blocked('reviewed_link_projection')

    def test_manifest_description_drift_is_blocked(self):
        self.write('_source/pages.json', '[{"id":"home","description":"Changed."},'
                 '{"id":"bio","description":"New description."}]')
        self.assert_blocked('manifest_search_description')

    def test_og_description_drift_is_blocked(self):
        self.write('bio/index.html', self.read('bio/index.html').replace(
            '<meta property="og:description" content="New description.">',
            '<meta property="og:description" content="Old description.">'))
        self.assert_blocked('manifest_search_description')

    def test_duplicate_meta_description_is_blocked(self):
        self.write('index.html', self.read('index.html') +
                   '<meta name="description" content="New description.">')
        self.assert_blocked('manifest_search_description')

    def test_jsonld_description_drift_is_blocked(self):
        self.write('index.html', self.read('index.html').replace(
            '{"description":"New description."}', '{"description":"Old description."}'))
        self.assert_blocked('manifest_search_description')

    def test_find_stale_is_blocked(self):
        self.write('find/index.html', '<a href="/bio/">Bio</a><p>Old description.</p>')
        self.assert_blocked('find_bio_description')

    def test_html_entities_normalized_in_search_metadata(self):
        self.write('bio/index.html', self.read('bio/index.html').replace(
            'content="New description."', 'content="New description&#46;"'))
        self.assertEqual(inspect(self.root)['blocked'], 0)


if __name__ == '__main__':
    unittest.main()
