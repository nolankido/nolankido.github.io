"""Original homepage syllabus links, with the actual committed fragment as a fixture."""
from hashlib import sha1
from html import escape
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_legacy_nav as nav
import poker_foundations_release_audit as audit

# Exact six rows from the unchanged committed poker/index.html, Git blob
# 0944f40ea0be4c6f93707dc0cb1772677c600dab. Not a generated-candidate build.
ROWS = (
    ('Cards, actions and the pot', 'Name your legal actions, count an additional call and build the best five cards.'),
    ('Your starting hand in context', 'Describe position and earlier action before judging two private cards.'),
    ('Your first decisions after the flop', 'Name a made hand and a draw separately, then read the action.'),
    ('The turn, river and showdown', 'Rebuild the best five after each new card and distinguish a call price from a reason to call.'),
    ('Your first range', 'Separate known cards, possible opposing hands and assumptions about their frequency.'),
    ('Betting with a purpose', 'Say which worse hands might call or better hands might fold, and compare betting with checking.'),
)
BEFORE = '<ol class="poker-foundations-syllabus">'+''.join(
    '<li><a href="'+route+'">'+escape(title)+'</a><p>'+escape(goal)+'</p></li>'
    for route,(title,goal) in zip(nav.ROUTES,ROWS))+'</ol>'
EXPECTED = BEFORE
for route in nav.ROUTES:
    EXPECTED = EXPECTED.replace('href="'+route+'"','href="'+route+nav.FIRST+'"')


class HomeSyllabusTests(unittest.TestCase):
    def check(self, html):
        return audit.inspect_page(html, {'original homepage syllabus':EXPECTED}, [], ('foundations-title',))

    def test_actual_archived_six_stage_fragment_and_exact_byte_reversal(self):
        self.assertEqual(sha1(BEFORE.encode()).hexdigest(),'efaf3845e0a2e6e507d865fb73ca81e9da341951')
        fixed = nav.pin_syllabus(BEFORE, nav.ROUTES)
        self.assertEqual(fixed, EXPECTED)
        self.assertEqual(nav.Anchors(fixed).links,[r+nav.FIRST for r in nav.ROUTES])
        self.assertEqual(fixed.replace(nav.FIRST,''),BEFORE)

    def test_preserve_text_and_unrelated_attribute_bytes(self):
        source = BEFORE.replace('<li>','<li data-note="♠ &amp; &lt;">',1)
        source = source.replace('Cards, actions and the pot','Cards, actions &amp; the pot',1)
        self.assertEqual(nav.pin_syllabus(source,nav.ROUTES).replace(nav.FIRST,''),source)

    def test_missing_duplicate_wrong_order_or_wrong_route_fail_closed(self):
        for source in (BEFORE.replace('href="'+nav.ROUTES[0]+'"','',1),
                       BEFORE.replace('</ol>','<li><a href="'+nav.ROUTES[0]+'">Extra</a></li></ol>'),
                       BEFORE.replace(nav.ROUTES[0],nav.ROUTES[1],1), EXPECTED,
                       BEFORE.replace(nav.ROUTES[0],'https://example.org/',1),
                       BEFORE.replace('<ol class="poker-foundations-syllabus">','<div>',1)):
            with self.subTest(source=source[:140]),self.assertRaises(ValueError):
                nav.pin_syllabus(source,nav.ROUTES)

    def test_homepage_parity_requires_visible_native_syllabus(self):
        heading = '<h2 id="foundations-title">Poker Foundations.</h2>'
        valid = heading+EXPECTED
        self.assertEqual(self.check(valid)['status'],'pass')
        for body in (BEFORE, '', EXPECTED+EXPECTED, '<!--'+EXPECTED+'-->',
                     '<div hidden>'+EXPECTED+'</div>', '<template>'+EXPECTED+'</template>',
                     '<details open><summary>Other</summary>'+EXPECTED+'</details>',
                     '<details><summary>Other</summary>'+EXPECTED+'</details>'):
            with self.subTest(body=body[:100]):
                self.assertEqual(self.check(heading+body)['status'],'fail')

    def test_other_site_links_do_not_replace_missing_syllabus(self):
        extra = ''.join('<a href="'+r+nav.FIRST+'">Other</a>' for r in nav.ROUTES)
        html = '<h2 id="foundations-title">Course</h2><!--'+EXPECTED+'-->'+extra
        self.assertEqual(self.check(html)['status'],'fail')
        self.assertEqual(self.check('<h2 id="foundations-title">Course</h2>'+EXPECTED+extra)['status'],'pass')

    def test_all_six_destination_headings_must_resolve_on_their_own_routes(self):
        plan = {'/poker/':({'original homepage syllabus':EXPECTED},[],('foundations-title',))}
        docs = {'/poker/':audit.Markup(EXPECTED)}
        for route in nav.ROUTES:
            plan[route] = ({},[],(nav.FIRST[1:],))
            docs[route] = audit.Markup('<h2 id="'+nav.FIRST[1:]+'">Short lesson</h2>')
        checked, problems = audit.course_link_issues(docs,plan)
        self.assertEqual(checked,6)
        self.assertEqual(problems['/poker/'],[])
        for route in nav.ROUTES:
            changed = dict(docs)
            changed[route] = audit.Markup('')
            self.assertEqual(audit.course_link_issues(changed,plan)[1]['/poker/'],
                             ['unresolved or unavailable course link: '+route+nav.FIRST])


class FullRepositoryHomeSyllabusTests(unittest.TestCase):
    def test_real_renderer_and_adapted_syllabus_preserve_original_bytes(self):
        import poker_course
        original = poker_course.syllabus(ROOT)
        fixed = nav.syllabus_fragment(ROOT)
        self.assertEqual(nav.Anchors(original).links,list(nav.ROUTES))
        self.assertEqual(nav.Anchors(fixed).links,[r+nav.FIRST for r in nav.ROUTES])
        self.assertEqual(fixed.replace(nav.FIRST,''),original)
        self.assertEqual(fixed,nav.pin_syllabus(original,nav.ROUTES))


if __name__ == '__main__':
    unittest.main()
