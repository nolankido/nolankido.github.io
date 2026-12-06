"""L20: a legal check does not settle the remaining betting action."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def classify(s):
    """Independent mapping for the eight bounded purpose/evidence exercises."""
    if s['kind'] == 'betting-purpose':
        return {'worse-calls':'value', 'better-folds':'bluff', 'free-check':'check',
                'pot-control':'check', 'unspecified':'unknown'}[s['goal']]
    if s['kind'] == 'betting-evidence':
        return 'unknown'
    if s['kind'] == 'action-boundary':
        return {'check-other-player':'may-bet', 'stated-bet-intent':'intent'}[s['case']]
    raise AssertionError('Unexpected L20 scenario')


class CheckBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        catalog = json.loads((ROOT/'_source/poker/foundations-curriculum.json').read_text(encoding='utf-8'))
        bank = json.loads((ROOT/'_source/poker/foundations-pilots.json').read_text(encoding='utf-8'))
        cls.meta = next(l for l in catalog['lessons'] if l['id'] == 'L20')
        cls.lesson = next(l for l in bank['lessons'] if l['id'] == 'L20')

    def test_check_feedback_is_conditional_not_a_free_card_promise(self):
        self.assertEqual((self.meta['contentVersion'], self.lesson['contentVersion']), (3,3))
        question = next(q for q in self.lesson['questions'] if q['id'] == 'q.l20.003')
        self.assertEqual(question['version'], 2)
        self.assertEqual(question['expected'], 'check')
        self.assertEqual(question['scenario']['goal'], 'free-check')
        feedback = next(o['feedback'] for o in question['options'] if o['id'] == 'check')
        self.assertEqual(feedback, 'Correct. '+question['explanation'])
        self.assertIn('A later player may still bet.', question['explanation'])
        self.assertIn('only if the betting round closes without another payment from this player',
                      question['explanation'])
        self.assertNotIn('seeing the next card requires no subsequent bet', question['explanation'])

    def test_worked_flop_alternatives_and_recall_preserve_chip_totals(self):
        worked = self.lesson['worked']
        self.assertIn('a separate heads-up flop with a pot of 30', worked['setup'])
        self.assertIn('If B checks too, the turn arrives with the pot still 30.', worked['answer'])
        self.assertIn('If B bets 10 and A calls 10, the turn arrives with a pot of 50.', worked['answer'])
        self.assertIn('If A folds instead, the hand ends without a turn card.', worked['answer'])
        # Separate branches, not consecutive actions in one hand.
        for b_payment, a_payment, pot, refund in ((0,0,30,0),(10,10,50,0),(10,0,30,10)):
            self.assertEqual(30+b_payment+a_payment, pot+refund)
        self.assertIn('A check alone does not guarantee a free next card.', self.lesson['recallCheck'][1])
        self.assertIn('pot goes from 40 to 40, 50, 70 and 80', self.lesson['recallCheck'][1])
        self.assertEqual(len(self.lesson['recallCheck']), 3)

    def test_all_eight_existing_scenario_keys(self):
        questions = self.lesson['questions']
        self.assertEqual(len(questions), 8)
        self.assertEqual(self.meta['questionQuota'], 8)
        self.assertEqual([q['id'] for q in questions], self.meta['practiceIds'])
        for q in questions:
            with self.subTest(question=q['id']):
                self.assertEqual(classify(q['scenario']), q['expected'])
                self.assertEqual(sum(o['id'] == q['expected'] for o in q['options']), 1)


if __name__ == '__main__':
    unittest.main()
