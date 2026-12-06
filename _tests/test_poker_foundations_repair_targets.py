"""Check original practice repairs as route-bound, visible full-article headings."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_release_audit as audit
import poker_foundations_legacy_nav as nav
from test_poker_foundations_practice_handoff import BEFORE, REPAIRS

PRACTICE = '/poker/beginner-practice/'
ROUTES = nav.ROUTES
TARGETS = [ROUTES[j]+'#'+anchor for row in REPAIRS for j,anchor in row]
FRAGMENT = nav.pin_practice_references(BEFORE, ROUTES)


def fixture():
    targets = {r: [] for r in ROUTES}
    for href in TARGETS:
        route, anchor = href.split('#')
        if anchor not in targets[route]:
            targets[route].append(anchor)
    plan = {r: ({}, [], ('lesson-reference',)) for r in ROUTES}
    documents = {r: '<h2 id="lesson-reference">Full article</h2>'+''.join(
        '<h2 id="'+anchor+'">Repair topic</h2>' for anchor in targets[r]) for r in ROUTES}
    plan[PRACTICE] = ({'original practice':FRAGMENT}, [], ())
    documents[PRACTICE] = FRAGMENT
    return targets, plan, documents


class RepairTargetTests(unittest.TestCase):
    def setUp(self):
        self.targets, self.plan, self.documents = fixture()
        audit.add_practice_repair_targets(self.plan, FRAGMENT, ROUTES)

    def test_all_eighteen_occurrences_resolve_to_thirteen_route_bound_headings(self):
        self.assertEqual(len(TARGETS), 18)
        self.assertEqual(len(set(TARGETS)), 13)
        for route in ROUTES:
            self.assertEqual(self.plan[route][2], ('lesson-reference', *self.targets[route]))
        checked, problems = audit.course_link_issues({r:audit.Markup(h) for r,h in self.documents.items()}, self.plan)
        self.assertEqual(checked, 24)  # six full-article links and eighteen repairs
        self.assertTrue(all(not p for p in problems.values()))

    def test_each_missing_duplicate_or_unavailable_repair_fails_link_resolution(self):
        for href in sorted(set(TARGETS)):
            route, anchor = href.split('#')
            heading = '<h2 id="'+anchor+'">Repair topic</h2>'
            for replacement in ('', heading+heading, '<div hidden>'+heading+'</div>'):
                with self.subTest(href=href, replacement=replacement):
                    docs = dict(self.documents)
                    docs[route] = docs[route].replace(heading, replacement)
                    checked, problems = audit.course_link_issues({r:audit.Markup(h) for r,h in docs.items()}, self.plan)
                    self.assertEqual(checked, 24)
                    self.assertEqual(problems[PRACTICE], ['unresolved or unavailable course link: '+href])

    def test_every_repair_requires_a_visible_h2_outside_disclosures(self):
        # Reuse shared-page placement contract without constructing an actual lesson.
        fragments = {'page paths':'<nav id="pf-page-paths"><h2 id="pf-page-paths-title">Paths</h2></nav>'}
        prefix = fragments['page paths']+'\n<section class="course-first-pass"><h2 id="course-first-pass-title">Short</h2></section>'
        for route in ROUTES:
            required = ('course-first-pass-title', *self.plan[route][2])
            valid = prefix+self.documents[route]
            self.assertEqual(audit.inspect_page(valid,fragments,[],required)['status'], 'pass')
            for anchor in self.targets[route]:
                heading = '<h2 id="'+anchor+'">Repair topic</h2>'
                for replacement in (heading.replace('h2','div'), '<details open><summary>Other</summary>'+heading+'</details>',
                                    '<details><summary>Other</summary>'+heading+'</details>'):
                    with self.subTest(route=route, anchor=anchor, replacement=replacement):
                        result = audit.inspect_page(valid.replace(heading,replacement),fragments,[],required)
                        self.assertEqual(result['status'],'fail', result)

    def test_invalid_source_repair_inventory_fails_closed(self):
        link = '<a data-drill-repair href="'+TARGETS[0]+'">Revisit the exact lesson section</a>'
        for changed in (FRAGMENT.replace(link,'',1), FRAGMENT+link,
                        FRAGMENT.replace(link,'<!--'+link+'-->',1),
                        FRAGMENT.replace(TARGETS[0],'/wrong/#chips-owed',1),
                        FRAGMENT.replace(TARGETS[0],ROUTES[0],1),
                        FRAGMENT.replace(TARGETS[0],ROUTES[0]+'?bad=1#chips-owed',1),
                        FRAGMENT.replace(TARGETS[0], 'https://example.org'+TARGETS[0],1)):
            with self.subTest(changed=changed[:120]), self.assertRaisesRegex(ValueError,'practice repair'):
                audit.add_practice_repair_targets(fixture()[1],changed,ROUTES)

    def test_wrong_route_is_not_satisfied_by_an_identical_heading_elsewhere(self):
        docs = dict(self.documents)
        docs[ROUTES[0]] = docs[ROUTES[0]].replace('<h2 id="chips-owed">Repair topic</h2>','')
        docs[ROUTES[1]] += '<h2 id="chips-owed">Repair topic</h2>'
        _, problems = audit.course_link_issues({r:audit.Markup(h) for r,h in docs.items()},self.plan)
        self.assertEqual(problems[PRACTICE], ['unresolved or unavailable course link: '+TARGETS[0]])

    def test_required_targets_come_from_expected_fragment_not_observed_markup(self):
        # Losing a repair from the observed page cannot relax the destination plan.
        self.assertEqual(self.plan[ROUTES[0]][2],('lesson-reference','chips-owed','round-complete','best-five'))
        observed = FRAGMENT.replace('data-drill-repair','data-other')
        result = audit.inspect_page(observed,self.plan[PRACTICE][0],[],())
        self.assertEqual(result['status'],'fail')
        self.assertEqual(self.plan[ROUTES[0]][2],('lesson-reference','chips-owed','round-complete','best-five'))


if __name__ == '__main__':
    unittest.main()
