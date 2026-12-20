"""Current course contract, independent hand arithmetic and exact predecessor scope."""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import unittest
import html5lib
from test_site import ROOT, build
from test_viewer_guides import best
from release_snapshot import git_archive_files, published_snapshot
import check_live
import poker_course as course
import poker_finder
import poker_course_history as history
import poker_practice_history
import round_practice_history


COURSE_RELEASE = 'fd9fa67f65c367adba5026c8cc2321e61a0f2f94'


def document(source):
    return html5lib.parse(source, namespaceHTMLElements=False)


class LessonRetryTests(unittest.TestCase):
    """Solve each change from the learner's original facts before checking feedback."""

    @classmethod
    def setUpClass(cls):
        lessons = json.loads((ROOT / '_source/poker/course-lessons.json').read_text())['lessons']
        cls.attempts = {lesson['slug']: lesson['attempt'] for lesson in lessons}

    def test_flop_checks_close_action_without_repaying_preflop(self):
        attempt = self.attempts['first-decisions']
        self.assertIn('paid 6 preflop', attempt['setup'][0])
        retry = attempt['retry']
        self.assertIn('only opponent checks to you', retry['prompt'])
        self.assertTrue(retry['answer'].startswith('Yes.'))
        self.assertIn('turn card comes out', retry['answer'])
        self.assertIn('6 you paid preflop stays in the pot', retry['answer'])

    def test_blind_credit_does_not_skip_the_big_blind(self):
        retry = self.attempts['starting-hand-decisions']['retry']
        self.assertIn('raises to 8 and the button calls 8. You posted 1', retry['prompt'])
        self.assertIn(f'8 − 1 = {8 - 1}.', retry['answer'])
        self.assertIn('big blind still acts after you', retry['answer'])

    def test_changed_flop_requires_two_running_spades(self):
        attempt = self.attempts['first-flop-decisions']
        retry = attempt['retry']
        self.assertIn('eight of spades with the eight of hearts', retry['prompt'])
        cards = [card for group in attempt['cards'] for card in group['values']]
        cards[cards.index('8s')] = '8h'
        self.assertEqual(best(cards)[:2], (1, 13))
        self.assertEqual(5 - sum(c.endswith('s') for c in cards), 2)
        self.assertIn('pair of kings', retry['answer'])
        self.assertIn('both the turn and the river', retry['answer'])

    def test_river_price_uses_the_pot_after_calling(self):
        retry = self.attempts['turn-and-river-decisions']['retry']
        self.assertIn('bets 18 into the same pot of 36', retry['prompt'])
        final = 36 + 2 * 18
        self.assertIn(f'18 ÷ {final} = {18 / final:.0%}', retry['answer'])
        self.assertIn('chance of winning is still unknown', retry['answer'])

    def test_swapping_kings_changes_only_two_candidate_holdings(self):
        attempt = self.attempts['ranges-for-beginners']
        retry = attempt['retry']
        self.assertIn('king of spades to the king of clubs', retry['prompt'])
        known = {card for group in attempt['cards'] for card in group['values']}
        def possible(cards):
            return [cards.isdisjoint(c['values']) for c in attempt['candidates']]
        self.assertEqual(possible(known), [False, True, True])
        self.assertEqual(possible((known - {'Ks'}) | {'Kc'}), [True, False, True])
        self.assertIn('A becomes possible', retry['answer'])
        self.assertIn('B becomes impossible', retry['answer'])

    def test_worse_hand_folding_earns_no_extra_chips(self):
        attempt = self.attempts['betting-with-a-purpose']
        retry = attempt['retry']
        self.assertIn('eights now fold', retry['prompt'])
        hero, board = (group['values'] for group in attempt['cards'])
        eights, jacks = (group['values'] for group in attempt['candidates'])
        self.assertGreater(best(hero + board), best(eights + board))
        self.assertLess(best(hero + board), best(jacks + board))
        self.assertIn('same pot either way', retry['answer'])


class PokerCourseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = build.public_pages()
        cls.outputs = build.all_outputs()
        cls.data = course.load(ROOT)
        cls.baseline = json.loads((ROOT / '_tests/poker-course-baseline.json').read_text())

    def test_printable_sheets_and_study_card_keep_attempts_self_contained(self):
        path = Path('downloads/poker-lesson-sheets.html')
        sheets = document(self.outputs[path])
        self.assertFalse(sheets.findall('.//script') + sheets.findall('.//*[@src]') + sheets.findall('.//link'))
        visits = sheets.findall('body/main/section')
        self.assertEqual(len(visits), 3)
        for visit, plan in zip(visits, course.study_visits()[:-1], strict=True):
            self.assertEqual(visit.findtext('h2'), plan[1])
            self.assertEqual(len(visit.findall('article')), 2)
        card = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        lessons = json.loads((ROOT / '_source/poker/course-lessons.json').read_text())['lessons']
        for article, lesson in zip(sheets.findall('body/main/section/article'), lessons, strict=True):
            attempt = lesson['attempt']
            text = ''.join(article.itertext())
            self.assertEqual(len(article.findall('div[@class="line"]')), 4)
            link = 'https://nolankido.com/poker/' + lesson['slug'] + '/#course-lesson-'
            self.assertEqual(article.find('a').get('href'), link + 'try')
            self.assertEqual(card.count(link + 'retry'), 1)
            for medium in (text, card):
                for line in [*attempt['setup'], attempt['prompt'], attempt['retry']['prompt']]:
                    self.assertIn(line, medium)
                if lesson['slug'] in ('starting-hand-decisions', 'betting-with-a-purpose'):
                    self.assertIn(lesson['worked']['setup'][0], medium)
                if lesson['slug'] == 'turn-and-river-decisions':
                    self.assertIn('no fees', medium)
                for solution in [*attempt['answer'], *attempt['hints'], attempt['retry']['answer']]:
                    self.assertNotIn(solution, medium)

    def test_offline_hand_a_separates_decisions_answers_and_showdown(self):
        path = Path('downloads/poker-hand-a.html')
        source = self.outputs[path]
        self.assertEqual(source, (ROOT / path).read_text())
        doc = document(source)
        self.assertFalse(doc.findall('.//script') + doc.findall('.//*[@src]') + doc.findall('.//link'))
        self.assertIn('noindex', doc.find('head/meta[@name="robots"]').get('content'))
        self.assertFalse(doc.findall('.//details[@open]'))
        hand = json.loads((ROOT / '_source/poker/final-hands.json').read_text())['hands'][0]
        screen = doc.findall('body/main/div[@class="screen-only"]/section')
        paper = doc.findall('body/main/div[@class="print-only"]/section')
        self.assertEqual((len(screen), len(paper)), (5, 6))
        questions = ''.join(''.join(sheet.itertext()) for sheet in paper[:4])
        for stop, panel, sheet in zip(hand['stops'], screen[:4], paper[:4], strict=True):
            for field in ('setup', 'prompt'):
                self.assertIn(stop[field], ''.join(panel.itertext()))
                self.assertIn(stop[field], ''.join(sheet.itertext()))
            self.assertIn(stop['hint'], ''.join(panel.itertext()))
            self.assertNotIn(stop['hint'], questions)
            self.assertEqual(len(sheet.findall('.//*[@role="img"]')), 2 + stop['board_count'] +
                             sum(len(item['values']) for item in stop.get('candidates', [])))
            for line in stop['answer']:
                self.assertIn(line, ''.join(panel.itertext()))
                self.assertIn(line, ''.join(paper[4].itertext()))
                self.assertNotIn(line, questions)
        for line in hand['ending']:
            self.assertNotIn(line, questions)
            self.assertIn(line, ''.join(screen[-1].itertext()))
            self.assertIn(line, ''.join(paper[-1].itertext()))

    def test_offline_answer_key_matches_each_sheet_and_omits_external_dependencies(self):
        path = Path('downloads/poker-lesson-answers.html')
        source = self.outputs[path]
        self.assertEqual(source, (ROOT / path).read_text())
        key = document(source)
        self.assertFalse(key.findall('.//script') + key.findall('.//*[@src]') + key.findall('.//link'))
        self.assertIn('noindex', key.find('head/meta[@name="robots"]').get('content'))
        self.assertNotIn('{{', source)
        sheets = document(self.outputs[Path('downloads/poker-lesson-sheets.html')])
        lessons = json.loads((ROOT / '_source/poker/course-lessons.json').read_text())['lessons']
        for answers, practice in zip(key.findall('body/main/section'), sheets.findall('body/main/section'), strict=True):
            self.assertEqual(answers.findtext('h2'), practice.findtext('h2'))
            self.assertEqual([e.text for e in answers.findall('article/h3')],
                             [e.text for e in practice.findall('article/h3')])
        for article, lesson in zip(key.findall('body/main/section/article'), lessons, strict=True):
            attempt = lesson['attempt']
            self.assertEqual(article.findtext('p/strong'), attempt['prompt'])
            self.assertEqual([p.text for p in article.findall('p')[1:]], attempt['answer'])
            retry = article.find('div[@class="retry"]')
            self.assertIn(attempt['retry']['prompt'], ''.join(retry.itertext()))
            self.assertEqual(retry.findall('p')[1].text, attempt['retry']['answer'])
            for line in [*attempt['answer'], attempt['retry']['answer']]:
                self.assertNotIn(line, self.outputs[Path('poker/find/index.html')])

    def test_complete_predecessor_hashes_and_inventory_are_preserved(self):
        b = self.baseline
        self.assertEqual(b['commit'], '75dabee7daeb0d20bf696c48621b5fe8faf2968a')
        self.assertEqual((len(b['pages']), len(b['outputs'])), (192, 219))
        pages, outputs = published_snapshot(COURSE_RELEASE)
        self.assertEqual(history.pages(pages), b['pages'])
        previous = history.outputs(outputs)
        self.assertEqual(set(map(str, previous)), set(b['outputs']))
        for path, source in previous.items():
            self.assertEqual(sha256(source.encode()).hexdigest(), b['outputs'][str(path)], path)
        expected = {**b['files'], **b['extras']}
        published = git_archive_files(COURSE_RELEASE, expected)
        for path, digest in expected.items():
            self.assertEqual(sha256(history.before(path, published[path])).hexdigest(), digest, path)
        self.assertEqual(set(history.change()['new_files']), {course.DATA, course.CSS, course.SCRIPT, '_scripts/poker_course.py'})
        self.assertEqual(set(history.change()['new_outputs']), {'downloads/poker-beginner-study-card.txt'})
        self.assertEqual([p['id'] for p in poker_practice_history.pages(pages)], [p['id'] for p in b['pages']])

    def test_history_never_hides_an_unreviewed_change(self):
        for path in ['poker/free-poker-learning-path/index.html', '_scripts/poker_finder.py', '_source/poker/first-decisions.html', course.CSS]:
            value = (ROOT / path).read_bytes() + b'Unreviewed change'
            self.assertEqual(history.before(path, value), value)
        changed = deepcopy(self.pages)
        next(p for p in changed if p['path'] == course.ROUTE)['description'] += 'Unreviewed change'
        self.assertNotEqual(history.pages(changed), self.baseline['pages'])
        sheet_path = Path('downloads/poker-beginner-study-card.txt')
        sheet = self.outputs[sheet_path]
        self.assertIn(sheet_path, history.outputs({sheet_path: sheet + 'Unreviewed change'}))
        _, published = published_snapshot(COURSE_RELEASE)
        reviewed_sheet = published[sheet_path]
        self.assertIn(sheet_path, history.outputs({sheet_path: reviewed_sheet + 'Unreviewed change'}))
        self.assertFalse(history.outputs({sheet_path: history.before(sheet_path, reviewed_sheet)}))

    def test_no_unrelated_article_or_identity_content_is_edited(self):
        allowed = {course.ROUTE, '/poker/no-limit-holdem-guide/', '/poker/poker-books-and-courses/', '/poker/beginner-checkpoint/'} | {'/poker/' + slug + '/' for slug, _ in course.LESSONS}
        pages, outputs = published_snapshot(COURSE_RELEASE)
        for page in pages:
            if page['path'] in allowed:
                continue
            if page.get('poker_guide') or page.get('poker_entry') or page.get('note') or page.get('worked_guide') or page.get('living_well_entry') or page['path'] in {'/', '/about/', '/contact/'}:
                path = build.output_path(page['path'])
                self.assertEqual(sha256(round_practice_history.before(str(path), outputs[path]).encode()).hexdigest(), self.baseline['outputs'][str(path)], page['path'])

    def test_six_stages_share_one_order_and_valid_specific_practice(self):
        overview = document(self.outputs[build.output_path(course.ROUTE)])
        study_desk = document(self.outputs[build.output_path('/poker/study/')])
        study_ids = {element.get('id') for element in study_desk.iter()}
        short = json.loads((ROOT / '_source/poker/course-lessons.json').read_text())['lessons']
        path = next(e for e in overview.iter('section') if e.get('id') == 'beginner-practice')
        self.assertEqual([e.get('href') for h in path.iter('h3') for e in h.iter('a')], ['/poker/' + slug + '/' for slug, _ in course.LESSONS])
        later = next(e for e in overview.iter('section') if e.get('class') == 'course-later')
        self.assertFalse(any(e.get('id') in {'first-hand-practice', 'beginner-practice', 'return-practice'} for e in later.iter()))
        for index, lesson in enumerate(self.data['lessons']):
            doc = document(self.outputs[build.output_path('/poker/' + lesson['slug'] + '/')])
            first = next(e for e in doc.iter('section') if e.get('class') == 'course-first-pass')
            self.assertIn(f'Stage {index + 1} of 6:', ''.join(first.itertext()))
            review = list(short[index]['recall'])
            references = [anchor for anchor, _ in lesson['first_pass']]
            self.assertEqual([[a.get('href') for a in ul.iter('a')] for ul in first.iter('ul')],
                             [['#' + anchor for anchor in group] for group in (review, references)])
            ids = {e.get('id') for e in doc.iter()}
            self.assertTrue(all(a in ids for a in review + references))
            end = next(e for e in doc.iter('aside') if e.get('class') == 'course-stage-end')
            next_route = '/poker/' + self.data['lessons'][index + 1]['slug'] + '/' if index < 5 else '/poker/beginner-checkpoint/'
            self.assertEqual(next(a.get('href') for a in end.iter('a') if a.get('class') == 'button'), next_route)
            self.assertIn(lesson['recall'], ''.join(end.itertext()))
            study_anchor = 'progress-title-' + lesson['slug']
            self.assertIn(study_anchor, study_ids)
            for section in (first, end):
                self.assertIn('/poker/study/#' + study_anchor, {a.get('href') for a in section.iter('a')})
            route, anchor = lesson['practice'].split('#')
            target = document(self.outputs[build.output_path(route)])
            self.assertEqual(sum(e.get('id') == anchor for e in target.iter()), 1)
            nav = next(e for e in doc.iter('details') if e.get('id') == 'beginner-path-navigation')
            self.assertIn(f'Lesson {index + 1} of 6', ''.join(nav.itertext()))
            self.assertEqual(sum(e.get('aria-current') == 'page' for e in nav.iter()), 1)

    def test_hand_cards_ranks_and_hidden_information_are_correct(self):
        hand = self.data['hand']
        self.assertEqual(len(set(hand['hero'] + hand['opponent'] + hand['board'])), 9)
        self.assertEqual(best(hand['hero'] + hand['board'][:3]), (1, 11, 14, 7, 2))
        self.assertEqual(sum(c[1] == 'h' for c in hand['hero'] + hand['board'][:3]), 4)
        self.assertEqual(best(hand['hero'] + hand['board']), (1, 11, 14, 9, 7))
        self.assertEqual(best(hand['opponent'] + hand['board']), (1, 11, 12, 9, 7))
        self.assertGreater(best(hand['hero'] + hand['board']), best(hand['opponent'] + hand['board']))
        scenes = list(document(course.guided_hand(ROOT)).iter('li'))
        scenes = [s for s in scenes if 'data-course-scene' in s.attrib]
        for index, scene in enumerate(scenes):
            visible_cards = [e.get('aria-label') for e in scene.iter() if e.get('role') == 'img']
            self.assertEqual('Queen of hearts' in visible_cards, index == 5)
            self.assertEqual(len(visible_cards), 2 + hand['scenes'][index]['board_count'] + (2 if index == 5 else 0))
            self.assertTrue(all(' of ' in name for name in visible_cards))

    def test_every_scene_conserves_all_six_starting_stacks(self):
        hand = self.data['hand']
        self.assertEqual(hand['starting_stacks'], [100] * 6)
        for scene in hand['scenes']:
            self.assertEqual(scene['pot'] + scene['hero_behind'] + scene['opponent_behind'] + 99 + 300, 600, scene['id'])
            self.assertEqual(scene['pot'], 100 - scene['hero_behind'] + 100 - scene['opponent_behind'] + 1)
        self.assertEqual([(s['pot'], s['hero_behind'], s['opponent_behind']) for s in hand['scenes']], [(3,100,98),(9,94,98),(13,94,94),(29,90,82),(47,82,72),(57,72,72)])
        self.assertEqual(6 - 2, 4)
        self.assertEqual(12 - 4, 8)
        self.assertEqual(13 + 4 + 12 + 8, 37)
        self.assertEqual(Fraction(10, 37 + 10 + 10), Fraction(10,57))
        self.assertAlmostEqual(100 * 10 / 57, 17.54, places=2)
        self.assertEqual(sum(hand['contributions']), 57)
        winner = hand['hero_seat']
        final = [start - paid + (57 if i == winner else 0) for i, (start, paid) in enumerate(zip(hand['starting_stacks'], hand['contributions']))]
        self.assertEqual(final, [100,100,100,129,99,72])
        self.assertEqual(sum(final), 600)
        self.assertEqual(final[winner] - 100, 29)

    def test_worksheet_is_exact_native_preview_and_generated_download(self):
        sheet = course.workbook(ROOT)
        self.assertEqual(self.outputs[Path('downloads/poker-beginner-study-card.txt')], sheet)
        self.assertEqual((ROOT / 'downloads/poker-beginner-study-card.txt').read_text(), sheet)
        doc = document(self.outputs[build.output_path(course.ROUTE)])
        preview = next(e for e in doc.iter('details') if e.get('id') == 'course-workbook-preview')
        self.assertEqual(next(preview.iter('pre')).text, sheet)
        lesson_marks = [line for line in sheet.splitlines() if line.startswith('[ ]')]
        self.assertEqual(lesson_marks, [f'[ ] {n}. {lesson["title"].upper()}'
                                        for n, lesson in enumerate(self.data['lessons'], 1)])
        self.assertEqual(sheet.count('[ ] On my own    [ ] Try again'), 4)
        self.assertEqual(sheet.count('[ ]'), len(lesson_marks) + 8)
        self.assertEqual(sheet.count('My first reason:'), 6)
        self.assertNotIn('That matches the explanation', sheet)
        self.assertNotIn('Your stack finishes at 129', sheet)

    def test_course_reading_estimate_excludes_the_worksheet_preview(self):
        page = self.outputs[build.output_path(course.ROUTE)]
        measured = ' '.join(build.poker_library.PlainText(page).parts)
        self.assertIn('Retry with a larger raise', measured)
        self.assertNotIn('BEGINNER POKER STUDY CARD', measured)
        self.assertIn('Practice and the printable study card take extra time.', measured)

        doc = document(page)
        estimate = doc.find('.//a[@href="/poker/library/#reading-times"]').text
        library = document(self.outputs[Path('poker/library/index.html')])
        card = next(card for card in library.iter('article')
                    if card.find(f'h3/a[@href="{course.ROUTE}"]') is not None)
        self.assertIn(estimate, ''.join(card.itertext()))

        record = next(p for p in self.pages if p['path'] == course.ROUTE)
        summary = next(s for s in poker_finder.guide_sections(ROOT, record, {})
                       if s['anchor'] == 'course-workbook-preview')
        self.assertEqual(summary['text'], 'Preview the complete blank study card')

    def test_entrance_has_one_primary_start_and_six_direct_lesson_links(self):
        html = self.outputs[build.output_path(course.ROUTE)]
        welcome = document(html).find('.//div[@class="course-welcome"]')
        self.assertIsNotNone(welcome.find('.//h1'))
        self.assertIn('cost of a call', welcome.find('.//p[@class="course-promise"]').text)
        self.assertIn('No signup, purchase or wager', ''.join(welcome.itertext()))
        buttons = welcome.findall('.//a[@class="button"]')
        self.assertEqual([button.get('href') for button in buttons], ['#first-decisions-start'])
        self.assertEqual(buttons[0].text.strip(), 'Try a 5-minute activity')
        links = welcome.findall('nav/ol/li/a')
        self.assertEqual([(link.get('href'), link.find('span').tail) for link in links],
                         [('/poker/' + slug + '/', title) for slug, title in course.LESSONS])
        self.assertEqual(welcome.find('nav/a').get('href'), '/poker/beginner-checkpoint/#course-hand')
        self.assertLess(html.index('class="course-syllabus"'), html.index('class="reader-meta"'))
        self.assertNotIn('<!-- Course entrance -->', html)

    def test_visit_plan_matches_the_core_tasks_and_excludes_the_opening_activity(self):
        home = document(self.outputs[build.output_path(course.ROUTE)])
        plan = home.find('.//details[@class="course-visits"]')
        self.assertNotIn('open', plan.attrib)
        visits = plan.findall('div[@id="course-visit-plan"]/a')
        minutes = [int(link.find('span').text.split()[0]) for link in visits]
        self.assertEqual(minutes, [20, 20, 20, 15])
        self.assertIn(f'About {sum(minutes)} min', plan.find('summary').text)
        self.assertIn('Add 5 minutes', plan.find('div/p').text)
        routes = ['/poker/' + slug + '/' for slug, _ in course.LESSONS]
        checkpoint = '/poker/beginner-checkpoint/'
        self.assertEqual([a.get('href') for a in visits],
                         [r + '#course-first-pass-title' for r in routes[::2]] + [checkpoint + '#course-hand'])
        for index, route in enumerate(routes + [checkpoint]):
            with self.subTest(route=route):
                page = document(self.outputs[build.output_path(route)])
                meta = page.find('.//p[@class="reader-meta"]')
                self.assertIn('Full page · About ', ''.join(meta.itertext()))
                pace = ''.join(page.find('.//p[@class="course-pace"]').itertext())
                visit = index // 2
                self.assertIn(f'Visit {visit + 1} of 4', pace)
                budget = minutes[visit] if route == checkpoint else minutes[visit] // 2
                short = meta.find("span/a/strong")
                label = "Hand A" if route == checkpoint else "Short lesson"
                self.assertEqual(short.text, f"{label} · {budget} min")
                self.assertIn("Including optional reading", "".join(meta.itertext()))
                self.assertIn(f'Allow {budget} minutes', pace)
                end = page.find('.//p[@class="course-visit-end"]')
                if index % 2:
                    self.assertIn(f'End of visit {visit + 1}', end.find('strong').text)
                    self.assertEqual(end.find('a').get('href'), course.ROUTE + '#course-visit-plan')
                    self.assertEqual(page.find('.//nav[@class="course-lesson-next"]/a').get('href'),
                                     visits[visit + 1].get('href'))
                else:
                    self.assertIsNone(end)

    def test_core_course_ends_before_optional_practice(self):
        html = self.outputs[build.output_path(course.ROUTE)]
        order = ['beginner-practice', 'course-finish', 'practice-tools', 'course-workbook-preview',
                 'return-practice', 'river-practice', 'river-call-self-check', 'card-basics']
        self.assertEqual(order, sorted(order, key=lambda key: html.index(f'id="{key}"')))
        page = document(html)
        finish = page.find('.//section[@aria-labelledby="course-finish"]')
        self.assertIsNotNone(finish.find('p/a[@href="/poker/beginner-checkpoint/#course-hand"]'))
        extra = finish.find('details')
        self.assertNotIn('open', extra.attrib)
        self.assertEqual(len(extra.findall('.//li')), 5)
        checkpoint = self.outputs[build.output_path('/poker/beginner-checkpoint/')]
        self.assertLess(checkpoint.index('id="course-hand-a-ending"'), checkpoint.index('class="course-stop"'))
        self.assertLess(checkpoint.index('class="course-stop"'), checkpoint.index('id="course-hand-b"'))

    def test_first_hand_reveals_the_same_board_and_the_winning_pair(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        hand = page.find('.//details[@class="first-hand"]')
        hero, opponent = ['Qh', 'Js'], ['8s', 'Kd']
        board = ['Qc', '8d', '3s', '5h', '2c']
        groups = hand.findall('.//span[@class="viewer-cards"]')
        for group, values in zip(groups, [hero, board[:3], board[:4], board, hero, opponent], strict=True):
            self.assertEqual([c.get('aria-label') for c in group],
                             [c.get('aria-label') for c in document(course.cards(values)).findall('.//*[@role="img"]')])
        self.assertEqual(len(set(hero + opponent + board)), 9)
        self.assertEqual(best(hero + board), (1, 12, 11, 8, 5))
        self.assertEqual(best(opponent + board), (1, 8, 13, 12, 5))
        fold, call = hand.findall('div/ol/li/details')
        self.assertIn('unmatched 4', ''.join(fold.itertext()))
        self.assertIn('12 chips', ''.join(call.itertext()))
        self.assertIn('gained 6 chips', ''.join(call.itertext()))

    def test_chip_rows_compare_each_attempt_only_inside_its_feedback(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        starter = page.find('.//section[@class="course-starter"]')
        diagrams = starter.findall('.//div[@class="starter-chips"]')
        expected = [('Call 4 chips', 4, 0, 4), ('Add 2 chips', 6, 2, 2),
                    ('Add 4 chips', 6, 2, 4), ('Compare your explanation', 9, 2, 7),
                    ('Add 6 chips', 6, 2, 6)]
        choices = starter.findall('.//details')
        for diagram, (action, target, paid, added) in zip(diagrams, expected, strict=True):
            choice = next(item for item in choices if item.findtext('summary') == action)
            self.assertIs(choice.find('div/div[@class="starter-chips"]'), diagram)
            self.assertEqual(diagram.get('aria-hidden'), 'true')
            upper, lower = diagram.findall('div')
            self.assertEqual(len(upper.findall('i')), target)
            self.assertEqual([chip.get('class') for chip in lower.findall('i')],
                             ['paid'] * paid + [None] * added)
            self.assertEqual(diagram.findall('span')[1].text, f'{paid} paid + {added} added = {paid + added}')

    def test_first_activity_prices_only_the_current_betting_round(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        starter = page.find('.//section[@class="course-starter"]')
        self.assertEqual(starter.find('h2').get('id'), 'first-decisions-start')
        steps = starter.findall('div[@class="starter-step"]')
        groups = set()
        for step, (total, paid) in zip(steps, [(0, 0), (4, 0), (6, 2)], strict=True):
            self.assertNotIn('hidden', step.attrib)
            self.assertEqual([d.text for d in step.findall('dl/div/dd')],
                             [f'{total} chips', f'{paid} chips'])
            choices = step.findall('details')
            self.assertEqual(len(choices), 3)
            group = choices[0].get('name')
            self.assertTrue(group)
            self.assertNotIn(group, groups)
            groups.add(group)
            for choice in choices:
                self.assertEqual(choice.get('name'), group)
                self.assertNotIn('open', choice.attrib)
                self.assertTrue(choice.find('div/p/strong').text)
            action = 'Check' if total == paid else ('Add' if paid else 'Call') + f' {total - paid} chips'
            self.assertEqual([c.find('summary').text for c in choices if 'data-match' in c.attrib], [action])
        recall = steps[-1].find('.//details[@class="starter-recall"]')
        self.assertIn('9 − 2 = 7 chips', ''.join(recall.itertext()))
        self.assertEqual(starter.find('nav/a').get('href'), '/poker/first-decisions/#course-first-pass-title')

    def test_shareable_starter_and_lesson_one_handoff(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        starter = page.find('.//section[@class="course-starter"]')
        link = starter.find('.//a[@data-starter-link]')
        self.assertEqual(link.get('href'), course.ROUTE + '#' + starter.find('h2').get('id'))
        self.assertIn('hidden', starter.find('.//button[@data-copy-starter]').attrib)
        recall = starter.find('.//details[@class="starter-recall"]')
        self.assertIn('Five-minute practice complete.', ''.join(recall.itertext()))
        self.assertEqual([a.get('href') for a in recall.findall('.//a')], [
            '/poker/first-decisions/#course-first-pass-title',
            '/poker/study/#progress-title-first-decisions',
        ])

    def test_one_hand_routes_go_straight_to_the_matching_short_lesson(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        welcome = page.find('.//div[@class="course-welcome"]')
        direct = welcome.find('.//p[@class="course-promise"]/a')
        chooser = welcome.find('.//nav[@class="course-placement"]')
        self.assertIn('Q♥ J♠', ''.join(chooser.find('p').itertext()))
        self.assertIn('Q♣ 8♦ 3♠', ''.join(chooser.find('p').itertext()))
        links = chooser.findall('a')
        self.assertEqual(direct.get('href'), links[0].get('href'))
        for n, (link, (slug, _)) in enumerate(zip(links, course.LESSONS[:3], strict=True), 1):
            route = f'/poker/{slug}/'
            self.assertEqual(link.get('href'), route + '#course-first-pass-title')
            self.assertIn('?', ''.join(link.itertext()))
            lesson = document(self.outputs[build.output_path(route)])
            self.assertEqual(len(lesson.findall('.//*[@id="course-first-pass-title"]')), 1)
            self.assertIn(f'Stage {n} of 6', ''.join(lesson.itertext()))

    def test_course_entrance_links_to_the_study_desk_resume_control(self):
        page = document(self.outputs[build.output_path(course.ROUTE)])
        entrance = page.find('.//div[@class="link-row course-entry-actions"]')
        self.assertEqual([a.get('href') for a in entrance.findall('a')], [
            '#first-decisions-start', '#card-basics', '/poker/study/#progress-resume',
        ])
        desk = document(self.outputs[build.output_path('/poker/study/')])
        resume = desk.find('.//a[@id="progress-resume"]')
        self.assertEqual(resume.get('href'), '/poker/first-decisions/#course-first-pass-title')

    def test_river_practice_route_and_study_card_share_all_five_destinations(self):
        expected = [
            '/poker/beginner-checkpoint/#course-hand-call-comparison',
            '/poker/practice-room/#price-after-raise',
            '/poker/turn-and-river-decisions/#mixed-pot-share',
            '/poker/ranges-for-beginners/#weight-a-tie',
            '/poker/betting-with-a-purpose/#when-a-tie-folds',
        ]
        page = self.outputs[build.output_path(course.ROUTE)]
        route = next(section for section in document(page).iter('section')
                     if section.get('aria-labelledby') == 'river-practice')
        self.assertEqual([link.get('href') for link in route.findall('ol/li/a')], expected)
        for item, href in zip(route.findall('ol/li'), expected, strict=True):
            exercise = item.find('a')
            plan = item.find('span/a')
            self.assertEqual(plan.get('href'), '/poker/study/#plan-river-' + href.split('#', 1)[1])
            self.assertEqual(plan.get('aria-describedby'), exercise.get('id'))
        sheet = self.outputs[Path('downloads/poker-beginner-study-card.txt')]
        river_notes = sheet.split('FIVE RIVER EXERCISES\n', 1)[1].split('\nRIVER SELF-CHECK\n', 1)[0]
        self.assertEqual([line for line in river_notes.splitlines() if line.startswith('https://')],
                         ['https://nolankido.com' + href for href in expected])
        for href in expected:
            path, anchor = href.split('#', 1)
            self.assertIn(f'id="{anchor}"', self.outputs[build.output_path(path)])
        self.assertIn(['river-practice', 'Practice five river decisions'], build.search_sections.headings(page))
        self.assertNotIn('2.4 chips more than folding', river_notes)

    def test_river_self_check_combines_raise_price_and_weighted_ties(self):
        start, bet, raised_to = 14, 6, 18
        call = raised_to - bet
        final_pot = start + bet + raised_to + call
        price = Fraction(call, final_pot)
        shares = [(1 + Fraction(ties, 2)) / (1 + ties + 7) for ties in (2, 4)]
        self.assertLess(shares[0], price)
        self.assertGreater(shares[1], price)
        self.assertEqual([final_pot * share - call for share in shares], [-2, Fraction(1, 2)])

        page = self.outputs[build.output_path(course.ROUTE)]
        exercise = document(page).find('.//section[@aria-labelledby="river-call-self-check"]')
        checker = exercise.find('details[@id="river-math"]')
        self.assertIn('hidden', checker.attrib)
        self.assertNotIn('open', checker.attrib)
        steps = checker.findall('.//fieldset')
        self.assertEqual([step.get('data-river-step') for step in steps], ['price', 'A', 'B'])
        self.assertEqual([int(step.get('data-ties')) for step in steps[1:]], [2, 4])
        for step in steps:
            self.assertIsNotNone(step.find('p[@role="status"]'))
            self.assertEqual(len(step.findall('.//label/input')), 2)
        answer = exercise.find('details[@id="check-river-call-models"]')
        self.assertEqual(answer.get('id'), 'check-river-call-models')
        self.assertNotIn('open', answer.attrib)
        results = ' '.join(answer.itertext())
        self.assertIn(f'{call} / {final_pot} = {float(price):.0%}', results)
        for share in shares:
            self.assertIn(f'= {float(share):.0%}', results)
            self.assertIn(f'{abs(float(final_pot * share - call)):g} chips', results)
        self.assertEqual({link.get('href') for link in answer.iter('a')}, {
            '/poker/practice-room/#price-after-raise', '/poker/ranges-for-beginners/#weight-a-tie',
        })
        record = next(p for p in self.pages if p['path'] == course.ROUTE)
        passage = next(s['text'] for s in poker_finder.guide_sections(ROOT, record, {})
                       if s['anchor'] == 'river-call-self-check')
        self.assertIn('In model B, give the tying hands weight 4', passage)
        notes = self.outputs[Path('downloads/poker-beginner-study-card.txt')].split('RIVER SELF-CHECK\n', 1)[1]
        prompt = exercise.find('div[@id="river-call-prompt"]')
        paragraphs = [''.join(p.itertext()) for p in prompt.findall('p')]
        self.assertEqual(len(paragraphs), 3)
        self.assertEqual([' '.join(p.split()) for p in notes.strip().split('\n\n')[:3]], paragraphs)
        self.assertLess(notes.index('Break-even share'), notes.index('Model A expected share'))
        self.assertLess(notes.index('Model A chip gain or loss'), notes.index('Model B expected share'))
        self.assertLess(notes.index('Model B chip gain or loss'), notes.index('Check your reasoning online'))
        download = exercise.find('.//a[@download]')
        self.assertEqual(download.get('href'), '/downloads/poker-beginner-study-card.txt')
        self.assertIn('https://nolankido.com' + course.ROUTE + '#river-call-self-check', notes)
        for worked_value in ('24%', '20%', '25%', '0.5 chips'):
            self.assertNotIn(worked_value, passage)
            self.assertNotIn(worked_value, notes)

    def test_river_retry_changes_the_call_price_with_model_b_fixed(self):
        share = (1 + Fraction(4, 2)) / (1 + 4 + 7)
        original_call, retry_call = 18 - 6, 22 - 6
        original_pot, retry_pot = 14 + 18 * 2, 14 + 22 * 2
        retry_price = Fraction(retry_call, retry_pot)
        self.assertGreater(share, Fraction(original_call, original_pot))
        self.assertLess(share, retry_price)
        self.assertEqual(share * retry_pot - retry_call, Fraction(-3, 2))
        gains = {total: share * (14 + 2 * total) - (total - 6) for total in range(18, 23)}
        self.assertEqual([total for total, gain in gains.items() if gain == 0], [19])
        for total in range(19, 23):
            self.assertEqual(gains[total] - gains[total - 1], Fraction(-1, 2))

        page = self.outputs[build.output_path(course.ROUTE)]
        exercise = document(page).find('.//section[@aria-labelledby="river-call-self-check"]')
        retry = exercise.find('details[@id="check-river-raise-retry"]')
        self.assertNotIn('open', retry.attrib)
        answer = ' '.join(retry.itertext())
        self.assertIn('12 / 50 = 24%', answer)
        self.assertIn('gain 0.5 chips', answer)
        self.assertIn(f'{retry_call} / {retry_pot} ≈ {float(retry_price):.1%}', answer)
        self.assertIn('lose 1.5 chips', answer)
        boundary = exercise.find('details[@id="check-river-break-even"]')
        self.assertNotIn('open', boundary.attrib)
        solution = ' '.join(boundary.itertext())
        for value in ('raise to 19', '19 − 6 = 13', '0.25 × 52 − 13 = 0 chips'):
            self.assertIn(value, solution)
            self.assertNotIn(value, answer)

        notes = self.outputs[Path('downloads/poker-beginner-study-card.txt')].split('RETRY WITH A LARGER RAISE\n', 1)[1]
        prompt = exercise.find('div[@id="river-raise-retry-prompt"]')
        paragraphs = [''.join(p.itertext()) for p in prompt.findall('p')]
        self.assertEqual([' '.join(p.split()) for p in notes.strip().split('\n\n')[:2]], paragraphs)
        self.assertIn('https://nolankido.com' + course.ROUTE + '#river-raise-retry', notes)
        record = next(p for p in self.pages if p['path'] == course.ROUTE)
        passage = next(s['text'] for s in poker_finder.guide_sections(ROOT, record, {})
                       if s['anchor'] == 'river-call-self-check')
        self.assertIn('Compare a raise to 18 with a raise to 22', paragraphs[0])
        question = exercise.find('div[@id="river-break-even-prompt"]/p').text
        self.assertIn(question, passage)
        self.assertIn(question, ' '.join(notes.split()))
        for total in ('18', '22', '______'):
            self.assertIn(f'Raise to {total}    Extra to call', notes)
        for worked_value in ('27.6%', '14.5 chips', 'lose 1.5 chips', 'raise to 19', '0.25 × 52'):
            self.assertNotIn(worked_value, passage)
            self.assertNotIn(worked_value, notes)

    def test_search_reaches_each_guided_scene_without_solution_spoilers(self):
        page = next(p for p in self.pages if p['path'] == course.ROUTE)
        sections = poker_finder.guide_sections(ROOT, page, build.poker_content.load(ROOT))
        by_anchor = {s['anchor']: s for s in sections}
        for scene in self.data['hand']['scenes']:
            anchor = 'course-scene-' + scene['id']
            self.assertIn(anchor, by_anchor)
            self.assertIn(scene['question'], by_anchor[anchor]['text'])
            self.assertNotIn(scene['solution'], by_anchor[anchor]['text'])
            for _, feedback in scene['choices']:
                self.assertNotIn(feedback, by_anchor[anchor]['text'])
        self.assertIn('current pot 47', by_anchor['course-scene-river']['text'])

    def test_only_the_course_has_optional_practice_javascript(self):
        lessons = {course.ROUTE} | {'/poker/' + slug + '/' for slug, _ in course.LESSONS}
        paths = {build.output_path(route) for route in lessons | {'/poker/beginner-checkpoint/'}}
        for path, source in self.outputs.items():
            if path.suffix == '.html':
                self.assertEqual('/assets/poker-course.js?v=' in source, path == build.output_path(course.ROUTE), path)
                self.assertEqual('/assets/poker-course.css?v=' in source, path in paths, path)
        js = (ROOT / course.SCRIPT).read_text()
        for forbidden in ['fetch(', 'XMLHttpRequest', 'localStorage', 'sessionStorage', 'document.cookie', 'innerHTML', 'eval(', 'location.hash =', 'pushState', 'replaceState']:
            self.assertNotIn(forbidden, js)
        targets = check_live.targets()
        self.assertEqual(targets[course.ROUTE], (200, self.outputs[build.output_path(course.ROUTE)].encode()))
        for asset in (course.CSS, course.SCRIPT):
            self.assertEqual(targets['/' + asset], (200, (ROOT / asset).read_bytes()))

    def test_invalid_cards_stages_repairs_and_duplicate_scenes_are_rejected(self):
        variants = []
        bad = deepcopy(self.data); bad['hand']['hero'][0] = bad['hand']['board'][0]; variants.append(bad)
        bad = deepcopy(self.data); bad['hand']['scenes'][1]['id'] = bad['hand']['scenes'][0]['id']; variants.append(bad)
        bad = deepcopy(self.data); bad['hand']['scenes'][0]['repair'] = '/poker/first-decisions/#missing'; variants.append(bad)
        bad = deepcopy(self.data); bad['lessons'][0]['first_pass'][0][0] = 'missing'; variants.append(bad)
        bad = deepcopy(self.data); bad['lessons'].reverse(); variants.append(bad)
        bad = deepcopy(self.data); bad['hand']['scenes'][0]['correct'] = True; variants.append(bad)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / '_source/poker', root / '_source/poker')
            for bad in variants:
                (root / course.DATA).write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    course.load(root)


if __name__ == '__main__':
    unittest.main()
