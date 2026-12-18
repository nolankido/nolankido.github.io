"""The personal About page earns trust with source-linked, bounded claims."""
from datetime import date
import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from test_site import Page, build


class AboutEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = next(page for page in build.public_pages() if page['id'] == 'about')
        outputs = build.build_outputs()
        cls.html = outputs[Path('about/index.html')]
        cls.sitemap = ET.fromstring(outputs[Path('sitemap.xml')])

    def test_name_and_evidence_are_immediately_discoverable(self):
        self.assertIn('<h1 class="page-title">About Nolan Kido</h1>', self.html)
        self.assertIn("I'm <strong>Nolan Kido</strong>", self.html)
        self.assertLess(self.html.index('id="about-evidence-title"'), self.html.index('id="what-matters-in-the-work"'))
        self.assertEqual(self.html.count('class="identity-reading"'), 3)
        self.assertIn('AI Works, Human Decides', self.html)

    def test_evidence_links_to_existing_work_and_primary_publication(self):
        for link in (
            'https://onlinelibrary.wiley.com/doi/10.1111/j.1475-679X.2012.00447.x',
            'https://dspace.mit.edu/entities/publication/9e5c8e82-34b0-4931-a8cc-6ea0ae938829',
            '/technology/local-ai-review-replies/',
            '/technology/review-reply-evidence-audit/#reply-audit-controls',
            '/poker/nolan-kido/#player-record-title',
            'https://www.youtube.com/@NolanPoker',
        ):
            self.assertIn('href="' + link + '"', self.html)
        self.assertIn('The research concerns governmental accounting, not AI performance.', self.html)
        self.assertIn('Tournament cashes are gross results, not profit.', self.html)

    def test_metadata_and_structured_profile_stay_consistent(self):
        self.assertIn('<title>About Nolan Kido: Practical AI | AI Works, Human Decides</title>', self.html)
        canonical = 'https://nolankido.com/about/'
        tags = Page(self.html)
        self.assertEqual([link['href'] for link in tags.tags('link') if link.get('rel') == 'canonical'], [canonical])
        description = self.page['description']
        for phrase in ('practical AI', 'accounting research', 'poker'):
            self.assertIn(phrase, description)
        for attribute, name in (('name', 'description'), ('property', 'og:description'), ('name', 'twitter:description')):
            self.assertEqual([tag['content'] for tag in tags.tags('meta') if tag.get(attribute) == name], [description])
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html).group(1))
        self.assertEqual(schema['@type'], 'ProfilePage')
        self.assertEqual(schema['url'], canonical)
        self.assertEqual(schema['description'], description)
        self.assertEqual(schema['mainEntity']['@id'], canonical + '#nolan-kido')
        self.assertNotIn('jobTitle', schema['mainEntity'])
        self.assertNotIn('hasCredential', schema['mainEntity'])
        self.assertNotIn('Hawaii Dental Clinic and Affiliates', self.html)
        sitemap_dates = [entry.findtext('{*}lastmod') for entry in self.sitemap
                         if entry.findtext('{*}loc') == canonical]
        self.assertGreaterEqual(date.fromisoformat(self.page['updated']), date(2026, 11, 13))
        self.assertEqual(sitemap_dates, [self.page['updated']])


if __name__ == '__main__':
    unittest.main()
