"""Native book navigation integration checks with synthetic release pages."""
from pathlib import Path
import unittest

import test_turn39_ai_collection_release as fixture
import book_pages as books


class NativeBookLinkTests(unittest.TestCase):
    def setUp(self):
        self.fx = fixture.CollectionReleaseTests()
        self.addCleanup(self.fx.doCleanups)
        self.fx.setUp()
        self.root = self.fx.root
        self.book = books.BOOKS[0]
        self.route = books.route(self.book)
        self.link = f'<a href="{self.route}">Book</a>'.encode()
        self.book_pair = (Path('_source/books') / (self.book['slug'] + '.html'),
                          Path(self.route.strip('/')) / 'index.html')
        self.hub_pair = (books.HUB_SOURCE, books.HUB_OUTPUT)
        self.ai_pair = (books.AI_HUB_SOURCE, books.AI_HUB_OUTPUT)

    def replace(self, paths, old, new):
        for path in paths:
            raw = (self.root / path).read_bytes()
            self.assertEqual(raw.count(old), 1, str(path))
            self.fx.write(path, raw.replace(old, new, 1))

    def assert_registry_rejects(self, registry, message):
        with self.assertRaisesRegex(ValueError, message):
            registry(self.root)

    def test_home_comment_is_not_an_inbound_book_link(self):
        self.replace(('index.html',), self.link, b'<!-- ' + self.link + b' -->')
        self.assert_registry_rejects(books.published, 'inbound link')

    def test_creative_data_attribute_is_not_an_inbound_book_link(self):
        self.replace(('creative/index.html',), self.link,
                     f'<span data-href="{self.route}">Book</span>'.encode())
        self.assert_registry_rejects(books.published, 'inbound link')

    def test_catalog_comment_cannot_replace_book_card(self):
        self.replace(self.hub_pair, self.link, b'<!-- ' + self.link + b' -->')
        self.assert_registry_rejects(books.hub_record, 'unsupported or duplicate work data')

    def test_catalog_comment_does_not_count_as_duplicate_native_link(self):
        self.replace(self.hub_pair, self.link, self.link + b'<!-- ' + self.link + b' -->')
        self.assertIsNotNone(books.hub_record(self.root))

    def test_book_backlink_must_be_an_actual_anchor(self):
        back = b'<a href="/books/">Catalog</a>'
        self.replace(self.book_pair, back, b'<!-- ' + back + b' -->')
        self.assert_registry_rejects(books.hub_record, 'link back')

    def test_bio_catalog_link_must_be_an_actual_anchor(self):
        back = b'<a href="/books/">Catalog</a>'
        self.replace(('bio/index.html',), back, b'<!-- ' + back + b' -->')
        self.assert_registry_rejects(books.hub_record, 'native link')

    def test_ai_collection_item_link_must_be_an_actual_anchor(self):
        self.replace(self.ai_pair, self.link, b'<!-- ' + self.link + b' -->')
        self.assert_registry_rejects(books.ai_hub_record, 'link each reviewed book once')

    def test_ai_collection_inbound_comment_blocks_apply_before_writes(self):
        before = self.fx.outputs()
        self.replace(('technology/index.html',), self.fx.link, b'<!-- ' + self.fx.link + b' -->')
        self.fx.write(books.HUB_SOURCE, (self.root / books.HUB_SOURCE).read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, 'inbound link'):
            self.fx.run_build()
        self.assertEqual(before, self.fx.outputs())

    def test_alternate_valid_anchor_format_is_accepted(self):
        alternate = f"<A class='book' HREF='{self.route}'>Book</A>".encode()
        self.replace(('index.html',), self.link, alternate)
        self.replace(self.hub_pair, self.link, alternate)
        self.replace(self.ai_pair, self.link, alternate)
        self.assertEqual(books.published(self.root), books.BOOKS)
        self.assertIsNotNone(books.hub_record(self.root))
        self.assertIsNotNone(books.ai_hub_record(self.root))

    def test_duplicate_href_is_not_a_valid_native_link(self):
        broken = f'<a href="{self.route}" href="/wrong/">Book</a>'.encode()
        self.replace(('index.html',), self.link, broken)
        self.assert_registry_rejects(books.published, 'Ambiguous native link')

    def test_inert_template_and_textarea_examples_do_not_count(self):
        for tag in (b'template', b'textarea'):
            with self.subTest(tag=tag):
                path = self.root / 'index.html'
                original = path.read_bytes()
                self.fx.write('index.html', original.replace(self.link, b'<' + tag + b'>' + self.link + b'</' + tag + b'>'))
                try:
                    self.assert_registry_rejects(books.published, 'inbound link')
                finally:
                    self.fx.write('index.html', original)


if __name__ == '__main__':
    unittest.main()
