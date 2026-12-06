"""A visible course sequence, optional repair tools and the exact predecessor."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import unittest
from archived_poker_workflow import before as historical_bytes
import html5lib
from test_site import ROOT, build
import poker_course
import course_route_history as history
from course_home_contract import HOME_ORDER, MENU_HREFS, expected_home_ids, check_menu


class CourseRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs=build.build_outputs()
        cls.html=cls.outputs[build.output_path(poker_course.ROUTE)]
        cls.doc=html5lib.parse(cls.html,namespaceHTMLElements=False)
        cls.baseline=json.loads((ROOT/'_tests/course-route-baseline.json').read_text())

    def test_exact_published_predecessor_and_inventory_survive_the_reviewed_change(self):
        b=self.baseline
        self.assertEqual((b['commit'],len(b['pages']),len(b['outputs']),len(b['files'])),('2e9f369d57be882cc9ffbaf983056af3f4d1e07e',193,221,480))
        self.assertEqual(history.pages(build.public_pages()),b['pages'])
        restored=history.outputs(self.outputs)
        self.assertEqual(set(map(str,restored)),set(b['outputs']))
        for path,text in restored.items():
            self.assertEqual(sha256(text.encode()).hexdigest(),b['outputs'][str(path)],str(path))
        for path,digest in {**b['files'],**b['extras']}.items():
            self.assertEqual(sha256(historical_bytes(ROOT, path, b['commit'], history.before)).hexdigest(),digest,path)
        actual={p.relative_to(ROOT).as_posix() for d in ['_source','_scripts','assets','downloads'] for p in (ROOT/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts}
        self.assertEqual(history.files(actual),set(b['files']))
        self.assertEqual(history.change()['new_files'],{})
        self.assertEqual(history.change()['new_pages'],{})
        self.assertEqual(history.change()['new_outputs'],{})

    def test_entrance_and_map_expose_the_course_before_all_supporting_tools(self):
        ids=[e.get('id') for e in self.doc.iter() if e.get('id')]
        self.assertEqual(Counter(ids),expected_home_ids(self.baseline['course_anchors']))
        self.assertEqual(sorted(HOME_ORDER,key=ids.index),list(HOME_ORDER))
        intro=next(e for e in self.doc.iter('div') if 'course-entry-actions' in e.get('class','').split())
        self.assertLess(self.html.index('course-entry-actions'),self.html.index('class="reader-meta"'))
        primary=next(a for a in intro.iter('a') if a.get('class')=='button')
        self.assertEqual(primary.get('href'),'/poker/first-decisions/#pf-l01')
        self.assertIn('Start expanded draft course',''.join(primary.itertext()))
        self.assertEqual([a.get('href') for a in intro.iter('a')],
                         ['/poker/first-decisions/#pf-l01','/poker/first-decisions/#course-first-pass-title',
                          '#pf-dashboard','/poker/study/#course-progress','#card-basics'])
        course=next(e for e in self.doc.iter('section') if e.get('id')=='beginner-practice')
        self.assertEqual([a.get('href') for h in course.iter('h3') for a in h.iter('a')],['/poker/'+slug+'/#course-first-pass-title' for slug,_ in poker_course.LESSONS])
        # The expanded dashboard is now the first course map. Keep the original
        # introduction budget before the first learning path, not both maps.
        self.assertLess(len(re.sub('<[^>]+>',' ',self.html.split('id="pf-dashboard"')[0]).split()),1000)

    def test_optional_menu_and_card_basics_provide_real_continuations(self):
        menu=next(e for e in self.doc.iter('section') if e.get('class')=='course-tool-menu')
        choices=next(menu.iter('ul'))
        ids=Counter(e.get('id') for e in self.doc.iter() if e.get('id'))
        self.assertEqual(check_menu(choices,ids),MENU_HREFS)
        ready=next(e for e in self.doc.iter('p') if e.get('class')=='hand-basics-ready')
        self.assertEqual(next(ready.iter('a')).get('href'),'/poker/first-decisions/#course-first-pass-title')
        card_basics=next(e for e in self.doc.iter('section') if e.get('id')=='card-basics')
        starts=[a for a in card_basics.iter('a') if ''.join(a.itertext())=='Begin original lesson 1']
        self.assertEqual([a.get('href') for a in starts],['/poker/first-decisions/#course-first-pass-title']*3)
        self.assertFalse(any(a.get('href')=='/poker/first-decisions/' for a in card_basics.iter('a')))
        self.assertIn('optional',' '.join(ready.itertext()))
        for name in ['hand-foundations-next','course-practice-return']:
            return_link=next(e for e in self.doc.iter('p') if e.get('class')==name)
            self.assertIn('#beginner-practice',[a.get('href') for a in return_link.iter('a')])

    def test_exercise_data_scoring_downloads_and_full_lessons_are_unchanged(self):
        b=self.baseline
        for path,digest in b['files'].items():
            if path.endswith('.js') or path.startswith('downloads/') or path in ['_source/poker/'+slug+'.html' for slug,_ in poker_course.LESSONS] or path in ['_source/poker/beginner-course.json','_source/poker/course-lessons.json','_source/poker/hand-lab.json','_source/poker/round-practice.json','_source/poker/final-hands.json']:
                raw=(ROOT/path).read_bytes()
                if path=='assets/poker-hand-lab.js':
                    previous=history.before(path,raw)
                    self.assertEqual(sha256(previous).hexdigest(),digest,path)
                    marker=b"  restart.addEventListener('click'"
                    self.assertEqual(raw.split(marker)[0],previous.split(marker)[0])
                    self.assertEqual(history.before(path,raw+b'\n// Unreviewed change'),raw+b'\n// Unreviewed change')
                else:self.assertEqual(sha256(history.before(path,raw)).hexdigest(),digest,path)
        self.assertEqual(self.html.count('data-lab-case'),10)
        self.assertEqual(self.html.count('data-course-scene '),6)
        self.assertNotIn('<form',self.html)
        changed=self.html+'Unreviewed change'
        self.assertEqual(history.before('poker/free-poker-learning-path/index.html',changed),changed)
        raw=(ROOT/'_scripts/poker_hand_lab.py').read_bytes()+b'\n# Unreviewed change'
        self.assertEqual(history.before('_scripts/poker_hand_lab.py',raw),raw)
        pages=deepcopy(build.public_pages());next(p for p in pages if p['path']==poker_course.ROUTE)['description']+='Unreviewed claim'
        self.assertNotEqual(history.pages(pages),b['pages'])


if __name__=='__main__':unittest.main()
