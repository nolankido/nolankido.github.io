"""Module 1 duplicate guard: presentation invariants and distinct cases."""
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
from poker_foundations_module1_audit import scenario_key


class Module1AuditTests(unittest.TestCase):
    def test_unordered_cards_and_choices(self):
        s = {'kind': 'hand-category', 'cards': ['As', 'Kd', '9c', '7h', '2s'],
             'choices': ['high-card', 'pair', 'straight']}
        original = deepcopy(s)
        key = scenario_key(s)
        for cards in permutations(s['cards']):
            for choices in permutations(s['choices']):
                self.assertEqual(scenario_key(dict(s, cards=list(cards), choices=list(choices))), key)
        self.assertEqual(s, original)

    def test_symmetric_comparisons(self):
        s = {'kind': 'five-rank-compare', 'a': ['7c','7d','7h','7s','As'],
             'b': ['7c','7d','7h','7s','Kd']}
        self.assertEqual(scenario_key(s), scenario_key(dict(s, a=s['b'][::-1], b=s['a'][::-1])))
        s = {'kind': 'rank-order', 'cards': ['Ks','Ah']}
        self.assertEqual(scenario_key(s), scenario_key(dict(s, cards=s['cards'][::-1])))
        for kind in ('showdown', 'deal-validity', 'shared-cards'):
            s = {'kind': kind, 'hero': ['As','Kd'], 'opponent': ['Qd','9c']}
            if kind != 'deal-validity':
                s['board'] = ['2c','7h','Js'] if kind == 'shared-cards' else ['2c','7h','Js','4h','8d']
            t = dict(s, hero=s['opponent'][::-1], opponent=s['hero'][::-1])
            if 'board' in s:
                t['board'] = s['board'][::-1]
            self.assertEqual(scenario_key(s), scenario_key(t))
        s = {'kind':'board-street','board':['Js','7c','2d','9h'],'choices':['flop','turn','river']}
        self.assertEqual(scenario_key(s), scenario_key(dict(s, board=s['board'][::-1])))

    def test_best_five_keeps_roles_and_candidate_content(self):
        s = {'kind':'best-five-choice','hero':['9h','2d'], 'board':['4c','5h','6s','7d','8c'],
             'candidates':[['4c','5h','6s','7d','8c'], ['5h','6s','7d','8c','9h'], ['2d','4c','5h','6s','7d']]}
        key = scenario_key(s)
        for order in permutations(s['candidates']):
            self.assertEqual(scenario_key(dict(s, hero=s['hero'][::-1], board=s['board'][::-1],
                                               candidates=[h[::-1] for h in order])), key)
        changed = deepcopy(s)
        changed['candidates'][2] = ['2d','4c','5h','6s','8c']
        self.assertNotEqual(scenario_key(changed), key)
        changed = deepcopy(s)
        changed['hero'][0], changed['board'][0] = changed['board'][0], changed['hero'][0]
        self.assertNotEqual(scenario_key(changed), key)
        h = {k:v for k,v in s.items() if k != 'candidates'}
        h['kind'] = 'hole-count'
        self.assertNotEqual(scenario_key(h), key)
        self.assertEqual(scenario_key(h), scenario_key(dict(h, hero=h['hero'][::-1], board=h['board'][::-1])))

    def test_distinct_comparisons_and_noncard_cases(self):
        s = {'kind':'five-rank-compare','a':['As','Ad','9c','7h','2s'],'b':['Ks','Kd','Tc','8h','3s']}
        changed = deepcopy(s)
        changed['a'][4], changed['b'][4] = changed['b'][4], changed['a'][4]
        self.assertNotEqual(scenario_key(s), scenario_key(changed))
        s = {'kind':'stack-ledger','start':100,'paid':36,'refund':20,'award':32,'ask':'end','choices':['96','116','132']}
        self.assertNotEqual(scenario_key(s), scenario_key(dict(s, ask='change')))
        self.assertNotEqual(scenario_key(s), scenario_key(dict(s, refund=19)))
        self.assertEqual(scenario_key(s), scenario_key(dict(s, choices=s['choices'][::-1])))
        s = {'kind':'street-next','street':'flop','remaining':2,'choices':['turn','river','showdown']}
        self.assertNotEqual(scenario_key(s), scenario_key(dict(s, remaining=1)))


if __name__ == '__main__':
    unittest.main()
