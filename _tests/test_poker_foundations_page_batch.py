"""Native page-batch integration contracts, with deterministic in-memory fixtures."""
from html import escape
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_page_batch as batch

ROUTE = '/poker/first-decisions/'
MARKER = '<section class="course-first-pass"'
ORIGINAL = MARKER+'><h2 id="course-first-pass-title">Original</h2></section>'
CORE = {'L01':2, 'L02':1}


def lesson(ident, route=ROUTE, status='pilot'):
    return {'id':ident, 'anchor':'pf-'+ident.lower(), 'canonicalPath':route, 'status':status,
            'practiceIds':[f'q.{ident.lower()}.{i:03}' for i in range(1,4)]}


def markup(meta, progress=None):
    out = [f'<section class="pf-lesson" id="{meta["anchor"]}" data-lesson-id="{meta["id"]}">']
    for i, q in enumerate(meta['practiceIds']):
        if i==CORE[meta['id']]:
            out.append('<details class="pf-extra-practice"><summary>Optional extra practice</summary>')
        anchor = meta['anchor']+'-'+q.replace('.', '-')
        out.append(f'<section class="pf-attempt" id="{anchor}"><h4>{escape(q)}</h4>'
                   '<ol><li>A</li><li>B</li></ol><details><summary>Check your explanation</summary>'
                   '<p>Answer</p></details></section>')
    out.append('</details>')
    if progress:
        out.append(progress(meta))
    out.append('</section>')
    return ''.join(out)


class PageBatchTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {'lessons':[lesson('L01'),lesson('L02'),lesson('L03','/other/')], 'modules':[]}
        self.bank = {'lessons':[{'id':l['id']} for l in self.catalog['lessons']]}
        self.load = Mock(return_value=(self.catalog,self.bank))
        self.render = Mock(side_effect=lambda c,b,card,p: markup(next(l for l in c['lessons'] if l['id']==b['id']),p))
        self.progress = Mock(side_effect=lambda l: '<p>Keep your place: '+l['id']+'</p>')
        self.factory = Mock(return_value=self.progress)

    def decorate(self, body=ORIGINAL, route=ROUTE, **kwargs):
        return batch.decorate_page({'path':route},body,ROOT,lambda cards:'',legacy_routes={ROUTE,'/empty/'},
                                   marker=MARKER,core_questions=CORE,load=self.load,render=self.render,**kwargs)

    def test_one_snapshot_one_factory_and_original_bytes(self):
        result = self.decorate(progress_factory=self.factory)
        self.load.assert_called_once_with(ROOT)
        self.factory.assert_called_once_with(self.catalog)
        self.assertEqual(self.render.call_count,2)
        self.assertEqual(self.progress.call_count,2)
        self.assertTrue(result.endswith(ORIGINAL))
        self.assertEqual(result.count('Check your explanation'),6)
        self.assertIn('Keep your place: L02',result)
        self.assertNotIn('pf-l03',result)

    def test_nonlesson_and_unselected_routes_do_not_build_progress(self):
        self.assertEqual(self.decorate(route='/other/',progress_factory=self.factory),ORIGINAL)
        self.load.assert_not_called()
        self.assertEqual(self.decorate(route='/empty/',progress_factory=self.factory),ORIGINAL)
        self.load.assert_called_once()
        self.factory.assert_not_called()
        self.render.assert_not_called()

    def test_legacy_callback_remains_supported(self):
        result=self.decorate(progress_renderer=self.progress)
        self.assertTrue(result.endswith(ORIGINAL))
        self.assertEqual(self.progress.call_count,2)
        self.factory.assert_not_called()
        with self.assertRaisesRegex(ValueError,'conflicting progress'):
            self.decorate(progress_factory=self.factory,progress_renderer=self.progress)

    def test_missing_duplicate_or_ambiguous_original_marker(self):
        for body in ('<p>Nothing</p>', ORIGINAL+ORIGINAL,
                     ORIGINAL+"<h2 id='course-first-pass-title'>Other</h2>"):
            with self.subTest(body=body),self.assertRaisesRegex(ValueError,'legacy first-pass'):
                self.decorate(body)

    def test_existing_lesson_or_question_id_collision(self):
        for anchor in ('pf-l01','pf-l02-q-l02-003'):
            with self.subTest(anchor=anchor),self.assertRaisesRegex(ValueError,'anchor'):
                self.decorate(ORIGINAL+f"<p id='{anchor}'>Existing</p>")

    def test_duplicate_generated_id_fails_closed(self):
        html=markup(self.catalog['lessons'][0])+markup(self.catalog['lessons'][1])
        html=html.replace('id="pf-l02-q-l02-002"','id="pf-l01-q-l01-001"')
        with self.assertRaisesRegex(ValueError,'duplicate generated'):
            batch.validate_fragment(html,[],self.catalog['lessons'][:2],CORE)

    def test_missing_question_wrong_order_and_optional_boundary(self):
        first,second=self.catalog['lessons'][:2]
        valid=markup(first)+markup(second)
        for invalid in (markup(second)+markup(first),
                        valid.replace('class="pf-attempt" id="pf-l01-q-l01-002"','class="other" id="pf-l01-q-l01-002"'),
                        valid.replace('class="pf-extra-practice"','class="other"',1)):
            with self.subTest(invalid=invalid[:60]),self.assertRaises(ValueError):
                batch.validate_fragment(invalid,[],[first,second],CORE)

    def test_closed_feedback_is_owned_by_each_question(self):
        selected=self.catalog['lessons'][:2]
        valid=''.join(markup(l) for l in selected)
        for invalid in (valid.replace('<details><summary>Check your explanation','<details open><summary>Check your explanation',1),
                        valid.replace('Check your explanation','Other feedback',1),
                        valid.replace('<p>Answer</p>','<p>Answer</p><details><summary>Check your explanation</summary></details>',1),
                        '<details><summary>Check your explanation</summary></details>'+valid,
                        valid+'<script></script>'):
            with self.subTest(invalid=invalid[:60]),self.assertRaises(ValueError):
                batch.validate_fragment(invalid,[],selected,CORE)
        batch.validate_fragment(valid,[],selected,CORE)


if __name__=='__main__':
    unittest.main()
