"""Shared-page assembly parity: exact fragments must stay in their intended layout."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_page_batch as batch
import poker_foundations_release_audit as audit

ROUTE = '/poker/first-decisions/'
MARKER = '<section class="course-first-pass"'
ORIGINAL = MARKER + ' aria-labelledby="course-first-pass-title"><h2 id="course-first-pass-title">Original lesson</h2></section>'


def sample_catalog():
    return {'modules':[{'id':'M01','title':'Learning the Game'}], 'lessons':[
        {'id':ident, 'anchor':'pf-'+ident.lower(), 'moduleId':'M01', 'title':'Topic '+ident,
         'status':'pilot', 'canonicalPath':ROUTE,
         'practiceIds':['q.'+ident.lower()+'.001','q.'+ident.lower()+'.002']}
        for ident in ('L01','L02')]}


def render(catalog, content, card_renderer, progress_renderer):
    lesson = next(l for l in catalog['lessons'] if l['id']==content['id'])
    anchor = lesson['anchor']
    parts = [f'<section id="{anchor}" data-lesson-id="{lesson["id"]}">',
             f'<h2 id="{anchor}-title">Draft lesson</h2>']
    for i, ident in enumerate(lesson['practiceIds']):
        if i==1:
            parts.append('<details class="pf-extra-practice"><summary>Optional questions</summary>')
        q = anchor+'-'+ident.replace('.', '-')
        parts.append(f'<section class="pf-attempt" id="{q}"><h4>Question</h4>'
                     '<details><summary>Check your explanation</summary><p>Answer</p></details></section>')
    parts.append('</details><details class="pf-recall-check"><summary>Compare your recall</summary><p>Recall</p></details></section>')
    return ''.join(parts)


class SharedAssemblyTests(unittest.TestCase):
    def setUp(self):
        self.catalog = sample_catalog()
        lessons = self.catalog['lessons']
        bank = {'lessons':[{'id':l['id']} for l in lessons]}
        self.fragments = {'page paths':batch.route_index(self.catalog, lessons)}
        self.fragments.update({l['id']:render(self.catalog,l,None,None) for l in lessons})
        self.chooser, self.first, self.second = self.fragments.values()
        self.valid = batch.decorate_page({'path':ROUTE}, ORIGINAL, ROOT, None,
                                         legacy_routes={ROUTE}, marker=MARKER,
                                         core_questions={'L01':1,'L02':1},
                                         load=lambda root:(self.catalog,bank), render=render)
        self.assertEqual(self.valid, '\n'.join(self.fragments.values())+'\n'+ORIGINAL)

    def check(self, html):
        return audit.inspect_page(html,self.fragments,[],['course-first-pass-title'])

    def test_real_assembler_order_and_native_optional_feedback_pass(self):
        result = self.check(self.valid)
        self.assertEqual(result['status'],'pass',result)
        self.assertEqual((result['lessons'],result['questions'],result['recallGuides']),(2,4,2))
        self.assertEqual(self.check('<details><summary>Unrelated menu</summary><p>Menu</p></details>'+self.valid)['status'],'pass')

    def test_intact_fragments_in_wrong_positions_are_rejected(self):
        for html in ('\n'.join((self.first,self.second,self.chooser,ORIGINAL)),
                     '\n'.join((self.chooser,ORIGINAL,self.first,self.second)),
                     '\n'.join((ORIGINAL,self.chooser,self.first,self.second)),
                     '\n'.join((self.chooser,self.first,'<p>Unexpected interruption</p>',self.second,ORIGINAL))):
            with self.subTest(html=html[:120]):
                result = self.check(html)
                self.assertEqual(result['status'],'fail')
                self.assertIn('shared lesson batch placement mismatch',result['issues'])

    def test_primary_paths_cannot_be_wrapped_in_disclosures(self):
        for fragment in (self.valid,self.chooser,self.first,ORIGINAL):
            for opener in ('<details>','<details open>'):
                with self.subTest(fragment=fragment[:60],opener=opener):
                    html = self.valid.replace(fragment,opener+'<summary>Path</summary>'+fragment+'</details>',1)
                    result = self.check(html)
                    self.assertEqual(result['status'],'fail')
                    self.assertTrue(any(i.startswith('primary learning target inside disclosure: ') for i in result['issues']),result)

    def test_original_title_must_belong_to_the_original_section(self):
        title = '<h2 id="course-first-pass-title">Original lesson</h2>'
        moved = ORIGINAL.replace(title,'')+title
        result = self.check(self.valid.replace(ORIGINAL,moved))
        self.assertEqual(result['status'],'fail')
        self.assertIn('original short-lesson heading/section mismatch',result['issues'])


    def test_full_reference_target_required_and_outside_disclosures(self):
        reference = '<h2 id="lesson-reference">Full explanation and more examples</h2>'
        def check(html):
            return audit.inspect_page(html,self.fragments,[],
                                      ['course-first-pass-title','lesson-reference'])
        self.assertEqual(check(self.valid+reference)['status'],'pass')
        for html in (self.valid, self.valid+reference+reference,
                     self.valid+'<div hidden>'+reference+'</div>',
                     self.valid+'<details><summary>Reference</summary>'+reference+'</details>'):
            with self.subTest(html=html[-160:]):
                self.assertEqual(check(html)['status'],'fail')
        plan = {ROUTE: (self.fragments, [], ('course-first-pass-title','lesson-reference'))}
        link = '<a href="'+ROUTE+'#lesson-reference">Review the reference</a>'
        # Isolate link resolution from the chooser's independent dashboard link.
        for body, expected in ((reference, []), ('', [
                'unresolved or unavailable course link: '+ROUTE+'#lesson-reference'])):
            checked, problems = audit.course_link_issues({ROUTE:audit.Markup(body+link)}, plan)
            self.assertEqual(checked, 1)
            self.assertEqual(problems[ROUTE], expected)


if __name__ == '__main__':
    unittest.main()
