"""Source, exact score, native markup and failure checks."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_hand_trainers as ht
import poker_foundations_rules as rules
import poker_course

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.configs=[];self.controls=[];self.answers=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfht-config' in a:self.configs.append(json.loads(a['data-pfht-config']))
        if 'data-pfht-controls' in a:self.controls.append(a)
        if 'data-pfht-answer' in a:self.answers.append(a)

class HandTrainerTests(unittest.TestCase):
    def setUp(self):self.data=ht.load(ROOT)
    def test_categories_and_alternatives(self):
        self.assertEqual({c['score'][0] for c in self.data['builders']},set(range(9)))
        self.assertEqual(sum(c['optimalCount'] for c in self.data['builders']),17)
        self.assertEqual(sum(c['aScore']==c['bScore'] for c in self.data['comparisons']),2)
    def test_rendered_subsets_and_native_fallback(self):
        html=ht.render(ROOT,poker_course.cards);p=Markup(html)
        self.assertEqual(len(p.configs),26);self.assertEqual(len(p.ids),len(set(p.ids)))
        self.assertEqual(len(p.controls),26);self.assertTrue(all('hidden' in a for a in p.controls))
        self.assertEqual(len(p.answers),26);self.assertTrue(all('open' not in a and 'hidden' not in a for a in p.answers))
        for c in p.configs:
            if c['kind']=='build':
                self.assertEqual(len(c['table']),21)
                self.assertEqual(max(c['table'].values()),c['score'])
                for key,score in c['table'].items():
                    self.assertEqual(score,list(rules.five_rank([c['cards'][int(i)] for i in key])))
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
    def test_corruption(self):
        changes=[lambda d:d['comparisons'][0]['a'].__setitem__(0,d['comparisons'][0]['board'][0]),
                 lambda d:d['comparisons'][0]['aScore'].__setitem__(0,8),
                 lambda d:d['comparisons'][0]['board'].pop(),
                 lambda d:d['builders'][0]['hero'].__setitem__(0,'Xs'),
                 lambda d:d['builders'][0]['hero'].__setitem__(0,d['builders'][0]['board'][0]),
                 lambda d:d['builders'][0].update(optimalCount=2),
                 lambda d:d['builders'][0].update(score=[8,14]),
                 lambda d:d['builders'][0].update(id='build-02')]
        for change in changes:
            d=deepcopy(self.data);change(d)
            with self.assertRaises(ValueError):ht.validate(d)
    def test_integration(self):
        self.assertIn('hand_trainers.render(root, poker_course.cards)',(ROOT/'_scripts/poker_beginner_path.py').read_text(encoding='utf-8'))
        for p in ('_scripts/poker_foundations_v2.py','_source/poker/beginner-practice.html'):
            s=(ROOT/p).read_text(encoding='utf-8')
            self.assertIn('#pf-hand-rankings',s);self.assertIn('#pf-best-five',s)
        self.assertIn(ht.JS,ht.head({'path':ht.ROUTE},ROOT))
        self.assertEqual(ht.head({'path':'/poker/beginner-practice/'},ROOT),'')
if __name__=='__main__':unittest.main()
