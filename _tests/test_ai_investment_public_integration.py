"""Full-checkout release contracts for the new canonical hub and noindex tools.

These require the actual deterministic build, not a synthetic page wrapper.
"""
import json
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
sys.path.insert(0, str(ROOT / '_tests'))
import ai_investment_tools as tools
import build
import check_live
import check_html5
import check_search
import site_find

ROUTE = '/technology/ai-investment-decision-center/'
ORIGIN = 'https://nolankido.com'
HUB = Path('technology/ai-investment-decision-center/index.html')
SOURCE = Path('_source/technology/ai-investment-decision-center.html')
TOOL_ROUTES = {'/' + (tools.DESTINATION / name).as_posix() for name in tools.NAMES}
SECTIONS = {'investment-purpose', 'investment-measure', 'investment-cost',
            'investment-compare', 'investment-risk', 'investment-decide'}
CONTEXTS = (
    ('_source/technology/ai-workflow-pilot.html', 'technology/ai-workflow-pilot/index.html', ROUTE + '#investment-cost'),
    ('_source/technology/home.html', 'technology/index.html', ROUTE),
    ('_source/resources.html', 'resources/index.html', ROUTE),
    ('_source/books/one-workflow-at-a-time.html', 'books/one-workflow-at-a-time/index.html', ROUTE),
)


class InvestmentIntegrationTests(unittest.TestCase):
    def test_manifest_and_canonical_metadata(self):
        pages = build.public_pages(ROOT)
        matches = [p for p in pages if p['path'] == ROUTE]
        self.assertEqual(len(matches), 1)
        page = matches[0]
        self.assertEqual(page['id'], 'ai-investment-decision-center')
        self.assertEqual(page['section'], 'technology')
        self.assertFalse(page.get('noindex'))
        self.assertEqual(ROOT / SOURCE, ROOT / '_source' / page['source'])
        document = check_search.Document((ROOT / HUB).read_text(encoding='utf-8'))
        self.assertEqual(document.title, page['seo_title'])
        self.assertEqual(document.h1, page['title'])
        self.assertEqual([a['href'] for a in document.tags('link')
                          if a.get('rel') == 'canonical'], [ORIGIN + ROUTE])
        self.assertEqual([a.get('content') for a in document.tags('meta')
                          if a.get('name') == 'description'], [page['description']])
        self.assertFalse(any('noindex' in (a.get('content') or '').lower()
                             for a in document.tags('meta') if a.get('name') == 'robots'))
        self.assertEqual(len(document.schemas), 1)
        schema = document.schemas[0]
        self.assertEqual(schema['@type'], 'WebPage')
        self.assertEqual(schema['url'], ORIGIN + ROUTE)
        trail = schema['breadcrumb']['itemListElement']
        self.assertEqual([x['item'] for x in trail],
                         [ORIGIN + '/', ORIGIN + '/technology/', ORIGIN + ROUTE])

    def test_single_indexed_hub_and_section_projection(self):
        xml = ET.parse(ROOT / 'sitemap.xml').getroot()
        locations = [n.findtext('{*}loc') for n in xml]
        self.assertEqual(locations.count(ORIGIN + ROUTE), 1)
        self.assertTrue({ORIGIN + r for r in TOOL_ROUTES}.isdisjoint(locations))
        entries = site_find.entries(ROOT, build.public_pages(ROOT))
        self.assertEqual([e['path'] for e in entries].count(ROUTE), 1)
        self.assertTrue(TOOL_ROUTES.isdisjoint(e['path'] for e in entries))
        find = (ROOT / 'find/index.html').read_text(encoding='utf-8')
        self.assertEqual(find.count('<h3><a href="' + ROUTE + '">'), 1)
        for route in TOOL_ROUTES:
            self.assertNotIn(route, find)
        match = re.search(r'<script type="application/json" id="find-section-data">(.*?)</script>', find, re.S)
        self.assertIsNotNone(match)
        data = json.loads(match.group(1))
        self.assertEqual(data['version'], 4)
        sections = data['pages']['technology']['ai-investment-decision-center/']
        self.assertTrue(SECTIONS <= set(sections[::2]))

    def test_context_links_and_tool_destinations(self):
        for source, output, route in CONTEXTS:
            with self.subTest(source=source):
                for relative in (source, output):
                    text = (ROOT / relative).read_text(encoding='utf-8')
                    self.assertEqual(text.count('href="' + route + '"'), 1)
        hub = check_search.Document((ROOT / HUB).read_text(encoding='utf-8'))
        hrefs = [a.get('href', '') for a in hub.tags('a')]
        self.assertEqual({h.split('#')[0] for h in hrefs} & TOOL_ROUTES, TOOL_ROUTES)
        ids = [attrs.get('id') for _, attrs in hub.elements]
        for anchor in SECTIONS:
            self.assertEqual(ids.count(anchor), 1)

    def test_exact_live_and_html5_inventory(self):
        targets = check_live.targets(ROOT)
        downloads = check_html5.public_html_download_paths(ROOT)
        for name in tools.NAMES:
            relative = tools.DESTINATION / name
            route = '/' + relative.as_posix()
            with self.subTest(route=route):
                authored = (ROOT / tools.SOURCE / name).read_bytes()
                self.assertEqual((ROOT / relative).read_bytes(), authored)
                self.assertEqual(targets[route], (200, authored))
                self.assertEqual(downloads[route], relative)
                self.assertEqual(check_html5.parse_errors(authored.decode('utf-8')), [])
        self.assertEqual(targets[ROUTE], (200, (ROOT / HUB).read_bytes()))

    def test_full_generator_matches_committed_release_bytes(self):
        outputs = build.build_outputs()
        for relative in (HUB, Path('sitemap.xml'), Path('find/index.html'),
                         *(tools.DESTINATION / name for name in tools.NAMES)):
            with self.subTest(relative=relative):
                self.assertEqual(outputs[relative].encode('utf-8'), (ROOT / relative).read_bytes())


if __name__ == '__main__':
    unittest.main()
