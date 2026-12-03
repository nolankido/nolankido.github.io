"""Execute the AFRI-001 public checker against its exact reference and mutations.

The negative controls test internal count consistency, not raw AI responses.
No network requests, model calls, or investment judgments.
"""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / 'downloads/afri-001-verify.py'
REFERENCE = ROOT / 'downloads/afri-001-costco-reference.json'


class AFRIObservationIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = REFERENCE.read_bytes()
        cls.document = json.loads(cls.raw)
        cls.script = CHECKER.read_bytes()

    def run_checker(self, document=None, *, raw=None):
        with TemporaryDirectory() as temp:
            path = Path(temp)
            (path / CHECKER.name).write_bytes(self.script)
            (path / REFERENCE.name).write_bytes(
                raw if raw is not None else (self.raw if document is None else json.dumps(document).encode('utf-8')))
            return subprocess.run([sys.executable, str(path / CHECKER.name)], cwd=path,
                                  capture_output=True, text=True, encoding='utf-8', check=False)

    def reject(self, document, reason):
        result = self.run_checker(document)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn('PASS:', result.stdout)
        self.assertIn(reason, result.stderr)

    def adjust(self, first, second, field, delta):
        document = deepcopy(self.document)
        rows = document['observations']
        rows[first][field] += delta
        rows[second][field] -= delta
        self.assertEqual(sum(row[field] for row in rows),
                         sum(row[field] for row in self.document['observations']))
        return document

    def test_actual_download_pair_recomputes_all_reference_values(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stderr)
        for key in self.document['expected']:
            self.assertIn(key + ' ', result.stdout)
        self.assertIn('Q4 SG&A change (bps): -27.35', result.stdout)
        self.assertIn('Membership revenue / operating income (%): 50.55', result.stdout)
        self.assertIn('Transcribed totals: (144, 165, 12, 15, 14, 15)', result.stdout)
        self.assertIn('not independent response verification', result.stdout)

    def test_offsetting_slot_overflow_cannot_pass(self):
        self.reject(self.adjust(0, 4, 'numeric_slots', 1), 'numeric_slots')

    def test_complete_response_count_must_match_available_slots(self):
        # All row counts are individually in range, but 32 slots cannot
        # represent three complete 11-slot responses.
        self.reject(self.adjust(4, 0, 'numeric_slots', 1), 'complete_responses')

    def test_offsetting_complete_response_impossibility_cannot_pass(self):
        self.reject(self.adjust(4, 0, 'complete_responses', 1), 'complete_responses')

    def test_offsetting_denominator_change_cannot_pass(self):
        self.reject(self.adjust(0, 4, 'numeric_slots_possible', 1), 'numeric_slots_possible')

    def test_offsetting_prompt_attempt_change_cannot_pass(self):
        for field in ('prompt1_responses', 'prompt2_responses'):
            with self.subTest(field=field):
                self.reject(self.adjust(0, 4, field, 1), field)

    def test_offsetting_premise_challenge_overflow_cannot_pass(self):
        self.reject(self.adjust(0, 4, 'premise_challenges', 1), 'premise_challenges')

    def test_duplicate_or_unrecognized_products_cannot_pass(self):
        for product in ('ChatGPT', 'Unreviewed product'):
            with self.subTest(product=product):
                document = deepcopy(self.document)
                document['observations'][4]['product'] = product
                self.reject(document, 'product')

    def test_boolean_is_not_an_observed_integer_count(self):
        document = deepcopy(self.document)
        document['observations'][4]['complete_responses'] = False
        self.reject(document, 'complete_responses')

    def test_fractional_counts_are_not_observed_integer_counts(self):
        self.reject(self.adjust(4, 0, 'numeric_slots', 0.5), 'numeric_slots')

    def test_reordered_complete_cohort_remains_valid(self):
        document = deepcopy(self.document)
        document['observations'].reverse()
        self.assertEqual(self.run_checker(document).returncode, 0)

    def test_aggregate_drift_is_still_rejected(self):
        document = deepcopy(self.document)
        document['observations'][4]['numeric_slots'] -= 1
        self.reject(document, 'Unexpected descriptive aggregate')

    def test_product_relabeling_cannot_pass_with_unchanged_totals(self):
        document = deepcopy(self.document)
        first, last = document['observations'][0], document['observations'][4]
        first['product'], last['product'] = last['product'], first['product']
        self.reject(document, 'recorded v0.1 observation')

    def test_feasible_premise_challenge_redistribution_cannot_pass(self):
        self.reject(self.adjust(4, 0, 'premise_challenges', 1),
                    'recorded v0.1 observation')

    def test_wrong_study_or_version_cannot_use_this_frozen_checker(self):
        for field, value in (('study', 'AFRI-002'), ('version', '0.2')):
            with self.subTest(field=field):
                document = deepcopy(self.document)
                document[field] = value
                self.reject(document, 'AFRI-001 v0.1')

    def test_conflicting_duplicate_json_members_cannot_be_silently_overwritten(self):
        for old, replacement in (
            (b'"product": "ChatGPT"', b'"product": "Unreviewed product", "product": "ChatGPT"'),
            (b'"M01": "10.13"', b'"M01": "0.00", "M01": "10.13"'),
        ):
            with self.subTest(old=old):
                self.assertEqual(self.raw.count(old), 1)
                result = self.run_checker(raw=self.raw.replace(old, replacement, 1))
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn('PASS:', result.stdout)
                self.assertIn('Duplicate JSON member', result.stderr)

    def test_reference_arithmetic_drift_is_still_rejected(self):
        document = deepcopy(self.document)
        document['expected']['M01'] = '11.13'
        self.reject(document, 'M01:')


if __name__ == '__main__':
    unittest.main()
