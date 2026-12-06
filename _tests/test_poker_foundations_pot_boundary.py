"""L23: reconcile the eligible pot with an explicit contribution ledger."""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_math as math_questions
import poker_foundations_rules as rules


def ledger(before, bet, stack):
    """Two eligible players; equal prior contributions; a new heads-up bet."""
    call = stack if stack < bet else bet
    returned = bet-call
    final = before+bet+call-returned
    return call, returned, final, F(call, final)


def independent_answer(s):
    kind = s['kind']
    if kind == 'math-pot-odds-from-bet':
        return str(ledger(s['potBefore'], s['bet'], s['stack'])[3])
    if kind == 'math-eligible-pot-odds':
        return str(F(s['call'], s['eligible']+s['call']))
    if kind == 'math-pot-odds':
        return str(F(s['call'], s['pot']+s['call']))
    if kind == 'math-call-threshold':
        net = F(s['equity'])*(s['pot']+s['call'])-s['call']
        return 'above' if net > 0 else 'below' if net < 0 else 'equal'
    raise AssertionError('Unexpected L23 scenario: '+kind)


class EligiblePotBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cat = json.loads((ROOT/'_source/poker/foundations-curriculum.json').read_text(encoding='utf-8'))
        bank = json.loads((ROOT/'_source/poker/foundations-pilots.json').read_text(encoding='utf-8'))
        cls.meta = next(l for l in cat['lessons'] if l['id'] == 'L23')
        cls.lesson = next(l for l in bank['lessons'] if l['id'] == 'L23')

    def check_ledger(self, before, bet, stack):
        call, returned, final, threshold = ledger(before, bet, stack)
        contributions = {'A':before//2+call, 'B':before//2+bet}
        self.assertEqual(before % 2, 0)
        result = rules.pot_layers(contributions)
        self.assertEqual(result['pots'], [{'amount':final, 'eligible':('A','B')}])
        self.assertEqual(result['refunds'], {'B':returned} if returned else {})
        self.assertEqual(final+returned, sum(contributions.values()))
        self.assertEqual(rules.call_cost(bet, 0, stack), call)
        scenario = {'kind':'math-pot-odds-from-bet', 'potBefore':before,
                    'bet':bet, 'stack':stack, 'choices':[str(threshold),'0','1']}
        self.assertEqual(math_questions.contract(scenario)[0], str(threshold))
        return call, returned, final, threshold

    def test_teaching_and_two_independent_examples(self):
        self.assertEqual((self.meta['contentVersion'], self.lesson['contentVersion']), (2,2))
        self.assertIn('only the part of that bet you can match belongs in the eligible pot',
                      self.lesson['teach'][0])
        worked = self.lesson['worked']
        self.assertIn('the eligible pot starts at 60, your opponent bets 50, and you have only 20 behind', worked['setup'])
        self.assertIn('remaining 30 is returned', worked['answer'])
        self.assertIn('P = 60 + 20 = 80, C = 20', worked['answer'])
        self.assertIn('20/100 = 1/5 (20%), not 20/130', worked['answer'])
        self.assertEqual(self.check_ledger(100,50,50), (50,0,200,F(1,4)))
        self.assertEqual(self.check_ledger(60,50,20), (20,30,100,F(1,5)))
        self.assertIn('pot of 80 before a new heads-up bet of 60, with only 20 behind', self.lesson['recall'])
        self.assertIn('return 40; the matched final pot is 80 + 20 + 20 = 120', self.lesson['recallCheck'][1])
        self.assertIn('20/120 = 1/6 (about 16.67%)', self.lesson['recallCheck'][1])
        self.assertEqual(self.check_ledger(80,60,20), (20,40,120,F(1,6)))
        self.assertEqual(len(self.lesson['recallCheck']), 3)

    def test_all_twelve_existing_answers_and_ordered_labels(self):
        questions = self.lesson['questions']
        self.assertEqual(len(questions), 12)
        self.assertEqual(self.meta['questionQuota'], 12)
        self.assertEqual([q['id'] for q in questions], self.meta['practiceIds'])
        for q in questions:
            with self.subTest(question=q['id']):
                s = q['scenario']
                expected, ids = math_questions.contract(s)
                self.assertEqual(independent_answer(s), q['expected'])
                self.assertEqual(expected, q['expected'])
                self.assertEqual(ids, {o['id'] for o in q['options']})
                self.assertEqual([math_questions.option_label(s,o['id']) for o in q['options']],
                                 [o['text'] for o in q['options']])

    def test_bounded_ledger_matrix_short_exact_and_full_calls(self):
        counts = {'short':0,'exact':0,'full':0}
        for before, bet, stack in product(range(2,21,2), range(1,13), range(1,13)):
            self.check_ledger(before, bet, stack)
            counts['short' if stack < bet else 'exact' if stack == bet else 'full'] += 1
        self.assertEqual(counts, {'short':660,'exact':120,'full':660})


if __name__ == '__main__':
    unittest.main()
