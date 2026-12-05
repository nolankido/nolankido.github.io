"""Exact-title book discovery and catalog-backed identity, not edition verification."""
from html import unescape
import json
from pathlib import Path
import re
import sys
import tempfile
import shutil
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_scripts"))
import book_pages

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def schema(page):
    return json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S).group(1))

class CatalogIdentityTests(unittest.TestCase):
    def test_search_copy_and_share_summary(self):
        page = read("books/index.html")
        self.assertEqual(page, read("_source/books/index.html"))
        desc = book_pages.HUB_DESCRIPTION
        for title in [book_pages.THIRD_BOOK["name"]] + [b["title"] for b in book_pages.BOOKS]:
            self.assertIn(title, desc)
        for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            self.assertEqual(unescape(re.search(r'<meta ' + attr + r' content="([^"]+)">', page).group(1)), desc)
        self.assertEqual(schema(page)["description"], desc)
        self.assertIn('<h3><a href="/books/">Books by Nolan Kido</a></h3><p class="find-description">' + desc + '</p>', read("find/index.html"))

    def test_catalog_and_identity_graph_agree(self):
        page = read("books/index.html")
        expected = book_pages.THIRD_BOOK
        authored = json.loads(read("_source/person-schema.jsonld"))
        public = json.loads(read("assets/nolan-kido-identity.jsonld"))
        self.assertEqual(authored, public)
        self.assertEqual(schema(page)["mainEntity"]["itemListElement"][2]["item"], expected)
        self.assertNotIn("mentions", schema(page))
        self.assertEqual([n for n in public["@graph"] if n["@id"] == expected["@id"]], [expected])
        self.assertEqual(len([n for n in public["@graph"] if n["@type"] == "Book"]), len(book_pages.BOOKS))
        self.assertEqual(len(book_pages.BOOKS), 4)
        self.assertEqual(page.count('id="book-ai-works-human-decides"'), 1)
        self.assertIn(expected["description"], page)
        for field in ("isbn", "offers", "datePublished", "bookFormat", "aggregateRating", "sameAs"):
            self.assertNotIn(field, expected)

    def test_canonical_and_separate_essay(self):
        page = read("books/index.html")
        self.assertIn('href="/notes/keep-the-judgment/"', page)
        self.assertIn("The essay is not a book excerpt.", page)
        self.assertIn('<link rel="canonical" href="https://nolankido.com/notes/keep-the-judgment/">', read("notes/keep-the-judgment/index.html"))
        self.assertEqual(len(schema(page)["mainEntity"]["itemListElement"]), len(book_pages.BOOKS))
        rows = ET.fromstring(read("sitemap.xml"))
        urls = [(r.findtext("{*}loc"), r.findtext("{*}lastmod")) for r in rows]
        self.assertEqual([d for u,d in urls if u == book_pages.HUB_URL], [book_pages.UPDATED])
        self.assertEqual(len(urls), len(set(u for u,d in urls)))
        self.assertEqual([d for u,d in urls if u == "https://nolankido.com/books/ai-works-human-decides/"], [book_pages.BOOKS[2]["modified"]])

    def test_registry_rejects_unverified_third_work_claims(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = [book_pages.HUB_SOURCE, book_pages.HUB_OUTPUT,
                     Path("index.html"), Path("creative/index.html"),
                     Path("about/index.html"), Path("bio/index.html")]
            for book in book_pages.BOOKS:
                paths.extend([Path("_source/books") / (book["slug"] + ".html"),
                              Path("books") / book["slug"] / "index.html"])
            for path in paths:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / path, target)
            self.assertIsNotNone(book_pages.hub_record(root))
            original = read("books/index.html")
            changed = original.replace('"position": 3, "item": {"@type": "Book",', '"position": 3, "item": {"@type": "Book", "offers": {"price": "1.00"},', 1)
            self.assertNotEqual(changed, original)
            for path in (book_pages.HUB_SOURCE, book_pages.HUB_OUTPUT):
                (root / path).write_text(changed, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "third-title provenance"):
                book_pages.hub_record(root)

    def test_author_reported_icm_publication_notice_and_study_links(self):
        page = read("books/index.html")
        self.assertEqual(page, read("_source/books/index.html"))
        notices = re.findall(r'<p id="icm-book-publication">(.*?)</p>', page, re.S)
        self.assertEqual(len(notices), 1)
        notice = notices[0]
        for text in ("The Definitive Guide to ICM",
                     "Independent Chip Model: The Mathematics and Strategy of Tournament Poker",
                     "by Nolan Kido",
                     "proposed imprint Clear Ledger Publishing",
                     "final retailer title and imprint have not been independently checked",
                     "author update on November 27, 2026",
                     "Kindle edition had been published",
                     "exact Amazon product URL and ASIN are not yet established",
                     "not independently verified", "not verified excerpts"):
            self.assertIn(text, notice)
        routes = (("/poker/tournament-equity/", "toy-model"),
                  ("/poker/10bb/", "icm-title"))
        self.assertEqual(re.findall(r'href="([^"]+)"', notice),
                         [route + "#" + anchor for route, anchor in routes])
        for route, anchor in routes:
            with self.subTest(route=route):
                self.assertEqual(read(route.lstrip("/") + "index.html").count('id="' + anchor + '"'), 1)
        self.assertIn("The Definitive Guide to ICM", book_pages.HUB_DESCRIPTION)
        self.assertEqual(schema(page)["dateModified"], book_pages.UPDATED)
        self.assertEqual(book_pages.UPDATED, "2026-11-29")
        self.assertEqual(schema(page)["mainEntity"]["itemListElement"], book_pages.entity_list())
        self.assertEqual(len(book_pages.BOOKS), 4)

    def test_icm_publication_notice_is_reachable_from_related_poker_guides(self):
        route = "/books/#icm-book-publication"
        anchor = '<a href="' + route + '"><cite>The Definitive Guide to ICM</cite> publication notice</a>'
        for source, output in (
            ("_source/poker/tournament-equity.html", "poker/tournament-equity/index.html"),
            ("_source/poker/poker-books-and-courses.html", "poker/poker-books-and-courses/index.html"),
        ):
            with self.subTest(output=output):
                for path in (source, output):
                    document = read(path)
                    self.assertEqual(document.count('href="' + route + '"'), 1)
                    self.assertIn(anchor, document)
        self.assertEqual(read("books/index.html").count('id="icm-book-publication"'), 1)
        self.assertIn("not an independent review", read("poker/poker-books-and-courses/index.html"))
        self.assertIn("not an actual tournament hand or an ICM strategy recommendation",
                      read("poker/tournament-equity/index.html"))

    def test_icm_book_introductory_example_is_exact_and_bounded(self):
        from fractions import Fraction
        page = read("books/index.html")
        self.assertEqual(page, read("_source/books/index.html"))
        examples = re.findall(r'<p id="icm-book-study-example">(.*?)</p>', page, re.S)
        self.assertEqual(len(examples), 1)
        example = examples[0]
        for phrase in ("What is ICM in tournament poker?", "10,000 chips in total",
                       "prizes of $60 and $40", "Holding 6,000 chips",
                       "Holding 7,000 chips",
                       "0.60 × $60 + 0.40 × $40 = <strong>$52</strong>",
                       "0.70 × $60 + 0.30 × $40 = <strong>$54</strong>",
                       "adds $2 of modeled prize equity",
                       "linear in chip share", "does not establish a bubble risk premium",
                       "not a book excerpt, actual hand, or prediction"):
            self.assertIn(phrase, example)
        self.assertEqual(Fraction(6, 10)*60 + Fraction(4, 10)*40, 52)
        self.assertEqual(Fraction(7, 10)*60 + Fraction(3, 10)*40, 54)
        self.assertEqual(re.findall(r'href="([^"]+)"', example),
                         ["/poker/tournament-equity/#threshold"])
        self.assertEqual(read("poker/tournament-equity/index.html").count('id="threshold"'), 1)
        self.assertEqual(len(schema(page)["mainEntity"]["itemListElement"]), 4)

    def test_icm_catalog_section_is_a_native_find_destination(self):
        from search_sections import headings
        page = read("books/index.html")
        legacy = "icm-book-discovery"
        anchor = "book-definitive-guide-icm"
        label = "The Definitive Guide to ICM"
        self.assertEqual(page, read("_source/books/index.html"))
        self.assertEqual(page.count('id="' + anchor + '"'), 1)
        self.assertIn('aria-labelledby="' + anchor + '"', page)
        self.assertEqual(page.count('id="' + legacy + '"'), 1)
        self.assertLess(page.index('id="' + legacy + '"'), page.index('id="' + anchor + '"'))
        self.assertLess(page.index('id="' + anchor + '"'), page.index('id="icm-book-publication"'))
        self.assertLess(page.index('id="icm-book-publication"'), page.index('id="icm-book-study-example"'))
        actual = headings(page)
        self.assertEqual(actual.count([anchor, label]), 1)
        raw = re.search(r'<script type="application/json" id="find-section-data">(.*?)</script>',
                        read("find/index.html"), re.S)
        self.assertIsNotNone(raw)
        packed = json.loads(raw.group(1))
        rows = packed["pages"]["books"][""]
        decoded = [[rows[i], packed["labels"][rows[i+1]] if isinstance(rows[i+1], int)
                    else rows[i+1]] for i in range(0, len(rows), 2)]
        self.assertEqual(decoded, actual)
        self.assertEqual(decoded.count([anchor, label]), 1)

    def test_catalog_discovery_covers_both_subjects_without_duplicate_cards(self):
        import site_find
        entries = book_pages.find_entries(ROOT)
        catalogs = [entry for entry in entries if entry["path"] == "/books/"]
        self.assertEqual(len(catalogs), 1)
        record = catalogs[0]
        self.assertEqual(record["home"], "creative")
        self.assertEqual(record["interests"], ["creative", "technology", "poker"])
        self.assertEqual(record["kind"], "collection")
        self.assertIn("The Definitive Guide to ICM", record["description"])
        self.assertEqual(record["description"], book_pages.HUB_DESCRIPTION)
        page = read("books/index.html")
        self.assertEqual(schema(page)["description"], record["description"])
        rendered = site_find.render([record])
        card = re.search(r'<li class="find-item"[^>]*>.*?</li>', rendered, re.S)
        self.assertIsNotNone(card)
        finder = read("find/index.html")
        self.assertEqual(finder.count('href="/books/"'), 1)
        self.assertIn(card.group(0), finder)
        self.assertIn('data-interests="creative technology poker"', card.group(0))
        self.assertIn('Creative Work · Technology · Poker', card.group(0))
        self.assertIn('id="icm-book-discovery"', page)



if __name__ == "__main__":
    unittest.main()
