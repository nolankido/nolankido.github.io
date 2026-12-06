"""Preserve the original practice renderer while improving its six reference links."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import poker_foundations_legacy_nav as nav

LABEL = 'Read the full stage explanation'
REFERENCE = '#lesson-reference'
# Actual ordered unit/repair roster from beginner-practice.json.
REPAIRS = (
    ((0, 'chips-owed'), (0, 'chips-owed'), (0, 'chips-owed')),
    ((1, 'position'), (1, 'position'), (0, 'round-complete')),
    ((2, 'made-and-drawing'), (2, 'made-and-drawing'), (2, 'made-and-drawing')),
    ((2, 'counterfeited'), (0, 'best-five'), (3, 'river-reset')),
    ((4, 'remove-known-cards'), (4, 'known-and-possible'), (4, 'one-reveal')),
    ((5, 'value'), (5, 'bluff'), (5, 'purpose')),
)


def model(route):
    return '<a href="'+route+'">'+LABEL+'</a>'


BEFORE = '\n'.join('<details class="poker-details drill-model" data-drill-model open><summary>Worked example</summary><p>'
                   + model(route) + '</p></details>' + ''.join(
                   '<a data-drill-repair href="'+nav.ROUTES[j]+'#'+anchor+'">Revisit the exact lesson section</a>'
                   for j, anchor in REPAIRS[i]) for i, route in enumerate(nav.ROUTES))


def expected(source):
    for route in nav.ROUTES:
        source = source.replace(model(route), model(route+REFERENCE))
    return source


class PracticeHandoffTests(unittest.TestCase):
    def test_six_models_and_eighteen_exact_repairs(self):
        fixed = nav.pin_practice_references(BEFORE, nav.ROUTES)
        self.assertEqual(fixed, expected(BEFORE))
        self.assertEqual(len(nav.Anchors(fixed).links), 24)
        self.assertEqual([h for h in nav.Anchors(fixed).links if h.endswith(REFERENCE)],
                         [route+REFERENCE for route in nav.ROUTES])
        repairs = [nav.ROUTES[j]+'#'+a for row in REPAIRS for j,a in row]
        self.assertEqual([h for h in nav.Anchors(fixed).links if not h.endswith(REFERENCE)], repairs)

    def test_reversing_only_six_href_changes_recovers_every_byte(self):
        fixed = nav.pin_practice_references(BEFORE, nav.ROUTES)
        for route in nav.ROUTES:
            fixed = fixed.replace(model(route+REFERENCE), model(route))
        self.assertEqual(fixed, BEFORE)

    def test_missing_duplicate_reordered_or_mislabeled_models_fail_closed(self):
        for bad in (BEFORE.replace(model(nav.ROUTES[0]), '', 1),
                    BEFORE+model(nav.ROUTES[0]),
                    BEFORE.replace(model(nav.ROUTES[0]),model(nav.ROUTES[1]),1),
                    BEFORE.replace(LABEL,'Read another page',1)):
            with self.subTest(bad=bad[:160]), self.assertRaisesRegex(ValueError,'practice reference'):
                nav.pin_practice_references(bad, nav.ROUTES)

    def test_wrong_or_already_pinned_destination_is_rejected(self):
        for target in (nav.ROUTES[0]+nav.FIRST, nav.ROUTES[0]+REFERENCE,
                       nav.ROUTES[0]+'#pf-l01','https://example.org/'):
            with self.subTest(target=target),self.assertRaisesRegex(ValueError,'practice reference'):
                nav.pin_practice_references(BEFORE.replace(model(nav.ROUTES[0]),model(target),1),nav.ROUTES)

    def test_comment_or_script_cannot_supply_missing_model(self):
        link = model(nav.ROUTES[0])
        for wrapped in ('<!--'+link+'-->', '<script>'+link+'</script>'):
            with self.subTest(wrapped=wrapped),self.assertRaisesRegex(ValueError,'practice reference'):
                nav.pin_practice_references(BEFORE.replace(link,wrapped,1),nav.ROUTES)

    def test_unrelated_markup_and_unicode_offsets_remain_exact(self):
        prefix = '♠\n<p data-href="'+nav.ROUTES[0]+'">Not a link</p>'
        suffix = '<a href="'+nav.ROUTES[0]+'#pf-l01">Expanded</a>'
        self.assertEqual(nav.pin_practice_references(prefix+BEFORE+suffix,nav.ROUTES),
                         prefix+expected(BEFORE)+suffix)

    def test_duplicate_href_and_extra_bare_link_fail_closed(self):
        link = model(nav.ROUTES[0])
        for bad in (BEFORE.replace(link,link.replace('href=', 'href="/wrong/" href=',1),1),
                    BEFORE+'<a href="'+nav.ROUTES[0]+'">Another link</a>'):
            with self.subTest(bad=bad[:160]),self.assertRaises(ValueError):
                nav.pin_practice_references(bad,nav.ROUTES)


class FullRepositoryPracticeHandoffTests(unittest.TestCase):
    def test_actual_renderer_only_changes_six_model_destinations(self):
        import poker_practice
        data = poker_practice.load(ROOT)
        original = poker_practice.render(ROOT)
        fixed = nav.practice_fragment(ROOT)
        self.assertEqual(fixed, expected(original))
        self.assertEqual(fixed.count('data-drill-model open'),6)
        self.assertEqual(fixed.count('data-drill-case data-answer='),18)
        self.assertEqual(fixed.count('data-drill-repair href='),18)
        self.assertEqual([h for h in nav.Anchors(fixed).links if h.endswith(REFERENCE)],
                         [r+REFERENCE for r in nav.ROUTES])
        self.assertEqual([h for h in nav.Anchors(fixed).links if h in {c['repair'] for u in data['units'] for c in u['cases']}],
                         [c['repair'] for u in data['units'] for c in u['cases']])
        for route in nav.ROUTES:
            fixed = fixed.replace(model(route+REFERENCE),model(route))
        self.assertEqual(fixed, original)


if __name__ == '__main__':
    unittest.main()
