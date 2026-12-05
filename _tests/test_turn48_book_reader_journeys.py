"""Turn 48: reader-first, keyboard-friendly book paths and original practice.

Runs offline. Any future edition offer needs a separately verified listing;
the site-only exercises must never be represented as book excerpts.
"""
from __future__ import annotations

from fractions import Fraction
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "assets/book-reader-journey.css"
ICM_SLUG = "the-definitive-guide-to-icm"
ICM_TARGETS = ("icm-book-purpose", "icm-book-reader", "icm-book-example",
               "icm-book-study", "icm-book-edition-evidence")
# Work dates are independent of the catalog and AI collection revisions.
REVIEWED_WORK_DATES = {
    "one-workflow-at-a-time": "2026-11-22",
    "how-to-play-no-limit-texas-holdem": "2026-11-22",
    "ai-works-human-decides": "2026-11-24",
    ICM_SLUG: "2026-11-29",
}
CSS_URLS = {
    "one-workflow-at-a-time": "/assets/book-reader-journey.css?v=20261124-turn111",
    "how-to-play-no-limit-texas-holdem": "/assets/book-reader-journey.css?v=20261124-turn111",
    "ai-works-human-decides": "/assets/book-reader-journey.css?v=20261124-turn111",
}
PAGES = (
    {"slug": "one-workflow-at-a-time", "class": "page-book-one-workflow-at-a-time",
     "reader": "ai-book-reader", "example": "ai-book-first-exercise",
     "worksheet_section": "ai-book-free", "edition": "ai-book-listing",
     "answer": "ai-book-sample-answer",
     "worksheet": "/downloads/one-workflow-ai-pilot-worksheet.md",
     "math": ("10 × 12", "30 + (10 × 8)", "120 minutes", "110 minutes", "hypothetical 10-minute advantage")},
    {"slug": "how-to-play-no-limit-texas-holdem", "class": "page-book-how-to-play-no-limit-texas-holdem",
     "reader": "poker-book-reader", "example": "poker-book-first-exercise",
     "worksheet_section": "poker-book-free", "edition": "poker-book-listing",
     "answer": "poker-book-sample-answer",
     "worksheet": "/downloads/holdem-river-call-check-worksheet.md",
     "math": ("20%", "25%", "hypothetical", "not an observed range")},
    {"slug": "ai-works-human-decides", "class": "page-book-ai-works-human-decides",
     "reader": "human-decides-reader", "example": "human-decides-exercise",
     "worksheet_section": "human-decides-evidence", "edition": "human-decides-edition-evidence",
     "answer": "human-decides-exercise-answer",
     "worksheet": "/downloads/ai-human-decision-review-worksheet.md",
     "math": ("$480 + $36", "$516", "$16", "hold the order")},
)
sys.path.insert(0, str(ROOT / "_scripts"))
import book_pages


class Elements(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.anchors = []
        self.tags = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        self.tags.append((tag, attr))
        if attr.get("id"):
            self.ids.append(attr["id"])
        if tag == "a":
            self.anchors.append((attr.get("href"), "download" in attr))


def journey(document):
    matches = re.findall(
        r'<nav class="shell book-reader-jumps" aria-label="[^"]+">(.*?)</nav>',
        document, re.S)
    if len(matches) != 1:
        raise ValueError("Expected one named first-screen reader journey")
    return matches[0]


def practice(document, item):
    matches = re.findall(
        r'<details class="book-sample-answer" id="' + item["answer"] +
        r'">(.*?)</details>', document, re.S)
    if len(matches) != 1:
        raise ValueError("Expected one native answer-reveal control")
    return matches[0]


class BookReaderJourneyTests(unittest.TestCase):
    def test_source_and_published_book_pages_exactly_match(self):
        for item in PAGES:
            with self.subTest(slug=item["slug"]):
                source = (ROOT / "_source/books" / (item["slug"] + ".html")).read_text(encoding="utf-8")
                public = (ROOT / "books" / item["slug"] / "index.html").read_text(encoding="utf-8")
                self.assertEqual(source, public)
                self.assertEqual(source.count('href="' + CSS_URLS[item["slug"]] + '"'), 1)
                self.assertNotIn(chr(0x2014), public)
        self.assertEqual({p["slug"] for p in book_pages.published(ROOT)},
                         {p["slug"] for p in PAGES} | {ICM_SLUG})

    def test_reader_navigation_links_to_four_true_destinations(self):
        for item in PAGES:
            with self.subTest(slug=item["slug"]):
                html = (ROOT / "books" / item["slug"] / "index.html").read_text(encoding="utf-8")
                nav = journey(html)
                parser = Elements(html)
                expected = [item["reader"], item["example"], item["worksheet_section"], item["edition"]]
                self.assertEqual([ref for ref, _ in Elements(nav).anchors],
                                 ["#" + x for x in expected])
                self.assertTrue(all(parser.ids.count(x) == 1 for x in expected))
                self.assertLess(html.index('class="page-hero shell'),
                                html.index('class="shell book-reader-jumps"'))
                self.assertLess(html.index('class="shell book-reader-jumps"'),
                                html.index('id="' + item["reader"] + '"'))
                self.assertEqual(len(re.findall(r'<h1\b', html)), 1)
                self.assertIn('aria-label="Explore ', html)

    def test_practice_uses_native_details_with_no_scripts_or_excerpt_claims(self):
        for item in PAGES:
            with self.subTest(slug=item["slug"]):
                html = (ROOT / "books" / item["slug"] / "index.html").read_text(encoding="utf-8")
                answer = practice(html, item)
                self.assertEqual(answer.count("<summary>"), 1)
                self.assertEqual(answer.count("</summary>"), 1)
                self.assertLess(html.index('id="' + item["example"] + '"'),
                                html.index('id="' + item["answer"] + '"'))
                self.assertIn("original site-only", html)
                self.assertIn("not a verified chapter excerpt", answer.lower())
                self.assertNotIn("onclick=", answer)
                self.assertNotIn("<script", answer)
                for expected in item["math"]:
                    self.assertIn(expected, answer)
                self.assertIn('href="' + item["worksheet"] + '" download', html)
                self.assertTrue((ROOT / item["worksheet"].lstrip("/")).is_file())

    def test_author_supplied_kindle_link_does_not_imply_verified_print_or_offer(self):
        for item in PAGES:
            page = (ROOT / "books" / item["slug"] / "index.html").read_text(encoding="utf-8")
            record = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
            self.assertIsNotNone(record)
            schema = json.loads(record.group(1))
            self.assertEqual(schema["mainEntity"]["author"]["@id"],
                             "https://nolankido.com/about/#nolan-kido")
            self.assertIn("not independently verified", page)
            for bad in ("isbn", "offers", "datePublished", "bookFormat", "aggregateRating"):
                self.assertNotIn(bad, schema["mainEntity"])
            self.assertNotIn('href="https://www.amazon.com/dp/', page)
            if item["slug"] == "how-to-play-no-limit-texas-holdem":
                self.assertIn("https://www.amazon.com/Play-Limit-Texas-Holdem-Poker-ebook/dp/B0HSB98324", page)
                self.assertIn('data-umami-event="poker-book-kindle-amazon-click"', page)
            elif item["slug"] == "ai-works-human-decides":
                self.assertIn("https://www.amazon.com/Works-Human-Decides-Nolan-Kido-ebook/dp/B0HSF8K76R", page)
                self.assertNotIn("B0HSB98324", page)
                self.assertNotIn("B0HRQNCP7Y", page)
            else:
                self.assertNotIn("B0HSB98324", page)
                self.assertIn("https://www.amazon.com/One-Workflow-Time-Nolan-Kido-ebook/dp/B0HRQNCP7Y", page)
                self.assertIn('data-umami-event="one-workflow-kindle-amazon-click"', page)
            self.assertIn("not an official cover of this book", page)

    def test_fourth_book_has_its_own_reader_journey_and_publication_boundary(self):
        source = ROOT / "_source/books" / (ICM_SLUG + ".html")
        public = ROOT / "books" / ICM_SLUG / "index.html"
        self.assertEqual(source.read_bytes(), public.read_bytes())
        html = public.read_text(encoding="utf-8")
        self.assertNotIn(chr(0x2014), html)
        self.assertEqual(html.count('href="' + CSS_URLS["ai-works-human-decides"] + '"'), 1)
        parser = Elements(html)
        self.assertEqual([ref for ref, _ in Elements(journey(html)).anchors],
                         ["#" + target for target in ICM_TARGETS])
        self.assertTrue(all(parser.ids.count(target) == 1 for target in ICM_TARGETS))
        self.assertLess(html.index('class="page-hero shell'),
                        html.index('class="shell book-reader-jumps"'))
        self.assertLess(html.index('class="shell book-reader-jumps"'),
                        html.index('id="' + ICM_TARGETS[0] + '"'))
        self.assertEqual(len(re.findall(r'<h1\b', html)), 1)

        answers = re.findall(r'<details class="book-sample-answer">(.*?)</details>',
                             html, re.S)
        self.assertEqual(len(answers), 1)
        answer = answers[0]
        self.assertEqual(answer.count("<summary>"), 1)
        self.assertEqual(answer.count("</summary>"), 1)
        self.assertLess(html.index('id="icm-book-example"'),
                        html.index('<details class="book-sample-answer">'))
        self.assertNotRegex(answer.lower(), r'<script|\bon\w+\s*=')
        for expected in ("19/56", "305/7", "$43.57", "not a call-or-fold answer",
                         "not a verified excerpt from the book"):
            self.assertIn(expected, answer)
        second = Fraction(30, 100) * Fraction(50, 70) + Fraction(20, 100) * Fraction(50, 80)
        self.assertEqual(second, Fraction(19, 56))
        self.assertEqual(60 * Fraction(1, 2) + 40 * second, Fraction(305, 7))

        links = [ref for ref, _ in parser.anchors]
        for route in ("/poker/tournament-equity/", "/poker/short-stack-decisions/", "/poker/10bb/"):
            self.assertIn(route, links)
            self.assertTrue((ROOT / route.lstrip("/") / "index.html").is_file())
        evidence = "/downloads/nolan-kido-book-edition-verification.md"
        self.assertIn((evidence, True), parser.anchors)
        self.assertTrue((ROOT / evidence.lstrip("/")).is_file())
        self.assertIn("Author-confirmed Kindle eBook publication", html)
        self.assertIn("No purchase link is inferred.", html)
        self.assertIn("Paperback and hardcover listing status remains unconfirmed.", html)
        self.assertIn("not an official cover of this book", html)
        self.assertNotIn('href="https://www.amazon.com/', html)
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                      html, re.S).group(1))
        entity = schema["mainEntity"]
        self.assertEqual(entity["author"]["@id"], book_pages.PERSON)
        for field in ("isbn", "offers", "datePublished", "bookFormat", "aggregateRating", "sameAs"):
            self.assertNotIn(field, entity)
        catalog = (ROOT / "books/index.html").read_text(encoding="utf-8")
        self.assertEqual(catalog.count('href="/books/' + ICM_SLUG + '/"'), 1)
        self.assertEqual(links.count("/books/"), 1)

    def test_ai_collection_is_a_collection_of_two_reviewed_works_not_a_fifth_book(self):
        source, public = ROOT / book_pages.AI_HUB_SOURCE, ROOT / book_pages.AI_HUB_OUTPUT
        self.assertEqual(source.read_bytes(), public.read_bytes())
        html = public.read_text(encoding="utf-8")
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                      html, re.S).group(1))
        self.assertEqual(schema["@type"], "CollectionPage")
        self.assertEqual(schema["@id"], book_pages.AI_HUB_URL + "#webpage")
        expected_slugs = ("ai-works-human-decides", "one-workflow-at-a-time")
        by_slug = {book["slug"]: book for book in book_pages.BOOKS}
        expected = [book_pages.book_entity(by_slug[slug]) for slug in expected_slugs]
        self.assertEqual([row["item"] for row in schema["mainEntity"]["itemListElement"]], expected)
        self.assertEqual(book_pages.ai_hub_record(ROOT)["url"], book_pages.AI_HUB_URL)
        self.assertNotIn(book_pages.AI_HUB_ROUTE,
                         {book_pages.route(book) for book in book_pages.published(ROOT)})

    def test_css_has_responsive_320px_routes_and_keyboard_focus(self):
        css = CSS.read_text(encoding="utf-8")
        for token in ("book-reader-jumps", "book-sample-answer", "flex-wrap: wrap",
                      "@media (max-width: 480px)", "flex: 1 1 100%",
                      "min-height: 44px", "overflow-wrap: anywhere",
                      ":focus-visible", "outline: 3px",
                      "@media (forced-colors: active)", "@media print"):
            with self.subTest(token=token):
                self.assertIn(token, css)
        self.assertIn(".book-sample-answer:not([open]) > :not(summary)", css)
        self.assertNotIn(chr(0x2014), css)

    def test_catalog_paths_and_existing_companions_stay_distinct(self):
        html = (ROOT / "books/index.html").read_text(encoding="utf-8")
        self.assertEqual(html, (ROOT / "_source/books/index.html").read_text(encoding="utf-8"))
        for item in PAGES:
            with self.subTest(slug=item["slug"]):
                book = "/books/" + item["slug"] + "/"
                book_page = (ROOT / book.lstrip("/") / "index.html").read_text(encoding="utf-8")
                self.assertEqual(html.count('href="' + book + '"'), 1)
                self.assertEqual(book_page.count('href="/books/"'), 1)
                self.assertIn("not independently verified", book_page)
        self.assertIsNotNone(book_pages.hub_record(ROOT))

    def test_existing_book_dates_and_sitemap_have_no_fake_retail_release(self):
        root = ElementTree.parse(ROOT / "sitemap.xml").getroot()
        records = [(node.findtext("{*}loc"), node.findtext("{*}lastmod")) for node in root]
        self.assertEqual({book["slug"]: book["modified"] for book in book_pages.BOOKS},
                         REVIEWED_WORK_DATES)
        expected_dates = {"/books/": book_pages.UPDATED,
                          book_pages.AI_HUB_ROUTE: book_pages.AI_HUB_UPDATED,
                          **{"/books/" + slug + "/": modified
                             for slug, modified in REVIEWED_WORK_DATES.items()}}
        for route, expected in expected_dates.items():
            with self.subTest(route=route):
                url = book_pages.ORIGIN + route
                self.assertEqual([modified for loc, modified in records if loc == url], [expected])
                html = (ROOT / route.lstrip("/") / "index.html").read_text(encoding="utf-8")
                schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                              html, re.S).group(1))
                self.assertEqual(schema["dateModified"], expected)

    def test_public_css_and_two_worksheets_in_live_inventory(self):
        import check_live
        targets = check_live.targets(ROOT)
        css_route = "/assets/book-reader-journey.css"
        self.assertEqual(targets[css_route], (200, CSS.read_bytes()))
        for item in PAGES:
            self.assertIn(item["worksheet"], targets)
        for route in ("/books/" + ICM_SLUG + "/", book_pages.AI_HUB_ROUTE,
                      "/downloads/nolan-kido-book-edition-verification.md"):
            path = ROOT / route.lstrip("/")
            if route.endswith("/"):
                path = path / "index.html"
            self.assertEqual(targets[route], (200, path.read_bytes()))

    def test_release_checklist_includes_reader_regression_and_books_build(self):
        file = (ROOT / "_scripts/local_release_checks.py").read_text(encoding="utf-8")
        self.assertIn("test_turn48_book_reader_journeys.py", file)
        self.assertIn("['_scripts/build_books.py', '--check']", file)
        workflows = ROOT / ".github/workflows"
        self.assertFalse(workflows.exists() and any(
            x.is_file() and x.suffix.lower() in (".yaml", ".yml") for x in workflows.iterdir()))


    def test_each_book_has_a_linked_first_screen_author(self):
        for item in PAGES:
            with self.subTest(slug=item["slug"]):
                document = (ROOT / "books" / item["slug"] / "index.html").read_text(encoding="utf-8")
                hero = re.search(r'<section class="page-hero shell[^"]*"[^>]*>(.*?)</section>', document, re.S)
                self.assertIsNotNone(hero)
                self.assertIn('By <a href="/about/">Nolan Kido</a>.', hero.group(1))
                self.assertTrue((ROOT / "about/index.html").is_file())

    def test_related_ai_books_link_to_the_actual_free_method_and_exercise(self):
        workflow = (ROOT / "books/one-workflow-at-a-time/index.html").read_text(encoding="utf-8")
        judgment = (ROOT / "books/ai-works-human-decides/index.html").read_text(encoding="utf-8")
        self.assertIn('href="/books/ai-works-human-decides/#human-decides-method"', workflow)
        self.assertIn('href="/books/one-workflow-at-a-time/#ai-book-first-exercise"', judgment)
        self.assertIn('href="#human-decides-method"', judgment)
        self.assertEqual(Elements(workflow).ids.count("ai-book-first-exercise"), 1)
        self.assertEqual(Elements(judgment).ids.count("human-decides-method"), 1)



if __name__ == "__main__":
    unittest.main()
