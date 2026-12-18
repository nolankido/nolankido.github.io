"""A visible course sequence, optional repair tools and the exact predecessor."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import unittest
import html5lib
from test_site import ROOT, build
import poker_course
import poker_finder
import poker_reading
import course_route_history as history
from release_snapshot import git_archive_files, published_snapshot

ROUTE_RELEASE = '515ca7e2fec02ed8177d3e0aa474a7a28fce5dc6'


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
        pages, outputs = published_snapshot(ROUTE_RELEASE)
        self.assertEqual(history.pages(pages), b['pages'])
        self.assertEqual(set(map(str, outputs)), set(b['outputs']))
        for path, text in outputs.items():
            self.assertEqual(sha256(history.before(path, text).encode()).hexdigest(), b['outputs'][str(path)], path)
        files = git_archive_files(ROUTE_RELEASE, ('_source', '_scripts', 'assets', 'downloads'))
        self.assertEqual(set(files), set(b['files']))
        files.update(git_archive_files(ROUTE_RELEASE, b['extras']))
        for path, digest in {**b['files'], **b['extras']}.items():
            self.assertEqual(sha256(history.before(path, files[path])).hexdigest(), digest, path)
        self.assertEqual(history.change()['new_files'],{})
        self.assertEqual(history.change()['new_pages'],{})
        self.assertEqual(history.change()['new_outputs'],{})

    def test_entrance_and_map_expose_the_course_before_all_supporting_tools(self):
        ids=[e.get('id') for e in self.doc.iter() if e.get('id')]
        ordered=['beginner-practice','course-finish','practice-tools','card-basics','first-hand-practice','betting-rehearsal','how-to-use']
        self.assertEqual(sorted(ordered,key=ids.index),ordered)
        for ident in self.baseline['course_anchors']:
            self.assertEqual(ids.count(ident),1,ident)
        # The later river exercises also have published deep links. Preserve every
        # one exactly once when rearranging the entrance and the lesson map.
        added = {
            'course-menu', 'course-visit-plan', 'practice-tools', 'river-practice', 'river-call-self-check', 'river-call-prompt',
            'river-math', 'check-river-call-models', 'river-raise-retry', 'river-raise-retry-prompt',
            'check-river-raise-retry', 'river-break-even-prompt', 'check-river-break-even',
            'plan-river-course-hand-call-comparison-exercise', 'plan-river-price-after-raise-exercise',
            'plan-river-mixed-pot-share-exercise', 'plan-river-weight-a-tie-exercise',
            'plan-river-when-a-tie-folds-exercise',
        }
        self.assertEqual(set(ids) - set(self.baseline['course_anchors']), added)
        self.assertEqual(len(ids), len(set(ids)))
        intro=next(e for e in self.doc.iter('div') if 'course-entry-actions' in e.get('class','').split())
        self.assertLess(self.html.index('course-entry-actions'),self.html.index('class="reader-meta"'))
        primary=next(a for a in intro.iter('a') if a.get('class')=='button')
        self.assertEqual(primary.get('href'),'#first-decisions-start')
        self.assertIn('#card-basics',[a.get('href') for a in intro.iter('a')])
        course=next(e for e in self.doc.iter('section') if e.get('id')=='beginner-practice')
        self.assertEqual([a.get('href') for h in course.iter('h3') for a in h.iter('a')],['/poker/'+slug+'/' for slug,_ in poker_course.LESSONS])
        # Count reader content (including all the feedback), excluding schema and site chrome.
        before_map = self.html.split('<main ', 1)[1].split('id="beginner-practice"', 1)[0]
        self.assertLess(len(re.sub('<[^>]+>', ' ', before_map).split()), 1000)
        self.assertLess(before_map.index('class="course-syllabus"'), before_map.index('id="first-decisions-start"'))

    def test_course_schema_uses_the_visible_lesson_map_and_author(self):
        schemas = [json.loads(script.text) for script in self.doc.iter('script')
                   if script.get('type') == 'application/ld+json']
        self.assertEqual(len(schemas), 1)
        article = schemas[0]
        course = article['mainEntity']
        self.assertEqual(article['@type'], 'Article')
        self.assertEqual(course['@type'], 'Course')
        self.assertEqual(course['name'], 'Poker Foundations')
        self.assertEqual(course['@id'], article['url'] + '#course')
        self.assertEqual(course['url'], article['url'])
        self.assertEqual(course['provider']['@id'], article['author']['@id'])
        self.assertIs(course['isAccessibleForFree'], True)
        lesson_map = next(e for e in self.doc.iter('section') if e.get('id') == 'beginner-practice')
        visible = [(link.get('href'), ''.join(link.itertext()))
                   for heading in lesson_map.iter('h3') for link in heading.iter('a')]
        lessons = course['hasPart']
        self.assertEqual(len(lessons), 6)
        self.assertEqual([lesson['position'] for lesson in lessons], list(range(1, 7)))
        self.assertEqual([(lesson['url'], lesson['name']) for lesson in lessons],
                         [('https://nolankido.com' + href, name) for href, name in visible])

    def test_optional_menu_and_card_basics_provide_real_continuations(self):
        menu=next(e for e in self.doc.iter('section') if e.get('class')=='course-tool-menu')
        choices=next(menu.iter('ul'))
        self.assertEqual([next(li.iter('a')).get('href') for li in choices],['#card-basics','#first-hand-practice','#betting-rehearsal'])
        groups = {el.get('data-extra'): el for el in self.doc.iter('details')
                  if el.get('class') == 'course-extra'}
        self.assertEqual(set(groups), {'goals','paper','review','river','cards','guided','betting','study'})
        for group in groups.values():
            self.assertNotIn('open', group.attrib)
            self.assertTrue(group.findtext('summary').strip())
        for li, key in zip(choices, ('cards','guided','betting'), strict=True):
            link = next(li.iter('a'))
            self.assertTrue(link.text.endswith('?'))
            self.assertIsNotNone(groups[key].find(f'.//*[@id="{link.get("href")[1:]}"]'))
        ready=next(e for e in self.doc.iter('p') if e.get('class')=='hand-basics-ready')
        self.assertEqual(next(ready.iter('a')).get('href'),'/poker/first-decisions/')
        self.assertIn('optional',' '.join(ready.itertext()))
        for name in ['hand-foundations-next','course-practice-return']:
            return_link=next(e for e in self.doc.iter('p') if e.get('class')==name)
            self.assertIn('#beginner-practice',[a.get('href') for a in return_link.iter('a')])

    def test_topics_remain_searchable_but_nested_answers_do_not(self):
        sample = ('<details class="course-extra"><summary>Try a hand</summary>'
                  '<section><h2 id="round">Your turn</h2><p>What is the price?</p>'
                  '<details><summary>Check</summary><h2 id="answer">Answer</h2>'
                  '<p>Six counters</p></details></section></details>')
        self.assertEqual(poker_reading.VisibleHeadings(sample).headings, [('round', 'Your turn')])
        sections = poker_finder.GuideText(sample).sections
        self.assertTrue(any(row['anchor'] == 'round' and 'What is the price?' in row['text']
                            for row in sections))
        self.assertNotIn('Six counters', str(sections))

    def test_exercise_data_scoring_downloads_and_full_lessons_are_unchanged(self):
        b=self.baseline
        released = git_archive_files(ROUTE_RELEASE, b['files'])
        for path,digest in b['files'].items():
            if path.endswith('.js') or path.startswith('downloads/') or path in ['_source/poker/'+slug+'.html' for slug,_ in poker_course.LESSONS] or path in ['_source/poker/beginner-course.json','_source/poker/course-lessons.json','_source/poker/hand-lab.json','_source/poker/round-practice.json','_source/poker/final-hands.json']:
                raw=released[path]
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
