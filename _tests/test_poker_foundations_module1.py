"""Current M01 data and independent question proofs. Run without a site build."""
from copy import deepcopy
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_basics as b
import poker_foundations_rules as r
import poker_foundations_components as components
from test_poker_foundations_components import oracle, fixture_cards


class NativeMarkup(HTMLParser):
    def __init__(self, value):
        super().__init__(convert_charrefs=True)
        self.details = []
        self.labels = []
        self.tags = []
        self.feed(value)
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == 'details': self.details.append(attrs)
        if attrs.get('role') == 'img': self.labels.append(attrs['aria-label'])


class Module1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((ROOT / '_source/poker/foundations-pilots.json').read_text())['lessons'][:5]
        cls.qs = [q for l in cls.bank for q in l['questions']]

    def test_five_lessons_and_unique_question_ids(self):
        self.assertEqual([l['id'] for l in self.bank], [f'L{i:02}' for i in range(1,6)])
        self.assertEqual([len(l['questions']) for l in self.bank], [8,8,24,22,8])
        self.assertEqual(len({q['id'] for q in self.qs}),70)
        self.assertEqual(self.bank[0]['contentVersion'],2)
        for l in self.bank:
            self.assertEqual([q['id'] for q in l['questions']], [f'q.{l["id"].lower()}.{i:03}' for i in range(1,len(l['questions'])+1)])
            self.assertTrue(all(l[k] for k in ['teach','worked','misconceptions','recall']))
            self.assertIsNone(l['video'])
            self.assertTrue(all(q['primaryLessonId']==l['id'] and q['reviewStatus']=='draft' for q in l['questions']))

    def test_every_typed_answer_and_canonical_option_label(self):
        for q in self.qs:
            with self.subTest(q=q['id']):
                s=q['scenario']; answer,options=r.question_contract(s)
                self.assertEqual(q['expected'],answer)
                self.assertEqual(options,{o['id'] for o in q['options']})
                self.assertEqual(len(options),len(q['options']))
                for o in q['options']:
                    self.assertTrue(o['feedback'].strip())
                    if s['kind'] in b.KINDS:self.assertEqual(o['text'],b.option_label(s,o['id']))

    def test_independent_card_oracle_and_all_nine_categories(self):
        covered=set()
        for q in self.qs:
            s=q['scenario']; k=s['kind']
            with self.subTest(q=q['id']):
                if k=='hand-category':
                    expected=b.CATEGORIES[oracle(s['cards'])[0]];covered.add(expected)
                    self.assertEqual(q['expected'],expected)
                elif k=='five-rank-compare':
                    a=oracle(s['a']);c=oracle(s['b'])
                    self.assertEqual(q['expected'],'a' if a>c else 'b' if c>a else 'split')
                elif k=='stack-ledger':
                    end=s['start']-s['paid']+s['refund']+s['award']
                    self.assertEqual(q['expected'],str(end-s['start'] if s['ask']=='change' else end))
                elif k=='card-code':
                    self.assertEqual(q['expected'],s['rank']+s['suit'])
                elif k=='showdown':
                    a=max(oracle(h) for h in combinations(s['hero']+s['board'],5))
                    c=max(oracle(h) for h in combinations(s['opponent']+s['board'],5))
                    self.assertEqual(q['expected'],'a' if a>c else 'b' if c>a else 'split')
                elif k in {'best-five-choice','hole-count'}:
                    pool=s['hero']+s['board']; possible=list(combinations(pool,5));best=max(map(oracle,possible))
                    if k=='best-five-choice':
                        self.assertEqual([i for i,h in zip('abc',s['candidates']) if oracle(h)==best],[q['expected']])
                    else:
                        self.assertEqual({str(len(set(h)&set(s['hero']))) for h in possible if oracle(h)==best},{q['expected']})
        self.assertEqual(covered,set(b.CATEGORIES))

    def test_native_question_disclosures_and_card_labels(self):
        for q in self.qs:
            with self.subTest(q=q['id']):
                html=components.scenario_view(q['scenario'],fixture_cards)+components.choices_feedback(q,lambda p,label:f'<a href="{p}">{label}</a>')
                doc=NativeMarkup(html)
                self.assertEqual(len(doc.details),1)
                self.assertNotIn('open',doc.details[0]);self.assertFalse(set(doc.tags)&{'script','iframe','form'})
                if q['scenario']['kind']=='card-suit':self.assertEqual(doc.labels,['Ten of diamonds'])

    def test_invalid_and_ambiguous_inputs_rejected(self):
        cases=[
            {'kind':'hand-category','cards':['As']*5,'choices':['straight','pair','flush']},
            {'kind':'hand-category','cards':'As Ad 9c 7h 2s'.split(),'choices':['straight','flush','full-house']},
            {'kind':'card-suit','card':'Xs'},
            {'kind':'rank-order','cards':['As','As']},
            {'kind':'stack-ledger','start':10,'paid':12,'refund':0,'award':0,'ask':'change','choices':['-12','0','12']},
            {'kind':'stack-ledger','start':10,'paid':2,'refund':3,'award':0,'ask':'end','choices':['11','10','9']},
            {'kind':'stack-ledger','start':10,'paid':2,'refund':0,'award':0,'ask':'change','choices':['-02','-2','0']},
            {'kind':'stack-ledger','start':10,'paid':2,'refund':0,'award':0,'ask':'unknown','choices':['-2','0','8']},
            {'kind':'card-code','rank':'T','suit':'x','choices':['Tc','Ts','Jc']},
            {'kind':'card-code','rank':'T','suit':'c','choices':['Tc','Tc','Jc']},
            {'kind':'card-code','rank':'T','suit':'c','choices':['Ts','Th','Jc']},
            {'kind':'five-rank-compare','a':['As']*5,'b':['Ah','Kh','Qh','Jh','Th']},
            {'kind':'deal-validity','hero':['As','As'],'opponent':['2s','3s']},
            {'kind':'deck-count','unit':'unknown','choices':['13','4','52']},
            {'kind':'deck-count','unit':'cards','choices':['13','4','26']},
            {'kind':'street-next','street':'turn','remaining':0,'choices':['river','turn','flop']},
            {'kind':'street-next','street':'showdown','remaining':2,'choices':['river','showdown','turn']},
            {'kind':'board-street','board':['As','Ks'],'choices':['flop','turn','river']},
            {'kind':'net-award','award':30,'paid':40,'choices':['30','40','0']},
            {'kind':'net-award','award':30,'paid':12,'choices':['30','12','018']},
        ]
        q=next(q for q in self.qs if q['scenario']['kind']=='best-five-choice')
        s=deepcopy(q['scenario']);s['candidates'][1]=s['candidates'][0][:-1]+['Th'];cases.append(s)
        s=deepcopy(q['scenario']);s['candidates'][1][0]='2c';cases.append(s)
        s=deepcopy(q['scenario']);s['candidates'][1]=list(reversed(s['candidates'][0]));cases.append(s)
        # Two equally optimal selections use different numbers of hole cards.
        cases.append({'kind':'hole-count','hero':['As','2d'],'board':['Ah','Kc','Qh','Jd','Ts']})
        for s in cases:
            with self.subTest(s=s),self.assertRaises(ValueError):r.question_contract(s)

    def test_replayed_hand_conserves_counters_and_winner(self):
        pot=2+2;self.assertEqual(pot,4);pot+=3+3;self.assertEqual(pot,10)
        self.assertEqual(r.showdown('Ah Jd'.split(),'Kh Jc'.split(),'Js 7c 2d 9h 4s'.split()),'a')
        self.assertEqual((20-5+pot,20-5),(25,15));self.assertEqual(25+15,40)

if __name__=='__main__':unittest.main()
