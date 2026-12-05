"""Exhaustive bounded table contracts, without generated-site dependencies."""
from itertools import product
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_rules as rules
import poker_foundations_table as table


def unit_layers(contributions, folded):
    """Enumerate contribution depth one counter at a time as a second oracle."""
    pots, refunds = [], {}
    for depth in range(1, max(contributions.values()) + 1):
        contributors = [seat for seat, paid in contributions.items() if paid >= depth]
        eligible = tuple(seat for seat in contributors if seat not in folded)
        if not eligible:
            raise ValueError('No eligible recipient')
        if len(contributors) == 1:
            seat = contributors[0]
            refunds[seat] = refunds.get(seat, 0) + 1
        elif pots and pots[-1]['eligible'] == eligible:
            pots[-1]['amount'] += len(contributors)
        else:
            pots.append({'amount': len(contributors), 'eligible': eligible})
    return {'pots': pots, 'refunds': refunds}


class ExhaustiveTableTests(unittest.TestCase):
    def test_all_supported_initial_orders_with_every_active_subset(self):
        count = 0
        for n in (2, 6, 9):
            seats = list('ABCDEFGHI'[:n])
            for offset, button in enumerate(seats):
                rotation = seats[offset:] + seats[:offset]
                for street in ('preflop', 'flop', 'turn', 'river'):
                    if street == 'preflop':
                        order = rotation if n == 2 else rotation[3:] + rotation[:3]
                    else:
                        order = rotation[1:] + rotation[:1]
                    for bits in range(1 << n):
                        active = [seat for j, seat in enumerate(seats) if bits & (1 << j)]
                        if len(active) < 2:
                            continue
                        expected = [seat for seat in order if seat in active]
                        for kind, answer in [('first-action', expected[0]),
                                             ('last-action', expected[-1])]:
                            scenario = dict(kind=kind, seats=seats, button=button,
                                            street=street, canAct=active,
                                            choices=[answer, next(seat for seat in active if seat != answer)])
                            self.assertEqual(table.contract(scenario)[0], answer, scenario)
                            count += 1
        self.assertEqual(count, 38896)

    def test_cumulative_short_all_ins_and_raise_to_totals(self):
        reopen_count = minimum_count = 0
        for opening in range(2, 16):
            for first, second in product(range(1, opening), repeat=2):
                middle = opening + first
                final = middle + second
                for acted_at in (opening, middle, None):
                    reopened = acted_at is None or final - acted_at >= opening
                    scenario = dict(kind='reopen', opening=opening,
                                    shortTotals=[middle, final], actedAt=acted_at,
                                    choices=['yes', 'no'])
                    self.assertEqual(table.contract(scenario)[0], 'yes' if reopened else 'no')
                    reopen_count += 1
                    minimum = final + opening
                    scenario.update(kind='raise-after-shorts', choices=[str(minimum), str(minimum + 1)])
                    if reopened:
                        self.assertEqual(table.contract(scenario)[0], str(minimum))
                        minimum_count += 1
                    else:
                        with self.assertRaises(ValueError):
                            table.contract(scenario)
        self.assertEqual((reopen_count, minimum_count), (3045, 1575))

    def test_small_positive_contribution_vectors_and_every_fold_subset(self):
        valid = rejected = 0
        for n in (2, 3, 4):
            seats = list('ABCD'[:n])
            for values in product(range(1, 6), repeat=n):
                contributions = dict(zip(seats, values))
                for bits in range(1 << n):
                    folded = [seat for j, seat in enumerate(seats) if bits & (1 << j)]
                    try:
                        expected = unit_layers(contributions, folded)
                    except ValueError:
                        with self.assertRaises(ValueError):
                            rules.pot_layers(contributions, folded)
                        rejected += 1
                        continue
                    actual = rules.pot_layers(contributions, folded)
                    self.assertEqual(actual, expected, (contributions, folded))
                    self.assertEqual(sum(p['amount'] for p in actual['pots'])
                                     + sum(actual['refunds'].values()), sum(values))
                    self.assertTrue(all(set(p['eligible']).isdisjoint(folded)
                                        for p in actual['pots']))
                    self.assertTrue(set(actual['refunds']).isdisjoint(folded))
                    valid += 1
        self.assertEqual((valid, rejected), (6625, 4475))


if __name__ == '__main__':
    unittest.main()
