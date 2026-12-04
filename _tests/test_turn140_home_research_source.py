"""The homepage identifies published research without borrowing its authority for AI."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PUBLISHER = "https://onlinelibrary.wiley.com/doi/10.1111/j.1475-679X.2012.00447.x"
MANUSCRIPT = "https://dspace.mit.edu/entities/publication/9e5c8e82-34b0-4931-a8cc-6ea0ae938829"
TITLE = "The Influence of Elections on the Accounting Choices of Governmental Entities."


class HomepageResearchSourceTests(unittest.TestCase):
    def test_homepage_research_card_has_identifiable_public_sources(self):
        for path in ["_source/home.html", "index.html"]:
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index('Research / Publisher record')
                end = html.index('Practical AI / Reproducible audit', start)
                card = html[start:end]
                self.assertIn(f'<a href="{PUBLISHER}">{TITLE}</a>', card)
                self.assertIn("Reining Petacchi and Joseph Weber", card)
                self.assertIn("<em>Journal of Accounting Research</em> in 2012", card)
                self.assertIn(f'<a href="{MANUSCRIPT}">Read the author\'s manuscript at MIT</a>', card)
                self.assertIn("state-government accounting around gubernatorial elections", card)
                self.assertIn("not evidence that my AI projects work", card)
                self.assertNotIn("\u2014", card)

    def test_research_and_project_evidence_stay_distinct(self):
        html = (ROOT / "_source/home.html").read_text(encoding="utf-8")
        section = html.split('id="home-proof-title"', 1)[1].split('id="selected-reading-title"', 1)[0]
        self.assertEqual(section.count('class="identity-reading"'), 3)
        self.assertIn('href="/technology/review-reply-evidence-audit/"', section)
        self.assertIn('href="/poker/nolan-kido/"', section)
        self.assertEqual(section.count(PUBLISHER), 1)
        self.assertEqual(section.count(MANUSCRIPT), 1)


    def test_homepage_ai_research_intro_is_early_bounded_and_source_linked(self):
        import re
        from html.parser import HTMLParser

        class Links(HTMLParser):
            def __init__(self, html):
                super().__init__(convert_charrefs=True)
                self.hrefs = []
                self.ids = []
                self.feed(html)

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == 'a' and values.get('href'):
                    self.hrefs.append(values['href'])
                if values.get('id'):
                    self.ids.append(values['id'])

        routes = [
            '/technology/ai-research/',
            '/technology/ai-research/#ai-research-evidence-matrix',
            '/technology/ai-research/afri/',
            '/technology/ai-research/afri-001-costco/',
            '/books/ai/#ai-books-choose',
        ]
        blocks = []
        for path in ('_source/home.html', 'index.html'):
            html = (ROOT / path).read_text(encoding='utf-8')
            matches = re.findall(r'<div class="home-ai-research-intro">.*?</div>', html, re.S)
            self.assertEqual(len(matches), 1, path)
            block = matches[0]
            blocks.append(block)
            self.assertLess(html.index('id="ai-in-real-life-title"'), html.index(block))
            self.assertLess(html.index(block), html.index('<div class="identity-readings">'))
            self.assertEqual(Links(block).hrefs, routes)
            self.assertEqual(block.count('<p>'), 3)
            for phrase in ('recorded model tests', 'proposed studies',
                           'provisional Costco FY2026 working report',
                           'reproducible financial reference calculations',
                           'not independently rescored or peer reviewed',
                           'AI Works, Human Decides', 'One Workflow at a Time',
                           'not independent book reviews'):
                self.assertIn(phrase, block, path)
        self.assertEqual(blocks[0], blocks[1])
        for href in routes:
            route, _, fragment = href.partition('#')
            path = ROOT / route.lstrip('/') / 'index.html'
            html = path.read_text(encoding='utf-8')
            self.assertEqual(html.count(
                'rel="canonical" href="https://nolankido.com' + route + '"'), 1)
            if fragment:
                self.assertEqual(Links(html).ids.count(fragment), 1)


if __name__ == "__main__":
    unittest.main()
