"""Negative controls for the read-only generated artifact gate, using synthetic files."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_scripts"))
from strategic_generated_parity import (BOOK_PAIRS, LINKS, META, inspect,
    INVESTMENT_PAIRS, INVESTMENT_ROUTE, INVESTMENT_ROUTES, INVESTMENT_LINKS,
    INVESTMENT_SOURCE, INVESTMENT_OUTPUT, INVESTMENT_ANCHORS, ORIGIN, NS)


class GeneratedParityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.description = "New description."
        for source, published in (*BOOK_PAIRS, *INVESTMENT_PAIRS):
            self.write(source, "COMPANION CONTENT\n")
            self.write(published, "COMPANION CONTENT\n")
        self.write('_source/person-schema.jsonld', '{"@graph": []}\n')
        self.write('assets/nolan-kido-identity.jsonld', '{\n  "@graph": []\n}\n')
        anchors = {}
        for source, published, href in LINKS:
            for path in (source, published):
                anchors.setdefault(path, []).append(href)
        for path, urls in anchors.items():
            self.write(path, ''.join(f'<a href="{url}">Continue</a>' for url in urls))
        self.pages = [{'id': 'home', 'description': self.description},
                      {'id': 'bio', 'description': self.description},
                      {'id': 'ai-investment-decision-center', 'section': 'technology',
                       'path': INVESTMENT_ROUTE, 'source': INVESTMENT_SOURCE.removeprefix('_source/'),
                       'title': 'Decision center', 'seo_title': 'Decision center', 'description': 'A fixture.'}]
        self.write('_source/pages.json', json.dumps(self.pages))
        for _, target in META:
            body = '<meta name="description" content="New description.">' \
                   '<meta property="og:description" content="New description.">' \
                   '<meta name="twitter:description" content="New description.">' \
                   '<script type="application/ld+json">{"description":"New description."}</script>'
            self.write(target, self.read(target) + body)
        hub = ''.join(f'<h2 id="{a}">Heading</h2>' for a in INVESTMENT_ANCHORS)
        hub += ''.join(f'<a href="{r}">Tool</a>' for r in INVESTMENT_LINKS)
        self.write(INVESTMENT_SOURCE, hub)
        self.write(INVESTMENT_OUTPUT, '<link rel="canonical" href="' + ORIGIN + INVESTMENT_ROUTE + '">' + hub)
        self.find_data = {'version': 4, 'labels': [], 'pages': {'technology': {
            'ai-investment-decision-center/': [v for a in INVESTMENT_ANCHORS for v in (a, 'Heading')]}}}
        self.write_find()
        self.write('sitemap.xml', '<urlset xmlns="' + NS[1:-1] + '"><url><loc>' + ORIGIN + INVESTMENT_ROUTE + '</loc></url></urlset>')

    def write_find(self):
        self.write('find/index.html', '<a href="/bio/">Bio</a><p>New description.</p><a href="' + INVESTMENT_ROUTE + '">Hub</a>'
                   '<script type="application/json" id="find-section-data">' + json.dumps(self.find_data) + '</script>')

    def write(self, path, content):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content.encode('utf-8'))

    def read(self, path):
        return (self.root / path).read_text(encoding='utf-8')

    def assert_blocked(self, check):
        result = inspect(self.root)
        self.assertEqual(result['status'], 'blocked')
        self.assertGreater(result['blocked'], 0)
        self.assertFalse(result['release_qualified'])
        self.assertTrue(any(f['check'] == check and f['status'] == 'blocked'
                            for f in result['findings']))
        return result

    def test_valid_synthetic_fixture_is_only_focused_parity(self):
        result = inspect(self.root)
        self.assertEqual(result['checked'], len(BOOK_PAIRS) + len(INVESTMENT_PAIRS) + 1 + len(LINKS) + len(META) + 1 + 4)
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
        self.pages[0]['description'] = 'Changed.'
        self.write('_source/pages.json', json.dumps(self.pages))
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

    def test_crlf_book_bytes_do_not_pass(self):
        self.write('books/index.html', self.read('books/index.html').replace('\n', '\r\n'))
        self.assert_blocked('standalone_byte_parity')

    def test_crlf_identity_bytes_do_not_pass(self):
        path = 'assets/nolan-kido-identity.jsonld'
        self.write(path, self.read(path).replace('\n', '\r\n'))
        self.assert_blocked('identity_projection')

    def test_double_encoded_metadata_not_normalized_twice(self):
        self.write('bio/index.html', self.read('bio/index.html').replace(
            'content="New description."', 'content="New description&amp;#46;"'))
        self.assert_blocked('manifest_search_description')

    def test_all_four_companions_require_exact_bytes(self):
        for source, output in INVESTMENT_PAIRS:
            with self.subTest(output=output):
                original = (self.root / output).read_bytes()
                (self.root / output).write_bytes(original.replace(b'\n', b'\r\n'))
                self.assert_blocked('standalone_byte_parity')
                (self.root / output).write_bytes(original)
        self.assertEqual(inspect(self.root)['blocked'], 0)

    def test_missing_hub_and_stale_projections_reported_independently(self):
        (self.root / INVESTMENT_OUTPUT).unlink()
        self.write('sitemap.xml', '<urlset xmlns="' + NS[1:-1] + '"/>')
        self.write('find/index.html', '<a href="/bio/">Bio</a><p>New description.</p>')
        result = self.assert_blocked('investment_hub_projection')
        self.assertTrue({'investment_hub_projection', 'investment_sitemap_projection', 'investment_find_projection'} <=
                        {f['check'] for f in result['findings'] if f['status'] == 'blocked'})

    def test_duplicate_manifest_owner(self):
        self.pages.append({**self.pages[-1], 'id': 'another-id'})
        self.write('_source/pages.json', json.dumps(self.pages))
        self.assert_blocked('investment_manifest_source')

    def test_manifest_noindex(self):
        self.pages[-1]['noindex'] = True
        self.write('_source/pages.json', json.dumps(self.pages))
        self.assert_blocked('investment_manifest_source')

    def test_hub_wrong_canonical(self):
        self.write(INVESTMENT_OUTPUT, self.read(INVESTMENT_OUTPUT).replace(ORIGIN + INVESTMENT_ROUTE, ORIGIN + '/technology/'))
        self.assert_blocked('investment_hub_projection')

    def test_hub_missing_tool_link(self):
        self.write(INVESTMENT_OUTPUT, self.read(INVESTMENT_OUTPUT).replace(INVESTMENT_LINKS[3], '/wrong/'))
        self.assert_blocked('investment_hub_projection')

    def test_source_missing_anchor(self):
        self.write(INVESTMENT_SOURCE, self.read(INVESTMENT_SOURCE).replace('id="investment-cost"', 'id="wrong"'))
        self.assert_blocked('investment_manifest_source')

    def test_all_four_context_links_required(self):
        for _, public, href in LINKS[-4:]:
            with self.subTest(public=public):
                original = self.read(public)
                self.write(public, original.replace(f'<a href="{href}">Continue</a>', ''))
                self.assert_blocked('reviewed_link_projection')
                self.write(public, original)

    def test_tool_in_sitemap(self):
        self.write('sitemap.xml', self.read('sitemap.xml').replace('</urlset>', '<url><loc>' + ORIGIN + INVESTMENT_ROUTES[0] + '</loc></url></urlset>'))
        self.assert_blocked('investment_sitemap_projection')

    def test_duplicate_hub_in_sitemap(self):
        self.write('sitemap.xml', self.read('sitemap.xml').replace('</urlset>', '<url><loc>' + ORIGIN + INVESTMENT_ROUTE + '</loc></url></urlset>'))
        self.assert_blocked('investment_sitemap_projection')

    def test_find_missing_section(self):
        self.find_data['pages']['technology']['ai-investment-decision-center/'] = []
        self.write_find()
        self.assert_blocked('investment_find_projection')

    def test_find_companion_leak(self):
        self.find_data['pages']['downloads'] = {'ai-investment-decision-center/risk.html': ['x', 'Heading']}
        self.write_find()
        self.assert_blocked('investment_find_projection')

    def test_find_companion_native_link(self):
        self.write('find/index.html', self.read('find/index.html') + '<a href="' + INVESTMENT_ROUTES[3] + '#decide">Tool</a>')
        self.assert_blocked('investment_find_projection')


if __name__ == '__main__':
    unittest.main()
