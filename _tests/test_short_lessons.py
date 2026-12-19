"""Check learning tasks against independent cards and the exact prior release."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import shutil
import unittest
import html5lib
from test_site import ROOT, build
from poker_release_checks import check_release, check_current_scripts
from test_viewer_guides import best
import poker_course
import poker_lessons
import poker_finder
import search_sections
import short_lessons_history as history
from release_snapshot import git_bytes


RELEASE = 'b55e003f43f48289ab791683ac7d1583eb79451e'


class ShortLessonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.slugs = [slug for slug, _ in poker_course.LESSONS]
        cls.lessons = poker_lessons.load(ROOT, cls.slugs)
        cls.outputs = build.build_outputs()
        cls.baseline = json.loads((ROOT / '_tests/short-lessons-baseline.json').read_text())

    def test_exact_prior_release_and_inventory_survive_only_the_reviewed_delta(self):
        b = self.baseline
        self.assertEqual((b['commit'], len(b['pages']), len(b['outputs']), len(b['files'])), ('bf9a4ae8a4f6afb173ce309bd18a954718db1eca', 193, 221, 476))
        check_release(self, RELEASE, history, b)
        self.assertEqual(set(history.change()['new_files']), {poker_lessons.DATA, '_scripts/poker_lessons.py'})
        self.assertEqual(history.change()['new_pages'], {})
        self.assertEqual(history.change()['new_outputs'], {})

    def test_history_does_not_conceal_unreviewed_content(self):
        for path in ['_scripts/poker_course.py', 'assets/poker-course.css', 'poker/first-decisions/index.html', 'downloads/poker-beginner-study-card.txt']:
            modified = (ROOT / path).read_bytes() + b'Unreviewed change'
            self.assertEqual(history.before(path, modified), modified)
        pages = deepcopy(build.public_pages())
        next(p for p in pages if p['path'] == '/poker/first-decisions/')['description'] += 'Unreviewed change'
        self.assertNotEqual(history.pages(pages), self.baseline['pages'])

    def test_six_native_lessons_offer_a_model_attempt_repair_and_continuation(self):
        for index, lesson in enumerate(self.lessons):
            source = self.outputs[Path('poker') / lesson['slug'] / 'index.html']
            doc = html5lib.parse(source, namespaceHTMLElements=False)
            first = next(e for e in doc.iter('section') if e.get('class') == 'course-first-pass')
            terms = first.find('details[@id="course-lesson-terms"]')
            self.assertNotIn('open', terms.attrib)
            self.assertEqual(terms.get('data-reading-optional'), 'true')
            self.assertEqual([e.text for e in terms.findall('div/dl/dt/strong')], list(lesson['terms']))
            self.assertEqual([e.text for e in terms.findall('div/dl/dd')], list(lesson['terms'].values()))
            self.assertNotIn(lesson['attempt']['prompt'], ''.join(terms.itertext()))
            ids = [e.get('id') for e in first.iter()]
            self.assertLess(ids.index('course-lesson-model'), ids.index('course-lesson-try'))
            self.assertLess(ids.index('course-lesson-try'), ids.index('course-lesson-answer'))
            answer = next(e for e in first.iter('details') if e.get('id') == 'course-lesson-answer')
            self.assertNotIn('open', answer.attrib)
            self.assertIn(lesson['attempt']['prompt'], ''.join(first.itertext()))
            self.assertIn(lesson['attempt']['repair'], [a.get('href') for a in answer.iter('a')])
            nav = next(e for e in first.iter('nav') if e.get('class') == 'course-lesson-next')
            expected = '/poker/' + self.slugs[index + 1] + '/#course-first-pass-title' if index < 5 else '/poker/beginner-checkpoint/#course-hand'
            self.assertEqual(next(nav.iter('a')).get('href'), expected)
            self.assertNotIn('#lesson-reference', [a.get('href') for a in nav.iter('a')])
            extra = first.find('details[@class="poker-details course-lesson-options"]')
            self.assertNotIn('open', extra.attrib)
            self.assertIn('Optional', extra.find('summary').text)
            self.assertIsNotNone(extra.find('.//a[@href="#lesson-reference"]'))
            self.assertIn('href="#course-lesson-try"', source.split('id="lesson-reference"', 1)[1])
            self.assertFalse(list(first.iter('input')) + list(first.iter('textarea')))
            path = '_source/poker/' + lesson['slug'] + '.html'
            # The reference lessons were edited after the original short-lesson release.
            # Verify both snapshots and retain the anchors from each version.
            original = git_bytes(self.baseline['commit'], path)
            self.assertEqual(sha256(original).hexdigest(), self.baseline['files'][path])
            prior = git_bytes('6fdd18e5e45c105e25904e36c3314b57df2ba1b7', path)
            self.assertEqual((ROOT / path).read_bytes(), prior)
            for anchor in set(re.findall(r'\bid="([^"]+)"', original.decode() + prior.decode())):
                self.assertEqual(source.count('id="' + anchor + '"'), 1)
            self.assertLess(source.index('id="course-lesson-try"'), source.index('id="lesson-reference"'))

    def test_turn_and_river_use_the_best_five_from_the_worked_flop(self):
        doc = html5lib.parse(self.outputs[Path('poker/first-decisions/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-best-five"]')
        self.assertTrue(all('open' not in item.attrib for item in panel.iter('details')))
        private, flop = [group['values'] for group in self.lessons[0]['worked']['cards']]
        turn = flop + ['8s']
        river = turn + ['8c']
        opponent = ['Qd', 'Tc']
        self.assertEqual(len(set(private + opponent + river)), 9)
        compare = doc.find('.//section[@id="course-compare"]')
        def read(row):
            suits = dict(zip('♠♥♦♣', 'shdc'))
            return [text[0] + suits[text[-1]] for text in (''.join(c.itertext()) for c in row)]
        groups = [read(row) for row in panel.findall('.//span[@class="viewer-cards"]')]
        self.assertEqual([groups[0], groups[1], groups[4]], [private, turn, river])
        first = [read(row) for row in compare.findall('.//span[@class="viewer-cards"]')]
        for board, rows, expected in [
                (flop, first, [(1, 12, 11, 8, 3), (1, 12, 10, 8, 3)]),
                (turn, groups[2:4], [(2, 12, 8, 11), (2, 12, 8, 10)]),
                (river, groups[5:], [(6, 8, 12), (6, 8, 12)])]:
            for holding, hand, rank in zip([private, opponent], rows, expected, strict=True):
                self.assertEqual(len(hand), 5)
                self.assertEqual(len(set(hand)), 5)
                self.assertTrue(set(hand) <= set(holding + board))
                self.assertEqual(best(holding + board), rank)
                self.assertEqual(best(hand), rank)

    def test_lesson_one_rank_examples_run_from_royal_flush_to_high_card(self):
        doc = html5lib.parse(self.outputs[Path('poker/first-decisions/index.html')], namespaceHTMLElements=False)
        guide = doc.find('.//details[@id="course-ranks"]')
        self.assertNotIn('open', guide.attrib)
        rows = guide.findall('div/ol/li')
        hands = [row.get('data-rank-cards').split() for row in rows]
        self.assertEqual([best(hand)[0] for hand in hands], [8, 8, 7, 6, 5, 4, 3, 2, 1, 0])
        self.assertEqual(best(hands[0]), (8, 14))
        self.assertGreater(best(hands[0]), best(hands[1]))
        for row, hand in zip(rows, hands, strict=True):
            self.assertEqual([''.join(c.itertext()).replace('10', 'T') for c in row.find('span')],
                             [c[0] + dict(s='♠', h='♥', d='♦', c='♣')[c[1]] for c in hand])

    def test_button_call_credit_and_flop_order_after_the_small_blind_folds(self):
        table = self.lessons[1]['worked']['table']
        self.assertEqual((table['hero'], table['folded']), (3, [0, 1, 2]))
        first_call = max(table['paid']) - table['paid'][table['hero']]
        doc = html5lib.parse(self.outputs[Path('poker/starting-hand-decisions/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-action-practice"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertTrue(all('open' not in item.attrib for item in panel.iter('details')))
        diagrams = panel.findall('.//figure')
        for diagram, pot, actor, payments in zip(diagrams, [5, 5, 11], [5, 5, 3],
                [[0, 0, 0, 2, 1, 2], [0] * 6, [0, 0, 0, 2, 1, 8]], strict=True):
            self.assertEqual(diagram.findtext('div/span/b'), f'Pot · {pot} chips')
            rows = diagram.findall('div/ol/li')
            self.assertEqual([len(row.findall('.//i')) for row in rows], payments)
            self.assertIn('is-acting', rows[actor].get('class'))
            self.assertIn('is-folded', rows[4].get('class'))
        check, raise_to_eight = panel.findall('div/section')
        live = [seat for seat in [4, 5, 0, 1, 2, 3] if seat not in table['folded'] + [4]]
        self.assertEqual(live, [5, 3])
        for branch, answer in [(check, 'The big blind'), (raise_to_eight, f'{8 - first_call} chips')]:
            self.assertEqual([d.findtext('summary') for d in branch.findall('details')
                              if d.find('div/p/strong') is not None], [answer])

    def test_draw_practice_uses_three_independent_turns_and_the_best_five(self):
        doc = html5lib.parse(self.outputs[Path('poker/first-flop-decisions/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-draw-practice"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertTrue(all('open' not in elem.attrib for elem in panel.iter('details')))
        known = [card for group in self.lessons[2]['worked']['cards'] for card in group['values']]
        cases = [('9d', 'One pair · Tens', 1, 4), ('9h', 'Ace-high flush', 5, 5),
                 ('Ts', 'Three of a kind · Tens', 3, 4)]
        suits = dict(zip('♠♥♦♣', 'shdc'))

        def read_cards(row):
            return [card.text + suits[card.findtext('small')] for card in row.findall('span/span')]

        for choice, (turn, label, category, hearts) in zip(panel.findall('div/details'), cases, strict=True):
            self.assertEqual(read_cards(choice.find('summary/span/span')), [turn])
            self.assertEqual(choice.findtext('div/strong'), label)
            pool = known + [turn]
            self.assertEqual(len(set(pool)), 6)
            self.assertEqual(sum(c.endswith('h') for c in pool), hearts)
            hand = read_cards(choice.find('div/span'))
            self.assertEqual(len(set(hand)), 5)
            self.assertTrue(set(hand) <= set(pool))
            self.assertEqual(best(hand), best(pool))
            self.assertEqual(best(hand)[0], category)

    def test_chip_groups_and_break_even_examples_balance(self):
        doc = html5lib.parse(self.outputs[Path('poker/turn-and-river-decisions/index.html')], namespaceHTMLElements=False)
        for panel, start in [(doc.find('.//section[@class="course-lesson-model"]'), 24),
                             (doc.find('.//details[@id="course-lesson-answer"]'), 36)]:
            figure = panel.find('.//figure[@class="call-price"]')
            rows = figure.findall('ol/li')
            for row, amount in zip(rows, [start, start + 12, start + 24], strict=True):
                stacks = row.findall('span[@class="call-groups"]/span')
                self.assertEqual([len(g.findall('i')) for g in stacks], [12] * (amount // 12))
            self.assertEqual(len(figure.findall('.//span[@class="call-stack your-call"]')), 1)
            final = start + 24
            self.assertIn(f'12 ÷ {final} = {1200 // final}%', ''.join(figure.itertext()))
            example = panel.find('.//details[@class="break-even-example"]')
            self.assertNotIn('open', example.attrib)
            outcomes = [int(x.text.replace('−', '-')) for x in example.findall('.//span[@class="call-outcomes"]/span')]
            self.assertEqual(outcomes, [final - 12] + [-12] * (final // 12 - 1))
            self.assertEqual(sum(outcomes), 0)
        for invalid in [(24, 0), (25, 12), (12, 12)]:
            with self.assertRaises(ValueError):
                poker_lessons.river_chip_steps(*invalid)

    def test_river_prices_include_the_call_once_in_each_final_pot(self):
        doc = html5lib.parse(self.outputs[Path('poker/turn-and-river-decisions/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-price-practice"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertTrue(all('open' not in item.attrib for item in panel.iter('details')))
        shares = [('16⅔%', Fraction(1, 6)), ('25%', Fraction(1, 4)), ('33⅓%', Fraction(1, 3))]
        for choice, bet, (label, share) in zip(panel.findall('div/details'), [6, 12, 24], shares, strict=True):
            self.assertEqual(choice.findtext('summary'), f'Opponent bets {bet} chips')
            blocks = [int(cell.text) for cell in choice.findall('div/div/span')]
            self.assertEqual(sum(blocks[:-1]), 24 + bet)
            self.assertEqual(set(blocks), {bet})
            self.assertEqual(Fraction(bet, sum(blocks)), share)
            self.assertEqual(choice.find('div/strong/br').tail, f'{bet} ÷ {sum(blocks)} = {label}')
            self.assertEqual((24 + bet) - (len(blocks) - 1) * bet, 0)

    def test_all_changed_hands_and_draws_match_an_independent_ranker(self):
        expectations = {
            0: [(1, 12, 11, 8, 3), (1, 12, 11, 9, 5)],
            2: [(1, 10, 14, 7, 2), (1, 13, 12, 8, 3)],
            3: [(1, 11, 10, 8, 5), (1, 12, 11, 9, 6)],
            4: [(1, 10, 14, 8, 5), (1, 12, 13, 9, 6)],
            5: [(1, 10, 11, 8, 5), (1, 9, 11, 8, 7)]
        }
        for index, ranks in expectations.items():
            for case, expected in zip([self.lessons[index]['worked'], self.lessons[index]['attempt']], ranks):
                self.assertEqual(best([c for g in case['cards'] for c in g['values']]), expected, index)
        for index in [2, 3]:
            for key, suit in [('worked', 'h'), ('attempt', 's')]:
                known = [c for g in self.lessons[index][key]['cards'] for c in g['values']]
                self.assertEqual(sum(c[1] == suit for c in known), 4)

    def test_bet_practice_compares_net_stack_changes_to_checking(self):
        doc = html5lib.parse(self.outputs[Path('poker/betting-with-a-purpose/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-bet-practice"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertTrue(all('open' not in item.attrib for item in panel.iter('details')))
        private, board = [g['values'] for g in self.lessons[5]['worked']['cards']]
        suits = dict(zip('♠♥♦♣', 'shdc'))
        for group, name, ahead in zip(panel.findall('div/section'), ['Nines', 'Queens'], [True, False], strict=True):
            holding = [c.text + suits[c.findtext('small')] for c in group.findall('span/span/span')]
            self.assertEqual(len(set(private + board + holding)), 9)
            self.assertEqual(best(private + board) > best(holding + board), ahead)
            outcomes = {d.findtext('summary'): d for d in group.findall('details')}
            self.assertEqual(set(outcomes), {name + ' call', name + ' fold'})
            for label, outcome in outcomes.items():
                check, bet = [int(v.text) for v in outcome.findall('div/dl/div/dd')]
                self.assertEqual(check, 12 if ahead else 0)
                payout = 16 if label.endswith('fold') else (20 if ahead else 0)
                self.assertEqual(bet, payout - 4)
        self.assertIn('no assigned probabilities', panel.findtext('div/details/div/p'))

    def test_range_practice_checks_card_conflicts_and_each_showdown(self):
        doc = html5lib.parse(self.outputs[Path('poker/ranges-for-beginners/index.html')], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-range-practice"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertTrue(all('open' not in item.attrib for item in panel.iter('details')))
        private, board = [g['values'] for g in self.lessons[4]['worked']['cards']]
        hero = best(private + board)
        suits = dict(zip('♠♥♦♣', 'shdc'))

        def read_cards(row):
            return [c.text + suits[c.findtext('small')] for c in row.findall('span/span')]

        choices = panel.findall('div/details')
        self.assertEqual(len(choices), 5)
        results = []
        for choice in choices[:-1]:
            holding = read_cards(choice.find('summary/span'))
            self.assertEqual(len(set(holding)), 2)
            shown = choice.find('div/span')
            if set(holding) & set(private + board):
                self.assertIsNone(shown)
                result = 'Impossible'
            else:
                hand = read_cards(shown)
                self.assertEqual(len(set(hand)), 5)
                self.assertTrue(set(hand) <= set(holding + board))
                opponent = best(holding + board)
                self.assertEqual(best(hand), opponent)
                result = 'You win' if hero > opponent else 'You lose' if hero < opponent else 'You split the pot'
            self.assertEqual(choice.findtext('div/strong'), result)
            results.append(result)
        self.assertEqual(results, ['Impossible', 'You lose', 'You win', 'You split the pot'])
        self.assertIn('one-in-three', choices[-1].findtext('div/p'))

    def test_range_candidates_separate_impossible_legal_and_stronger(self):
        for key in ['worked', 'attempt']:
            case = self.lessons[4][key]
            hero, board = [g['values'] for g in case['cards']]
            legal = [not (set(c['values']) & set(hero + board)) for c in case['candidates']]
            self.assertEqual(legal, [False, True, True])
            stronger = [best(c['values'] + board) > best(hero + board) for c in case['candidates'][1:]]
            self.assertEqual(stronger, [False, True] if key == 'worked' else [True, False])
        for key in ['worked', 'attempt']:
            case = self.lessons[5][key]
            hero, board = [g['values'] for g in case['cards']]
            weak, strong = [c['values'] for c in case['candidates']]
            for candidate in [weak, strong]:
                self.assertFalse(set(candidate) & set(hero + board))
            self.assertLess(best(weak + board), best(hero + board))
            self.assertGreater(best(strong + board), best(hero + board))

    def test_visit_checks_pair_skills_and_keep_solutions_private(self):
        finder = self.outputs[Path('poker/find/index.html')]
        for index, lesson in enumerate(self.lessons):
            source = self.outputs[Path('poker') / lesson['slug'] / 'index.html']
            doc = html5lib.parse(source, namespaceHTMLElements=False)
            panel = doc.find('.//details[@id="course-visit-check"]')
            if index % 2 == 0:
                self.assertIsNone(panel)
                continue
            self.assertNotIn('open', panel.attrib)
            self.assertEqual(panel.get('data-reading-optional'), 'true')
            for n, (part, answer) in enumerate(zip(lesson['visit_check']['parts'], panel.findall('div/details'), strict=True)):
                self.assertIn(part['prompt'], ''.join(panel.itertext()))
                self.assertNotIn('open', answer.attrib)
                self.assertEqual(answer.findtext('div/p'), part['answer'])
                self.assertNotIn(part['answer'], finder)
                self.assertEqual(answer.find('.//a').get('href'), '/poker/' + self.slugs[index-1+n] + '/#course-lesson-model')
        seat, river, purpose = [l['visit_check'] for l in self.lessons[1::2]]
        self.assertIn(f'{5-1} more counters', seat['parts'][0]['answer'])
        self.assertIn('big blind', seat['parts'][1]['answer'])
        cards = [c for g in river['cards'] for c in g['values']]
        self.assertEqual(sum(c.endswith('h') for c in cards[:5]), 4)
        self.assertEqual(best(cards), (1, 8, 14, 13, 11))
        self.assertIn(f'{15/(30+15+15):.0%}', river['parts'][1]['answer'])
        hero, board = [g['values'] for g in purpose['cards']]
        blocked, weak, strong = [g['values'] for g in purpose['candidates']]
        self.assertEqual(set(blocked).intersection(hero + board), {'Qs'})
        self.assertFalse(set(weak + strong).intersection(hero + board))
        self.assertLess(best(weak + board), best(hero + board))
        self.assertGreater(best(strong + board), best(hero + board))

    def test_retry_decisions_match_the_changed_cards_and_prices(self):
        cases = [lesson['attempt'] for lesson in self.lessons]
        answers = [case['retry']['answer'] for case in cases]
        self.assertIn('Your check ends this betting round', answers[0])
        self.assertIn(f'8 − 1 = {8 - 1}', answers[1])

        hero, flop = [g['values'] for g in cases[2]['cards']]
        changed = hero + ['8h' if c == '8s' else c for c in flop]
        self.assertEqual(sum(c.endswith('s') for c in changed), 3)
        self.assertEqual(best(changed)[:2], (1, 13))
        self.assertIn('both the turn and the river', answers[2])

        pot = 36 + 2 * 18
        self.assertIn(f'18 ÷ {pot} = {1800 // pot}%', answers[3])
        hero, board = [g['values'] for g in cases[4]['cards']]
        known = (set(hero + board) - {'Ks'}) | {'Kc'}
        self.assertEqual([known.isdisjoint(c['values']) for c in cases[4]['candidates']],
                         [True, False, True])
        self.assertIn('A becomes possible', answers[4])
        self.assertIn('B becomes impossible', answers[4])

        hero, board = [g['values'] for g in cases[5]['cards']]
        self.assertGreater(best(hero + board), best(cases[5]['candidates'][0]['values'] + board))
        self.assertIn('same pot either way', answers[5])

    def test_retry_choices_link_each_mistake_to_its_explanation(self):
        correct = ['Yes, and the turn comes next.', 'Add 7 chips.',
                   'A pair of kings. One more spade is still short.', '25%',
                   'A is possible and B is impossible.', 'No change in what I win.']
        for index, lesson in enumerate(self.lessons):
            doc = html5lib.parse(self.outputs[Path('poker') / lesson['slug'] / 'index.html'], namespaceHTMLElements=False)
            panel = doc.find('.//details[@id="course-lesson-retry"]')
            retry = lesson['attempt']['retry']
            options = panel.findall('.//details[@name="lesson-retry"]')
            self.assertEqual(len(options), 3)
            self.assertEqual([o.findtext('summary') for o in options if o.get('class') == 'retry-match'], [correct[index]])
            for option, choice in zip(options, retry['choices'], strict=True):
                self.assertNotIn('open', option.attrib)
                self.assertEqual(option.findtext('div/p'), choice.get('feedback', retry['answer']))
            if index in (2, 4):
                groups = panel.findall('.//span[@class="viewer-cards"]')
                expected = [['K♠', 'Q♠'], ['K♦', '8♥', '3♠']] if index == 2 else [
                    ['K♣', 'Q♥'], ['Q♠', '9♦', '6♣', '4♠', '2♥'], ['K♠', 'J♥'], ['K♥', 'K♣'], ['J♦', 'T♦']]
                self.assertEqual([[''.join(c.itertext()) for c in g] for g in groups], expected)

    def test_retry_validation_rejects_ambiguous_choices_and_impossible_swaps(self):
        attempt = self.lessons[2]['attempt']
        for swap in (['8s', 'Ks'], ['7d', '8h'], ['8s', '1h']):
            with self.assertRaises(ValueError):
                poker_lessons.validate_retry(attempt, dict(attempt['retry'], swap=swap))
        right, wrong, other = attempt['retry']['choices']
        for choices in ([right, wrong], [right, right, wrong], [wrong, other, wrong],
                        [right, wrong, dict(other, feedback='')], [right, wrong, dict(other, label=wrong['label'])]):
            with self.assertRaises(ValueError):
                poker_lessons.validate_retry(attempt, dict(attempt['retry'], choices=choices))

    def test_payment_and_price_explanations_count_the_current_round_and_final_pot(self):
        self.assertIn('7 - 0 = 7', ' '.join(self.lessons[0]['attempt']['answer']))
        self.assertIn('6 - 1 = 5', ' '.join(self.lessons[1]['attempt']['answer']))
        for key, earlier_pot, bet, percentage in [('worked', 24, 12, 25), ('attempt', 36, 12, 20)]:
            final_pot = earlier_pot + bet * 2
            self.assertEqual(Fraction(bet, final_pot), Fraction(percentage, 100))
            self.assertIn(f'{bet} / {final_pot} = {percentage}%', ' '.join(self.lessons[3][key]['answer']))

    def test_private_study_card_contains_attempts_without_revealed_solutions(self):
        sheet = poker_course.workbook(ROOT)
        self.assertIn('Qh means queen of hearts', sheet)
        for lesson in self.lessons:
            self.assertIn(lesson['attempt']['prompt'], sheet)
            self.assertNotIn(lesson['attempt']['retry']['answer'], sheet)
            for hint in lesson['attempt']['hints']:
                self.assertNotIn(hint, sheet)
            for answer in lesson['attempt']['answer']:
                self.assertNotIn(answer, sheet)
        doc = html5lib.parse(self.outputs[Path('poker/free-poker-learning-path/index.html')], namespaceHTMLElements=False)
        preview = next(e for e in doc.iter('details') if e.get('id') == 'course-workbook-preview')
        self.assertEqual(next(preview.iter('pre')).text, sheet)

    def test_search_retains_reference_sections_and_excludes_attempt_answers(self):
        pages = build.public_pages()
        index = search_sections.index(self.outputs, pages)
        for lesson in self.lessons:
            route = '/poker/' + lesson['slug'] + '/'
            self.assertIn(['course-first-pass-title', 'Start with the short lesson.'], index[route])
            self.assertIn(['lesson-reference', 'Full explanation and more examples'], index[route])
            text = ' '.join(s['text'] for s in poker_finder.guide_sections(ROOT, next(p for p in pages if p['path'] == route), {}))
            self.assertIn(lesson['idea'], text)
            self.assertNotIn(lesson['attempt']['retry']['answer'], text)
            for choice in lesson['attempt']['retry']['choices']:
                if 'feedback' in choice:
                    self.assertNotIn(choice['feedback'], text)
            for hint in lesson['attempt']['hints']:
                self.assertNotIn(hint, text)
            for answer in lesson['attempt']['answer']:
                self.assertNotIn(answer, text)
            for part in lesson['attempt']['guide']:
                self.assertNotIn(part['answer'], text)

    def test_visible_self_checks_and_retry_help(self):
        for lesson in self.lessons:
            source = self.outputs[Path('poker') / lesson['slug'] / 'index.html']
            doc = html5lib.parse(source, namespaceHTMLElements=False)
            panel = doc.find('.//section[@class="course-lesson-attempt"]/div[@id="lesson-self-check"]')
            self.assertEqual([(a.get('href'), a.text) for a in panel.iter('a')],
                             [('#' + key, text) for key, text in lesson['recall'].items()])
            self.assertEqual(len(doc.findall('.//a[@class="review-return"][@href="#lesson-self-check"]')), 2)
            self.assertLess(source.index('id="lesson-self-check"'), source.index('id="course-lesson-retry"'))
            links = doc.findall('.//details[@class="retry-miss"]/div/a')
            self.assertEqual([a.get('href') for a in links], ['#' + lesson['attempt']['retry']['review']] * 2)
            self.assertFalse(doc.findall('.//details[@class="retry-match"]//a'))

    def test_guided_questions(self):
        for lesson, count in zip(self.lessons, (3, 3, 4, 6, 3, 3), strict=True):
            attempt = lesson['attempt']
            doc = html5lib.parse(self.outputs[Path('poker') / lesson['slug'] / 'index.html'],
                                 namespaceHTMLElements=False)
            rows = doc.findall('.//div[@class="lesson-questions"]/details')
            self.assertEqual(len(rows), count + 1)
            self.assertTrue(all(row.get('name') == 'lesson-question' for row in rows))
            self.assertEqual([row for row in rows if 'open' in row.attrib], rows[:1])
            for n, (row, part) in enumerate(zip(rows[:-1], attempt['guide'], strict=True), 1):
                self.assertEqual(row.findtext('summary'), f"{n} of {count} · {part['label']}")
                self.assertEqual(row.findtext('div/p'), part['question'])
                check = row.find('div/details')
                self.assertNotIn('open', check.attrib)
                self.assertEqual(check.findtext('div/p'), part['answer'])
            self.assertEqual(rows[-1].findtext('div/p'), attempt['prompt'])
        river = self.lessons[3]['attempt']['guide']
        for part, fact in zip(river, ('Q-Q-J-9-6', 'Four spades', '36 + 12 = 48',
                                      '48 + 12 = 60', '12 ÷ 60 = 20%', 'including ties'), strict=True):
            self.assertIn(fact, part['answer'])

    def test_malformed_lessons_fail_instead_of_publishing_broken_exercises(self):
        original = json.loads((ROOT / poker_lessons.DATA).read_text())
        variants = []
        for invalid in (None, {}, {'chips-owed': 'Why?', 'missing': 'How?'}, {'chips-owed': 'Why?', 'legal-actions': ''}):
            bad = deepcopy(original)
            bad['lessons'][0]['recall'] = invalid
            variants.append(bad)
        bad = deepcopy(original)
        bad['lessons'][0]['attempt']['retry']['review'] = 'missing'
        variants.append(bad)
        guide = original['lessons'][0]['attempt']['guide']
        for invalid in (None, [], [guide[0]] * 2, [guide[0], {**guide[1], 'answer': ''}]):
            bad = deepcopy(original)
            bad['lessons'][0]['attempt']['guide'] = invalid
            variants.append(bad)
        for invalid in (None, {}, {'setup': ['Hand'], 'cards': [{}], 'parts': []}):
            bad = deepcopy(original)
            bad['lessons'][1]['visit_check'] = invalid
            variants.append(bad)
        for invalid in (None, {}, ['Pot'], {' ': 'Chips'}, {'Pot': ' '}, {'Pot': 5}):
            bad = deepcopy(original)
            bad['lessons'][0]['terms'] = invalid
            variants.append(bad)
        for invalid in (None, {}, {'prompt': 'Try', 'answer': ' '}, {'prompt': 'Same', 'answer': 'Same'}):
            bad = deepcopy(original)
            bad['lessons'][0]['attempt']['retry'] = invalid
            variants.append(bad)
        for invalid in ([], ['Only one'], ['Same', 'Same'], ['', 'Next']):
            bad = deepcopy(original)
            bad['lessons'][0]['attempt']['hints'] = invalid
            variants.append(bad)
        bad = deepcopy(original); bad['version'] = 2; variants.append(bad)
        bad = deepcopy(original); bad['lessons'].reverse(); variants.append(bad)
        bad = deepcopy(original); bad['lessons'][0]['worked']['cards'][0]['values'][0] = '1s'; variants.append(bad)
        bad = deepcopy(original); bad['lessons'][0]['worked']['cards'][1]['values'][0] = 'Qh'; variants.append(bad)
        bad = deepcopy(original); bad['lessons'][0]['attempt']['repair'] = '/poker/first-decisions/#missing'; variants.append(bad)
        bad = deepcopy(original); bad['lessons'][0]['attempt']['prompt'] = ''; variants.append(bad)
        for bad in variants:
            with TemporaryDirectory() as folder:
                root = Path(folder)
                shutil.copytree(ROOT / '_source/poker', root / '_source/poker')
                (root / poker_lessons.DATA).write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    poker_lessons.load(root, self.slugs)

    def test_short_lessons_add_no_script_or_personal_state_and_stay_bounded(self):
        paths = [Path('poker') / slug / 'index.html' for slug in self.slugs]
        check_current_scripts(self, RELEASE, self.outputs, paths)
        for original in json.loads(git_bytes(RELEASE, poker_lessons.DATA))['lessons']:
            self.assertLess(len(json.dumps(original).split()), 550)
        for lesson in self.lessons:
            # The 550-word source budget applies to the original lesson structure.
            # Exclude only additions verified to be collapsed on the current page.
            core = deepcopy(lesson)
            doc = html5lib.parse(self.outputs[Path('poker') / lesson['slug'] / 'index.html'], namespaceHTMLElements=False)
            for group, key, anchor in [(core, 'terms', 'course-lesson-terms'),
                                       (core, 'visit_check', 'course-visit-check'),
                                       (core['attempt'], 'hints', 'course-lesson-hint'),
                                       (core['attempt'], 'retry', 'course-lesson-retry')]:
                if key in group:
                    panel = doc.find(f'.//details[@id="{anchor}"]')
                    self.assertEqual(panel.get('data-reading-optional'), 'true')
                    self.assertNotIn('open', panel.attrib)
                    del group[key]
            self.assertLess(len(json.dumps(core).split()), 550)
            self.assertNotIn(chr(0x2014), json.dumps(lesson, ensure_ascii=False))


if __name__ == '__main__':
    unittest.main()
