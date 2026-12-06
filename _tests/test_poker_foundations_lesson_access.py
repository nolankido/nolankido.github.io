"""Scoped native lesson navigation and accessible-name contracts."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_lesson_access as access


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.tags=[]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag,dict(attrs)))


class LessonAccessTests(unittest.TestCase):
    def test_section_links_match_native_targets_and_optional_sections(self):
        for extra in (False,True):
            for progress in (False,True):
                with self.subTest(extra=extra,progress=progress):
                    html=access.jump_navigation('pf-l09',has_extra=extra,has_progress=progress)
                    tags=Markup(html).tags
                    expected=['idea','worked','practice']+(['extra-practice'] if extra else [])+['misconceptions','recall']+(['progress'] if progress else [])
                    self.assertEqual([a['href'] for t,a in tags if t=='a'],['#pf-l09-'+v for v in expected])
                    self.assertEqual(tags[0],('nav',{'class':'pf-jump','aria-label':'Jump within lesson L09'}))
                    self.assertFalse(any(t in {'script','button','input'} for t,a in tags))

    def test_question_heading_preserves_prompt_and_has_stable_fragment(self):
        html=access.question_open('pf-l09-q-l09-003',3,'What if <x> & "y"?')
        tags=Markup(html).tags
        self.assertEqual(tags[0],('section',{'class':'pf-attempt','id':'pf-l09-q-l09-003','tabindex':'-1'}))
        self.assertEqual(tags[1],('h4',{'id':'pf-l09-q-l09-003-prompt'}))
        self.assertIn('Question 3: What if &lt;x&gt; &amp; &quot;y&quot;?',html)

    def test_feedback_name_references_visible_label_then_question(self):
        html=''.join(access.question_open(f'pf-l09-q-l09-{i:03}',i,'Same wording?')+'<details>'+access.feedback_summary(f'pf-l09-q-l09-{i:03}-prompt')+'</details></section>' for i in range(1,4))
        tags=Markup(html).tags
        ids=[a['id'] for t,a in tags if 'id' in a]
        self.assertEqual(len(ids),len(set(ids)))
        names=[a['aria-labelledby'].split() for t,a in tags if t=='summary']
        self.assertEqual(len(names),3)
        self.assertEqual(len({tuple(n) for n in names}),3)
        self.assertTrue(all(len(n)==2 and all(v in ids for v in n) for n in names))
        self.assertEqual(html.count('Check your explanation'),3)
        self.assertTrue(all('open' not in a for t,a in tags if t=='details'))

    def test_existing_standalone_component_contract(self):
        self.assertEqual(access.feedback_summary(),'<summary>Check your explanation</summary>')

    def test_markup_values_are_escaped(self):
        html=access.question_open('pf-"bad',1,'<script>alert(1)</script>')+access.feedback_summary('pf-"bad-prompt')
        self.assertNotIn('<script>',html)
        self.assertIn('&quot;',html)
        self.assertFalse(any(t=='script' for t,a in Markup(html).tags))

    def test_first_expanded_lesson_returns_to_its_own_dashboard(self):
        home = '/poker/free-poker-learning-path/'
        self.assertEqual(access.previous_destination(None, home=home),
                         (home+'#pf-dashboard', 'Return to expanded learning dashboard'))

    def test_planned_previous_lesson_is_not_a_destination(self):
        home = '/poker/free-poker-learning-path/'
        previous = {'id':'L01', 'status':'planned', 'canonicalPath':None, 'anchor':None}
        self.assertEqual(access.previous_destination(previous, home=home),
                         (home+'#pf-dashboard', 'Return to expanded learning dashboard'))

    def test_previous_pilot_has_exact_fragment_and_specific_label(self):
        previous = {'id':'L09', 'status':'pilot', 'canonicalPath':'/poker/starting-hand-decisions/',
                    'anchor':'pf-l09', 'title':'Minimum raises and all-ins'}
        self.assertEqual(access.previous_destination(previous, home='/poker/free-poker-learning-path/'),
                         ('/poker/starting-hand-decisions/#pf-l09', 'Previous: L09 Minimum raises and all-ins'))


    def test_full_reference_destinations_on_all_six_shared_routes(self):
        shared = {'/poker/'+slug+'/' for slug in ('first-decisions', 'starting-hand-decisions',
                  'first-flop-decisions', 'turn-and-river-decisions', 'ranges-for-beginners',
                  'betting-with-a-purpose')}
        for route in shared:
            with self.subTest(route=route):
                self.assertEqual(access.reference_destination(route, shared_routes=shared),
                                 route+'#lesson-reference')

    def test_reference_adapter_preserves_nonshared_and_already_pinned_links(self):
        route = '/poker/first-decisions/'
        for href in ('/poker/hand-rankings/', '/poker/study/', '/poker/first-decisions-extra/',
                     route+'#best-five', route+'#pf-l01', route+'#lesson-reference',
                     route+'?mode=reference', 'https://example.com'+route, '#lesson-reference'):
            with self.subTest(href=href):
                self.assertEqual(access.reference_destination(href, shared_routes={route}), href)

    def test_reference_adapter_does_not_change_navigation_or_reference_metadata(self):
        route = '/poker/first-decisions/'
        refs = [route, '/poker/hand-rankings/']
        mapped = [access.reference_destination(p, shared_routes={route}) for p in refs]
        self.assertEqual(mapped, [route+'#lesson-reference', refs[1]])
        self.assertEqual(refs, [route, '/poker/hand-rankings/'])
        previous = {'id':'L01', 'status':'pilot', 'canonicalPath':route,
                    'anchor':'pf-l01', 'title':'The objective'}
        self.assertEqual(access.previous_destination(previous, home='/poker/free-poker-learning-path/')[0],
                         route+'#pf-l01')


if __name__=='__main__':unittest.main()
