"""Module 5 exact numerical and range validation. No network or wagers."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import json
import random
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_math as m


def oracle_five(hand):
    ranks=sorted(('23456789TJQKA'.index(c[0])+2 for c in hand),reverse=True)
    counts=Counter(ranks)
    flush=len({c[1] for c in hand})==1
    straight=next((high for high in range(14,4,-1) if set(ranks)==(set(range(high-4,high+1)) if high>5 else {14,2,3,4,5})),0)
    fours=sorted((n for n,k in counts.items() if k==4),reverse=True)
    trips=sorted((n for n,k in counts.items() if k==3),reverse=True)
    pairs=sorted((n for n,k in counts.items() if k==2),reverse=True)
    singles=sorted((n for n,k in counts.items() if k==1),reverse=True)
    if flush and straight:return (8,straight)
    if fours:return (7,*fours,*singles)
    if trips and pairs:return (6,*trips,*pairs)
    if flush:return (5,*ranks)
    if straight:return (4,straight)
    if trips:return (3,*trips,*singles)
    if len(pairs)==2:return (2,*pairs,*singles)
    if pairs:return (1,*pairs,*singles)
    return (0,*ranks)


def oracle(hand):return max(oracle_five(h) for h in combinations(hand,5))


def outcome(h,o,b):
    a,c=oracle(h+b),oracle(o+b)
    return 'win' if a>c else 'lose' if a<c else 'tie'


def independent(s):
    k=s['kind']
    if k=='math-target-union':return str(len(set(s['groupA']+s['groupB'])))
    if k=='math-river-count':return str(sum(outcome(s['hero'],s['opponent'],s['board']+[c])==s['outcome'] for c in m.DECK if c not in s['hero']+s['opponent']+s['board']))
    if k=='math-target-result':return outcome(s['hero'],s['opponent'],s['board']+[s['river']])
    if k=='math-hit':
        n,o,d=s['unseen'],s['outs'],s['draws'];hits=sum(any(c<o for c in sample) for sample in combinations(range(n),d));total=sum(1 for _ in combinations(range(n),d));return str(F(hits,total))
    if k=='math-approximation':return str(F(s['outs']*s['draws'],50))
    if k=='math-approx-comparison':
        exact=F(independent(dict(s,kind='math-hit')))
        approx=F(s['outs']*s['draws'],50)
        return 'over' if approx>exact else 'under' if approx<exact else 'equal'
    if k=='math-pot-odds-from-bet':
        call=min(s['bet'],s['stack'])
        return str(F(call,s['potBefore']+2*call))
    if k=='math-eligible-pot-odds':return str(F(s['call'],s['eligible']+s['call']))
    if k=='math-pot-odds':return str(F(s['call'],s['pot']+s['call']))
    if k=='math-call-threshold':
        net=F(s['equity'])*(s['pot']+s['call'])-s['call'];return 'above' if net>0 else 'below' if net<0 else 'equal'
    if k=='math-equity':
        results=[1]*s['wins']+[F(1,2)]*s['ties']+[0]*s['losses'];return str(sum(results)/len(results)) if not all(type(v) is int for v in results) else str(F(sum(results),len(results)))
    if k=='math-call-ev':return str(F(s['equity'])*s['pot']-(1-F(s['equity']))*s['call'])
    if k in {'math-combo-count','math-range-weight'}:
        def count(c):
            a,b=c[:2];aa=[a+x for x in 'cdhs' if a+x not in s['blocked']];bb=[b+x for x in 'cdhs' if b+x not in s['blocked']]
            if a==b:return len(aa)*(len(aa)-1)//2
            return sum((x[1]==y[1])==(c[2]=='s') for x,y in product(aa,bb))
        if k=='math-combo-count':return str(count(s['handClass']))
        masses=[count(c)*F(w) for c,w in zip(s['classes'],s['weights'])];return str(masses[s['classes'].index(s['selected'])]/sum(masses))
    if k=='math-range-evidence':return 'impossible' if set(s['holding'])&set(s['blocked']) else 'possible'
    raise AssertionError(k)


class Markup(HTMLParser):
    def __init__(self,html):super().__init__();self.tags=[];self.feed(html)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))


class Module5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Complete repo uses the merged bank. Scoped authoring fixture uses the exact addition.
        path=ROOT/'_source/poker/foundations-pilots.json'
        cls.lessons=json.loads(path.read_text(encoding='utf-8'))['lessons'][20:25] if path.exists() else json.loads((ROOT/'module5-new.json').read_text(encoding='utf-8'))
        cls.qs=[q for l in cls.lessons for q in l['questions']]

    def test_inventory_and_independent_answer_labels(self):
        self.assertEqual([l['id'] for l in self.lessons],[f'L{i:02}' for i in range(21,26)])
        self.assertEqual([len(l['questions']) for l in self.lessons],[12,10,12,9,7])
        self.assertEqual(len({q['id'] for q in self.qs}),50)
        for q in self.qs:
            with self.subTest(q=q['id']):
                a,ids=m.contract(q['scenario']);self.assertEqual(a,q['expected']);self.assertEqual(a,independent(q['scenario']))
                self.assertEqual(q['claimType'],m.claim_type(q['scenario']));self.assertEqual(ids,{o['id'] for o in q['options']})
                self.assertTrue(all(m.option_label(q['scenario'],o['id'])==o['text'] and o['feedback'] for o in q['options']))
                def cards(v):return ''.join('<span role="img" aria-label="Card '+c+'">'+c+'</span>' for c in v)
                def group(label,v,renderer):return '<div role="group" aria-label="'+label+'">'+renderer(v)+'</div>'
                view=Markup(m.scenario_view(q['scenario'],cards,group))
                self.assertEqual(sum(t=='figure' for t,a in view.tags),1);self.assertFalse(set(t for t,a in view.tags)&{'form','script','iframe','input'})

    def test_fixed_targets_exhaustive_small_and_canonical_cases(self):
        checks=0
        for n in range(2,21):
            for k in range(n+1):
                for d in (1,2):
                    expected=independent({'kind':'math-hit','unseen':n,'outs':k,'draws':d})
                    self.assertEqual(str(m.r.fixed_outs(n,k,d)),expected);checks+=1
        self.assertEqual(checks,456)
        self.assertEqual(m.r.fixed_outs(47,9,2),F(378,1081));self.assertEqual(m.r.fixed_outs(46,9,1),F(9,46))
        self.assertEqual(m.percent(F(378,1081)),'378/1081 (about 34.97%)');self.assertEqual(m.percent(F(9,46)),'9/46 (about 19.57%)')

    def test_river_partitions_against_independent_rank_oracle(self):
        rng=random.Random(1044)
        for _ in range(24):
            cards=rng.sample(m.DECK,8);h,o,b=cards[:2],cards[2:4],cards[4:];expected=Counter(outcome(h,o,b+[c]) for c in m.DECK if c not in cards)
            self.assertEqual(m.river_counts(h,o,b),{k:expected[k] for k in ('win','tie','lose')})
        self.assertEqual(m.river_counts(['Ac','Ad'],['Ah','As'],['2c','7d','9h','Jc']),{'win':0,'tie':44,'lose':0})

    def test_range_combinations_and_blockers(self):
        ranks='23456789TJQKA';classes=[r+r for r in ranks]+[b+a+s for a,b in combinations(ranks,2) for s in 'so']
        all_combos=set();rng=random.Random(1025)
        for c in classes:
            group=m.combo_set(c,[]);self.assertFalse(all_combos&group);all_combos.update(group)
            self.assertEqual(len(group),6 if len(c)==2 else 4 if c.endswith('s') else 12)
        self.assertEqual(len(classes),169);self.assertEqual(len(all_combos),1326)
        for _ in range(250):
            c=rng.choice(classes);blocked=rng.sample(m.DECK,rng.randrange(8));s={'kind':'math-combo-count','handClass':c,'blocked':blocked}
            self.assertEqual(str(len(m.combo_set(c,blocked))),independent(s))

    def test_chip_ev_exact_and_threshold(self):
        rng=random.Random(1024)
        for _ in range(500):
            pot=rng.randrange(1,10001);call=rng.randrange(1,pot+1);equity=F(rng.randrange(101),100)
            expected=equity*pot-(1-equity)*call
            self.assertEqual(m.r.call_ev(equity,pot,call),expected)
            threshold=m.r.pot_odds(pot,call)
            self.assertEqual(m.r.call_ev(threshold,pot,call),0)
            self.assertEqual((expected>0)-(expected<0),(equity>threshold)-(equity<threshold))
        self.assertEqual(m.r.pot_odds(150,50),F(1,4));self.assertEqual(m.r.call_ev(F(3,10),150,50),10)

    def test_extended_math_contracts(self):
        for n,d in ((47,1),(47,2),(46,1)):
            for outs in range(21):
                s={'kind':'math-approx-comparison','unseen':n,'outs':outs,'draws':d}
                self.assertEqual(m.contract(s)[0],independent(s))
        for before,bet,stack in product((1,20,100),(1,10,80),(1,10,30,100)):
            cost=min(bet,stack)
            actual=str(F(cost,before+2*cost))
            choices=[actual]+[x for x in ('0','1/2','1') if x!=actual][:2]
            s={'kind':'math-pot-odds-from-bet','potBefore':before,'bet':bet,'stack':stack,'choices':choices}
            self.assertEqual(m.contract(s)[0],independent(s))
        for excluded in (1,70,1000):
            s={'kind':'math-eligible-pot-odds','eligible':90,'excluded':excluded,'call':30,'choices':['3/19','1/3','1/4']}
            self.assertEqual(m.contract(s)[0],'1/4')
        self.assertEqual(m.river_counts(['Ks','2d'],['Qh','3c'],['Ac','Ad','Ah','As']),{'win':41,'tie':3,'lose':0})
        self.assertEqual(m.river_counts(['2c','2d'],['As','Ah'],['Ac','Ad','7h','Ks']),{'win':0,'tie':0,'lose':44})
        valid={'kind':'math-pot-odds-from-bet','potBefore':100,'bet':80,'stack':30,'choices':['3/16','1/7','3/13']}
        eligible={'kind':'math-eligible-pot-odds','eligible':90,'excluded':70,'call':30,'choices':['3/19','1/3','1/4']}
        approx={'kind':'math-approx-comparison','unseen':47,'outs':20,'draws':2}
        bad=[dict(valid,potBefore=0),dict(valid,stack=0),dict(valid,bet=True),dict(valid,choices=['1/7','1/3','3/13']),
             dict(eligible,call=100),dict(eligible,excluded=0),dict(eligible,eligible=m.r.MAX_CHIPS),
             dict(approx,outs=21),dict(approx,unseen=44),dict(approx,draws=3)]
        for s in bad:
            with self.subTest(s=s),self.assertRaises(ValueError):m.contract(s)

    def test_invalid_and_ambiguous_inputs_fail_closed(self):
        valid=[q['scenario'] for q in self.qs];find=lambda k:next(s.copy() for s in valid if s['kind']==k)
        bad=[]
        for change in [{'unseen':False},{'outs':48},{'draws':3},{'choices':['9/47','9/47','1']},{'choices':['18/94','1/3','1/2']},{'choices':['9/47','2','1/2']}]:bad.append(dict(find('math-hit'),**change))
        for change in [{'pot':0},{'call':0},{'call':151},{'equity':'5/4'},{'equity':'-0'},{'equity':'0.3'}]:bad.append(dict(find('math-call-ev'),**change))
        for change in [{'handClass':'KAs'},{'handClass':'AAs'},{'blocked':['As','As']},{'blocked':['Xs']}]:bad.append(dict(find('math-combo-count'),**change))
        for change in [{'weights':['0','0']},{'classes':['AA','AA']},{'weights':['1/2','2']},{'selected':'KK'}]:bad.append(dict(find('math-range-weight'),**change))
        bad.extend([dict(find('math-target-result'),river='Kh'),dict(find('math-river-count'),board=['2c','7h','9s']),dict(find('math-target-union'),groupA=['8h']),dict(find('math-approximation'),outs=21),dict(find('math-equity'),wins=0,ties=0,losses=0),dict(find('math-hit'),extra=True)])
        for s in bad:
            with self.subTest(s=s),self.assertRaises(ValueError):m.contract(s)
        self.assertEqual(len(bad),26)

if __name__=='__main__':unittest.main()
