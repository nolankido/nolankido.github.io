"""Independent bounded oracles and authored Module 3 checks; no poker solver."""
from copy import deepcopy
from html import escape
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_preflop as p


class Module3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bank = ROOT/'_source/poker/foundations-pilots.json'
        cls.lessons = json.loads(bank.read_text(encoding='utf-8'))['lessons'][10:15] if bank.exists() else json.loads((ROOT/'module3-new.json').read_text(encoding='utf-8'))
        cls.qs = [q for lesson in cls.lessons for q in lesson['questions']]

    def test_authored_answers_independent_expected_values(self):
        expected = ['pair','suited','offsuit','0','1','a','2','wheel','broadway','neither','b','b','b','a','b','b','b','a','unopened','limped','raised','reraised','action','action','unopened','reraised','action','30','24','70','35','4','1','17','1/2','format','7','opponent','stack','position','price','action','9','16','12']
        self.assertEqual([l['id'] for l in self.lessons],[f'L{i:02}' for i in range(11,16)])
        self.assertEqual([len(l['questions']) for l in self.lessons],[10,8,9,8,10])
        self.assertEqual(len({q['id'] for q in self.qs}),45)
        self.assertEqual([q['expected'] for q in self.qs],expected)
        for q,answer in zip(self.qs,expected):
            with self.subTest(question=q['id']):
                result,labels=p.evaluate(q['scenario'])
                self.assertEqual(result,answer)
                self.assertEqual(p.contract(q['scenario']),(answer,set(labels)))
                self.assertEqual({o['id']:o['text'] for o in q['options']},labels)
                self.assertTrue(all(o['feedback'] for o in q['options']))
                self.assertEqual(q['claimType'],p.claim_type(q['scenario']))
                self.assertEqual(q['reviewStatus'],'draft')
                self.assertTrue(q['assumptions'])
                html=p.scenario_view(q['scenario'],lambda values: escape(' '.join(values)),lambda label,values,renderer: '<p>'+escape(label)+': '+renderer(values)+'</p>')
                self.assertTrue(html)
                self.assertNotIn('<script',html)
                self.assertNotIn('<form',html)

    def test_all_two_card_shapes(self):
        counts={'pair':0,'suited':0,'offsuit':0}
        for hand in combinations([r+s for r in '23456789TJQKA' for s in 'cdhs'],2):
            answer,_=p.contract({'kind':'hand-shape','cards':list(hand)})
            counts[answer]+=1
        self.assertEqual(counts,{'pair':78,'suited':312,'offsuit':936})

    def test_relative_order_against_independent_clockwise_walk(self):
        count=0
        for n in (2,3,6,9):
            seats=list('ABCDEFGHI'[:n])
            for button in seats:
                for street in ('preflop','flop'):
                    for active_n in (n,max(2,n-1)):
                        active=seats[:active_n]
                        walk=seats[seats.index(button)+1:]+seats[:seats.index(button)+1]
                        if street=='preflop':
                            walk=walk[-1:]+walk[:-1] if n==2 else walk[2:]+walk[:2]
                        order=[x for x in walk if x in active]
                        for a,b in combinations(active,2):
                            s={'kind':'relative-order','seats':seats,'button':button,'street':street,'active':active,'a':a,'b':b}
                            self.assertEqual(p.contract(s)[0],'a' if order.index(a)>order.index(b) else 'b');count+=1
        self.assertGreater(count,1000)
        print('independent seat comparisons:',count)

    def test_history_classification_bounded_prefixes(self):
        patterns=0
        for length in range(5):
            for actions in product(['fold','limp','raise','reraise','call'],repeat=length):
                seen=False;valid=True
                for action in actions:
                    if (action in {'reraise','call'} and not seen) or (action in {'limp','raise'} and seen): valid=False;break
                    if action in {'raise','reraise'}:seen=True
                if not valid:
                    with self.assertRaises(ValueError):p.history(list(actions))
                else:
                    expected='reraised' if 'reraise' in actions else 'raised' if 'raise' in actions else 'limped' if 'limp' in actions else 'unopened'
                    self.assertEqual(p.history(list(actions)),expected)
                patterns+=1
        self.assertEqual(patterns,781)

    def test_pairwise_stack_and_price_oracle(self):
        rng=Random(20261202)
        for _ in range(500):
            a,b,c=[rng.randint(1,1000) for _ in range(3)]
            expected=a if a<=c else c
            s={'kind':'effective-stack','hero':a,'opponents':{'B':b,'C':c},'target':'C','choices':[expected,expected+1,expected+2]}
            self.assertEqual(p.contract(s)[0],str(expected))
            paid=rng.randint(0,100);wager=paid+rng.randint(1,100);stack=rng.randint(1,200)
            cost=stack if paid+stack<wager else wager-paid
            self.assertEqual(p.contract({'kind':'preflop-call-price','wager':wager,'paid':paid,'stack':stack,'choices':[cost,cost+1,cost+2]})[0],str(cost))

    def test_ace_fit_against_straight_windows(self):
        for ace, other in product(['Ac','Ad','Ah','As'], [r+s for r in '23456789TJQK' for s in 'cdhs']):
            ranks = {ace[0], other[0]}
            expected = 'wheel' if ranks <= set('A2345') else 'broadway' if ranks <= set('TJQKA') else 'neither'
            for cards in ([ace,other],[other,ace]):
                self.assertEqual(p.contract({'kind':'ace-straight-fit','cards':cards})[0],expected)

    def test_stack_units_and_fractional_spr(self):
        from fractions import Fraction
        for blind, units in product((2,5,50,100),(1,3,17,40)):
            a = units*blind
            self.assertEqual(p.contract({'kind':'stack-in-bb','hero':a,'opponent':a+blind,'blind':blind,
                                         'choices':[units,units+1,units+2]})[0],str(units))
        count = 0
        for small, pot in product(range(1,26),range(2,26)):
            ratio = Fraction(small,pot)
            if ratio.denominator == 1:
                continue
            s = {'kind':'fractional-spr','hero':small+3,'opponent':small,'pot':pot,
                 'choices':[str(ratio),str(ratio+1),str(ratio+2)]}
            self.assertEqual(p.contract(s)[0],str(ratio))
            count += 1
        self.assertGreater(count,400)
        bad = [
            {'kind':'ace-straight-fit','cards':['As','Ah']},
            {'kind':'ace-straight-fit','cards':['Ks','Qh']},
            {'kind':'stack-in-bb','hero':50,'opponent':60,'blind':0,'choices':[1,2,3]},
            {'kind':'stack-in-bb','hero':51,'opponent':60,'blind':2,'choices':[25,26,27]},
            {'kind':'fractional-spr','hero':45,'opponent':80,'pot':90,'choices':['2/4','2','3/2']},
            {'kind':'fractional-spr','hero':45,'opponent':80,'pot':90,'choices':['1/2','1/2','3/2']},
            {'kind':'fractional-spr','hero':45,'opponent':80,'pot':0,'choices':['1/2','2','3/2']},
            {'kind':'fractional-spr','hero':45,'opponent':80,'pot':90,'choices':['1/0','2','1/2']},
            {'kind':'fractional-spr','hero':90,'opponent':90,'pot':90,'choices':['1','2','3']},
        ]
        for s in bad:
            with self.subTest(s=s), self.assertRaises(ValueError):
                p.contract(s)

    def test_invalid_scenarios_and_escaping(self):
        bad=[{'kind':'hand-shape','cards':['As','As']},{'kind':'hand-shape','cards':['Xs','As']},
             {'kind':'rank-gaps','cards':['As','2s']},{'kind':'rank-gaps','cards':['2c','2d']},
             {'kind':'shared-high-card','hero':['As','Kd'],'opponent':['As','Jc']},
             {'kind':'shared-high-card','hero':['As','Kd'],'opponent':['Qh','Jc']},
             {'kind':'relative-order','seats':['A','A'],'button':'A','street':'flop','active':['A','B'],'a':'A','b':'B'},
             {'kind':'prior-action','actions':['call']},{'kind':'prior-action','actions':['raise','limp']},
             {'kind':'prior-action','actions':['raise','raise']},{'kind':'prior-action','actions':['reraise']},
             {'kind':'action-evidence','actions':['fold']},
             {'kind':'effective-stack','hero':True,'opponents':{'B':5},'target':'B','choices':[1,2,3]},
             {'kind':'effective-stack','hero':10,'opponents':{'B':5},'target':'C','choices':[5,6,7]},
             {'kind':'effective-stack','hero':10,'opponents':{'B':5},'target':'B','choices':[5,5,7]},
             {'kind':'effective-stack','hero':10,'opponents':{'B':5},'target':'B','choices':[6,7,8]},
             {'kind':'stack-to-pot','hero':10,'opponent':10,'pot':3,'choices':[3,4,5]},
             {'kind':'stack-to-pot','hero':10,'opponent':10,'pot':0,'choices':[3,4,5]},
             {'kind':'preflop-call-price','wager':2,'paid':3,'stack':10,'choices':[0,1,2]},
             {'kind':'missing-context','known':{'position':'only this'}}, {'kind':'unknown'}]
        for s in bad:
            with self.subTest(s=s),self.assertRaises((ValueError,TypeError)):
                p.contract(s)
        q=deepcopy(self.lessons[-1]['questions'][0]['scenario'])
        q['known']['action']='<script>alert(1)</script>'
        html=p.scenario_view(q,None,None)
        self.assertIn('&lt;script&gt;',html); self.assertNotIn('<script>',html)
        self.assertEqual(len(bad),21)


if __name__=='__main__':unittest.main()
