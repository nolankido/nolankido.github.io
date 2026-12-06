"""Offline controls for the pinned historical sitemap and reviewed route delta."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

import current_release_inventory as inventory

ROOT = Path(__file__).resolve().parents[1]
HUB = inventory.ORIGIN + '/technology/ai-investment-decision-center/'
TOOL = inventory.ORIGIN + '/downloads/ai-investment-decision-center/risk.html'


class ReviewedInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / inventory.BASELINE).read_bytes()
        cls.old = inventory.locations(cls.raw)
        cls.expected = inventory.reviewed_urls(ROOT)

    def test_exact_historical_baseline_and_seven_reviewed_additions(self):
        self.assertEqual(len(self.old), 230)
        self.assertEqual(len(self.expected), 237)
        self.assertEqual(self.expected - set(self.old), inventory.ADDITIONS)
        self.assertIn(HUB, self.expected)
        self.assertFalse(any('/downloads/' in url for url in self.expected))

    def test_complete_reviewed_set_passes_independent_of_order(self):
        self.assertEqual(inventory.inventory_errors(self.expected, sorted(self.expected, reverse=True)), [])

    def test_each_missing_addition_fails(self):
        for route in inventory.ADDITIONS:
            with self.subTest(route=route):
                self.assertEqual(inventory.inventory_errors(self.expected, self.expected - {route}),
                                 ['missing reviewed canonical: ' + route])

    def test_missing_historical_page_fails(self):
        old = self.old[0]
        self.assertEqual(inventory.inventory_errors(self.expected, self.expected - {old}),
                         ['missing reviewed canonical: ' + old])

    def test_same_count_substitution_fails(self):
        wrong = inventory.ORIGIN + '/unreviewed-route/'
        replacement = self.expected - {HUB} | {wrong}
        self.assertEqual(len(replacement), len(self.expected))
        self.assertEqual(inventory.inventory_errors(self.expected, replacement),
                         ['missing reviewed canonical: ' + HUB, 'unexpected canonical: ' + wrong])

    def test_duplicate_fails_even_when_set_matches(self):
        self.assertEqual(inventory.inventory_errors(self.expected, [*self.expected, HUB]),
                         ['duplicate canonical: ' + HUB])

    def test_unreviewed_addition_and_tool_leak_fail(self):
        self.assertEqual(inventory.inventory_errors(self.expected, [*self.expected, TOOL]),
                         ['unexpected canonical: ' + TOOL])

    def test_historical_bytes_not_replaceable_by_equivalent_xml(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / inventory.BASELINE
            path.parent.mkdir(parents=True)
            path.write_bytes(self.raw.replace(b'\n', b'\r\n'))
            self.assertEqual(inventory.locations(path.read_bytes()), self.old)
            with self.assertRaisesRegex(ValueError, 'pinned evidence'):
                inventory.reviewed_urls(root)

    def test_invalid_sitemap_records_rejected(self):
        ns = inventory.NS[1:-1]
        for body in ('<url/>', '<url><loc>' + HUB + '</loc><loc>' + HUB + '</loc></url>',
                     '<loc>' + HUB + '</loc>', '<url><loc>https://example.invalid/</loc></url>',
                     '<url><loc>' + HUB + '?query=1</loc></url>',
                     '<url><loc>' + HUB + '</loc><nested><loc>' + HUB + '</loc></nested></url>'):
            with self.subTest(body=body), self.assertRaises(ValueError):
                inventory.locations(('<urlset xmlns="' + ns + '">' + body + '</urlset>').encode())

    def test_assertion_reads_real_xml_and_rejects_missing_route(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            baseline = root / inventory.BASELINE
            baseline.parent.mkdir(parents=True)
            baseline.write_bytes(self.raw)
            xml = ET.Element(inventory.NS + 'urlset')
            for url in sorted(self.expected):
                ET.SubElement(ET.SubElement(xml, inventory.NS + 'url'), inventory.NS + 'loc').text = url
            target = root / 'sitemap.xml'
            ET.ElementTree(xml).write(target, encoding='utf-8')
            self.assertEqual(set(inventory.assert_current_sitemap(self, root)), self.expected)
            xml.remove(next(node for node in xml if node.findtext(inventory.NS + 'loc') == HUB))
            ET.ElementTree(xml).write(target, encoding='utf-8')
            with self.assertRaisesRegex(AssertionError, 'missing reviewed canonical'):
                inventory.assert_current_sitemap(self, root)


if __name__ == '__main__':
    unittest.main()
