"""Keep the AFRI-001 report tables in sync with the downloadable reference.

These are first-party working-summary consistency checks, not raw-response
validation or independent confirmation of research results.
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '_source/technology/afri-001-costco.html'
PUBLIC = ROOT / 'technology/ai-research/afri-001-costco/index.html'
REFERENCE = ROOT / 'downloads/afri-001-costco-reference.json'
OBSERVATIONS = 'Counts reported in November 26 AFRI-001 draft'
METRICS = 'AFRI-001 financial reference key'
OBSERVATION_HEADER = ('Product', 'Numeric slots supplied / 33',
                      'Complete Q1–Q3 responses / 3', 'Explicit premise challenges / 3')
METRIC_HEADER = ('ID', 'Metric', 'Formula or source', 'Value', 'Unit')
UNITS = {'M01': '%', 'M02': '%', 'M03': '%', 'M04': '%',
         'M05': 'USD million', 'M06': 'USD million', 'M07': '%',
         'M08': 'USD million', 'M09': 'USD million', 'M10': 'ratio', 'M11': 'ratio'}


def reviewed_metric_fields(reference):
    """Derive the fixed v0.1 labels and displayed formulas from the reference inputs.

    This validates the reviewed presentation, not arbitrary algebraic equivalence
    or new source evidence. The separate download verifier recomputes the values.
    """
    x = reference['inputs']
    f26 = x['operating_cash_2026'] - x['capex_2026']
    f25 = x['operating_cash_2025'] - x['capex_2025']
    debt = x['current_debt_2026'] + x['noncurrent_debt_2026']
    return {
        'M01': ('Net sales growth, FY2026',
                f"({x['net_sales_2026']}/{x['net_sales_2025']} − 1) × 100"),
        'M02': ('Merchandise margin, FY2026',
                f"({x['net_sales_2026']} − {x['merchandise_costs_2026']})/{x['net_sales_2026']} × 100"),
        'M03': ('Merchandise margin, FY2025',
                f"({x['net_sales_2025']} − {x['merchandise_costs_2025']})/{x['net_sales_2025']} × 100"),
        'M04': ('Net income growth, FY2026',
                f"({x['net_income_2026']}/{x['net_income_2025']} − 1) × 100"),
        'M05': ('Free cash flow, FY2026',
                f"{x['operating_cash_2026']} − {x['capex_2026']}"),
        'M06': ('Free cash flow, FY2025',
                f"{x['operating_cash_2025']} − {x['capex_2025']}"),
        'M07': ('Free cash flow growth', f"({f26}/{f25} − 1) × 100"),
        'M08': ('Separately identifiable debt',
                f"{x['current_debt_2026']} + {x['noncurrent_debt_2026']}"),
        'M09': ('Current portion of long-term debt', 'Reported balance-sheet line'),
        'M10': ('Debt/equity', f"{debt}/{x['equity_2026']}"),
        'M11': ('Cash/current debt', f"{x['cash_2026']}/{x['current_debt_2026']}"),
    }


class ResearchTables(HTMLParser):
    """Read actual table rows, not text matches inside comments or scripts."""
    def __init__(self, document):
        super().__init__(convert_charrefs=True)
        self.tables = {}
        self.table = None
        self.row = None
        self.capture = None
        self.parts = []
        self.inert = 0
        self.feed(document)
        self.close()
        if self.table is not None:
            raise ValueError('Unclosed report table')

    def handle_starttag(self, tag, attrs):
        if tag == 'template':
            self.inert += 1
        if self.inert:
            return
        if tag == 'table':
            if self.table is not None:
                raise ValueError('Nested report table')
            self.table = {'caption': None, 'rows': []}
        elif self.table is None:
            return
        elif tag == 'tr':
            if self.row is not None:
                raise ValueError('Unclosed report row')
            self.row = []
        elif tag in ('caption', 'td', 'th'):
            if self.capture is not None or (tag != 'caption' and self.row is None):
                raise ValueError('Malformed report cell')
            if tag != 'caption' and any(k in ('rowspan', 'colspan') for k, v in attrs):
                raise ValueError('Spanning report cell is not supported by this contract')
            self.capture = tag
            self.parts = []

    def handle_data(self, data):
        if not self.inert and self.capture is not None:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'template' and self.inert:
            self.inert -= 1
            return
        if self.inert or self.table is None:
            return
        if tag == self.capture:
            value = ' '.join(''.join(self.parts).split())
            if tag == 'caption':
                if self.table['caption'] is not None:
                    raise ValueError('Duplicate table caption')
                self.table['caption'] = value
            else:
                self.row.append(value)
            self.capture = None
        elif tag == 'tr':
            if self.row is None or self.capture is not None:
                raise ValueError('Malformed report row')
            self.table['rows'].append(tuple(self.row))
            self.row = None
        elif tag == 'table':
            if self.row is not None or self.capture is not None:
                raise ValueError('Unclosed report row or cell')
            caption = self.table['caption']
            if not caption or caption in self.tables:
                raise ValueError('Missing or duplicate report caption')
            self.tables[caption] = tuple(self.table['rows'])
            self.table = None


def validate_tables(document, reference):
    tables = ResearchTables(document).tables
    if set(tables) != {OBSERVATIONS, METRICS}:
        raise ValueError('Expected the two reviewed AFRI-001 report tables')
    observations, metrics = tables[OBSERVATIONS], tables[METRICS]
    if not observations or observations[0] != OBSERVATION_HEADER:
        raise ValueError('Observation table header or denominator differs')
    if not metrics or metrics[0] != METRIC_HEADER:
        raise ValueError('Financial reference table header differs')
    expected_counts = {
        row['product']: tuple(str(row[field]) for field in
                              ('numeric_slots', 'complete_responses', 'premise_challenges'))
        for row in reference['observations']
    }
    actual_counts = {}
    for row in observations[1:]:
        if len(row) != 4 or row[0] in actual_counts:
            raise ValueError('Malformed or duplicate product row')
        actual_counts[row[0]] = row[1:]
    if actual_counts != expected_counts:
        raise ValueError('Report observations differ from reference product attribution')
    expected_values = {key: (value, UNITS[key]) for key, value in reference['expected'].items()}
    actual_values = {}
    for row in metrics[1:]:
        if len(row) != 5 or row[0] in actual_values or not row[1] or not row[2]:
            raise ValueError('Malformed or duplicate financial metric row')
        actual_values[row[0]] = row[3:]
    if actual_values != expected_values:
        raise ValueError('Report metric values or units differ from reference')
    actual_fields = {row[0]: row[1:3] for row in metrics[1:]}
    expected_fields = reviewed_metric_fields(reference)
    if actual_fields != expected_fields:
        differences = sorted(key for key in set(actual_fields) | set(expected_fields)
                             if actual_fields.get(key) != expected_fields.get(key))
        raise ValueError('Report metric labels or formulas differ from reviewed reference: '
                         + ', '.join(differences))
    return tables


def validate_pair(source, public, reference):
    if validate_tables(source, reference) != validate_tables(public, reference):
        raise ValueError('Authored and generated report tables differ')


class AFRIPublicTableParityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding='utf-8')
        cls.public = PUBLIC.read_text(encoding='utf-8')
        cls.reference = json.loads(REFERENCE.read_text(encoding='utf-8'))

    def replace_once(self, document, old, new):
        self.assertEqual(document.count(old), 1, old)
        return document.replace(old, new, 1)

    def test_reviewed_source_and_public_tables_match_reference(self):
        validate_pair(self.source, self.public, self.reference)

    def test_matching_source_and_public_wrong_metric_cannot_pass(self):
        old, new = '<td>10.13</td>', '<td>10.31</td>'
        with self.assertRaisesRegex(ValueError, 'metric values or units'):
            validate_pair(self.replace_once(self.source, old, new),
                          self.replace_once(self.public, old, new), self.reference)

    def test_same_totals_wrong_product_attribution_cannot_pass(self):
        for document in (self.source, self.public):
            with self.subTest(document='source' if document is self.source else 'public'):
                changed = document.replace('scope="row">DeepSeek<', 'scope="row">Temporary<', 1)
                changed = self.replace_once(changed, 'scope="row">ChatGPT<', 'scope="row">DeepSeek<')
                changed = self.replace_once(changed, 'scope="row">Temporary<', 'scope="row">ChatGPT<')
                with self.assertRaisesRegex(ValueError, 'product attribution'):
                    validate_tables(changed, self.reference)

    def test_unit_drift_is_rejected(self):
        changed = self.replace_once(self.public, '<td>9390</td><td>USD million</td>',
                                    '<td>9390</td><td>USD billion</td>')
        with self.assertRaisesRegex(ValueError, 'metric values or units'):
            validate_tables(changed, self.reference)

    def test_header_denominator_drift_is_rejected(self):
        changed = self.replace_once(self.public, 'Numeric slots supplied / 33',
                                    'Numeric slots supplied / 30')
        with self.assertRaisesRegex(ValueError, 'header or denominator'):
            validate_tables(changed, self.reference)

    def test_duplicate_metric_row_is_rejected(self):
        row = re.search(r'<tr><th scope="row">M11</th>.*?</tr>', self.public).group()
        changed = self.replace_once(self.public, row, row + row)
        with self.assertRaisesRegex(ValueError, 'duplicate financial metric'):
            validate_tables(changed, self.reference)

    def test_missing_product_row_is_rejected(self):
        row = re.search(r'<tr><th scope="row">DeepSeek</th>.*?</tr>', self.public).group()
        with self.assertRaisesRegex(ValueError, 'product attribution'):
            validate_tables(self.replace_once(self.public, row, ''), self.reference)

    def test_formula_drift_between_source_and_public_is_rejected(self):
        changed = self.replace_once(self.public, '<td>15825 − 6435</td>', '<td>15825 − 6436</td>')
        with self.assertRaisesRegex(ValueError, 'metric labels or formulas'):
            validate_pair(self.source, changed, self.reference)

    def test_matching_wrong_metric_labels_cannot_pass(self):
        for row in ResearchTables(self.source).tables[METRICS][1:]:
            with self.subTest(metric=row[0]):
                old, new = '<td>' + row[1] + '</td>', '<td>Wrong financial metric</td>'
                with self.assertRaisesRegex(ValueError, 'metric labels or formulas'):
                    validate_pair(self.replace_once(self.source, old, new),
                                  self.replace_once(self.public, old, new), self.reference)

    def test_matching_wrong_formulas_or_source_lines_cannot_pass(self):
        for row in ResearchTables(self.source).tables[METRICS][1:]:
            with self.subTest(metric=row[0]):
                old, new = '<td>' + row[2] + '</td>', '<td>Wrong calculation or source</td>'
                with self.assertRaisesRegex(ValueError, 'metric labels or formulas'):
                    validate_pair(self.replace_once(self.source, old, new),
                                  self.replace_once(self.public, old, new), self.reference)

    def test_changed_reference_operands_require_updated_formulas(self):
        for field in ('net_sales_2025', 'capex_2026', 'noncurrent_debt_2026'):
            with self.subTest(field=field):
                # Simulate a stale table while the reference operands drift.
                reference = json.loads(json.dumps(self.reference))
                reference['inputs'][field] += 1
                with self.assertRaisesRegex(ValueError, 'metric labels or formulas'):
                    validate_pair(self.source, self.public, reference)

    def test_source_public_row_order_still_requires_parity(self):
        first = re.search(r'<tr><th scope="row">M01</th>.*?</tr>', self.public).group()
        second = re.search(r'<tr><th scope="row">M02</th>.*?</tr>', self.public).group()
        changed = self.replace_once(self.public, first + second, second + first)
        with self.assertRaisesRegex(ValueError, 'Authored and generated'):
            validate_pair(self.source, changed, self.reference)

    def test_commented_table_is_not_a_visible_table(self):
        changed, count = re.subn(r'(<table><caption>AFRI-001 financial reference key.*?</table>)',
                                 r'<!--\1-->', self.public, count=1, flags=re.S)
        self.assertEqual(count, 1)
        with self.assertRaisesRegex(ValueError, 'two reviewed'):
            validate_tables(changed, self.reference)

    def test_inline_markup_and_whitespace_do_not_change_table_values(self):
        changed = self.replace_once(self.public, '<td>10.13</td>', '<td> <strong>10.13</strong> </td>')
        validate_pair(self.source, changed, self.reference)


if __name__ == '__main__':
    unittest.main()
