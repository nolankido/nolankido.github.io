"""Focused tests for the expanded curriculum contract, independent of whole-site build."""
from copy import deepcopy
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_v2 as pf


class Markup(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.headings = [], [], []
        self.scripts, self.forms, self.open_details = 0, 0, 0
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs['href'])
        if tag in {'h2', 'h3', 'h4'}:
            self.headings.append(tag)
        if tag == 'script':
            self.scripts += 1
        if tag in {'form', 'input'}:
            self.forms += 1
        if tag == 'details' and 'open' in attrs:
            self.open_details += 1


def cards(values):
    ranks = dict(zip('23456789TJQKA', 'Two Three Four Five Six Seven Eight Nine Ten Jack Queen King Ace'.split()))
    suits = {'s': ('spades', '♠'), 'h': ('hearts', '♥'), 'd': ('diamonds', '♦'), 'c': ('clubs', '♣')}
    return '<span class="viewer-cards">' + ''.join(f'<span role="img" aria-label="{ranks[c[0]]} of {suits[c[1]][0]}">{c[0]}{suits[c[1]][1]}</span>' for c in values) + '</span>'


class FoundationsV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog, cls.bank = pf.load(ROOT)
        cls.public = pf.routes(ROOT)

    def test_exact_roster_and_allocations(self):
        self.assertEqual([l['id'] for l in self.catalog['lessons']], [f'L{i:02}' for i in range(1, 31)])
        self.assertEqual(sum(l['estimatedMinutes'] for l in self.catalog['lessons']), 225)
        self.assertEqual(sum(l['questionQuota'] for l in self.catalog['lessons']), 300)
        self.assertEqual([l['id'] for l in self.catalog['lessons'] if l['status'] == 'pilot'], ['L01'])
        self.assertEqual(len(self.bank['lessons'][0]['questions']), 2)

    def test_native_render_and_exact_legacy_retention(self):
        before = '<section class="course-first-pass" aria-labelledby="course-first-pass-title"><h2 id="course-first-pass-title">Original first pass</h2><p>Original answer.</p></section><h2 id="lesson-reference">Full reference</h2>'
        after = pf.decorate({'path': '/poker/first-decisions/'}, before, ROOT, cards)
        self.assertTrue(after.endswith(before))
        self.assertEqual(after.count('class="course-first-pass"'), 1)
        self.assertEqual(after.count('class="course-lesson-next"'), 0)
        self.assertIn('data-lesson-id="L01"', after)
        self.assertIn('About 4 min', after)
        self.assertIn('Ace of spades', after)
        self.assertIn('Seven of hearts', after)
        self.assertEqual(after.count('planned, not available'), 4)
        self.assertIn('Expanded-lesson completion is not saved yet.', after)
        parsed = Markup(after)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        self.assertEqual((parsed.scripts, parsed.forms, parsed.open_details), (0, 0, 0))
        self.assertIn('#course-first-pass-title', parsed.links)
        self.assertIn(pf.HOME + '#beginner-practice', parsed.links)
        self.assertIn(pf.DESK, parsed.links)
        for link in parsed.links:
            if link.startswith('#'):
                self.assertIn(link[1:], parsed.ids)
            else:
                self.assertIn(link.split('#')[0], self.public)
        for path in pf.LEGACY - {'/poker/first-decisions/'}:
            self.assertEqual(pf.decorate({'path': path}, before, ROOT, cards), before)
        with self.assertRaises(ValueError):
            pf.decorate({'path': '/poker/first-decisions/'}, after, ROOT, cards)
        with self.assertRaises(ValueError):
            pf.decorate({'path': '/poker/first-decisions/'}, '<p>Missing marker</p>', ROOT, cards)

    def test_reject_corrupt_records(self):
        mutations = [
            ('duplicate lesson ID', lambda c, b, p: c['lessons'][1].update(id='L01')),
            ('missing prerequisite', lambda c, b, p: c['lessons'][1].update(prerequisiteIds=['L99'])),
            ('forward prerequisite', lambda c, b, p: c['lessons'][0].update(prerequisiteIds=['L02'])),
            ('duplicate skill', lambda c, b, p: c['lessons'][1].update(skillIds=['rules.objective'])),
            ('missing reference', lambda c, b, p: c['lessons'][1].update(referencePaths=['/poker/no-such-page/'])),
            ('planned route', lambda c, b, p: c['lessons'][1].update(canonicalPath='/poker/first-decisions/')),
            ('invalid pilot anchor', lambda c, b, p: c['lessons'][0].update(anchor='course-first-pass-title')),
            ('quota drift', lambda c, b, p: c['lessons'][0].update(questionQuota=9)),
            ('duration drift', lambda c, b, p: c['lessons'][0].update(estimatedMinutes=5)),
            ('duplicate question ID', lambda c, b, p: c['lessons'][0].update(practiceIds=['q.l01.001']*2)),
            ('wrong fold winner', lambda c, b, p: b['lessons'][0]['questions'][0].update(expected='b')),
            ('wrong shared cards', lambda c, b, p: b['lessons'][0]['questions'][1].update(expected='hero')),
            ('duplicate physical card', lambda c, b, p: b['lessons'][0]['questions'][1]['scenario'].update(board=['As','7h','Js'])),
            ('bad card', lambda c, b, p: b['lessons'][0]['questions'][1]['scenario'].update(board=['Xs','7h','Js'])),
            ('missing feedback', lambda c, b, p: b['lessons'][0]['questions'][0]['options'][0].update(feedback='')),
            ('missing pilot content', lambda c, b, p: b.update(lessons=[])),
            ('fake video link', lambda c, b, p: b['lessons'][0].update(video={'companionPath':'/poker/absent/','transcriptPath':'/poker/holdem-basics/'})),
            ('missing resume route', lambda c, b, p: p.pop('/poker/study/')),
        ]
        for label, mutate in mutations:
            with self.subTest(label=label):
                c, b, p = deepcopy(self.catalog), deepcopy(self.bank), deepcopy(self.public)
                mutate(c, b, p)
                with self.assertRaises((ValueError, TypeError)):
                    pf.validate(c, b, p)

    def test_user_text_is_escaped(self):
        c, b = deepcopy(self.catalog), deepcopy(self.bank)
        b['lessons'][0]['teach'][0] = '<script>alert(1)</script>'
        pf.validate(c, b, self.public)
        html = pf.render(c, b['lessons'][0], cards)
        self.assertIn(escape('<script>alert(1)</script>'), html)
        self.assertNotIn('<script>', html)

    def test_optional_reference_video_contract(self):
        c, b = deepcopy(self.catalog), deepcopy(self.bank)
        b['lessons'][0]['video'] = {'companionPath':'/poker/holdem-basics/','transcriptPath':'/poker/first-decisions/'}
        pf.validate(c, b, self.public)
        html = pf.render(c, b['lessons'][0], cards)
        self.assertIn('Video companion', html)
        self.assertIn('Transcript', html)
        self.assertNotIn('<iframe', html)


if __name__ == '__main__':
    unittest.main()
