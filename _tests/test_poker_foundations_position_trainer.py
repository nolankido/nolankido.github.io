"""P04 fixture, exhaustive binary mask and native markup checks."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from html.parser import HTMLParser
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_position_trainer as p

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__(); self.ids=[]; self.payloads=[]; self.controls=[]; self.answers=[]; self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if 'data-pfpos-config' in a: self.payloads.append(json.loads(a['data-pfpos-config']))
        if 'data-pfpos-controls' in a: self.controls.append(a)
        if 'data-pfpos-answer' in a: self.answers.append(a)

class PositionTrainerTests(unittest.TestCase):
    def setUp(self):
        self.data=p.load(ROOT)

    def test_fixture_inventory(self):
        self.assertEqual(len(self.data['cases']),18)
        for c in self.data['cases']:
            m=p.table_state(c['seats'],c['button'],c['street'],c['states'])
            self.assertEqual({k:m[k] for k in ('sb','bb','order')},c['expected'])
        self.assertEqual(sum(not c['expected']['order'] for c in self.data['cases']),4)

    def test_all_postflop_active_masks(self):
        count=0
        fold_count=0
        positions={2:['BTN/SB','BB'],6:['BTN','SB','BB','UTG','HJ','CO'],
                   9:['BTN','SB','BB','UTG','UTG+1','UTG+2','LJ','HJ','CO']}
        for n in (2,6,9):
            seats=list('ABCDEFGHI'[:n])
            for i,b in enumerate(seats):
                clock=seats[i:]+seats[:i]
                scan=clock[1:]+clock[:1]
                for mask in range(1<<n):
                    active=[s for j,s in enumerate(seats) if mask&(1<<j)]
                    for street in ('flop','turn','river'):
                        states=['active' if s in active else 'all-in' for s in seats]
                        m=p.table_state(seats,b,street,states)
                        self.assertEqual(m['order'],[s for s in scan if s in active] if len(active)>=2 else [])
                        self.assertEqual(m['sb'],clock[0 if n==2 else 1])
                        self.assertEqual(m['bb'],clock[1 if n==2 else 2])
                        self.assertEqual(m['positions'],dict(zip(clock,positions[n])))
                        count+=1
                        if len(active)>=2:
                            folded=['active' if s in active else 'folded' for s in seats]
                            m=p.table_state(seats,b,street,folded)
                            self.assertEqual(m['order'],[s for s in scan if s in active])
                            fold_count+=1
        self.assertEqual(count,15000)
        self.assertEqual(fold_count,14586)

    def test_preflop_rotations_and_forced_all_in_blinds(self):
        count=0
        for n in (2,6,9):
            seats=list('ABCDEFGHI'[:n])
            for i,b in enumerate(seats):
                clock=seats[i:]+seats[:i]
                scan=clock if n==2 else clock[3:]+clock[:3]
                sb,bb=clock[0 if n==2 else 1],clock[1 if n==2 else 2]
                variants=[[]] if n==2 else [[],[sb],[bb],[sb,bb]]
                for allin in variants:
                    states=['all-in' if s in allin else 'active' for s in seats]
                    m=p.table_state(seats,b,'preflop',states)
                    self.assertEqual((m['sb'],m['bb'],m['order']),(sb,bb,[s for s in scan if s not in allin]))
                    count+=1
        self.assertEqual(count,62)

    def test_malformed_states(self):
        bad=[(['A','A'],'A','flop',['active','active']),
             (['A','C'],'A','flop',['active','active']),
             (['A','B','C'],'A','flop',['active']*3),
             (['A','B'],'C','flop',['active']*2),
             (['A','B'],'A','showdown',['active']*2),
             (['A','B'],'A','flop',['active']),
             (['A','B'],'A','flop',['active','unknown']),
             (['A','B'],'A','flop',['active','folded']),
             (['A','B'],'A','preflop',['all-in','active']),
             (list('ABCDEF'),'A','preflop',['active','active','active','folded','active','active']),
             (list('ABCDEF'),'A','preflop',['active','active','active','all-in','active','active']),
             (['A','B'],['A'],'flop',['active']*2)]
        for args in bad:
            with self.subTest(args=args),self.assertRaises(ValueError):
                p.table_state(*args)
        for mutation in [lambda d:d['cases'][0]['expected'].update(sb='B'),
                         lambda d:d['cases'][0]['expected'].update(order=['B','A']),
                         lambda d:d['cases'][0].update(id='position-02')]:
            d=deepcopy(self.data);mutation(d)
            with self.assertRaises(ValueError):p.validate(d)

    def test_markup_native_and_links(self):
        html=p.render(ROOT);m=Markup(html)
        self.assertEqual(len(m.ids),len(set(m.ids)))
        self.assertEqual(len(m.payloads),18)
        self.assertEqual(len(m.controls),18)
        self.assertEqual(len(m.answers),18)
        self.assertTrue(all('hidden' in a for a in m.controls))
        self.assertTrue(all('hidden' not in a and 'open' not in a for a in m.answers))
        self.assertEqual(html.count('class="pfpos-roster"'),18)
        self.assertIn('/poker/starting-hand-decisions/#pf-l06',html)
        self.assertIn('/poker/starting-hand-decisions/#pf-l07',html)
        self.assertNotIn('<form',html)
        for path in ('_scripts/poker_foundations_v2.py','_source/poker/beginner-practice.html','_scripts/poker_beginner_path.py'):
            self.assertIn('#pf-position-trainer',(ROOT/path).read_text(encoding='utf-8'))
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT))
        self.assertEqual(p.head({'path':'/poker/beginner-practice/'},ROOT),'')

if __name__=='__main__':unittest.main()
