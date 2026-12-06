"""Check the L08 full-call versus short-all-in teaching boundary independently."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def answer(s):
    """Independent arithmetic for the twelve bounded L08 scenarios."""
    owed = s['wager'] - s['paid']
    stack = s['stack']
    kind = s['kind']
    if kind == 'call-price':
        return str(min(owed, stack))
    if kind == 'normal-actions':
        if owed == 0:
            return 'check-raise' if s['wager'] else 'check-bet'
        return 'fold-call' if stack <= owed else 'fold-call-raise'
    if kind == 'move-kind':
        added = s['add']
        if added < owed:
            return 'short-call' if added == stack else 'invalid'
        if added == owed:
            return 'call'
        if not s['wager']:
            return 'bet' if added >= s['minBet'] else 'invalid'
        increase = added - owed
        return ('raise' if increase >= s['lastFullIncrement'] else
                'short-raise' if added == stack else 'invalid')
    if kind == 'raise-payment':
        assert s['ask'] == 'add'
        return str(s['target'] - s['paid'])
    if kind == 'no-responder':
        assert s['otherActive'] == 0 and owed > 0
        return 'fold-call'
    raise AssertionError('Unexpected L08 scenario kind: ' + kind)


class CallBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cat = json.loads((ROOT/'_source/poker/foundations-curriculum.json').read_text(encoding='utf-8'))
        bank = json.loads((ROOT/'_source/poker/foundations-pilots.json').read_text(encoding='utf-8'))
        cls.meta = next(l for l in cat['lessons'] if l['id'] == 'L08')
        cls.lesson = next(l for l in bank['lessons'] if l['id'] == 'L08')

    def test_distinct_full_and_short_call_teaching_and_recall(self):
        self.assertEqual((self.meta['contentVersion'], self.lesson['contentVersion']), (2, 2))
        self.assertIn('A full call matches the outstanding total for this street.', self.lesson['teach'][0])
        self.assertIn('without fully matching the wager', self.lesson['teach'][0])
        self.assertNotIn('A full call is capped', ' '.join(self.lesson['recallCheck']))
        self.assertIn('7 behind means a full call all-in; 3 behind means a short all-in call of 3',
                      self.lesson['recallCheck'][2])
        self.assertEqual(len(self.lesson['recallCheck']), 3)

    def test_worked_example_distinguishes_all_three_stack_sizes(self):
        worked = self.lesson['worked']
        self.assertIn('30 counters behind', worked['setup'])
        self.assertIn('9 minus 2 = 7', worked['answer'])
        self.assertIn('With exactly 7 behind', worked['answer'])
        self.assertIn('With only 3 behind', worked['answer'])
        self.assertIn('the outstanding wager stays 9', worked['answer'])
        for stack, cost, kind in ((30, 7, 'call'), (7, 7, 'call'), (3, 3, 'short-call')):
            s = dict(kind='call-price', wager=9, paid=2, stack=stack, earlier=5)
            self.assertEqual(answer(s), str(cost))
            self.assertEqual(answer(dict(s, kind='move-kind', add=cost)), kind)
        self.assertEqual(2+3, 5)

    def test_all_twelve_existing_answers_and_ids(self):
        questions = self.lesson['questions']
        self.assertEqual(len(questions), self.meta['questionQuota'])
        self.assertEqual(len(questions), 12)
        self.assertEqual([q['id'] for q in questions], self.meta['practiceIds'])
        for q in questions:
            with self.subTest(question=q['id']):
                self.assertIn(q['expected'], q['scenario']['choices'])
                self.assertEqual(answer(q['scenario']), q['expected'])


if __name__ == '__main__':
    unittest.main()
