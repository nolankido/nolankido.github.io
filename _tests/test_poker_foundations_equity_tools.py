"""P08/P09 exact shared-rule fixture checks and native markup contract."""
import json
import random
import sys
import unittest
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_equity_tools as p
import poker_course

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.odds=[];self.equity=[];self.controls=[];self.answers=[];self.meters=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfme-odds' in a:self.odds.append(json.loads(a['data-pfme-odds']))
        if 'data-pfme-equity' in a:self.equity.append(json.loads(a['data-pfme-equity']))
        if 'data-pfme-controls' in a:self.controls.append(a)
        if 'data-pfme-answer' in a:self.answers.append(a)
        if tag=='meter':self.meters.append(a)

class EquityToolsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=p.load(ROOT)

    def test_fixture_totals_and_equity(self):
        self.assertEqual(len(self.d['odds']),8);self.assertEqual(len(self.d['equity']),10)
        self.assertEqual(sum(sum(c['expected'].values()) for c in self.d['equity']),2203)
        for c in self.d['equity']:
            n,shares,e=p.metrics(c['expected'])
            self.assertEqual(sum(shares.values()),1)
            self.assertEqual(e,shares['win']+shares['tie']/2)
        self.assertEqual(p.metrics({'win':5,'tie':36,'lose':3})[2],Fraction(23,44))
        self.assertEqual(p.metrics({'win':0,'tie':44,'lose':0})[2],Fraction(1,2))
        for c in self.d['odds']:
            self.assertEqual(p.pot_price(c['pot'],c['call'],c['equity']),c['expected'])

    def test_seeded_pot_price(self):
        rng=random.Random(1609)
        for _ in range(2000):
            pot=rng.randrange(1,p.LIMIT+1);call=rng.randrange(pot+1);u=rng.randrange(10001)
            eq=Fraction(u,10000);threshold=Fraction(call,pot+call);ev=eq*(pot+call)-call
            actual=p.pot_price(pot,call,f'{u//100}.{u%100:02d}')
            self.assertEqual(actual,{'threshold':str(threshold),'relation':'free' if call==0 else 'above' if ev>0 else 'below' if ev<0 else 'equal','ev':None if call==0 else str(ev)})
        self.assertEqual(p.pot_price(100,20),{'threshold':'1/6','relation':'unknown','ev':None})
        self.assertEqual(p.pot_price(2,1,'33.33')['ev'],'-1/10000')

    def test_invalid(self):
        for args in [(0,0,''),(0,1,''),(5,6,''),(True,0,''),(10,-1,''),(10,1.5,''),(p.LIMIT+1,0,''),(10,1,'100.01'),(10,1,'1.001'),(10,1,'-1'),(10,1,' 1'),(10,1,'1.٢'),(10,1,None)]:
            with self.subTest(args=args),self.assertRaises(ValueError):p.pot_price(*args)
        for c in ({'win':0,'tie':0,'lose':0},{'win':1,'tie':1,'lose':0},{'win':True,'tie':0,'lose':0},{'win':1,'tie':0,'lose':0,'x':0}):
            with self.assertRaises(ValueError):p.metrics(c)
        c=self.d['equity'][3]
        for mutate in [lambda x:x['hero'].__setitem__(0,x['board'][0]),lambda x:x['opponent'].__setitem__(0,x['hero'][0]),lambda x:x['board'].clear()]:
            bad=deepcopy(c);mutate(bad)
            with self.assertRaises(ValueError):p.equity_counts(bad['hero'],bad['opponent'],bad['board'])

    def test_markup_and_links(self):
        html=p.render(ROOT,poker_course.cards);m=Markup(html)
        self.assertEqual((len(m.odds),len(m.equity),len(m.controls),len(m.answers),len(m.meters)),(1,10,11,10,40))
        self.assertEqual(len(m.odds[0]),8);self.assertEqual(len(m.ids),len(set(m.ids)))
        self.assertTrue(all('hidden' in x for x in m.controls))
        self.assertTrue(all('open' not in x and 'hidden' not in x for x in m.answers))
        self.assertTrue(all('aria-label' in x and 0<=int(x['value'])<=int(x['max']) for x in m.meters))
        self.assertIn('pf-pot-odds-trainer',m.ids);self.assertIn('pf-equity-visualizer',m.ids)
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT))
        self.assertEqual(p.head({'path':'/poker/study/'},ROOT),'')
        for path in ('_scripts/poker_foundations_v2.py','_scripts/poker_beginner_path.py','_source/poker/beginner-practice.html'):
            s=(ROOT/path).read_text(encoding='utf-8')
            self.assertIn('#pf-pot-odds-trainer',s);self.assertIn('#pf-equity-visualizer',s)

if __name__=='__main__':unittest.main()
