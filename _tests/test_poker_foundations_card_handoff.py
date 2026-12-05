"""Original card-basics handoffs: only the three reviewed anchors may change."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_legacy_nav as nav

FIRST = nav.ROUTES[0]
BEFORE = ('<section id="card-basics"><p class="hand-basics-ready"><strong>Ready for the course?</strong> '
          '<a href="/poker/first-decisions/">Begin lesson 1</a> after these basics and the worked selection below. '
          'The ten changed hands are optional extra practice.</p>'
          '<p><strong>Try one hand, then pause.</strong> <a href="/poker/first-decisions/">Begin lesson 1</a>, '
          'or <a href="#first-hand-practice">follow a guided hand</a> when the actions need more explanation.</p>'
          '<a data-lab-repair href="/poker/first-decisions/#best-five">Review this rule in the full lesson</a>'
          '<p class="hand-foundations-next"><a class="button" href="/poker/first-decisions/">Begin lesson 1</a> '
          '<a href="#beginner-practice">Return to the six-lesson map</a></p></section>')
OLD = 'href="'+FIRST+'">Begin lesson 1</a>'
NEW = 'href="'+FIRST+nav.FIRST+'">Begin original lesson 1</a>'


class CardHandoffTests(unittest.TestCase):
    def test_exact_three_destinations_and_labels(self):
        fixed = nav.pin_card_basics(BEFORE, nav.ROUTES)
        self.assertEqual(fixed, BEFORE.replace(OLD, NEW))
        self.assertEqual(nav.Anchors(fixed).links.count(FIRST+nav.FIRST), 3)
        self.assertNotIn(FIRST, nav.Anchors(fixed).links)
        self.assertEqual(fixed.replace(NEW, OLD), BEFORE)

    def test_all_other_links_and_markup_remain_exact(self):
        fixed = nav.pin_card_basics(BEFORE, nav.ROUTES)
        self.assertEqual([x for x in nav.Anchors(fixed).links if x != FIRST+nav.FIRST],
                         [x for x in nav.Anchors(BEFORE).links if x != FIRST])
        self.assertIn('data-lab-repair href="/poker/first-decisions/#best-five"', fixed)
        self.assertIn('href="#first-hand-practice"', fixed)
        self.assertIn('href="#beginner-practice"', fixed)

    def test_missing_duplicate_or_changed_label_rejected(self):
        for bad in (BEFORE.replace('Begin lesson 1</a>', 'Start here</a>', 1),
                    BEFORE.replace('<a href="'+FIRST+'">Begin lesson 1</a>', '', 1),
                    BEFORE+'<a href="'+FIRST+'">Begin lesson 1</a>'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'card-basics'):
                nav.pin_card_basics(bad, nav.ROUTES)

    def test_wrong_stage_wrong_path_or_pretransformed_rejected(self):
        for target in (nav.ROUTES[1], FIRST+'#pf-l01', FIRST+nav.FIRST, 'https://example.org/', nav.HOME):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, 'card-basics'):
                nav.pin_card_basics(BEFORE.replace('href="'+FIRST+'"', 'href="'+target+'"', 1), nav.ROUTES)

    def test_comment_or_script_cannot_supply_missing_anchor(self):
        link = '<a href="'+FIRST+'">Begin lesson 1</a>'
        for wrapped in ('<!--'+link+'-->', '<script>'+link+'</script>'):
            with self.subTest(wrapped=wrapped), self.assertRaisesRegex(ValueError, 'card-basics'):
                nav.pin_card_basics(BEFORE.replace(link, wrapped, 1), nav.ROUTES)

    def test_unicode_and_extra_non_target_anchors_are_preserved(self):
        source = '♠\n'+BEFORE+'\n<a href="/poker/first-decisions/#pf-l01">Expanded</a>'
        self.assertEqual(nav.pin_card_basics(source, nav.ROUTES), source.replace(OLD, NEW))

    def test_extra_bare_original_route_rejected(self):
        with self.assertRaisesRegex(ValueError, 'card-basics'):
            nav.pin_card_basics(BEFORE+'<a href="'+nav.ROUTES[3]+'">Unexpected</a>', nav.ROUTES)


class FullRepositoryCardHandoffTests(unittest.TestCase):
    def test_real_rendered_card_basics_preserve_all_ten_exercises(self):
        import poker_hand_lab
        original = poker_hand_lab.render(ROOT)
        fixed = nav.pin_card_basics(original, nav.ROUTES)
        self.assertEqual(fixed, original.replace(OLD, NEW))
        self.assertEqual(fixed.replace(NEW, OLD), original)
        self.assertEqual(nav.Anchors(fixed).links.count(FIRST+nav.FIRST), 3)
        self.assertEqual(fixed.count('data-lab-case'), 10)


if __name__ == '__main__':
    unittest.main()
