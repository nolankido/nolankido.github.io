"""Public biography sources support only claims they can actually establish."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
RESEARCH = 'https://doi.org/10.1111/j.1475-679X.2012.00447.x'
MIT = 'https://dspace.mit.edu/entities/publication/9e5c8e82-34b0-4931-a8cc-6ea0ae938829'


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding='utf-8')


class PublicBioFactGuideTests(unittest.TestCase):
    def test_public_bio_has_one_source_guide_and_native_navigation(self):
        html = read('bio/index.html')
        self.assertEqual(html.count('id="profile-fact-check"'), 1)
        self.assertEqual(html.count('id="profile-citation-guide"'), 1)
        self.assertIn('href="#profile-fact-check"', html)
        self.assertIn('aria-labelledby="profile-fact-check"', html)
        self.assertIn('rel="canonical" href="https://nolankido.com/bio/"', html)
        self.assertNotIn('noindex', html)

    def test_independent_and_first_person_sources_remain_separate(self):
        html = read('bio/index.html')
        for expected in (
            RESEARCH, MIT, 'Reining Petacchi', 'Joseph Weber',
            'https://devpost.com/software/rightsreceipt',
            'https://github.com/nolankido/rightsreceipt-hackathon',
            '/technology/rightsreceipt-ai-licensing/',
            '/about/accounting-research/', '/technology/ai-workflow-pilot/',
            'https://www.youtube.com/@NolanPoker', '/poker/nolan-kido/',
            '/about/#wine-games-and-life',
            'not a current university appointment',
            'not a hackathon award',
            'not independently measured efficiency',
            'not net profit',
            'not evidence of a wine certification',
            'AI assistance and source review',
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, html)
        self.assertNotIn('\u2014', read('_source/bio.html'))

    def test_existing_reusable_biographies_remain_exact(self):
        site = json.loads(read('_source/site.json'))
        html = read('bio/index.html')
        for size in ('short', 'long'):
            text = site['bio_' + size]
            self.assertIn(text, html)
            self.assertEqual(read(f'downloads/nolan-kido-{size}-bio.txt'), text + '\n')

    def test_author_profiles_link_to_reported_icm_publication_separately(self):
        route = '/books/#icm-book-publication'
        for path in ('_source/about.html', 'about/index.html',
                     '_source/bio.html', 'bio/index.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn('<cite>The Definitive Guide to ICM</cite> author-reported Kindle publication notice', html)
        catalog = read('books/index.html')
        self.assertEqual(catalog.count('id="icm-book-publication"'), 1)
        self.assertIn('exact Amazon product URL and ASIN are not yet established', catalog)
        self.assertIn('separate from those three book pages', read('bio/index.html'))

    def test_catalog_discovery_copy_matches_publication_scope(self):
        notice = '/books/#icm-book-publication'
        for path in ('_source/home.html', 'index.html',
                     '_source/creative/home.html', 'creative/index.html'):
            with self.subTest(path=path):
                document = read(path)
                self.assertEqual(document.count(f'href="{notice}"'), 1)
                self.assertEqual(document.count('href="/books/"'), 1)
                self.assertIn('<cite>The Definitive Guide to ICM</cite>', document)
        self.assertIn('author-reported Kindle publication notice', read('creative/index.html'))
        self.assertEqual(read('books/index.html').count('id="icm-book-publication"'), 1)
        pages = {item['path']: item for item in json.loads(read('_source/pages.json'))}
        desc = pages['/bio/']['description']
        self.assertIn('books and publication notes', desc)
        bio = read('bio/index.html')
        from html import unescape
        for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            match = re.search(r'<meta ' + attr + r' content="([^"]+)">', bio)
            self.assertIsNotNone(match)
            self.assertEqual(unescape(match.group(1)), desc)
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', bio, re.S).group(1))
        self.assertEqual(schema['description'], desc)
        finder = unescape(read('find/index.html'))
        self.assertIn('<h3><a href="/bio/">A brief introduction.</a></h3><p class="find-description">' + desc + '</p>', finder)

    def test_about_reaches_fact_guide_and_does_not_mutate_research_date(self):
        self.assertIn('href="/bio/#profile-fact-check"', read('about/index.html'))
        self.assertEqual(read('bio/index.html').count('href="/projects/"'), 1)
        self.assertIn('href="/projects/#projects-checks"', read('bio/index.html'))
        self.assertIn('href="/projects/#projects-apps"', read('bio/index.html'))
        pages = {item['path']: item for item in json.loads(read('_source/pages.json'))}
        self.assertEqual(pages['/about/accounting-research/']['date'], '2026-11-13')
        sitemap = ET.fromstring(read('sitemap.xml'))
        # The identity pages were substantively revised after November 13.
        for route, modified in (('/bio/', '2026-11-24'), ('/about/', '2026-11-24')):
            with self.subTest(route=route):
                self.assertEqual(pages[route]['updated'], modified)
                self.assertNotIn('date', pages[route])
                urls = [node for node in sitemap.findall('{*}url')
                        if node.findtext('{*}loc') == 'https://nolankido.com' + route]
                self.assertEqual(len(urls), 1)
                self.assertEqual(urls[0].findtext('{*}lastmod'), modified)
        research = [node for node in sitemap.findall('{*}url')
                    if node.findtext('{*}loc') == 'https://nolankido.com/about/accounting-research/']
        self.assertEqual(len(research), 1)
        self.assertEqual(research[0].findtext('{*}lastmod'), '2026-11-13')
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                      read('bio/index.html'), re.S).group(1))
        self.assertEqual(schema['dateModified'], '2026-11-24')
        self.assertNotIn('datePublished', schema)


if __name__ == '__main__':
    unittest.main()
