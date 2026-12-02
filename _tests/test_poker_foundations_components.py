"""Focused, offline tests for shared expanded-course rules and native markup."""
from collections import Counter
from fractions import Fraction
from html import escape
from html.parser import HTMLParser
from itertools import combinations, permutations
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_scripts'))
import poker_foundations_rules as r
import poker_foundations_components as c


def cards(text):
    return text.split()


def oracle(hand):
    # Independent sorting by rank multiplicity; straight detection uses sets.
    counts = Counter('23456789TJQKA'.index(x[0]) + 2 for x in hand)
    ordered = sorted(counts, reverse=True)
    high = next((n for n in range(14, 4, -1) if set(range(n-4, n+1)) <= set(ordered)), 0)
    if not high and {14, 2, 3, 4, 5} <= set(ordered):
        high = 5
    flush = len({x[1] for x in hand}) == 1
    groups = {n: tuple(x for x in ordered if counts[x] == n) for n in range(1, 5)}
    if flush and high: return (8, high)
    if groups[4]: return (7,) + groups[4] + groups[1]
    if groups[3] and groups[2]: return (6,) + groups[3] + groups[2]
    if flush: return (5, *ordered)
    if high: return (4, high)
    if groups[3]: return (3,) + groups[3] + groups[1]
    if len(groups[2]) == 2: return (2,) + groups[2] + groups[1]
    if groups[2]: return (1,) + groups[2] + groups[1]
    return (0, *ordered)


def fixture_cards(values):
    ranks = dict(zip('23456789TJQKA', 'Two Three Four Five Six Seven Eight Nine Ten Jack Queen King Ace'.split()))
    suits = dict(zip('cdhs', ('clubs', 'diamonds', 'hearts', 'spades')))
    return '<span class="viewer-cards">' + ''.join(f'<span role="img" aria-label="{ranks[x[0]]} of {suits[x[1]]}">{x}</span>' for x in values) + '</span>'


class Markup(HTMLParser):
    def __init__(self, value):
        super().__init__(convert_charrefs=True)
        self.images, self.groups, self.details, self.tags = [], [], [], []
        self.feed(value)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if a.get('role') == 'img': self.images.append(a.get('aria-label'))
        if a.get('role') == 'group': self.groups.append(a.get('aria-label'))
        if tag == 'details': self.details.append(a)


class FoundationsComponentsTests(unittest.TestCase):
    def test_all_categories_and_order_invariance(self):
        fixtures = [('As Kd 9c 7h 2s', (0,14,13,9,7,2)),
                    ('As Ad Kc Qh 2s', (1,14,13,12,2)),
                    ('As Ad Kc Kh 2s', (2,14,13,2)),
                    ('As Ad Ac Kh 2s', (3,14,13,2)),
                    ('As 2d 3c 4h 5s', (4,5)),
                    ('As Ks 9s 7s 2s', (5,14,13,9,7,2)),
                    ('As Ad Ac Kh Ks', (6,14,13)),
                    ('As Ad Ac Ah Ks', (7,14,13)),
                    ('As Ks Qs Js Ts', (8,14))]
        for text, expected in fixtures:
            for perm in permutations(cards(text)):
                self.assertEqual(r.five_rank(perm), expected)
        self.assertGreater(r.five_rank(cards('2c 3d 4h 5s 6c')), r.five_rank(cards('As 2d 3c 4h 5s')))
        self.assertEqual(r.five_rank(cards('Ks Ad 2c 3h 4s'))[0], 0)

    def test_master_showdown_fixtures(self):
        cases = [('Ah Qh','7d 6d','As Kd 7c 7h 2s','b'),
                 ('Ad Qc','Ah Jc','Ks Kh 8d 4c 2s','a'),
                 ('2h 2s','9c 8c','Ac Kc Qc Jc Tc','split'),
                 ('As 2c','Qs 2d','9c 9d 9h 9s 4c','a'),
                 ('As Ad','Ks Kd','Ac Kc 2s 2c 3h','a')]
        for a,b,board,winner in cases:
            self.assertEqual(r.showdown(cards(a),cards(b),cards(board)),winner)

    def test_best_five_and_equally_optimal_physical_choices(self):
        score, subsets = r.best_five(cards('As Ad Kc Kh Ts Th 3s'))
        self.assertEqual(score,(2,14,13,10))
        self.assertEqual(len(subsets),2)
        self.assertEqual({x for h in subsets for x in h if x[0]=='T'}, {'Ts','Th'})
        self.assertEqual(r.best_five(cards('As Ad Ac Ks Kd Kc 2h'))[0],(6,14,13))
        self.assertEqual(r.best_five(cards('As Ks Js 9s 7s 4s 2d'))[0],(5,14,13,11,9,7))

    def test_seeded_best_five_independent_oracle(self):
        rng = Random(20261202)
        deck = [a+b for a in r.RANKS for b in 'cdhs']
        for length in (5,6,7):
            for _ in range(400):
                pool = rng.sample(deck,length)
                expected = max(oracle(h) for h in combinations(pool,5))
                result, sets = r.best_five(pool)
                self.assertEqual(result,expected)
                self.assertTrue(all(oracle(h)==expected for h in sets))
                self.assertEqual(len(sets),sum(oracle(h)==expected for h in combinations(pool,5)))

    def test_price_ev_and_fixed_outs_exact(self):
        self.assertEqual(r.pot_odds(150,50),Fraction(1,4))
        self.assertEqual(r.call_ev(Fraction(3,10),150,50),10)
        self.assertEqual(r.call_ev(Fraction(1,4),150,50),0)
        self.assertEqual(r.fixed_outs(47,9,2),1-Fraction(38*37,47*46))
        self.assertEqual(r.fixed_outs(46,9,1),Fraction(9,46))
        self.assertEqual(r.fixed_outs(3,3,2),1)
        self.assertEqual(r.fixed_outs(47,0,2),0)
        self.assertEqual([r.starting_combos(x) for x in ('pair','suited','offsuit','all')],[6,4,12,1326])
        # Compare each small fixed-target case to enumerated outcomes.
        for n in range(2,13):
            for o in range(n+1):
                for d in (1,2):
                    samples=list(combinations(range(n),d))
                    self.assertEqual(r.fixed_outs(n,o,d),Fraction(sum(any(k<o for k in sample) for sample in samples),len(samples)))

    def test_call_and_full_raise_bounds(self):
        self.assertEqual(r.call_cost(250,100,1000),150)
        self.assertEqual(r.call_cost(250,100,150),150)
        self.assertEqual(r.call_cost(250,100,45),45)
        self.assertEqual(r.minimum_full_raise_to(250,150,100),400)
        self.assertEqual(r.minimum_full_raise_to(0,100,100),100)
        self.assertEqual(r.minimum_full_raise_to(100,100,100),200)

    def test_standard_initial_order(self):
        self.assertEqual(r.initial_order(['btn','bb'],'btn','preflop',['btn','bb']),('btn','bb'))
        self.assertEqual(r.initial_order(['btn','bb'],'btn','river',['btn','bb']),('bb','btn'))
        seats=['btn','sb','bb','utg','hj','co']
        self.assertEqual(r.initial_order(seats,'btn','preflop',seats),('utg','hj','co','btn','sb','bb'))
        self.assertEqual(r.initial_order(seats,'btn','flop',{'btn','bb','co'}),('bb','co','btn'))
        self.assertEqual(r.initial_order(seats,'co','turn',{'co','utg'}),('utg','co'))

    def test_side_pots_and_refunds(self):
        self.assertEqual(r.pot_layers({'A':100,'B':200,'C':300}),{'pots':[{'amount':300,'eligible':('A','B','C')},{'amount':200,'eligible':('B','C')}],'refunds':{'C':100}})
        self.assertEqual(r.pot_layers({'A':100,'B':300}),{'pots':[{'amount':200,'eligible':('A','B')}],'refunds':{'B':200}})
        self.assertEqual(r.pot_layers({'A':100,'B':100,'C':50},['C']),{'pots':[{'amount':250,'eligible':('A','B')}],'refunds':{}})
        self.assertEqual(r.pot_layers({'A':30,'B':30},['B']),{'pots':[{'amount':60,'eligible':('A',)}],'refunds':{}})
        rng=Random(505)
        for _ in range(500):
            contrib={str(i):rng.randint(1,300) for i in range(rng.randint(2,10))}
            result=r.pot_layers(contrib)
            self.assertEqual(sum(p['amount'] for p in result['pots'])+sum(result['refunds'].values()),sum(contrib.values()))
            self.assertTrue(all(len(p['eligible'])>=2 for p in result['pots']))

    def test_invalid_inputs_fail_closed(self):
        cases=[lambda:r.deal([['As','Kd'],['As','Qd']],[]),lambda:r.deal([['As','Kd'],['Ah','Qd']],['As','2c','3h']),
               lambda:r.five_rank(cards('Xs Ad Kc Qh 2s')),lambda:r.best_five(cards('As As Kc Qh 2s')),
               lambda:r.showdown(cards('As Kd'),cards('Ah Qd'),cards('2c 3h 4d')),
               lambda:r.pot_odds(0,0),lambda:r.pot_odds(-1,1),lambda:r.pot_odds(r.MAX_CHIPS,1),
               lambda:r.call_ev(0.25,100,25),lambda:r.call_ev(Fraction(5,4),100,25),lambda:r.fixed_outs(47,48,2),
               lambda:r.fixed_outs(47,9,3),lambda:r.call_cost(10,11,4),lambda:r.call_cost(True,0,2),
               lambda:r.minimum_full_raise_to(100,50,100),lambda:r.minimum_full_raise_to(30,100,100),
               lambda:r.minimum_full_raise_to(r.MAX_CHIPS,100,100),lambda:r.initial_order(['A','A'],'A','flop',[]),
               lambda:r.initial_order(['A','B'],'C','river',[]),lambda:r.pot_layers({'A':10,'B':20},['B']),
               lambda:r.pot_layers({'A':10,'B':-20}),lambda:r.pot_layers({'A':0,'B':0}),
               lambda:r.question_contract({'kind':'fold-winner','pot':5,'remaining':'c'}),
               lambda:r.question_contract({'kind':'shared-cards','hero':['As','Kd'],'opponent':['Qd','9c'],'board':['2c','7h','As']}),
               lambda:r.question_contract({'kind':'unsupported'})]
        for i,fn in enumerate(cases):
            with self.subTest(i=i),self.assertRaises(ValueError):fn()

    def test_question_contract_and_native_components(self):
        fold={'kind':'fold-winner','pot':24,'remaining':'a'}
        shared={'kind':'shared-cards','hero':['As','Kd'],'opponent':['Qd','9c'],'board':['2c','7h','Js']}
        self.assertEqual(r.question_contract(fold),('a',{'a','b','split'}))
        self.assertEqual(r.question_contract(shared),('board',{'hero','board','all'}))
        showdown={**shared,'kind':'showdown','board':['2c','7h','Js','3d','4s']}
        self.assertEqual(r.question_contract(showdown),('a',{'a','b','split'}))
        self.assertIn('24 counters',c.scenario_view(fold,fixture_cards))
        view=c.scenario_view(shared,fixture_cards); parsed=Markup(view)
        self.assertEqual(parsed.groups,['Shared board','Player A private cards','Player B private cards'])
        self.assertEqual(parsed.images,['Two of clubs','Seven of hearts','Jack of spades','Ace of spades','King of diamonds','Queen of diamonds','Nine of clubs'])
        self.assertIn('figure',parsed.tags);self.assertIn('figcaption',parsed.tags)
        self.assertNotIn('script',parsed.tags)
        with self.assertRaises(ValueError):c.scenario_view({**shared,'board':['As','7h','Js']},fixture_cards)
        seats=[{'label':'A','position':'Button','stack':70,'committed':30,'status':'active'}, {'label':'B <safe>','position':'Big blind','stack':0,'committed':30,'status':'all-in'}]
        table=c.table_summary(seats,60)
        self.assertIn('Pot: 60 counters',table);self.assertIn('B &lt;safe&gt;',table);self.assertIn('all-in; behind 0 counters',table)
        with self.assertRaises(ValueError):c.table_summary(seats,61)
        with self.assertRaises(ValueError):c.table_summary([seats[0],seats[0]],60)
        with self.assertRaises(ValueError):c.seat_summary('A','Button',1,30,'all-in')
        q={'options':[{'text':'<yes>','feedback':'<safe>'}], 'explanation':'<script>alert(1)</script>','sourceOrDerivation':'/poker/holdem-basics/'}
        feedback=c.choices_feedback(q,lambda href,label:f'<a href="{escape(href)}">{escape(label)}</a>')
        parsed=Markup(feedback)
        self.assertEqual(parsed.details,[{'class':'poker-details'}]);self.assertIn('summary',parsed.tags)
        self.assertNotIn('script',parsed.tags);self.assertIn('&lt;yes&gt;',feedback)
        self.assertIn('&lt;script&gt;',feedback)

if __name__ == '__main__':
    unittest.main()
