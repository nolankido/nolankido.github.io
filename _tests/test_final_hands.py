"""Independent card/accounting checks and preservation of the published course."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import unittest
import html5lib
from test_site import ROOT, build
from poker_release_checks import check_release, check_current_scripts
from test_viewer_guides import best
import poker_course
import poker_final_hands as final
import poker_finder
import final_hands_history as history


RELEASE = '2e9f369d57be882cc9ffbaf983056af3f4d1e07e'


class FinalHandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hands = final.load(ROOT)
        cls.outputs = build.all_outputs()
        cls.baseline = json.loads((ROOT / '_tests/final-hands-baseline.json').read_text())

    def test_exact_predecessor_is_preserved_without_refreshing_old_contracts(self):
        b = self.baseline
        self.assertEqual((b['commit'], len(b['pages']), len(b['outputs']), len(b['files'])), ('b55e003f43f48289ab791683ac7d1583eb79451e', 193, 221, 478))
        check_release(self, RELEASE, history, b)
        self.assertEqual(set(history.change()['new_files']), {final.DATA, '_scripts/poker_final_hands.py'})
        self.assertEqual(history.change()['new_pages'], {})
        self.assertEqual(history.change()['new_outputs'], {})

    def test_each_street_and_showdown_match_independent_card_ranking(self):
        expected = [[(1,10,14,7,2), (1,10,14,7,4), (1,10,14,9,7)],
                    [(1,12,13,8,3), (5,13,12,8,5,3), (5,13,12,8,5,3)]]
        for hand, ranks in zip(self.hands, expected):
            for stop, rank in zip(hand['stops'][1:], ranks):
                self.assertEqual(best(hand['hero'] + hand['board'][:stop['board_count']]), rank)
            hero = best(hand['hero'] + hand['board'])
            opponent = best(hand['opponent'] + hand['board'])
            self.assertEqual(hand['winner_seat'], hand['hero_seat'] if hero > opponent else hand['opponent_seat'])
        self.assertEqual(best(self.hands[0]['opponent'] + self.hands[0]['board']), (3,9,10,7))
        self.assertEqual(best(self.hands[1]['opponent'] + self.hands[1]['board']), (5,11,10,8,5,3))

    def test_candidates_are_distinct_alternatives_with_correct_comparisons(self):
        for hand, stronger in zip(self.hands, [[False,True], [True,False]]):
            candidates = hand['stops'][-1]['candidates']
            known = hand['hero'] + hand['board']
            self.assertEqual([bool(set(c['values']) & set(known)) for c in candidates], [True,False,False])
            self.assertEqual([best(c['values'] + hand['board']) > best(known) for c in candidates[1:]], stronger)
        hand = self.hands[1]
        board = hand['board'][:4]
        worse, better = [c['values'] for c in hand['stops'][2]['candidates']]
        self.assertLess(best(worse + board), best(hand['hero'] + board))
        self.assertGreater(best(better + board), best(hand['hero'] + board))

    def test_hand_b_turn_change_removes_one_candidate_and_compares_second_ranks(self):
        hand = self.hands[1]
        turn = hand['stops'][2]
        self.assertEqual([c['label'] for c in turn['candidates']], ['Candidate A', 'Candidate B'])
        a, b = [c['values'] for c in turn['candidates']]
        board = hand['board'][:3] + ['Ah']
        known = hand['hero'] + board
        self.assertEqual(len(set(known + a)), 8)
        self.assertEqual(set(b).intersection(known), {'Ah'})
        self.assertEqual(best(known), (5, 14, 13, 12, 8, 3))
        self.assertEqual(best(a + board), (5, 14, 11, 10, 8, 3))
        self.assertEqual(hand['board'][3], '5h')
        source = self.outputs[build.output_path(final.ROUTE)]
        doc = html5lib.parse(source, namespaceHTMLElements=False)
        change = doc.find('.//details[@id="course-hand-b-turn"]/div/details[@id="hand-b-turn-change"]')
        self.assertIn(poker_course.cards(board), source)
        self.assertEqual(change.findtext('div/p'), final.TURN_CHANGE)
        self.assertEqual(change.findtext('div/details/div/p'), final.TURN_FEEDBACK)
        sheet = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        self.assertIn(final.TURN_CHANGE, sheet)
        self.assertLess(sheet.index(final.TURN_RESET), sheet.index(hand['stops'][3]['setup']))
        self.assertNotIn(final.TURN_FEEDBACK, sheet)
        self.assertNotIn(final.TURN_FEEDBACK, self.outputs[Path('poker/find/index.html')])
        for text in (sheet, source):
            self.assertNotIn('A possible worse caller', text)
            self.assertNotIn('A possible better caller', text)

    def test_river_chip_diagrams_match_both_ledgers_inside_feedback_only(self):
        doc = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        self.assertEqual(len(doc.findall('.//figure[@class="call-price"]')), 2)
        for hand in self.hands:
            river = hand['stops'][-1]
            answer = doc.find(f'.//details[@id="course-hand-{hand["id"]}-river-answer"]')
            self.assertNotIn('open', answer.attrib)
            figure = answer.find('.//figure[@class="call-price"]')
            current = sum(river['paid'])
            call = river['wager'] - river['street_paid']
            self.assertEqual([len(row.findall('.//i')) for row in figure.findall('ol/li')],
                             [sum(hand['stops'][-2]['paid']), current, current + call])
            self.assertEqual(len(figure.findall('.//span[@class="call-stack your-call"]/i')), call)
            share = Fraction(call, current + call)
            self.assertIn(f'{call} ÷ {current + call} = {100 * share}%', ''.join(figure.itertext()))

    def test_pot_breakdowns_separate_earlier_chips_from_current_round(self):
        doc = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        for hand, earlier, current, folded in zip(self.hands, [[0, 13, 21, 21], [0, 14, 28, 28]],
                                                  [[3, 0, 0, 7], [9, 7, 0, 14]],
                                                  ['Small blind', 'Big blind'], strict=True):
            for stop, old, now in zip(hand['stops'], earlier, current, strict=True):
                sid = f'course-hand-{hand["id"]}-{stop["street"].lower()}'
                pot = doc.find(f'.//details[@id="{sid}-pot"]')
                self.assertEqual(pot.get('data-reading-optional'), 'true')
                self.assertEqual(pot.findtext('div/p/strong'), f'{old} from earlier rounds + {now} this round = {old + now}')
                figure = pot.find('div/figure')
                self.assertEqual(figure.findtext('div/span/b'), f'Pot · {old + now} chips')
                seats = figure.findall('div/ol/li')
                self.assertEqual(len(seats), 6)
                self.assertEqual([len(row.findall('.//i')) for row in seats], final.round_payments(hand, stop))
                self.assertEqual(sum(len(row.findall('.//i')) for row in seats), now)
                self.assertIn('is-acting', seats[hand['hero_seat']].get('class'))
                if old:
                    self.assertEqual([i for i, row in enumerate(seats) if 'is-folded' not in row.get('class')],
                                     sorted([hand['hero_seat'], hand['opponent_seat']]))
                rows = [''.join(row.itertext()) for row in pot.findall('div/ul/li')]
                self.assertEqual(sum(int(row.split(' = ')[1]) for row in rows), old + now)
                hero = next(row for row in rows if '(you)' in row)
                self.assertIn(f"+ {stop['street_paid']} this round", hero)
                if old:
                    blind = 1 if folded == 'Small blind' else 2
                    self.assertIn(f'{folded} (folded) · {blind} earlier + 0 this round = {blind}', rows)
                else:
                    self.assertNotIn('folded', ''.join(rows))

    def test_original_calls_compare_twenty_results_with_folding(self):
        prompts, hint, explanations = final.repeated_calls(self.hands)
        source = self.outputs[build.output_path(final.ROUTE)]
        doc = html5lib.parse(source, namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-hand-b"]//details[@id="river-outcomes"]')
        self.assertEqual(panel.get('data-reading-optional'), 'true')
        self.assertEqual([p.text for p in panel.findall('div/div/p')], prompts)
        self.assertEqual(panel.findtext('div/details[@id="river-outcomes-hint"]/div/p'), hint)
        self.assertEqual([p.text for p in panel.findall('div/details[@id="river-outcomes-answer"]/div/p')], explanations)
        for i, (hand, wins, net) in enumerate(zip(self.hands, (5, 4), (35, -56), strict=True)):
            pot = sum(hand['finish_paid'])
            call = pot - sum(hand['stops'][-1]['paid'])
            self.assertEqual(wins * pot - 20 * call, net)
            self.assertEqual(hand['winner_seat'] == hand['hero_seat'], net < 0)
            self.assertIn(f'{net:+d} chips, or {net / 20:+.2f} per call', explanations[i])
        sheet = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        for prompt in prompts:
            self.assertIn(prompt, sheet)
        self.assertIn(final.ROUTE + '#river-outcomes-answer', sheet)
        for hidden in [hint, *explanations]:
            self.assertNotIn(hidden, sheet)
            self.assertNotIn(hidden, self.outputs[Path('poker/find/index.html')])

    def test_split_pot_counts_ties_and_keeps_both_solutions_closed(self):
        hero, board, *opponents = [cards for _, cards in final.SPLIT_CARDS]
        for opponent in opponents:
            self.assertEqual(len(set(hero + board + opponent)), 9)
        ours = best(hero + board)
        self.assertEqual(ours, (1, 13, 12, 11, 9))
        ranks = [best(cards + board) for cards in opponents]
        self.assertLess(ranks[0], ours)
        self.assertEqual(ranks[1], ours)
        self.assertGreater(ranks[2], ours)
        counts = [int(label.split()[2]) for label, _ in final.SPLIT_CARDS[2:]]
        self.assertEqual(counts, [4, 2, 14])
        river = self.hands[1]['stops'][-1]
        cost = river['wager'] - river['street_paid']
        pot = sum(river['paid']) + cost
        self.assertEqual((cost, pot), (14, 56))
        self.assertEqual(counts[0] * pot + counts[1] * pot // 2, sum(counts) * cost)
        doc = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        panel = doc.find('.//details[@id="course-hand-b"]//details[@id="split-pot"]')
        sheet = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        self.assertIn(final.SPLIT_SETUP, sheet)
        for n, (_, question, answer) in enumerate(final.SPLIT_STEPS, 1):
            self.assertIn(question, sheet)
            self.assertIn(final.ROUTE + '#split-pot-' + str(n), sheet)
            self.assertEqual(panel.findtext(f'div/details[@id="split-pot-{n}"]/div/p'), answer)
            self.assertNotIn(answer, sheet)
            self.assertNotIn(answer, self.outputs[Path('poker/find/index.html')])

    def test_one_ledger_carries_blinds_and_bets_through_all_four_rounds(self):
        for hand, pots, stacks, price in zip(self.hands, [[3,13,21,28], [9,21,28,42]], [[100,94,90,90], [99,94,87,87]], [Fraction(1,5), Fraction(1,4)]):
            self.assertEqual([sum(s['paid']) for s in hand['stops']], pots)
            self.assertEqual([100-s['paid'][hand['hero_seat']] for s in hand['stops']], stacks)
            for stop in hand['stops']:
                self.assertEqual(sum(100-n for n in stop['paid']) + sum(stop['paid']), 600)
            last = hand['stops'][-1]
            call = last['wager'] - last['street_paid']
            final_pot = sum(hand['finish_paid'])
            self.assertEqual(sum(last['paid']) + call, final_pot)
            self.assertEqual(Fraction(call,final_pot), price)
            ending = [100-n for n in hand['finish_paid']]
            ending[hand['winner_seat']] += final_pot
            self.assertEqual(sum(ending), 600)
            self.assertEqual(ending[hand['hero_seat']], 83 if hand['id']=='a' else 129)
        self.assertEqual([h['stops'][0]['wager'] - h['stops'][0]['street_paid'] for h in self.hands], [2,5])

    def test_hand_a_finish_check_matches_paper_and_retries_each_exact_decision(self):
        source = self.outputs[build.output_path(final.ROUTE)]
        doc = html5lib.parse(source, namespaceHTMLElements=False)
        review = doc.find('.//aside[@class="course-stop"]')
        self.assertEqual(review.find('h3').get('id'), 'course-hand-review')
        self.assertLess(source.index('id="course-hand-review"'), source.index('id="course-hand-b"'))
        self.assertNotIn('completed draw and price change', source)
        paper = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        check = paper.split('HAND A SELF-CHECK', 1)[1].split(self.hands[1]['title'], 1)[0]
        self.assertEqual(check.count('[ ] On my own    [ ] Try again'), 4)
        for stop, row in zip(self.hands[0]['stops'], review.findall('ol/li'), strict=True):
            street = stop['street']
            self.assertEqual(row.findtext('strong'), street)
            self.assertIn(final.HAND_A_CHECKS[street], ''.join(row.itertext()))
            self.assertIn(final.HAND_A_CHECKS[street], check)
            url = final.ROUTE + '#course-hand-a-' + street.lower() + '-decision'
            self.assertEqual(row.find('a').get('href'), url)
            self.assertIn('https://nolankido.com' + url, check)
            for hidden in [stop['hint'], *stop['answer']]:
                self.assertNotIn(hidden, check)
                self.assertNotIn(hidden, ''.join(review.itertext()))

    def test_finish_offers_one_fresh_question_per_skill_and_an_optional_return(self):
        doc = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        review = doc.find('.//aside[@class="course-stop"]')
        menu = review.find('details[@id="finish-practice"]')
        self.assertNotIn('open', menu.attrib)
        card = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        offline = self.outputs[Path('downloads/poker-hand-a.html')]
        for message in (final.FINISH, final.TAKEAWAY):
            self.assertIn(message, ''.join(review.itertext()))
            self.assertIn(message, card)
            self.assertEqual(offline.count(message), 2)
        cases = ('call', 'position', 'draw', 'price', 'range', 'purpose')
        for case, link, label in zip(cases, menu.iter('a'), final.SKILL_PRACTICE, strict=True):
            target = doc.find(f'.//section[@data-case="{case}"]/h3')
            url = final.ROUTE + '#' + target.get('id')
            self.assertEqual(link.get('href'), url)
            self.assertEqual(link.get('target'), '_blank')
            self.assertIn('noopener', link.get('rel').split())
            self.assertIn(final.SKILL_PRACTICE[label], link.text)
            self.assertIn(final.SKILL_PRACTICE[label] + '\nhttps://nolankido.com' + url, card)
        fresh = review.find(f'.//a[@href="{final.ROUTE}#course-hand-b-title"]')
        self.assertEqual(fresh.get('target'), '_blank')
        self.assertIn('noopener', fresh.get('rel').split())
        self.assertNotIn('open', doc.find('.//details[@id="course-hand-b"]').attrib)

    def test_big_blind_practice_across_formats(self):
        card = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        self.assertIn(final.SEAT_PROMPT, card)
        self.assertIn(final.ROUTE + '#hand-a-seat-answer', card)
        for path in (build.output_path(final.ROUTE), Path('downloads/poker-hand-a.html')):
            doc = html5lib.parse(self.outputs[path], namespaceHTMLElements=False)
            panel = doc.find('.//details[@id="hand-a-seat"]')
            self.assertNotIn('open', panel.attrib)
            self.assertEqual(panel.findtext('div/p'), final.SEAT_SETUP)
            self.assertEqual(panel.findtext('div/p/strong'), final.SEAT_PROMPT)
            answer = panel.find('div/details[@id="hand-a-seat-answer"]')
            self.assertNotIn('open', answer.attrib)
            feedback = ''.join(answer.itertext())
            for phrase in ('2 − 2 = 0', '6 − 2 = 4', 'you act again first on the flop'):
                self.assertIn(phrase, feedback)
                self.assertNotIn(phrase, card)
        printed = ''.join(doc.findall('.//div[@class="print-only"]/section')[-1].itertext())
        self.assertLess(printed.index(final.SEAT_PROMPT), printed.index(final.SEAT_ANSWER[0]))

    def test_future_cards_results_and_feedback_start_closed_without_choices(self):
        doc = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        section = next(e for e in doc.iter('section') if e.get('class')=='course-final')
        details = list(section.iter('details'))
        hints = [e for e in details if e.get('class') == 'poker-details course-final-hint']
        self.assertEqual(len(hints), 4)
        guided = [e for e in details if e.get('class') == 'step-clue']
        self.assertEqual(len(guided), 15)
        hints += guided
        changes = [e for e in details if e.get('id') in ('hand-b-turn-change', 'hand-b-turn-change-answer')]
        self.assertEqual(len(changes), 2)
        pots = [e for e in details if e.get('class') == 'poker-details course-pot']
        self.assertEqual(len(pots), 8)
        outcomes = [e for e in details if e.get('id', '').startswith('river-outcomes')]
        self.assertEqual(len(outcomes), 3)
        split = [e for e in details if e.get('id', '').startswith('split-pot')]
        self.assertEqual(len(split), 3)
        seat = [e for e in details if e.get('id') in ('hand-a-seat', 'hand-a-seat-answer')]
        self.assertEqual(len(seat), 2)
        practice = [e for e in details if e.get('id') == 'finish-practice']
        self.assertEqual(len(practice), 1)
        self.assertEqual(len(details) - len(practice) - len(seat) - len(hints) - len(changes) - len(pots) - len(outcomes) - len(split), 17)
        workbook = final.workbook(ROOT)
        self.assertFalse(any('open' in e.attrib for e in details))
        self.assertFalse(list(section.iter('input')) + list(section.iter('textarea')) + list(section.iter('button')))
        for hand in self.hands:
            for stop in hand['stops']:
                answer = next(e for e in details if e.get('id')=='course-hand-'+hand['id']+'-'+stop['street'].lower()+'-answer')
                for n, part in enumerate(final.questions(stop), 1):
                    suffix = '' if n == 1 else f'-{n}'
                    target = answer.get('id').removesuffix('-answer') + '-hint' + suffix
                    hint = next(e for e in hints if e.get('id') == target)
                    self.assertLess(details.index(hint), details.index(answer))
                    self.assertEqual(hint.findtext('div/p'), part['hint'])
                    self.assertNotIn(part['hint'], workbook)
                    self.assertFalse(list(hint.iter('span')))
                links = list(answer.iter('a'))
                self.assertEqual([a.get('href') for a in links[:-1]], [url for url, _ in stop['repairs']])
                target = answer.get('id').removesuffix('-answer') + '-decision'
                self.assertEqual(links[-1].get('href'), final.ROUTE + '#' + target)
                self.assertEqual(section.find(f'.//h4[@id="{target}"]').get('tabindex'), '-1')
                for link in links:
                    self.assertEqual(link.get('target'), '_blank')
                    self.assertIn('noopener', link.get('rel').split())
                    self.assertIn('(new tab)', link.text)
        page = next(p for p in build.public_pages() if p['path']==final.ROUTE)
        passages = poker_finder.guide_sections(ROOT,page,{})
        searchable = ' '.join(s['text'] for s in passages)
        self.assertIn('course-hand', [s['anchor'] for s in passages])
        for hand in self.hands:
            for stop in hand['stops']:
                for part in final.questions(stop):
                    self.assertNotIn(part['hint'], searchable)
                for answer in stop['answer']:
                    self.assertNotIn(answer, searchable)
            for stop in hand['stops'][1:]:
                self.assertNotIn(stop['setup'], searchable)
            for ending in hand['ending']:
                self.assertNotIn(ending, searchable)

    def test_equal_river_calls_compare_different_pots_without_spoiling_the_workbook(self):
        start_pots = [sum(hand['stops'][-2]['paid']) for hand in self.hands]
        bet = self.hands[0]['stops'][-1]['wager']
        self.assertEqual((start_pots, bet), ([21, 28], 7))
        final_pots = [pot + bet + bet for pot in start_pots]
        self.assertEqual([Fraction(bet, pot) for pot in final_pots], [Fraction(1, 5), Fraction(1, 6)])
        html = self.outputs[build.output_path(final.ROUTE)]
        doc = html5lib.parse(html, namespaceHTMLElements=False)
        exercise = next(section for section in doc.iter('section')
                        if section.get('aria-labelledby') == 'course-hand-call-comparison')
        prompt = exercise.find('p[2]').text
        answer = exercise.find('details')
        self.assertNotIn('open', answer.attrib)
        feedback = ' '.join(answer.itertext())
        for value in ('7 ÷ 35, or 20%', '7 ÷ 42, or about 16.7%', 'including ties'):
            self.assertIn(value, feedback)
            self.assertNotIn(value, prompt)
        workbook = (ROOT / 'downloads/poker-beginner-study-card.txt').read_text()
        self.assertIn(prompt, workbook)
        self.assertIn(final.ROUTE + '#course-hand-call-comparison', workbook)
        self.assertIn(final.CALL_PRICE_PRACTICE, workbook)
        self.assertIn(final.CALL_PRICE_PRACTICE, {link.get('href') for link in answer.iter('a')})
        self.assertNotIn('7 ÷ 42', workbook)
        self.assertNotIn('23.5%', workbook)
        page = next(page for page in build.public_pages() if page['path'] == final.ROUTE)
        passages = {entry['anchor']: entry['text'] for entry in poker_finder.guide_sections(ROOT, page, {})}
        self.assertIn(prompt, passages['course-hand-call-comparison'])
        self.assertNotIn(prompt, passages['course-hand'])
        self.assertNotIn('7 ÷ 42', ' '.join(passages.values()))
        self.assertIn(['course-hand-call-comparison', exercise.find('h2').text], build.search_sections.headings(html))
        outline = next(nav for nav in doc.iter('nav') if nav.get('aria-label') == 'On this page')
        self.assertEqual([link.get('href') for link in outline.iter('a')].count('#course-hand-call-comparison'), 1)

        share = Fraction(18, 100)
        payouts = [share * pot for pot in final_pots]
        self.assertEqual([payout - bet for payout in payouts], [Fraction(-7, 10), Fraction(14, 25)])
        self.assertLess(share, Fraction(bet, final_pots[0]))
        self.assertGreater(share, Fraction(bet, final_pots[1]))
        retry_prompt = exercise.findall('p')[-1].text
        self.assertIn(f'Hand A starts the river with {start_pots[0]} chips in the pot and Hand B starts with {start_pots[1]}', retry_prompt)
        self.assertIn(f'Calling costs {bet} chips and ends the betting', retry_prompt)
        self.assertIn(f'{float(share):.0%}, including any ties', retry_prompt)
        hint = exercise.find('details[@id="course-hand-same-share-hint"]')
        self.assertNotIn('open', hint.attrib)
        hint_text = ' '.join(hint.itertext())
        self.assertIn('Add the opponent’s bet and your call', hint_text)
        retry = exercise.find('details[@id="course-hand-same-share-answer"]')
        self.assertNotIn('open', retry.attrib)
        retry_answer = ' '.join(retry.itertext())
        table = retry.find('div/table')
        self.assertEqual([h.text for h in table.findall('thead/tr/th[@scope="col"]')], ['Step', 'Hand A', 'Hand B'])
        rows = {row.find('th[@scope="row"]').text: [cell.text for cell in row.findall('td')]
                for row in table.findall('tbody/tr')}
        self.assertEqual(rows, {
            'Before your call': [str(pot + bet) for pot in start_pots],
            'After your call': [str(pot) for pot in final_pots],
            '18% of final pot': [f'{float(amount):.2f}' for amount in payouts],
            'Call cost': [str(bet), str(bet)],
            'Net vs. folding': ['−0.70', '+0.56'],
        })
        self.assertIn(retry_prompt, workbook)
        self.assertEqual(workbook.count('Average return ______'), 2)
        self.assertIn(final.ROUTE + '#course-hand-same-share', workbook)
        self.assertIn(retry_prompt, passages['course-hand-call-comparison'])
        for value in ('6.30', '7.56', '−0.70 chips', '+0.56 chips', '0.18 × 7 = 1.26 chips'):
            self.assertIn(value, retry_answer)
            self.assertNotIn(value, hint_text)
            self.assertNotIn(value, workbook)
            self.assertNotIn(value, ' '.join(passages.values()))

    def test_guided_steps_match_online_offline_and_study_card(self):
        web = html5lib.parse(self.outputs[build.output_path(final.ROUTE)], namespaceHTMLElements=False)
        offline = html5lib.parse(self.outputs[Path('downloads/poker-hand-a.html')], namespaceHTMLElements=False)
        card = final.workbook(ROOT)
        for stop, count in zip(self.hands[0]['stops'], [3, 4, 3, 5], strict=True):
            steps = final.questions(stop)
            self.assertEqual(len(steps), count)
            sid = 'course-hand-a-' + stop['street'].lower()
            guide = web.find(f'.//*[@id="{sid}"]//ol[@class="hand-steps"]')
            for n, (part, row) in enumerate(zip(steps, guide.findall('li'), strict=True), 1):
                self.assertEqual(row.findtext('p'), part['prompt'])
                self.assertEqual(row.findtext('details/div/p'), part['hint'])
                self.assertIn(f'{n}. ' + part['prompt'], card)
                for mode in ['screen-only', 'print-only']:
                    body = offline.find(f'.//div[@class="{mode}"]')
                    self.assertIn(part['prompt'], [li.text for li in body.iter('li')])
                    self.assertEqual(part['hint'] in ''.join(body.itertext()), mode == 'screen-only')
        self.assertEqual(len(web.findall('.//ol[@class="hand-steps"]')), 4)
        self.assertTrue(all('followups' not in stop for stop in self.hands[1]['stops']))

    def test_paper_prompts_match_the_page_without_solutions_or_revealed_opponents(self):
        paper = final.workbook(ROOT)
        self.assertIn(paper, poker_course.workbook(ROOT))
        for hand in self.hands:
            for stop in hand['stops']:
                self.assertIn(stop['setup'], paper)
                self.assertIn(stop['prompt'], paper)
                for answer in stop['answer']:
                    self.assertNotIn(answer, paper)
            for ending in hand['ending']:
                self.assertNotIn(ending, paper)

    def test_checkpoint_scripts_match_the_final_hands_release(self):
        check_current_scripts(self, RELEASE, self.outputs, [build.output_path(final.ROUTE)])

    def test_unreviewed_script_changes_are_detected_on_current_checkpoint(self):
        path = build.output_path(final.ROUTE)
        source = self.outputs[path]
        for extra in ('<script>void 0</script>', '<script src="/assets/ai-task-choice.js"></script>'):
            changed = source.replace('</body>', extra + '</body>')
            with self.subTest(extra=extra), self.assertRaises(AssertionError):
                check_current_scripts(self, RELEASE, {path: changed}, [path])

    def test_bad_cards_ledger_timing_and_repairs_fail_before_publication(self):
        data = json.loads((ROOT/final.DATA).read_text())
        variants = []
        for hand, extra in [(0, []), (0, [{'prompt': 'Why?', 'hint': ' '}]), (1, [{'prompt': 'Why?', 'hint': 'Hint'}])]:
            bad = deepcopy(data)
            bad['hands'][hand]['stops'][0]['followups'] = extra
            variants.append(bad)
        for street in (0, 1):
            bad = deepcopy(data)
            bad['hands'][0]['stops'][street]['wager'] += 1
            variants.append(bad)
        bad = deepcopy(data)
        bad['hands'][1]['stops'][2]['candidates'][0]['label'] = 'Weaker hand'
        variants.append(bad)
        for invalid in (None, ' ', data['hands'][0]['stops'][0]['answer'][0]):
            bad = deepcopy(data)
            bad['hands'][0]['stops'][0]['hint'] = invalid
            variants.append(bad)
        bad = deepcopy(data);bad['hands'][0]['opponent'][0]='Ah';variants.append(bad)
        bad = deepcopy(data);bad['hands'][0]['stops'][0]['board_count']=5;variants.append(bad)
        bad = deepcopy(data);bad['hands'][0]['stops'][1]['paid'][3]=101;variants.append(bad)
        bad = deepcopy(data);bad['hands'][0]['finish_paid'][3]=16;variants.append(bad)
        bad = deepcopy(data);bad['hands'][0]['stops'][0]['repairs'][0][0]='/poker/first-decisions/#missing';variants.append(bad)
        for bad in variants:
            with TemporaryDirectory() as folder:
                root=Path(folder);(root/'_source/poker').mkdir(parents=True)
                for slug,_ in poker_course.LESSONS:
                    shutil.copyfile(ROOT/'_source/poker'/(slug+'.html'),root/'_source/poker'/(slug+'.html'))
                (root/final.DATA).write_text(json.dumps(bad))
                with self.assertRaises(ValueError):final.load(root)
        path='poker/beginner-checkpoint/index.html'
        changed=self.outputs[Path(path)]+'Unreviewed material'
        self.assertEqual(history.before(path,changed),changed)


if __name__=='__main__':unittest.main()
