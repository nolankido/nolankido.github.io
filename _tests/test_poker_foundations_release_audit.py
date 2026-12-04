"""Negative controls for generated-course parity; fixtures are not a site build."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_release_audit as a

FRAGMENT = ('<section id="pf-l01" data-lesson-id="L01"><h2 id="pf-l01-title">Lesson</h2>'
            '<section class="pf-attempt" id="pf-l01-q-l01-001"><p>Question</p><details>'
            '<summary>Check your explanation</summary><p>Correct explanation</p></details></section>'
            '<details class="pf-recall-check"><summary>Compare your recall</summary><p>Recall</p></details></section>')
ASSETS = [('style','/assets/poker-foundations-progress.css?v=111111111111',False),
          ('script','/assets/poker-foundations-progress.js?v=222222222222',True)]
HTML = ('<!doctype html><html><head><link rel="stylesheet" href="'+ASSETS[0][1]+'">'
        '<script defer src="'+ASSETS[1][1]+'"></script></head><body>'+FRAGMENT+
        '<h2 id="course-first-pass-title">Original lesson</h2></body></html>')


class ParityTests(unittest.TestCase):
    def check(self,html):
        return a.inspect_page(html,{'L01':FRAGMENT},ASSETS,['course-first-pass-title'])

    def test_exact_fragment_and_assets(self):
        result = self.check(HTML)
        self.assertEqual(result['status'],'pass')
        self.assertEqual((result['lessons'],result['questions'],result['recallGuides']),(1,1,1))

    def test_stale_explanation_even_with_same_ids(self):
        self.assertEqual(self.check(HTML.replace('Correct explanation','Old explanation'))['status'],'fail')

    def test_hidden_comment_and_duplicate_anchor(self):
        for changed in (HTML.replace(FRAGMENT,'<!--'+FRAGMENT+'-->'),
                        HTML.replace('</body>', '<p id="pf-l01-title">Duplicate</p></body>')):
            self.assertEqual(self.check(changed)['status'],'fail')

    def test_intact_fragment_in_unavailable_wrapper(self):
        for start, end in [('<div hidden>', '</div>'), ('<template>', '</template>'),
                           ('<div inert>', '</div>'), ('<div aria-hidden="TRUE">', '</div>'),
                           ('<noscript>', '</noscript>')]:
            with self.subTest(wrapper=start):
                changed = HTML.replace(FRAGMENT, start+FRAGMENT+end)
                result = self.check(changed)
                self.assertEqual(result['status'], 'fail')
                self.assertIn('target unavailable in unexpected context: pf-l01', result['issues'])
                self.assertIn('recall disclosure unavailable in unexpected context', result['issues'])

    def test_authored_hidden_control_and_closed_details_are_allowed(self):
        fragment = FRAGMENT.replace('Correct explanation</p>',
                                    'Correct explanation</p><div hidden><input id="pf-control"></div>')
        html = HTML.replace(FRAGMENT, fragment)
        result = a.inspect_page(html, {'L01':fragment}, ASSETS, ['course-first-pass-title'])
        self.assertEqual(result['status'], 'pass')
        # A nested, unrelated hidden/void subtree does not hide following siblings.
        html = html.replace(fragment, '<div hidden><input><br/></div>'+fragment)
        self.assertEqual(a.inspect_page(html, {'L01':fragment}, ASSETS,
                         ['course-first-pass-title'])['status'], 'pass')

    def test_legacy_target_in_unavailable_wrapper(self):
        html = '<div inert><p id="course-progress">Original</p></div>'
        result = a.inspect_page(html, {}, [], ['course-progress'])
        self.assertEqual(result['status'], 'fail')
        self.assertIn('target unavailable in unexpected context: course-progress', result['issues'])

    def test_inactive_asset_is_not_accepted(self):
        script = '<script defer src="'+ASSETS[1][1]+'"></script>'
        for wrapper in ('template', 'noscript'):
            with self.subTest(wrapper=wrapper):
                changed = HTML.replace(script, '<'+wrapper+'>'+script+'</'+wrapper+'>')
                self.assertIn('expanded asset declared in unavailable context', self.check(changed)['issues'])
                self.assertEqual(self.check(changed)['status'], 'fail')

    def test_missing_question_recall_or_original_anchor(self):
        for before,after in [('pf-attempt','old-attempt'),('pf-recall-check','old-recall'),
                             ('id="course-first-pass-title"','id="different"')]:
            self.assertEqual(self.check(HTML.replace(before,after))['status'],'fail')

    def test_asset_hash_duplicate_defer_and_extra(self):
        for changed in (HTML.replace('222222222222','333333333333'),HTML.replace('script defer','script'),
                        HTML.replace('</head>','<script defer src="'+ASSETS[1][1]+'"></script></head>'),
                        HTML.replace('</head>','<script defer src="/assets/poker-foundations-extra.js"></script></head>')):
            self.assertEqual(self.check(changed)['status'],'fail')

    def test_legacy_isolation(self):
        self.assertEqual(a.inspect_page('<p id="course-progress">Original</p>',{},[],['course-progress'])['status'],'pass')
        self.assertEqual(a.inspect_page(HTML,{},[],['course-first-pass-title'])['status'],'fail')

    def test_missing_file_is_not_success(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(a,'page_plan',return_value={'/poker/missing/':({'L01':FRAGMENT},ASSETS,())}):
                result=a.audit(Path(directory))
            self.assertEqual(result['status'],'fail')
            self.assertIn('cannot read generated HTML',result['pages']['/poker/missing/']['issues'][0])
            self.assertFalse(result['publicationApproved'])

    def test_asset_versions_from_actual_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'assets').mkdir()
            for ext in ('css','js'):
                (root/('assets/poker-foundations-progress.'+ext)).write_text(ext,encoding='utf-8')
            first=a.course_assets(root,('progress',))
            (root/'assets/poker-foundations-progress.js').write_text('changed',encoding='utf-8')
            second=a.course_assets(root,('progress',))
            self.assertEqual(first[0],second[0]); self.assertNotEqual(first[1],second[1])


if __name__=='__main__':
    unittest.main()
