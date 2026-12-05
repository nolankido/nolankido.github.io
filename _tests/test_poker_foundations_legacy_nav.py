"""Original-course navigation must bypass expanded lesson blocks."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_legacy_nav as nav

ROUTES = ['/poker/'+slug+'/' for slug in ('first-decisions', 'starting-hand-decisions',
          'first-flop-decisions', 'turn-and-river-decisions', 'ranges-for-beginners', 'betting-with-a-purpose')]


def a(href):
    return '<a href="'+href+'">Link</a>'


def block(name, links):
    start, end = nav.REGIONS[name]
    return start+''.join(a(h) for h in links)+end


def lesson(i, pinned=False):
    suffix = nav.FIRST if pinned else ''
    following = ROUTES[i+1]+suffix if i+1 < len(ROUTES) else nav.CHECKPOINT
    previous = ROUTES[i-1]+suffix if i else (nav.MAP if pinned else nav.HOME)
    menu = [r+suffix for r in ROUTES if r != ROUTES[i]] + [nav.MAP,
            '/downloads/poker-beginner-study-card.txt','/poker/study/#course-progress']
    return (block('menu',menu) + '<p>Article '+a(ROUTES[0])+'</p>'
            + block('short',[following,'#lesson-reference'])
            + block('stage',[following,previous,nav.MAP])
            + '<section id="pf-l01">'+a(ROUTES[1]+'#pf-l06')+'</section>')


class LegacyNavigationTests(unittest.TestCase):
    def test_all_six_forward_and_backward_destinations(self):
        for i in range(6):
            with self.subTest(stage=i+1):
                raw = lesson(i)
                actual = nav.pin_region(nav.pin_lesson(raw, ROUTES),'menu',ROUTES)
                self.assertEqual(actual,lesson(i,True))
                self.assertEqual(nav.issues(actual,ROUTES[i],ROUTES),[])
                self.assertEqual(nav.pin_lesson(actual,ROUTES),actual)
                self.assertTrue(nav.issues(raw,ROUTES[i],ROUTES))

    def test_home_entry_links(self):
        entry = [ROUTES[0]+'#pf-l01', ROUTES[0], '#pf-dashboard', '/poker/study/#course-progress', '#card-basics']
        raw = block('entry',entry) + block('map',[ROUTES[0]+nav.FIRST]+[r+nav.FIRST for r in ROUTES])
        self.assertEqual(nav.issues(raw,nav.HOME,ROUTES),['original navigation destination mismatch: entry'])
        fixed = nav.pin_region(raw,'entry',ROUTES)
        self.assertEqual(nav.issues(fixed,nav.HOME,ROUTES),[])
        start, end = nav.region(fixed,'entry')
        self.assertEqual(nav.Anchors(fixed[start:end]).links,
                         [ROUTES[0]+'#pf-l01', ROUTES[0]+nav.FIRST, '#pf-dashboard',
                          '/poker/study/#course-progress', '#card-basics'])
        self.assertIn('original navigation destination mismatch: map',nav.issues(fixed.replace(ROUTES[2]+nav.FIRST,ROUTES[2]),nav.HOME,ROUTES))

    def test_home_entry_rejects_confused_start_and_resume_paths(self):
        expected = [ROUTES[0]+'#pf-l01', ROUTES[0]+nav.FIRST, '#pf-dashboard',
                    '/poker/study/#course-progress', '#card-basics']
        course_map = block('map',[ROUTES[0]+nav.FIRST]+[r+nav.FIRST for r in ROUTES])
        self.assertEqual(nav.issues(block('entry',expected)+course_map,nav.HOME,ROUTES),[])
        for bad in ([expected[1],expected[0],*expected[2:]],
                    [ROUTES[0],*expected[1:]],
                    [expected[0],ROUTES[0],*expected[2:]],
                    [*expected[:2],expected[3],*expected[3:]],
                    [*expected[:3],expected[2],expected[4]],
                    expected[:2]+expected[3:]):
            with self.subTest(links=bad):
                self.assertEqual(nav.issues(block('entry',bad)+course_map,nav.HOME,ROUTES),
                                 ['original navigation destination mismatch: entry'])

    def test_map_all_stage_links(self):
        raw = ''.join(a(r) for r in ROUTES)+a(nav.HOME)+a(ROUTES[0]+'#pf-l01')
        fixed = nav.pin_links(raw,ROUTES)
        self.assertEqual(nav.Anchors(fixed).links,[r+nav.FIRST for r in ROUTES]+[nav.MAP,ROUTES[0]+'#pf-l01'])

    def test_only_actual_anchor_href_not_other_markup(self):
        raw = ('é\n<!-- '+a(ROUTES[0])+' --><script>"'+a(ROUTES[0])+'"</script>'
               '<p data-href="'+ROUTES[0]+'">Text</p><a data-note="x > y" href=\''+ROUTES[0]+'\'>Go</a>'
               +a(ROUTES[0]+'#chips-owed')+a('https://example.org'+ROUTES[0])+a(ROUTES[0]+'?x=1'))
        expected = raw.replace("href='"+ROUTES[0]+"'", "href='"+ROUTES[0]+nav.FIRST+"'")
        self.assertEqual(nav.pin_links(raw,ROUTES),expected)

    def test_wrong_expanded_target_or_skipped_stage_rejected(self):
        valid = lesson(0,True)
        for target in (ROUTES[1]+'#pf-l06', ROUTES[2]+nav.FIRST, ROUTES[1]):
            changed = valid.replace(ROUTES[1]+nav.FIRST,target)
            self.assertTrue(nav.issues(changed,ROUTES[0],ROUTES))

    def test_missing_duplicate_and_unclosed_regions(self):
        raw = block('short',[ROUTES[1]])
        for bad in ('',raw+raw,raw.removesuffix('</nav>')):
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                nav.pin_region(bad,'short',ROUTES)
        with self.assertRaises(ValueError):
            nav.pin_links('<a href="'+ROUTES[0]+'" href="x">Bad</a>',ROUTES)

    def test_other_routes_not_subject_to_original_navigation(self):
        self.assertEqual(nav.issues('<p>Other</p>', '/poker/study/', ROUTES),[])


if __name__ == '__main__':
    unittest.main()
