"""T16A: shared rule parity, physical target enumeration, validation and native markup."""
import json
import random
import sys
import unittest
from copy import deepcopy
from itertools import combinations
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_context_tools as p
import poker_foundations_rules as rules
import poker_foundations_postflop as post
import poker_course

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.cases=[];self.controls=[];self.answers=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfctx-config' in a:self.cases.append(json.loads(a['data-pfctx-config']))
        if 'data-pfctx-controls' in a:self.controls.append(a)
        if 'data-pfctx-answer' in a:self.answers.append(a)

class ContextToolsTests(unittest.TestCase):
    def setUp(self):
        self.d=p.load(ROOT)
    def test_bank_and_key_cases(self):
        self.assertEqual((len(self.d['starting']),len(self.d['boards'])),(12,16))
        for c in self.d['starting']:self.assertEqual(p.starting(c),c['expected'])
        for c in self.d['boards']:self.assertEqual(p.board(c),c['expected'])
        e=self.d['boards'][0]['expected']
        self.assertEqual((len(e['straight']),len(e['flush']),len(e['union'])),(8,9,15))
        self.assertEqual(set(e['straight'])&set(e['flush']),{'4h','9h'})
        self.assertTrue(self.d['boards'][2]['expected']['straightBackdoor'])
        self.assertTrue(self.d['boards'][3]['expected']['flushBackdoor'])
        self.assertEqual(self.d['starting'][5]['expected']['notation'],'A2s')
        self.assertTrue(self.d['starting'][5]['expected']['wheel'])
        self.assertTrue(all(not c['expected']['union'] for c in self.d['boards'] if len(c['board'])==5))
    def test_seeded_targets_against_five_card_subsets(self):
        rng=random.Random(1616)
        def flags(pool):
            cats={rules.five_rank(x)[0] for x in combinations(pool,5)}
            return bool(cats&{4,8}),bool(cats&{5,8})
        for i in range(60):
            board_len=3+i%3
            deal=rng.sample(post.DECK,board_len+4)
            c={'id':'random','hero':deal[:2],'board':deal[2:2+board_len],'candidate':deal[-2:],'expected':{}}
            e=p.board(c);pool=c['hero']+c['board']
            now=flags(pool);s=[];f=[]
            if board_len<5:
                for x in post.DECK:
                    if x in pool:continue
                    a,b=flags(pool+[x])
                    if a and not now[0]:s.append(x)
                    if b and not now[1]:f.append(x)
            self.assertEqual(e['straight'],s);self.assertEqual(e['flush'],f)
            self.assertEqual(set(e['union']),set(s)|set(f))
    def test_invalid_records_rejected(self):
        mutations=[('starting',0,lambda x:x['cards'].__setitem__(1,x['cards'][0])),
                   ('starting',1,lambda x:x.update(actions=['reraise','call','fold'])),
                   ('starting',0,lambda x:x.update(heroBB=0)),
                   ('starting',0,lambda x:x.update(heroBB=True)),
                   ('starting',0,lambda x:x.update(pos='BB')),
                   ('starting',0,lambda x:x['expected'].update(effective=1)),
                   ('boards',0,lambda x:x['board'].__setitem__(0,x['hero'][0])),
                   ('boards',0,lambda x:x['candidate'].__setitem__(1,x['candidate'][0])),
                   ('boards',0,lambda x:x['board'].pop()),
                   ('boards',0,lambda x:x['expected']['union'].pop()),
                   ('boards',0,lambda x:x['expected'].update(straightMade=0)),
                   ('boards',0,lambda x:x['expected'].update(made=8))]
        for key,i,change in mutations:
            d=deepcopy(self.d);change(d[key][i])
            with self.subTest(key=key,change=change),self.assertRaises(ValueError):p.validate(d)
    def test_render_and_link_scope(self):
        html=p.render(ROOT,poker_course.cards);m=Markup(html)
        self.assertEqual((len(m.cases),len(m.controls),len(m.answers)),(28,28,28))
        self.assertEqual(len(m.ids),len(set(m.ids)))
        self.assertTrue(all('hidden' in x for x in m.controls))
        self.assertTrue(all('open' not in x and 'hidden' not in x for x in m.answers))
        self.assertIn('pf-starting-hand-explorer',m.ids);self.assertIn('pf-board-texture-trainer',m.ids)
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT))
        self.assertEqual(p.head({'path':'/poker/study/'},ROOT),'')
        for path in ('_scripts/poker_foundations_v2.py','_scripts/poker_beginner_path.py','_source/poker/beginner-practice.html'):
            s=(ROOT/path).read_text(encoding='utf-8')
            self.assertIn('#pf-starting-hand-explorer',s);self.assertIn('#pf-board-texture-trainer',s)

if __name__=='__main__':unittest.main()
