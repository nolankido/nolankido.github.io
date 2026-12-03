"""Bounded Module 2 proofs, independent of full site generation."""
import json
from copy import deepcopy
from itertools import combinations, product
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_rules as r
import poker_foundations_table as t
import poker_foundations_table_extra as ext
import poker_foundations_components as c
from test_poker_foundations_components import oracle,fixture_cards
from test_poker_foundations_module1 import NativeMarkup

class Module2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lessons=json.loads((ROOT/'_source/poker/foundations-pilots.json').read_text())['lessons'][5:10]
        cls.qs=[q for l in cls.lessons for q in l['questions']]
    def test_inventory(self):
        self.assertEqual([l['id'] for l in self.lessons],[f'L{i:02}' for i in range(6,11)])
        self.assertEqual([len(l['questions']) for l in self.lessons],[10,12,12,13,13])
        self.assertEqual(len({q['id'] for q in self.qs}),60)
        self.assertEqual({q['scenario']['kind'] for q in self.qs},t.KINDS)
        for l in self.lessons:
            self.assertTrue(all(l[k] for k in ('teach','worked','misconceptions','recall')))
            self.assertEqual([q['id'] for q in l['questions']],[f'q.{l["id"].lower()}.{i:03}' for i in range(1,len(l['questions'])+1)])
    def test_authored_contracts_and_native_feedback(self):
        for q in self.qs:
            with self.subTest(q=q['id']):
                s=q['scenario'];ans,opts=r.question_contract(s)
                self.assertEqual(ans,q['expected']);self.assertEqual(opts,{o['id'] for o in q['options']})
                self.assertTrue(q['assumptions']);self.assertEqual(q['reviewStatus'],'draft')
                for o in q['options']:self.assertEqual(o['text'],t.option_label(s,o['id']));self.assertTrue(o['feedback'])
                html=c.scenario_view(s,fixture_cards)+c.choices_feedback(q,lambda p,l:f'<a href="{p}">{l}</a>')
                doc=NativeMarkup(html);self.assertEqual(len(doc.details),1);self.assertNotIn('open',doc.details[0]);self.assertFalse(set(doc.tags)&{'form','script','iframe'})
    def test_all_initial_seat_orders(self):
        count=0
        for n in (2,6,9):
            ids=list('ABCDEFGHI'[:n])
            for i,b in enumerate(ids):
                around=ids[i:]+ids[:i]
                sb=around[0 if n==2 else 1];bb=around[1 if n==2 else 2]
                for role,expected in [('SB',sb),('BB',bb)]:
                    self.assertEqual(t.contract(dict(kind='blind-role',seats=ids,button=b,role=role,choices=ids[:2] if expected in ids[:2] else [ids[0],expected]))[0],expected)
                for street,order in [('preflop',around if n==2 else around[3:]+around[:3]),('flop',around[1:]+around[:1])]:
                    for exclude in [None]+ids:
                        active=[x for x in ids if x!=exclude]
                        if len(active)<2:continue
                        actual=[x for x in order if x in active]
                        for kind,expected in [('first-action',actual[0]),('last-action',actual[-1])]:
                            opts=[expected,next(x for x in active if x!=expected)]
                            self.assertEqual(t.contract(dict(kind=kind,seats=ids,button=b,street=street,canAct=active,choices=opts))[0],expected);count+=1
        self.assertEqual(count,536)
    def test_reopening_exhaustive_small_short_increments(self):
        count=0
        for base in range(2,9):
            for a,b in product(range(1,base),repeat=2):
                totals=[base+a,base+a+b]
                for last,expected in [(base,a+b>=base),(base+a,b>=base),(None,True)]:
                    s=dict(kind='reopen',opening=base,shortTotals=totals,actedAt=last,choices=['yes','no'])
                    self.assertEqual(t.contract(s)[0],'yes' if expected else 'no');count+=1
                    if expected:
                        amount=totals[-1]+base;s.update(kind='raise-after-shorts',choices=[str(amount),str(amount+1)])
                        self.assertEqual(t.contract(s)[0],str(amount))
        self.assertEqual(count,420)
    def test_pot_awards_independent_oracle_and_conservation(self):
        for q in self.qs:
            s=q['scenario'];k=s['kind']
            if k not in {'pot-amount','pot-eligible','pot-winner','pot-layer','pot-award'}:continue
            con=s['contributions'];folded=s['folded'];pots=[];refund=0
            # Independently distribute each unit of contribution depth, rather than layer differences.
            for level in range(1,max(con.values())+1):
                contributors=[p for p,v in con.items() if v>=level]
                eligible=tuple(p for p in contributors if p not in folded)
                if len(contributors)==1:refund+=1;continue
                if pots and pots[-1][1]==eligible:pots[-1]=(pots[-1][0]+len(contributors),eligible)
                else:pots.append((len(contributors),eligible))
            self.assertEqual(sum(x[0] for x in pots)+refund,sum(con.values()))
            if k=='pot-amount':ans=str(refund if s['target']=='refund' else pots[0 if s['target']=='main' else 1][0])
            elif k=='pot-eligible':ans='+'.join(pots[s['index']][1])
            elif k=='pot-layer':ans=str(pots[s['index']][0])
            elif k=='pot-award':
                ids=list(con);i=ids.index(s['button']);clock=ids[i+1:]+ids[:i+1]
                ranks={p:max(oracle(cards) for cards in combinations(s['holdings'][p]+s['board'],5)) for p in ids}
                awards=dict.fromkeys(ids,0)
                for amount,eligible in pots:
                    best=max(ranks[p] for p in eligible)
                    winners=[p for p in clock if p in eligible and ranks[p]==best]
                    for counter in range(amount):awards[winners[counter%len(winners)]]+=1
                self.assertEqual(sum(awards.values())+refund,sum(con.values()))
                self.assertTrue(all(awards[p]==0 for p in folded))
                ans=str(awards[s['seat']])
            else:
                scores={p:max(oracle(cards) for cards in combinations(s['holdings'][p]+s['board'],5)) for p in pots[s['index']][1]}
                ans='+'.join(p for p,score in scores.items() if score==max(scores.values()))
            self.assertEqual(q['expected'],ans)
    def test_extended_contract_boundaries(self):
        for i,button in enumerate('ABC'):
            ids=list('ABC');oldbb=ids[(i+2)%3]
            for eliminated in ids:
                live=[p for p in ids if p!=eliminated]
                order=ids[ids.index(oldbb)+1:]+ids[:ids.index(oldbb)+1]
                bb=next(p for p in order if p in live)
                ans=next(p for p in live if p!=bb)
                s=dict(kind='heads-up-transition',seats=ids,button=button,eliminated=eliminated,choices=live)
                self.assertEqual(t.contract(s)[0],ans)
        for s,expected in [
            (dict(wager=100,paid=0,stack=140,minBet=20,lastFullIncrement=100,add=140),'short-raise'),
            (dict(wager=100,paid=0,stack=500,minBet=20,lastFullIncrement=100,add=140),'invalid'),
            (dict(wager=100,paid=40,stack=60,minBet=20,lastFullIncrement=100,add=60),'call'),
            (dict(wager=100,paid=40,stack=20,minBet=20,lastFullIncrement=100,add=20),'short-call'),
            (dict(wager=100,paid=100,stack=20,minBet=20,lastFullIncrement=100,add=0),'check'),
            (dict(wager=100,paid=0,stack=200,minBet=20,lastFullIncrement=100,add=200),'raise'),
            (dict(wager=0,paid=0,stack=100,minBet=20,lastFullIncrement=20,add=20),'bet')]:
            opts=[expected,next(k for k in ext.MOVES if k!=expected)]
            self.assertEqual(t.contract(dict(kind='move-kind',choices=opts,**s))[0],expected)
        cases=[
            ('forced-post',{'anteMode':'unknown'}),
            ('forced-post',{'seat':'Z'}),
            ('heads-up-transition',{'eliminated':'Z'}),
            ('street-open',{'canAct':['B']}),
            ('street-open',{'street':'preflop'}),
            ('move-kind',{'paid':999}),
            ('move-kind',{'lastFullIncrement':0}),
            ('raise-payment',{'target':81}),
            ('no-responder',{'otherActive':1}),
            ('raise-history',{'raises':[{'to':60,'allIn':False}]}),
            ('pot-layer',{'index':99}),
            ('pot-award',{'board':['As']*5}),
            ('pot-award',{'button':'Z'})]
        for kind,patch in cases:
            s=deepcopy(next(q['scenario'] for q in self.qs if q['scenario']['kind']==kind));s.update(patch)
            with self.subTest(kind=kind,patch=patch),self.assertRaises(ValueError):t.contract(s)

    def test_bad_states_fail_closed(self):
        cases=[('blind-role',{'button':'Z'}),('first-action',{'canAct':['A']}),('first-action',{'canAct':['A','A']}),('position',{'seat':'Z'}),('forced-total',{'ante':-1}),('forced-total',{'players':True}),('call-price',{'paid':99}),('call-price',{'stack':False}),('normal-actions',{'stack':1}),('normal-actions',{'wager':0,'paid':1}),('full-raise',{'lastFullIncrement':0}),('reopen',{'shortTotals':[200]}),('reopen',{'shortTotals':[90]}),('reopen',{'actedAt':999}),('reopen',{'shortTotals':[]}),('raise-after-shorts',{'actedAt':140}),('pot-amount',{'contributions':{'A':100,'B':200,'C':-1}}),('pot-eligible',{'index':99}),('pot-eligible',{'folded':['Z']}),('pot-winner',{'board':['As']*5})]
        for kind,patch in cases:
            s=deepcopy(next(q['scenario'] for q in self.qs if q['scenario']['kind']==kind));s.update(patch)
            with self.subTest(kind=kind,patch=patch),self.assertRaises(ValueError):r.question_contract(s)

if __name__=='__main__':unittest.main()
