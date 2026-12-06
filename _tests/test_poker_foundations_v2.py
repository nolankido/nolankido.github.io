"""Focused tests for the expanded curriculum contract, independent of whole-site build."""
from copy import deepcopy
from html import escape
from html.parser import HTMLParser
import json
import re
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
        self.assertEqual([l['id'] for l in self.catalog['lessons'] if l['status'] == 'pilot'], [f'L{i:02}' for i in range(1,31)])
        self.assertEqual([len(l['questions']) for l in self.bank['lessons']], [8,8,24,22,8,10,12,12,13,13,10,8,9,8,10,9,12,8,8,8,12,10,12,9,7,5,5,5,7,8])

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
        self.assertEqual(after.count('planned, not available'), 0)
        self.assertIn('data-lesson-id="L02"', after)
        self.assertIn('Optional extra practice (6 questions)', after)
        self.assertIn('Expanded-lesson completion is not saved yet.', after)
        parsed = Markup(after)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        self.assertEqual((parsed.scripts, parsed.forms, parsed.open_details), (0, 0, 0))
        self.assertIn('#course-first-pass-title', parsed.links)
        self.assertIn(pf.HOME + '#pf-dashboard', parsed.links)
        self.assertIn(pf.DESK, parsed.links)
        for link in parsed.links:
            if link.startswith('#'):
                self.assertIn(link[1:], parsed.ids)
            elif link.startswith('https://'):
                self.assertEqual(link,'https://www.pokertda.com/view-poker-tda-rules/')
            else:
                self.assertIn(link.split('#')[0], self.public)
        for path in pf.LEGACY - {l['canonicalPath'] for l in self.catalog['lessons'] if l['status'] == 'pilot'}:
            self.assertEqual(pf.decorate({'path': path}, before, ROOT, cards), before)
        with self.assertRaises(ValueError):
            pf.decorate({'path': '/poker/first-decisions/'}, after, ROOT, cards)
        with self.assertRaises(ValueError):
            pf.decorate({'path': '/poker/first-decisions/'}, '<p>Missing marker</p>', ROOT, cards)

    def test_bidirectional_expanded_sequence_and_explicit_original_handoff(self):
        lessons = self.catalog['lessons']
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in lessons]
        dashboard = pf.HOME + '#pf-dashboard'
        for i, (lesson, content) in enumerate(zip(lessons, self.bank['lessons'])):
            with self.subTest(lesson=lesson['id']):
                html = pf.render(self.catalog, content, cards)
                nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>', html).group()
                next_href = locations[i+1] if i+1 < len(lessons) else dashboard
                prev_href = locations[i-1] if i else dashboard
                self.assertEqual(Markup(nav).links, [next_href, prev_href, pf.DESK])
                previous_label = ('Previous: '+lessons[i-1]['id']+' '+lessons[i-1]['title']
                                  if i else 'Return to expanded learning dashboard')
                self.assertIn(escape(previous_label), nav)
                self.assertIn('Open original six-stage Study Desk', nav)
                self.assertNotIn('Previous lesson or course map', nav)
                self.assertIn('#course-first-pass-title', Markup(html).links)

    def test_module1_sequence_and_checkpoint_links(self):
        pilots = self.catalog['lessons'][:5]
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in pilots]
        self.assertEqual(locations, ['/poker/first-decisions/#pf-l01',
                                     '/poker/first-decisions/#pf-l02',
                                     '/poker/first-flop-decisions/#pf-l03',
                                     '/poker/first-flop-decisions/#pf-l04',
                                     '/poker/turn-and-river-decisions/#pf-l05'])
        total_core, total_extra = 0, 0
        for i,l in enumerate(pilots):
            html = pf.render(self.catalog, self.bank['lessons'][i], cards)
            parsed = Markup(html)
            self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
            nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>',html).group()
            primary = re.search(r'<a class="button" href="([^"]+)"',nav).group(1)
            self.assertEqual(primary,locations[i+1] if i<4 else '/poker/starting-hand-decisions/#pf-l06')
            self.assertIn('#course-first-pass-title',parsed.links)
            self.assertNotIn('pf-l11',html)
            self.assertEqual(html.count('Check your explanation'),len(l['practiceIds']))
            core = pf.CORE_QUESTIONS[l['id']]
            total_core += core
            total_extra += len(l['practiceIds'])-core
            self.assertIn(f'Optional extra practice ({len(l["practiceIds"])-core} questions)',html)
            self.assertEqual(parsed.open_details,0)
            self.assertEqual((parsed.scripts,parsed.forms),(0,0))
        self.assertEqual((total_core,total_extra),(14,56))
        last = pf.render(self.catalog,self.bank['lessons'][4],cards)
        self.assertIn('Next module:',last)
        self.assertIn('Understanding the Poker Table',last)
        self.assertIn(pf.HOME+'#first-hand-practice',last)

    def test_module2_sequence_reference_and_checkpoint(self):
        pilots = self.catalog['lessons'][5:10]
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in pilots]
        self.assertEqual(locations, ['/poker/starting-hand-decisions/#pf-l06',
                                     '/poker/starting-hand-decisions/#pf-l07',
                                     '/poker/first-decisions/#pf-l08',
                                     '/poker/starting-hand-decisions/#pf-l09',
                                     '/poker/turn-and-river-decisions/#pf-l10'])
        core_count = 0
        for i,l in enumerate(pilots):
            html = pf.render(self.catalog, self.bank['lessons'][i+5], cards)
            parsed = Markup(html)
            self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
            nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>',html).group()
            primary = re.search(r'<a class="button" href="([^"]+)"',nav).group(1)
            self.assertEqual(primary, locations[i+1] if i<4 else '/poker/starting-hand-decisions/#pf-l11')
            self.assertIn('https://www.pokertda.com/view-poker-tda-rules/',parsed.links)
            self.assertNotIn('#pf-l16',html)
            self.assertEqual(html.count('Check your explanation'),len(l['practiceIds']))
            core_count += pf.CORE_QUESTIONS[l['id']]
            self.assertEqual(parsed.open_details,0)
            self.assertEqual((parsed.scripts,parsed.forms),(0,0))
        self.assertEqual(core_count,15)
        last = pf.render(self.catalog,self.bank['lessons'][9],cards)
        self.assertIn('Your First Strategic Decisions',last)
        self.assertIn('/poker/side-pot-lab/',last)

    def test_module3_sequence_and_reasoning_boundary(self):
        pilots = self.catalog['lessons'][10:15]
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in pilots]
        self.assertEqual(locations, ['/poker/starting-hand-decisions/#pf-l11',
                                     '/poker/starting-hand-decisions/#pf-l12',
                                     '/poker/ranges-for-beginners/#pf-l13',
                                     '/poker/starting-hand-decisions/#pf-l14',
                                     '/poker/betting-with-a-purpose/#pf-l15'])
        for i,l in enumerate(pilots):
            html = pf.render(self.catalog,self.bank['lessons'][i+10],cards)
            parsed = Markup(html)
            self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
            nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>',html).group()
            primary = re.search(r'<a class="button" href="([^"]+)"',nav).group(1)
            self.assertEqual(primary, locations[i+1] if i<4 else '/poker/first-flop-decisions/#pf-l16')
            self.assertNotIn('#pf-l21',html)
            self.assertIn('do not determine a universally correct fold, call or raise',html)
            self.assertEqual(html.count('Check your explanation'),len(l['practiceIds']))
            self.assertEqual(parsed.open_details,0)
            self.assertEqual((parsed.scripts,parsed.forms),(0,0))
        self.assertEqual(sum(pf.CORE_QUESTIONS[l['id']] for l in pilots),15)

    def test_module4_sequence_and_postflop_boundary(self):
        pilots = self.catalog['lessons'][15:20]
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in pilots]
        self.assertEqual(locations, ['/poker/first-flop-decisions/#pf-l16',
                                     '/poker/first-flop-decisions/#pf-l17',
                                     '/poker/first-flop-decisions/#pf-l18',
                                     '/poker/turn-and-river-decisions/#pf-l19',
                                     '/poker/betting-with-a-purpose/#pf-l20'])
        for i,l in enumerate(pilots):
            html = pf.render(self.catalog,self.bank['lessons'][i+15],cards)
            parsed = Markup(html)
            self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
            nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>',html).group()
            primary = re.search(r'<a class="button" href="([^"]+)"',nav).group(1)
            self.assertEqual(primary, locations[i+1] if i<4 else '/poker/first-flop-decisions/#pf-l21')
            self.assertNotIn('#pf-l26',html)
            self.assertIn('Target-completing cards are not necessarily winning outs',html)
            self.assertEqual(html.count('Check your explanation'),len(l['practiceIds']))
            self.assertEqual(parsed.open_details,0)
            self.assertEqual((parsed.scripts,parsed.forms),(0,0))
        self.assertEqual(sum(pf.CORE_QUESTIONS[l['id']] for l in pilots),15)
        last = pf.render(self.catalog,self.bank['lessons'][19],cards)
        self.assertIn('Module checkpoint:',last)
        self.assertIn('Poker Mathematics and Reasoning',last)

    def test_l20_river_action_remains_open_until_final_response(self):
        lesson, content = self.catalog['lessons'][19], self.bank['lessons'][19]
        self.assertEqual(lesson['id'], 'L20')
        self.assertEqual((lesson['contentVersion'], content['contentVersion']), (3, 3))
        html = pf.render(self.catalog, content, cards)
        self.assertIn('On the river there is no next community card, but legal bets, raises, calls and folds can still follow until the betting round ends.', html)
        self.assertNotIn('on the river they do not.', html)
        self.assertIn('B bets 10, A raises to 20 total, and B calls 10 more.', html)
        self.assertIn('pot goes from 40 to 40, 50, 70 and 80', html)
        self.assertIn('Only then does betting end', html)
        self.assertIn('If B checks too, the turn arrives with the pot still 30.', html)
        self.assertIn('If B bets 10 and A calls 10, the turn arrives with a pot of 50.', html)
        self.assertIn('If A folds instead, the hand ends without a turn card.', html)
        self.assertIn('A later player may still bet.', html)
        self.assertIn('A check alone does not guarantee a free next card.', html)
        self.assertEqual(html.count('Check your explanation'), 8)
        self.assertEqual(Markup(html).open_details, 0)

    def test_module5_sequence_and_math_boundary(self):
        pilots = self.catalog['lessons'][20:25]
        locations = [l['canonicalPath']+'#'+l['anchor'] for l in pilots]
        self.assertEqual(locations, ['/poker/first-flop-decisions/#pf-l21',
                                     '/poker/turn-and-river-decisions/#pf-l22',
                                     '/poker/betting-with-a-purpose/#pf-l23',
                                     '/poker/betting-with-a-purpose/#pf-l24',
                                     '/poker/ranges-for-beginners/#pf-l25'])
        for i,l in enumerate(pilots):
            html = pf.render(self.catalog,self.bank['lessons'][i+20],cards)
            parsed = Markup(html)
            self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
            nav = re.search(r'<nav class="link-row pf-lesson-next"[\s\S]*?</nav>',html).group()
            primary = re.search(r'<a class="button" href="([^"]+)"',nav).group(1)
            self.assertEqual(primary, locations[i+1] if i<4 else '/poker/first-decisions/#pf-l26')
            self.assertEqual('#pf-l26' in html, i == 4)
            self.assertIn('Exact fractions determine numeric answer choices',html)
            self.assertEqual(html.count('Check your explanation'),len(l['practiceIds']))
            self.assertEqual(parsed.open_details,0)
            self.assertEqual((parsed.scripts,parsed.forms),(0,0))
        self.assertEqual(sum(pf.CORE_QUESTIONS[l['id']] for l in pilots),15)
        last = pf.render(self.catalog,self.bank['lessons'][24],cards)
        self.assertIn('Module checkpoint:',last)
        self.assertIn('Putting Everything Together',last)

    def test_reject_corrupt_records(self):
        mutations = [
            ('duplicate lesson ID', lambda c, b, p: c['lessons'][1].update(id='L01')),
            ('missing prerequisite', lambda c, b, p: c['lessons'][1].update(prerequisiteIds=['L99'])),
            ('forward prerequisite', lambda c, b, p: c['lessons'][0].update(prerequisiteIds=['L02'])),
            ('duplicate skill', lambda c, b, p: c['lessons'][1].update(skillIds=['rules.objective'])),
            ('missing reference', lambda c, b, p: c['lessons'][1].update(referencePaths=['/poker/no-such-page/'])),
            ('unregistered route', lambda c, b, p: c['lessons'][25].update(canonicalPath='/poker/no-such-page/')),
            ('invalid capstone label', lambda c, b, p: b['lessons'][25]['questions'][0]['options'][0].update(text='Unrelated label')),
            ('mismatched capstone prompt', lambda c, b, p: b['lessons'][25]['questions'][0].update(prompt='Different prompt')),
            ('mismatched math option label', lambda c, b, p: b['lessons'][20]['questions'][0]['options'][0].update(text='Unrelated numeric label')),
            ('incorrect math claim type', lambda c, b, p: b['lessons'][20]['questions'][0].update(claimType='rules')),
            ('mismatched postflop option label', lambda c, b, p: b['lessons'][15]['questions'][0]['options'][0].update(text='Unrelated category label')),
            ('incorrect postflop claim type', lambda c, b, p: b['lessons'][15]['questions'][0].update(claimType='rules')),
            ('mismatched preflop option label', lambda c, b, p: b['lessons'][10]['questions'][0]['options'][0].update(text='Unrelated hand label')),
            ('incorrect preflop claim type', lambda c, b, p: b['lessons'][10]['questions'][0].update(claimType='rules')),
            ('mismatched table option label', lambda c, b, p: b['lessons'][5]['questions'][0]['options'][0].update(text='Unrelated seat label')),
            ('mismatched typed option label', lambda c, b, p: b['lessons'][1]['questions'][0]['options'][0].update(text='Unrelated label')),
            ('invalid pilot anchor', lambda c, b, p: c['lessons'][0].update(anchor='course-first-pass-title')),
            ('quota drift', lambda c, b, p: c['lessons'][0].update(questionQuota=9)),
            ('duration drift', lambda c, b, p: c['lessons'][0].update(estimatedMinutes=5)),
            ('duplicate question ID', lambda c, b, p: c['lessons'][0].update(practiceIds=['q.l01.001']*2)),
            ('wrong fold winner', lambda c, b, p: b['lessons'][0]['questions'][0].update(expected='b')),
            ('wrong shared cards', lambda c, b, p: b['lessons'][0]['questions'][1].update(expected='hero')),
            ('duplicate physical card', lambda c, b, p: b['lessons'][0]['questions'][1]['scenario'].update(board=['As','7h','Js'])),
            ('bad card', lambda c, b, p: b['lessons'][0]['questions'][1]['scenario'].update(board=['Xs','7h','Js'])),
            ('missing feedback', lambda c, b, p: b['lessons'][0]['questions'][0]['options'][0].update(feedback='')),
            ('missing recall feedback', lambda c, b, p: b['lessons'][0].pop('recallCheck')),
            ('blank recall feedback', lambda c, b, p: b['lessons'][0].update(recallCheck=['First point',' '])),
            ('duplicate recall feedback', lambda c, b, p: b['lessons'][0].update(recallCheck=['First point','FIRST  POINT'])),
            ('duplicate scenario', lambda c, b, p: b['lessons'][0]['questions'][4].update(scenario=deepcopy(b['lessons'][0]['questions'][0]['scenario']))),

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

    def test_native_section_navigation_and_distinct_feedback_for_all_questions(self):
        class AccessMarkup(HTMLParser):
            def __init__(self, html):
                super().__init__(convert_charrefs=True)
                self.elements = []
                self.feed(html)
            def handle_starttag(self, tag, attrs):
                self.elements.append((tag, dict(attrs)))
        count = 0
        for lesson, content in zip(self.catalog['lessons'], self.bank['lessons']):
            with self.subTest(lesson=lesson['id']):
                html = pf.render(self.catalog, content, cards)
                elements = AccessMarkup(html).elements
                ids = {a['id'] for t,a in elements if 'id' in a}
                self.assertIn(('nav',{'class':'pf-jump','aria-label':'Jump within lesson '+lesson['id']}), elements)
                self.assertTrue(all(a['href'][1:] in ids or a['href']=='#course-first-pass-title'
                                    for t,a in elements if t=='a' and a['href'].startswith('#')))
                summaries = [a['aria-labelledby'].split() for t,a in elements if t=='summary' and 'aria-labelledby' in a]
                expected = []
                for i,q in enumerate(content['questions'],1):
                    anchor = lesson['anchor']+'-'+q['id'].replace('.','-')
                    prompt = anchor+'-prompt'
                    self.assertIn(('section',{'class':'pf-attempt','id':anchor,'tabindex':'-1'}),elements)
                    self.assertIn(('h4',{'id':prompt}),elements)
                    self.assertIn('Question '+str(i)+': '+escape(q['prompt']),html)
                    expected.append([prompt+'-feedback-label',prompt])
                self.assertEqual(summaries,expected)
                self.assertTrue(all(v in ids for labels in summaries for v in labels))
                self.assertEqual(html.count('Check your explanation'),len(expected))
                count += len(summaries)
        self.assertEqual(count,300)

    def test_each_lesson_has_closed_recall_feedback_without_question_count_drift(self):
        total = 0
        for lesson, content in zip(self.catalog['lessons'], self.bank['lessons']):
            with self.subTest(lesson=lesson['id']):
                html = pf.render(self.catalog, content, cards)
                self.assertEqual(html.count('class="poker-details pf-recall-check"'),1)
                self.assertEqual(html.count('Compare your recall'),1)
                self.assertEqual(Markup(html).open_details,0)
                self.assertEqual(html.count('Check your explanation'),len(lesson['practiceIds']))
                self.assertTrue(all(escape(point) in html for point in content['recallCheck']))
                total += len(lesson['practiceIds'])
        self.assertEqual(total,300)
        self.assertEqual(self.catalog['lessons'][9]['contentVersion'],2)
        self.assertEqual(self.bank['lessons'][9]['contentVersion'],2)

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


    def test_all_question_and_optional_references_reach_the_full_articles(self):
        by_id = {c['id']:c for c in self.bank['lessons']}
        def expected(path):
            return path+'#lesson-reference' if path in pf.LEGACY else path
        question_total = optional_total = question_changed = optional_changed = 0
        for lesson in self.catalog['lessons']:
            with self.subTest(lesson=lesson['id']):
                content = by_id[lesson['id']]
                html = pf.render(self.catalog, content, cards)
                question_paths = [q['sourceOrDerivation'] for q in content['questions']]
                self.assertEqual(re.findall(r'<a href="([^"]+)">Review the reference</a>', html),
                                 [expected(p) for p in question_paths])
                references = re.findall(r'<details class="poker-details"><summary>Optional references</summary><ul>.*?</ul></details>',
                                        html, re.S)
                self.assertEqual(len(references), 1)
                self.assertEqual(Markup(references[0]).links, [expected(p) for p in lesson['referencePaths']])
                question_total += len(question_paths)
                optional_total += len(lesson['referencePaths'])
                question_changed += sum(p in pf.LEGACY for p in question_paths)
                optional_changed += sum(p in pf.LEGACY for p in lesson['referencePaths'])
        self.assertEqual((question_total, optional_total, question_changed, optional_changed),
                         (300, 54, 58, 15))


    def test_l08_full_and_short_all_in_call_are_distinct(self):
        lesson, content = self.catalog['lessons'][7], self.bank['lessons'][7]
        self.assertEqual((lesson['id'], content['id']), ('L08', 'L08'))
        self.assertEqual((lesson['contentVersion'], content['contentVersion']), (2, 2))
        html = pf.render(self.catalog, content, cards)
        self.assertIn('A full call matches the outstanding total for this street.', html)
        self.assertIn('With exactly 7 behind, the same payment is a full call all-in.', html)
        self.assertIn('With only 3 behind, adding all 3 makes a short all-in call to 5, and the outstanding wager stays 9.', html)
        self.assertNotIn('A full call is capped', html)
        self.assertEqual(html.count('Check your explanation'), 12)
        self.assertEqual(Markup(html).open_details, 0)


    def test_l23_excludes_uncalled_excess_before_calculating_pot_odds(self):
        lesson, content = self.catalog['lessons'][22], self.bank['lessons'][22]
        self.assertEqual((lesson['id'], content['id']), ('L23', 'L23'))
        self.assertEqual((lesson['contentVersion'], content['contentVersion']), (2, 2))
        html = pf.render(self.catalog, content, cards)
        self.assertIn('20 of the opposing bet is matched and the remaining 30 is returned.', html)
        self.assertIn('The threshold is 20/100 = 1/5 (20%), not 20/130.', html)
        self.assertIn('Break-even equity is 20/120 = 1/6 (about 16.67%).', html)
        self.assertEqual(html.count('Check your explanation'), 12)
        self.assertEqual(Markup(html).open_details, 0)


if __name__ == '__main__':
    unittest.main()
