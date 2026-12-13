"""Reuse only a fresh in-operation book inventory, with no partial sitemap writes."""
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import test_turn39_ai_collection_release as fixture
import book_pages as books


class RegistryPassTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.CollectionReleaseTests()
        self.addCleanup(self.fx.doCleanups)
        self.fx.setUp()
        self.root = self.fx.root

    def sitemap(self):
        tree = ET.Element('urlset')
        ET.SubElement(ET.SubElement(tree, 'url'), 'loc').text = books.ORIGIN + '/existing/'
        return tree

    def test_sitemap_validates_works_once_and_preserves_order(self):
        tree = self.sitemap()
        with patch.object(books, 'published', wraps=books.published) as scan:
            books.add_to_sitemap(tree, self.root)
        self.assertEqual(scan.call_count, 1)
        expected = [books.ORIGIN + '/existing/', books.HUB_URL]
        expected += [books.ORIGIN + books.route(item) for item in books.BOOKS]
        expected += [books.AI_HUB_URL]
        self.assertEqual([node.findtext('loc') for node in tree], expected)

    def test_find_validates_works_once_and_preserves_order(self):
        with patch.object(books, 'published', wraps=books.published) as scan:
            entries = books.find_entries(self.root)
        self.assertEqual(scan.call_count, 1)
        expected = [books.route(item) for item in books.BOOKS]
        expected += [books.HUB_ROUTE, books.AI_HUB_ROUTE]
        self.assertEqual([entry['path'] for entry in entries], expected)
        self.assertEqual([entry['kind'] for entry in entries], ['book'] * len(books.BOOKS) + ['collection'] * 2)

    def test_builder_check_validates_works_once(self):
        with patch.object(books, 'published', wraps=books.published) as scan:
            self.assertEqual(self.fx.run_build(check=True), 0)
        self.assertEqual(scan.call_count, 1)

    def test_builder_apply_validates_each_staged_and_actual_root_once(self):
        before = self.fx.outputs()
        with patch.object(books, 'published', wraps=books.published) as scan:
            self.assertEqual(self.fx.run_build(), 0)
        self.assertEqual(scan.call_count, 2)
        self.assertNotEqual(scan.call_args_list[0].args[0], self.root)
        self.assertEqual(scan.call_args_list[1].args[0], self.root)
        self.assertEqual(before, self.fx.outputs())

    def test_late_collection_failure_leaves_existing_sitemap_unchanged(self):
        tree = self.sitemap()
        before = ET.tostring(tree)
        self.fx.remove_collection()
        with self.assertRaisesRegex(ValueError, 'AI books collection'):
            books.add_to_sitemap(tree, self.root)
        self.assertEqual(ET.tostring(tree), before)

    def test_later_invalid_collection_schema_leaves_sitemap_unchanged(self):
        tree = self.sitemap()
        before = ET.tostring(tree)
        raw = (self.root / books.AI_HUB_SOURCE).read_bytes()
        wrong = raw.replace(b'</head>', b'<script type="application/ld+json">{}</script></head>', 1)
        for path in (books.AI_HUB_SOURCE, books.AI_HUB_OUTPUT):
            self.fx.write(path, wrong)
        with self.assertRaisesRegex(ValueError, 'one JSON-LD record'):
            books.add_to_sitemap(tree, self.root)
        self.assertEqual(ET.tostring(tree), before)

    def test_repeated_calls_revalidate_after_work_byte_drift(self):
        books.find_entries(self.root)
        target = self.fx.pairs[1][1]
        self.fx.write(target, (self.root / target).read_bytes() + b'\n')
        tree = self.sitemap()
        before = ET.tostring(tree)
        with self.assertRaisesRegex(ValueError, 'exact public source'):
            books.add_to_sitemap(tree, self.root)
        self.assertEqual(ET.tostring(tree), before)
        with self.assertRaisesRegex(ValueError, 'exact public source'):
            books.find_entries(self.root)

    def test_individual_collection_validators_still_check_actual_work_bytes(self):
        target = self.fx.pairs[1][1]
        self.fx.write(target, (self.root / target).read_bytes() + b'\n')
        for validator in (books.hub_record, books.ai_hub_record):
            with self.subTest(validator=validator.__name__), self.assertRaisesRegex(ValueError, 'exact public source'):
                validator(self.root)


if __name__ == '__main__':
    unittest.main()
