"""Source and strict inventory checks for the course-home compatibility repair."""
import ast
from collections import Counter
from copy import deepcopy
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_tests'))
from course_home_contract import (REVIEW_TARGETS, HOME_ORDER, MENU_HREFS,
                                  additions, expected_home_ids, check_menu)


class ReviewMarkup(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.stack = []
        self.review = {}
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        ident = a.get('id')
        if ident:
            self.ids.append(ident)
        if tag == 'a':
            self.links.append((a.get('href'), tuple(x[1] for x in self.stack)))
        if ident in REVIEW_TARGETS:
            self.review[ident] = (tag, a, tuple(self.stack))
        if tag not in {'br', 'hr', 'img', 'input', 'wbr', 'area', 'base', 'col',
                       'embed', 'link', 'meta', 'param', 'source', 'track'}:
            self.stack.append((tag, ident, a))

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def check_review_sections(html):
    parsed = ReviewMarkup(html)
    for section, heading in zip(REVIEW_TARGETS[::2], REVIEW_TARGETS[1::2]):
        for ident in (section, heading):
            if parsed.ids.count(ident) != 1:
                raise ValueError('Missing or duplicate review target: '+ident)
            tag, attrs, ancestors = parsed.review[ident]
            if any(t in {'details','template','noscript'} or 'hidden' in a or 'inert' in a
                   or a.get('aria-hidden','').strip().lower() == 'true'
                   for t, a in [(tag, attrs)]+[(t,a) for t,_,a in ancestors]):
                raise ValueError('Unavailable review target: '+ident)
        if (parsed.review[section][0] != 'section'
                or parsed.review[section][1].get('aria-labelledby') != heading
                or parsed.review[heading][0] != 'h2'
                or section not in [ident for _, ident, _ in parsed.review[heading][2]]):
            raise ValueError('Wrong review heading or section: '+section)
        if not any(href == '/poker/beginner-checkpoint/#course-hand' and section in owners
                   for href, owners in parsed.links):
            raise ValueError('Missing complete-hand checkpoint action: '+section)
    for target, owner in (('#beginner-next-step','beginner-practice'),
                          ('#return-practice','beginner-next-step')):
        if not any(href == target and owner in owners for href, owners in parsed.links):
            raise ValueError('Missing review handoff: '+target)
    ordered = ['beginner-practice', 'beginner-next-step', 'return-practice', 'course-finish']
    if [x for x in parsed.ids if x in ordered] != ordered:
        raise ValueError('Wrong original study section order')
    return parsed


def source_menu():
    # Inspect the actual constant markup, not an invented copy of the menu.
    tree = ast.parse((ROOT/'_scripts/poker_beginner_path.py').read_text(encoding='utf-8'))
    decorate = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name=='decorate')
    assignments = [node for node in decorate.body if isinstance(node,ast.Assign)
                   and any(isinstance(target,ast.Name) and target.id=='tools' for target in node.targets)]
    if len(assignments) != 1:
        raise ValueError('Expected one original optional menu assignment')
    menu = ET.fromstring(ast.literal_eval(assignments[0].value))
    return menu.find('ul')


class HomeContractTests(unittest.TestCase):
    def test_source_preserves_visible_original_review_targets(self):
        source = (ROOT/'_source/poker/beginner-learning-path.html').read_text(encoding='utf-8')
        parsed = check_review_sections(source)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))

    def test_review_mutations_rejected(self):
        source = (ROOT/'_source/poker/beginner-learning-path.html').read_text(encoding='utf-8')
        for bad in (source.replace('id="beginner-next-step"','id="lost"',1),
                    source.replace('id="return-practice-title"','id="lost"',1),
                    source.replace('id="return-practice"','id="return-practice" hidden',1),
                    source.replace('aria-labelledby="return-practice-title"','aria-labelledby="wrong"',1),
                    source.replace('href="#beginner-next-step"','href="#lost"',1),
                    source+'<p id="return-practice">Duplicate</p>',
                    source.replace('href="/poker/beginner-checkpoint/#course-hand"','href="/poker/"')):
            with self.subTest(mutation=bad[:80]), self.assertRaises(ValueError):
                check_review_sections(bad)

    def test_exact_reviewed_new_id_roster(self):
        extra = additions()
        self.assertEqual(len(extra),240)
        self.assertEqual(len(set(extra)),240)
        expected = expected_home_ids(['main',*REVIEW_TARGETS])
        self.assertEqual(len(expected),245)
        for bad in (list(expected)+['pf-unreviewed'], list(expected)+['pf-dashboard'],
                    [x for x in expected if x!='return-practice'],
                    [x for x in expected if x!='pfht-build-12-6']):
            self.assertNotEqual(Counter(bad),expected)
        with self.assertRaises(ValueError):
            expected_home_ids(['pf-dashboard'])

    def test_actual_menu_and_negative_controls(self):
        choices = source_menu()
        ids = Counter((*additions(), 'card-basics', 'first-hand-practice', 'betting-rehearsal'))
        self.assertEqual(check_menu(choices,ids),MENU_HREFS)
        for change in (lambda c:c.remove(c[0]),
                       lambda c:c[0].find('a').set('href','#pf-unreviewed'),
                       lambda c:c[1].find('a').set('href',MENU_HREFS[0]),
                       lambda c:c[0].find('p').clear(),
                       lambda c:c[0].find('a').clear()):
            bad = deepcopy(choices)
            change(bad)
            with self.assertRaises(ValueError):
                check_menu(bad,ids)
        for target, count in (('pf-range-explorer',0),('card-basics',2)):
            bad = ids.copy()
            bad[target] = count
            with self.assertRaises(ValueError):
                check_menu(choices,bad)


if __name__ == '__main__':
    unittest.main()
