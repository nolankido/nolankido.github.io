"""Real standalone builder/registry integration with constructed six-page fixtures."""
from contextlib import redirect_stderr, redirect_stdout
from html import escape
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import book_pages as books
import build_books as builder


def markup(title, heading, desc, url, schema, body):
    schema.update({'@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
                   'isPartOf': {'@type': 'WebSite', '@id': books.ORIGIN + '/#website',
                                'url': books.ORIGIN + '/', 'publisher': {'@type': 'Person',
                                '@id': books.PERSON, 'url': books.ORIGIN + '/about/'}}})
    fields = [('name', 'description', desc), ('property', 'og:url', url),
              ('property', 'og:title', title), ('property', 'og:description', desc),
              ('name', 'twitter:title', title), ('name', 'twitter:description', desc)]
    meta = '\n'.join(f'<meta {kind}="{field}" content="{escape(value, quote=True)}">'
                     for kind, field, value in fields)
    return ('<!doctype html>\n<html><head><title>' + escape(title) + '</title>\n'
            + '<link rel="canonical" href="' + url + '">\n' + meta
            + '\n<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False)
            + '</script></head>\n<body><main><h1>' + escape(heading) + '</h1>\n'
            + body + '</main></body></html>\n').encode('utf-8')


class CollectionReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pairs = [(books.HUB_SOURCE, books.HUB_OUTPUT)] + [
            (Path('_source/books') / (b['slug'] + '.html'),
             Path(books.route(b).strip('/')) / 'index.html') for b in books.BOOKS]
        self.pairs.append((books.AI_HUB_SOURCE, books.AI_HUB_OUTPUT))
        self.link = b'<a href="/books/ai/">AI collection</a>'
        links = ''.join('<a href="' + books.route(b) + '">Book</a>' for b in books.BOOKS)
        for path in ('index.html', 'creative/index.html', 'about/index.html', 'bio/index.html'):
            self.write(path, ('<a href="/books/">Catalog</a>' + links).encode())
        self.write('index.html', (self.root / 'index.html').read_bytes() + self.link)
        self.write('technology/index.html', self.link)
        hub = markup(books.HUB_TITLE, 'Books by Nolan Kido', books.HUB_DESCRIPTION, books.HUB_URL,
                     {'@type': 'CollectionPage', 'dateModified': books.UPDATED,
                      'about': {'@id': books.PERSON}, 'mainEntity': {'@type': 'ItemList',
                      '@id': books.HUB_URL + '#book-list', 'name': 'Books by Nolan Kido',
                      'itemListElement': books.entity_list()}},
                     '<section id="book-ai-works-human-decides">' + books.THIRD_BOOK['description']
                     + '</section>' + links + self.link.decode())
        self.write(books.HUB_SOURCE, hub)
        for item, (source, _) in zip(books.BOOKS, self.pairs[1:-1]):
            url = books.ORIGIN + books.route(item)
            self.write(source, markup(item['seo'], item['title'], item['description'], url,
                      {'@type': 'WebPage', 'dateModified': item['modified'],
                       'about': {'@id': url + '#book'}, 'mainEntity': books.book_entity(item)},
                      '<a href="/books/">Catalog</a>'))
        by_slug = {b['slug']: b for b in books.BOOKS}
        ai_items = [{'@type': 'ListItem', 'position': i, 'item': books.book_entity(by_slug[slug])}
                    for i, slug in enumerate(books.AI_BOOK_SLUGS, 1)]
        ai_links = ''.join('<a href="' + books.route(by_slug[slug]) + '">Book</a>'
                           for slug in books.AI_BOOK_SLUGS)
        self.write(books.AI_HUB_SOURCE, markup(
            books.AI_HUB_TITLE, books.AI_HUB_HEADING, books.AI_HUB_DESCRIPTION, books.AI_HUB_URL,
            {'@type': 'CollectionPage', 'dateModified': books.AI_HUB_UPDATED,
             'about': {'@id': books.PERSON}, 'mainEntity': {'@type': 'ItemList',
             '@id': books.AI_HUB_URL + '#book-list', 'name': books.AI_HUB_HEADING,
             'itemListElement': ai_items}}, '<a href="/books/">Catalog</a>' + ai_links))
        self.assertEqual(self.run_build(), 0)

    def write(self, relative, raw):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)

    def run_build(self, check=False):
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            return builder.build(self.root, check=check)

    def outputs(self):
        return {target: (self.root / target).read_bytes() if (self.root / target).is_file() else None
                for _, target in self.pairs}

    def remove_collection(self):
        for path in (books.AI_HUB_SOURCE, books.AI_HUB_OUTPUT):
            (self.root / path).unlink()

    def remove_links(self):
        for path in (books.HUB_SOURCE, books.HUB_OUTPUT, Path('index.html'), Path('technology/index.html')):
            self.write(path, (self.root / path).read_bytes().replace(self.link, b''))

    def test_six_pages_build_and_register_idempotently(self):
        before = self.outputs()
        self.assertEqual(self.run_build(check=True), 0)
        self.assertEqual(self.run_build(), 0)
        self.assertEqual(before, self.outputs())
        self.assertEqual(books.published(self.root), books.BOOKS)
        self.assertEqual(books.ai_hub_record(self.root)['url'], books.AI_HUB_URL)
        sitemap = ET.Element('urlset')
        books.add_to_sitemap(sitemap, self.root)
        expected = [books.HUB_URL] + [books.ORIGIN + books.route(b) for b in books.BOOKS] + [books.AI_HUB_URL]
        self.assertEqual([n.findtext('loc') for n in sitemap], expected)
        self.assertEqual({e['path'] for e in books.find_entries(self.root)},
                         {u.removeprefix(books.ORIGIN) for u in expected})

    def test_advertised_collection_cannot_disappear_from_registry(self):
        self.remove_collection()
        with self.assertRaisesRegex(ValueError, 'AI books collection'):
            books.ai_hub_record(self.root)
        with self.assertRaisesRegex(ValueError, 'AI books collection'):
            books.find_entries(self.root)
        with self.assertRaisesRegex(ValueError, 'AI books collection'):
            books.add_to_sitemap(ET.Element('urlset'), self.root)

    def test_both_files_missing_prevents_check_and_build_without_overwriting(self):
        self.remove_collection()
        before = self.outputs()
        with self.subTest(mode='check-clean-remaining-pages'):
            self.assertEqual(self.run_build(check=True), 1)
            self.assertEqual(before, self.outputs())
        self.write(books.HUB_SOURCE, (self.root / books.HUB_SOURCE).read_bytes() + b'\n')
        with self.subTest(mode='apply-with-unrelated-change'):
            self.assertEqual(self.run_build(), 1)
            self.assertEqual(before, self.outputs())

    def test_any_single_advertising_source_is_sufficient(self):
        self.remove_collection()
        self.remove_links()
        for path in (books.HUB_SOURCE, books.HUB_OUTPUT, Path('index.html'),
                     Path('technology/index.html'), Path('_source/home.html'), Path('_source/technology/home.html')):
            with self.subTest(path=path):
                f = self.root / path
                existed = f.is_file()
                original = f.read_bytes() if existed else b''
                self.write(path, original + b"<a class='button' href='/books/ai/'>AI books</a>")
                try:
                    with self.assertRaisesRegex(ValueError, 'AI books collection'):
                        books.ai_hub_record(self.root)
                    self.assertEqual(self.run_build(), 1)
                finally:
                    if existed:
                        self.write(path, original)
                    else:
                        f.unlink()

    def test_unadvertised_legacy_fixture_still_supported(self):
        self.remove_collection()
        self.remove_links()
        self.assertIsNone(books.ai_hub_record(self.root))
        self.assertEqual(self.run_build(check=True), 0)
        self.assertEqual(self.run_build(), 0)
        self.assertEqual(len(books.find_entries(self.root)), len(books.BOOKS) + 1)

    def test_comments_are_not_advertising_links(self):
        self.remove_collection()
        self.remove_links()
        home = (self.root / 'index.html').read_bytes()
        self.write('index.html', home + b'<!-- ' + self.link + b' -->')
        self.assertIsNone(books.ai_hub_record(self.root))
        self.assertEqual(self.run_build(), 0)

    def test_missing_source_is_blocked_and_missing_output_is_rebuilt_only_on_apply(self):
        source = self.root / books.AI_HUB_SOURCE
        raw = source.read_bytes()
        source.unlink()
        before = self.outputs()
        self.assertEqual(self.run_build(), 1)
        self.assertEqual(before, self.outputs())
        self.write(books.AI_HUB_SOURCE, raw)
        (self.root / books.AI_HUB_OUTPUT).unlink()
        self.assertEqual(self.run_build(check=True), 1)
        self.assertFalse((self.root / books.AI_HUB_OUTPUT).exists())
        self.assertEqual(self.run_build(), 0)
        self.assertEqual(raw, (self.root / books.AI_HUB_OUTPUT).read_bytes())

    def test_extra_script_in_ai_collection_blocks_all_writes(self):
        before = self.outputs()
        self.write(books.HUB_SOURCE, (self.root / books.HUB_SOURCE).read_bytes() + b'\n')
        raw = (self.root / books.AI_HUB_SOURCE).read_bytes()
        self.write(books.AI_HUB_SOURCE, raw.replace(b'</head>', b"<script id='extra' type='application/ld+json'>{}</script></head>"))
        with self.assertRaisesRegex(ValueError, 'one JSON-LD record'):
            self.run_build()
        self.assertEqual(before, self.outputs())

    def test_missing_inbound_technology_link_blocks_all_writes(self):
        before = self.outputs()
        self.write(books.HUB_SOURCE, (self.root / books.HUB_SOURCE).read_bytes() + b'\n')
        self.write('technology/index.html', b'<p>Missing link</p>')
        with self.assertRaisesRegex(ValueError, 'inbound link'):
            self.run_build()
        self.assertEqual(before, self.outputs())


if __name__ == '__main__':
    unittest.main()
