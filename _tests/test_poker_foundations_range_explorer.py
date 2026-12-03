"""P11 shared-rule checks, exact weighting and native markup contract."""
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
import poker_foundations_range_explorer as p
import poker_foundations_math as maths

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.configs=[];self.controls=[];self.select=None;self.options={'a':[],'b':[]};self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfrange' in a:self.configs.append(json.loads(a['data-pfrange']))
        if 'data-pfrange-controls' in a:self.controls.append(a)
        if tag=='select':
            self.select='a' if 'data-pfrange-a' in a else 'b' if 'data-pfrange-b' in a else None
        if tag=='option' and self.select:self.options[self.select].append(a['value'])
    def handle_endtag(self,tag):
        if tag=='select':self.select=None

class RangeExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=p.load(ROOT)

    def test_all_classes_and_card_removal(self):
        self.assertEqual(len(p.CLASSES),169);self.assertEqual(len(set(p.CLASSES)),169)
        partitions=[[],['As'],['As','Ks'],['As','Kh'],['As','Qc','Ah','7d','2c','9s','3h']]
        for blocked in partitions:
            groups=[maths.combo_set(c,blocked) for c in p.CLASSES]
            counts=sum(len(g) for g in groups)
            self.assertEqual(counts,(52-len(blocked))*(51-len(blocked))//2)
            self.assertEqual(len(set().union(*groups)),counts)
        self.assertEqual(sum(len(maths.combo_set(c,[])) for c in p.CLASSES if len(c)==2),78)
        self.assertEqual(sum(len(maths.combo_set(c,[])) for c in p.CLASSES if c.endswith('s')),312)
        self.assertEqual(sum(len(maths.combo_set(c,[])) for c in p.CLASSES if c.endswith('o')),936)

    def test_fixed_and_seeded_weights(self):
        for c in self.d['cases']:
            self.assertEqual(p.explore(c['blocked'],c['classes'],c['weights']),c['expected'])
        rng=random.Random(1611)
        for i in range(160):
            blocked=rng.sample(maths.DECK,i%8);classes=rng.sample(p.CLASSES,2)
            units=[rng.randrange(10001),rng.randrange(10001)]
            weights=[f'{u//100}.{u%100:02d}' for u in units]
            result=p.explore(blocked,classes,weights)
            counts=[len(maths.combo_set(c,blocked)) for c in classes]
            masses=[Fraction(n*u,10000) for n,u in zip(counts,units)]
            self.assertEqual(result['masses'],[str(x) for x in masses])
            self.assertEqual(result['shares'],[str(x/sum(masses)) if sum(masses) else None for x in masses])
        self.assertEqual(p.explore([],['AA','AKs'],['0','0'])['shares'],[None,None])
        self.assertEqual(p.explore(['As','Ah','Ad'],['AA','AKs'],['100','100'])['counts'],[0,1])

    def test_negative_and_corrupt_fixtures(self):
        for args in [(['As','As'],['AA','AKs'],['100','100']),(['Xs'],['AA','AKs'],['100','100']),
                     (list(maths.DECK[:8]),['AA','AKs'],['100','100']),([],['KAo','AA'],['100','100']),
                     ([],['AA','AA'],['100','100']),([],['AA','AKs'],['100.01','100']),
                     ([],['AA','AKs'],['1.001','100']),([],['AA','AKs'],['1.٢','100']),
                     ([],['AA','AKs'],[100,'100'])]:
            with self.subTest(args=args),self.assertRaises(ValueError):p.explore(*args)
        for change in [lambda c:c['expected'].update(available=0),lambda c:c['expected']['counts'].__setitem__(0,True),
                       lambda c:c.update(classes=['AA','AA']),lambda c:c.update(weights=['100','-1']),
                       lambda c:c.update(blocked=['As','As'])]:
            d=deepcopy(self.d);change(d['cases'][0])
            with self.assertRaises(ValueError):p.validate(d)

    def test_render_and_integration(self):
        html=p.render(ROOT);m=Markup(html)
        self.assertEqual(len(m.configs),1);self.assertEqual(len(m.configs[0]),12)
        self.assertEqual(len(m.controls),1);self.assertIn('hidden',m.controls[0])
        for options in m.options.values():
            self.assertEqual(len(options),169);self.assertEqual(set(options),set(p.CLASSES))
        self.assertEqual(len(m.ids),len(set(m.ids)));self.assertIn('pf-range-explorer',m.ids)
        self.assertEqual(html.count('class="poker-details pfrange-case"'),12)
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT));self.assertEqual(p.head({'path':'/poker/study/'},ROOT),'')
        for path in ('_scripts/poker_foundations_v2.py','_scripts/poker_beginner_path.py','_source/poker/beginner-practice.html'):
            self.assertIn('#pf-range-explorer',(ROOT/path).read_text(encoding='utf-8'))

if __name__=='__main__':unittest.main()
