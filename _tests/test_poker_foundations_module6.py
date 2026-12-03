"""Draft Module 6 integration and regression checks; not a human teaching review."""
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_v2 as pf
import poker_foundations_rules as rules
import poker_foundations_capstone as capstone

class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.open_feedback, self.primary = [], [], 0, []
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
            if a.get('class') == 'button': self.primary.append(a['href'])
        if tag == 'details' and 'open' in a: self.open_feedback += 1

def cards(values):
    return '<span>' + ' '.join(values) + '</span>'

class CapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog, cls.bank = pf.load(ROOT)
        cls.public = pf.routes(ROOT)

    def test_exact_counts_and_prior_curriculum(self):
        self.assertEqual(len(self.bank['lessons']),30)
        self.assertEqual(sum(len(x['questions']) for x in self.bank['lessons']),272)
        self.assertEqual(sum(len(x['questions']) for x in self.bank['lessons'][:25]),242)
        self.assertEqual([len(x['questions']) for x in self.bank['lessons'][25:]],[5,5,5,7,8])
        self.assertEqual(sum(x['estimatedMinutes'] for x in self.catalog['lessons']),225)
        self.assertEqual(sum(x['questionQuota'] for x in self.catalog['lessons']),300)

    def test_answer_contracts_and_labels(self):
        expected = ['b','a','c','a','b','b','a','c','a','b','c','a','b','c','a',
                    '20','a','30','180','B+C','1/4','20','split','b','45','8','1/4','3','-6','b']
        qs = [q for l in self.bank['lessons'][25:] for q in l['questions']]
        self.assertEqual([q['expected'] for q in qs],expected)
        for q in qs:
            answer, options = rules.question_contract(q['scenario'])
            self.assertEqual(answer,q['expected'],q['id'])
            self.assertEqual(options,{o['id'] for o in q['options']})
            if q['scenario']['kind'] in capstone.KINDS:
                capstone.validate_question(q)
                self.assertEqual({o['id']:o['text'] for o in q['options']}, capstone.case_for(q['scenario'])['options'])
        self.assertEqual(len(capstone.CASES),16)

    def test_session_accounting(self):
        self.assertEqual(100+100,70+70+60)
        self.assertEqual(130+70,200)
        self.assertEqual(rules.pot_layers({'A':60,'B':100,'C':100}),{'pots':[{'amount':180,'eligible':('A','B','C')},{'amount':80,'eligible':('B','C')}],'refunds':{}})
        from fractions import Fraction
        self.assertEqual(rules.pot_odds(120,40),Fraction(1,4))
        self.assertEqual(rules.call_ev(Fraction(3,8),120,40),20)
        self.assertEqual(rules.call_ev(Fraction(1,5),90,30),-6)

    def test_navigation_and_review_map(self):
        loc = lambda l: l['canonicalPath']+'#'+l['anchor']
        for i in range(24,30):
            lesson=self.catalog['lessons'][i]
            html=pf.render(self.catalog,self.bank['lessons'][i],cards)
            p=Markup(html)
            self.assertEqual(len(p.ids),len(set(p.ids)))
            self.assertEqual(p.open_feedback,0)
            self.assertEqual(p.primary,[loc(self.catalog['lessons'][i+1]) if i<29 else pf.HOME+'#pf-dashboard'])
            self.assertEqual(html.count('Check your explanation'),len(lesson['practiceIds']))
            if i==29:
                self.assertIn('pf-l30-review-map',p.ids)
                self.assertTrue(all(loc(self.catalog['lessons'][n-1]) in p.links for n in [4,7,14,17,23,25,24,28]))
                self.assertIn('These links do not record scores or infer mastery',html)
                self.assertNotIn('Optional extra practice',html)

    def test_capstone_rejects_corruption(self):
        for bad in [{'kind':'capstone-judgment','case':'missing'},
                    {'kind':'capstone-judgment','case':[]},
                    {'kind':'capstone-judgment','case':'cash-denomination','answer':'b'}]:
            with self.assertRaises((ValueError,TypeError)):
                capstone.contract(bad)
        mutations=[lambda q:q.update(expected='a'), lambda q:q.update(prompt='Unrelated question'),
                   lambda q:q.update(primaryLessonId='L27'), lambda q:q.update(explanation='Different reasoning'),
                   lambda q:q['options'][0].update(text='Wrong label'),lambda q:q.update(sourceOrDerivation='/poker/holdem-basics/')]
        for mutate in mutations:
            c,b=deepcopy(self.catalog),deepcopy(self.bank)
            mutate(b['lessons'][25]['questions'][0])
            with self.assertRaises((ValueError,TypeError)):
                pf.validate(c,b,self.public)

if __name__ == '__main__':
    unittest.main()
