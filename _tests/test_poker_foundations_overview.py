"""Scoped inventory controls plus full-checkout source/render integration."""
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_overview as overview


class Inventory(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.ids = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a':
            self.links.append(a['href'])


def fixture():
    modules = [{'id': m, 'title': 'Topic '+m} for m in overview.DESCRIPTIONS]
    lessons = [{'id': 'L'+str(i), 'moduleId': m['id'], 'status': 'pilot',
                'canonicalPath': '/poker/example/', 'anchor': 'pf-l'+str(i),
                'practiceIds': ['q'+str(i)]} for i, m in enumerate(modules, 1)]
    bank = {'lessons': [{'id': l['id'], 'questions': [{'id': q} for q in l['practiceIds']]}
                        for l in lessons]}
    return {'modules':modules, 'lessons':lessons}, bank


class OverviewTests(unittest.TestCase):
    def test_counts_derive_from_actual_bank_and_links(self):
        catalog, bank = fixture()
        catalog['lessons'][0]['practiceIds'].append('extra')
        bank['lessons'][0]['questions'].append({'id':'extra'})
        html = overview.render(catalog, bank)
        self.assertIn('6 of 6 expanded lessons authored, with 7 draft practice questions', html)
        self.assertIn('1 of 1 lessons authored; 2 draft practice questions', html)
        self.assertEqual(html.count('1 of 1 lessons authored; 1 draft practice questions'), 5)
        parsed = Inventory(html)
        self.assertEqual(parsed.ids, ['course-expansion-preview','course-expansion-title'])
        self.assertEqual([h for h in parsed.links if h.startswith('/poker/')],
                         ['/poker/example/#pf-l'+str(i) for i in range(1,7)])
        self.assertIn('Teaching review and release validation remain pending.', html)

    def test_planned_lesson_not_counted_or_linked(self):
        catalog, bank = fixture()
        catalog['lessons'][0].update(status='planned', canonicalPath=None, anchor=None, practiceIds=[])
        bank['lessons'].pop(0)
        html = overview.render(catalog, bank)
        self.assertIn('5 of 6 expanded lessons authored, with 5 draft practice questions', html)
        self.assertIn('0 of 1 lessons authored; 0 draft practice questions', html)
        self.assertNotIn('Start Module 1', html)
        self.assertNotIn('/poker/example/#pf-l1', html)

    def test_mismatches_fail_closed(self):
        catalog, bank = fixture()
        for mutation in ('missing', 'duplicate', 'wrong-id', 'unknown-module', 'wrong-roster'):
            c, b = deepcopy(catalog), deepcopy(bank)
            if mutation == 'missing': b['lessons'].pop()
            elif mutation == 'duplicate': b['lessons'].append(b['lessons'][0])
            elif mutation == 'wrong-id': b['lessons'][0]['questions'][0]['id'] = 'wrong'
            elif mutation == 'unknown-module': c['lessons'][0]['moduleId'] = 'M99'
            else: c['modules'].reverse()
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                overview.render(c, b)

    def test_source_marker_single_use_and_preserves_neighbors(self):
        catalog, bank = fixture()
        source = '<p>Before</p>'+overview.MARKER+'<p>After</p>'
        result = overview.insert(source, catalog, bank)
        self.assertEqual(result, '<p>Before</p>'+overview.render(catalog,bank)+'<p>After</p>')
        for invalid in ('<p>Missing</p>', overview.MARKER*2, result+overview.MARKER):
            with self.subTest(source=invalid[:30]), self.assertRaises(ValueError):
                overview.insert(invalid, catalog, bank)

    def test_escapes_title_and_destination(self):
        catalog, bank = fixture()
        catalog['modules'][0]['title'] = '<Topic & review>'
        catalog['lessons'][0]['anchor'] = 'pf-l1"bad'
        html = overview.render(catalog, bank)
        self.assertIn('&lt;Topic &amp; review&gt;', html)
        self.assertIn('pf-l1&quot;bad', html)


class FullCheckoutOverviewTests(unittest.TestCase):
    def test_actual_course_map_and_bank(self):
        import poker_foundations_v2 as pf
        import poker_beginner_path as path
        import poker_foundations_release_audit as audit
        catalog, bank = pf.load(ROOT)
        fragment = overview.render(catalog, bank)
        self.assertIn('30 of 30 expanded lessons authored, with 300 draft practice questions', fragment)
        for n in (70, 60, 45, 50, 30):
            self.assertIn(f'5 of 5 lessons authored; {n} draft practice questions', fragment)
        self.assertEqual(fragment.count('5 of 5 lessons authored; 45 draft practice questions'),2)
        source = (ROOT/'_source/poker/free-poker-learning-path.html').read_text(encoding='utf-8')
        body = path.decorate({'path':pf.HOME}, source, ROOT)
        self.assertEqual(body.count(fragment),1)
        self.assertNotIn(overview.MARKER, body)
        self.assertNotIn('199 draft practice questions', body)
        self.assertEqual(audit.page_plan(ROOT)[pf.HOME][0]['course overview'],fragment)


if __name__ == '__main__':
    unittest.main()
