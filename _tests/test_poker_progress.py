"""Private course progress preserves teaching, old releases and native access."""
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import json
import re
import subprocess
import unittest
from urllib.parse import urlsplit

from test_site import ROOT, Page, build
from release_snapshot import archived_directory, git_archive_files, git_bytes
import poker_progress_history as history
import poker_school_history as school


def load(name, path):
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


capture = load('progress_capture', '_reports/poker-progress/capture_history.py')
live = load('progress_live', '_scripts/check_live.py')
evaluation = load('progress_search', '_reports/poker-search-intent/evaluate.py')
PROGRESS_RELEASE = 'b923b06d4bc67ceb2ff1058262e219c996659c05'


def at_progress_release(path):
    return git_bytes(PROGRESS_RELEASE, path)


class PokerProgressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = build.build_outputs()
        cls.baseline = json.loads((ROOT / '_tests/poker-progress-baseline.json').read_text())

    def test_exact_published_parent_survives_only_the_reviewed_progress_release(self):
        b = self.baseline
        self.assertEqual(b['commit'], 'ca0264c251f2c999a8375d9e748521fe46ef22fe')
        sources = school.source_records(git_archive_files(PROGRESS_RELEASE, capture.PREFIXES))
        published = git_archive_files(PROGRESS_RELEASE, school.change()['base_outputs'])
        prior_outputs = school.outputs({Path(path): raw.decode('utf-8') for path, raw in published.items()})
        old_sources = history.source_records(sources)
        self.assertEqual((len(old_sources), len(prior_outputs)), (480, 221))
        self.assertEqual(len(sources), 483)
        self.assertEqual(capture.fingerprint({p: history.before(p, raw) for p, raw in old_sources.items()}), b['source_fingerprint'])
        self.assertEqual(capture.fingerprint({str(p): history.before(str(p), raw.encode()) for p, raw in prior_outputs.items()}), b['output_fingerprint'])
        self.assertEqual(set(history.change()['paths']), capture.SOURCE_EDITS | capture.OUTPUT_EDITS | capture.EXTRA_EDITS)
        self.assertEqual(set(history.change()['new_files']), capture.NEW_FILES)
        self.assertEqual(set(history.change()['pages']), {'privacy', 'poker-study'})
        for path, digest in b['extras'].items():
            self.assertEqual(sha256(history.before(path, at_progress_release(path))).hexdigest(), digest, path)

    def test_unknown_changes_are_not_removed_from_historical_views(self):
        for path, item in history.change()['paths'].items():
            raw = school.before(path, at_progress_release(path))
            self.assertEqual(sha256(raw).hexdigest(), item['new_sha256'], path)
            self.assertEqual(sha256(history.before(path, raw)).hexdigest(), item['old_sha256'], path)
            mutation = raw + b'Unreviewed change'
            self.assertEqual(history.before(path, mutation), mutation, path)
        for path, digest in history.change()['new_files'].items():
            raw = at_progress_release(path)
            self.assertEqual(sha256(raw).hexdigest(), digest, path)
            self.assertEqual(history.source_records({path: raw}), {})
            self.assertEqual(history.source_records({path: raw + b'Unreviewed'}), {path: raw + b'Unreviewed'})
        for key, pair in history.change()['pages'].items():
            self.assertEqual(history.pages([pair['new']]), [pair['old']], key)
            self.assertEqual(pair['old'], dict(pair['new'], updated=pair['old']['updated']), key)
            pages = deepcopy(build.public_pages())
            next(p for p in pages if p['id'] == key)['description'] += ' Unreviewed claim'
            self.assertIn('Unreviewed claim', next(p for p in history.pages(pages) if p['id'] == key)['description'])
        self.assertEqual(history.before('unknown.bin', b'\xff\x00'), b'\xff\x00')

    def test_instructional_material_is_identical_except_the_explicit_operating_notice(self):
        original_sentence = 'The website does not receive this file or save your progress.'
        new_notice = ("The website does not receive this file or your answers.',\n"
                      "             'Optional lesson marks can stay in your browser through the Study desk:',\n"
                      "             'https://nolankido.com/poker/study/#course-progress")
        for path, digest in self.baseline['teaching_inputs'].items():
            published = at_progress_release(path)
            if path == '_scripts/poker_course.py':
                previous = history.before(path, published)
                self.assertEqual(previous.decode().count(original_sentence), 1)
                self.assertEqual(published.decode(), previous.decode().replace(original_sentence, new_notice))
            else:
                self.assertEqual(sha256(published).hexdigest(), digest, path)
        sheet_path = 'downloads/poker-beginner-study-card.txt'
        sheet = at_progress_release(sheet_path).decode()
        previous = history.before(sheet_path, sheet)
        self.assertEqual(sheet, previous.replace(original_sentence,
            'The website does not receive this file or your answers.\n'
            'Optional lesson marks can stay in your browser through the Study desk:\n'
            'https://nolankido.com/poker/study/#course-progress'))

    def test_native_course_destinations_scoped_assets_and_live_verification(self):
        study = Page(self.outputs[Path('poker/study/index.html')])
        links = {a.get('href') for a in study.tags('a')}
        reading_paths = {urlsplit(link).path for link in links if link}
        course = json.loads((ROOT / '_source/poker/beginner-course.json').read_text())
        for lesson in course['lessons']:
            self.assertIn('/poker/' + lesson['slug'] + '/', reading_paths)
            self.assertIn(lesson['practice'], links)
        self.assertIn('/downloads/poker-beginner-study-card.txt', links)
        self.assertIn('/poker/beginner-checkpoint/#course-hand-b', links)
        self.assertIn('checkpoint-hand-b', {option.get('value') for option in study.tags('option')})
        self.assertIn('progress-hand-b', {div.get('id') for div in study.tags('div')})
        checkpoint = Page(self.outputs[Path('poker/beginner-checkpoint/index.html')])
        self.assertIn('/poker/study/#progress-hand-b', {a.get('href') for a in checkpoint.tags('a')})
        hand_b = next(panel for panel in checkpoint.tags('details') if panel.get('id') == 'course-hand-b')
        self.assertNotIn('open', hand_b)
        for path, content in self.outputs.items():
            if path.suffix != '.html':
                continue
            scripts = [urlsplit(s['src']).path for s in Page(content).tags('script') if s.get('src')]
            self.assertEqual(scripts.count('/assets/poker-progress.js'), int(path == Path('poker/study/index.html')), str(path))
        targets = live.targets(ROOT)
        self.assertEqual(targets['/poker/study/'], (200, self.outputs[Path('poker/study/index.html')].encode()))
        for asset in ('assets/poker-progress.js', 'assets/poker-progress.css'):
            self.assertEqual(targets['/' + asset], (200, (ROOT / asset).read_bytes()))
        privacy = self.outputs[Path('privacy/index.html')]
        for phrase in ['Optional Poker Foundations progress', 'one entry in your browser', 'without progress events', 'does not upload the file or enable device saving']:
            self.assertIn(phrase, privacy)

    def test_compatible_revisions_keep_existing_progress_fields_and_destinations(self):
        current = build.poker_progress.config(ROOT)
        destinations = {item['id']: item['href'] for item in current['destinations']}
        additions = ('river:', 'question:', 'retry:', 'hand-a:', 'hand-b:')
        original_ids = {ident for ident in destinations if not ident.startswith(additions)} - {'checkpoint-hand-a', 'checkpoint-hand-b'}
        revisions = current['compatibleRevisions']
        self.assertTrue(revisions)
        for revision in revisions:
            with self.subTest(revision=revision):
                commit = build.poker_progress.COMPATIBLE_REVISIONS[revision]
                source = subprocess.check_output(['git', 'show', f'{commit}:poker/study/index.html'], cwd=ROOT, text=True)
                payload = re.search(r'<script type="application/json" id="poker-progress-data">(.*?)</script>', source, re.S)
                self.assertIsNotNone(payload)
                archived = json.loads(payload[1])
                self.assertEqual(archived['revision'], revision)
                for field in ('format', 'version', 'course', 'storageKey'):
                    self.assertEqual(archived[field], current[field], field)
                for field in ('lessons', 'states'):
                    self.assertEqual({item['id'] for item in archived[field]}, {item['id'] for item in current[field]}, field)
                old_destinations = {item['id']: item['href'] for item in archived['destinations']}
                self.assertGreaterEqual(old_destinations.keys(), original_ids)
                self.assertEqual(old_destinations, {ident: destinations.get(ident) for ident in old_destinations})

    def test_visit_links_offer_the_next_start_without_changing_old_tasks(self):
        desk = self.outputs[Path('poker/study/index.html')]
        config = build.poker_progress.config(ROOT)
        tasks = {item['id']: item['href'] for item in config['destinations']}
        self.assertEqual(tasks['checkpoint'], '/poker/beginner-checkpoint/')
        self.assertEqual(tasks['checkpoint-hand-a'], '/poker/beginner-checkpoint/#course-hand')
        lessons = config['lessons']
        targets = [lessons[2]['read'], lessons[4]['read'], tasks['checkpoint-hand-a']]
        for visit, (lesson, target) in enumerate(zip(lessons[1::2], targets, strict=True), 2):
            source = self.outputs[build.output_path(lesson['read'].split('#')[0])]
            anchor = f'plan-visit-{visit}'
            self.assertEqual(source.count(f'href="/poker/study/#{anchor}"'), 1)
            panel = re.search(rf'<div class="progress-question-plan" id="{anchor}">(.*?)</div>', desk)
            self.assertIsNotNone(panel)
            self.assertEqual(Page(panel[1]).tags('a')[0]['href'], target)
            self.assertEqual(tasks[Page(panel[1]).tags('button')[0]['value']], target)

    def test_river_plans_keep_previous_records_and_match_resume_targets(self):
        path = Path('poker/study/index.html')
        previous = git_bytes('031d212861066c7292045cc5c0814d8fb49266a9', path.as_posix()).decode()
        payload = re.search(r'<script type="application/json" id="poker-progress-data">(.*?)</script>', previous, re.S)
        self.assertIsNotNone(payload)
        expected = json.loads(payload[1])
        current = build.poker_progress.config(ROOT)
        river = [item for item in current['destinations'] if item['id'].startswith('river:')]
        check = {'id': 'river:river-call-self-check', 'label': 'River call self-check',
                 'href': '/poker/free-poker-learning-path/#river-call-self-check'}
        retry_url = '/poker/free-poker-learning-path/#river-raise-retry'
        retry = {'id': 'river:river-raise-retry', 'label': 'Retry with a larger raise', 'href': retry_url}
        self.assertEqual([(item['label'], item['href']) for item in river[:-2]], list(build.poker_course.RIVER_PRACTICE))
        self.assertEqual(river[-2:], [check, retry])
        extra = ('question:', 'retry:', 'hand-a:', 'hand-b:', 'checkpoint-hand-a')
        self.assertEqual([item for item in current['destinations'] if not item['id'].startswith(extra)],
                         expected.pop('destinations') + [check, retry])
        previous_revision = expected.pop('revision')
        archived_revisions = expected.pop('compatibleRevisions')
        self.assertIn(previous_revision, current['compatibleRevisions'])
        self.assertGreaterEqual(set(current['compatibleRevisions']), set(archived_revisions))
        self.assertEqual({key: current[key] for key in expected}, expected)

        study = self.outputs[path]
        group = re.search(r'<optgroup label="River practice">(.*?)</optgroup>', study, re.S)
        self.assertIsNotNone(group)
        self.assertEqual([option['value'] for option in Page(group[1]).tags('option')], [item['id'] for item in river])
        for item in river:
            route, anchor = item['href'].split('#', 1)
            self.assertIn(f'id="{anchor}"', self.outputs[build.output_path(route)])
            plan_id = 'plan-river-' + anchor.removeprefix('river-')
            plan = re.search(f'<div class="progress-river-plan" id="{plan_id}">(.*?)</div>', study)
            self.assertIsNotNone(plan)
            panel = Page(plan[1])
            self.assertEqual(panel.tags('a')[0]['href'], item['href'])
            self.assertEqual(panel.tags('button')[0]['value'], item['id'])
        course_page = self.outputs[build.output_path(retry_url.split('#', 1)[0])]
        self.assertIn('href="/poker/study/#plan-river-call-self-check">Plan this self-check in the Study Desk</a>', course_page)
        self.assertIn('href="/poker/study/#plan-river-raise-retry">Plan this retry in the Study Desk</a>', course_page)

    def test_each_practice_question_has_a_matching_study_desk_plan(self):
        practice = build.poker_practice
        study = self.outputs[Path('poker/study/index.html')]
        room = self.outputs[build.output_path(practice.ROUTE)]
        group = re.search(r'<optgroup label="Practice room questions">(.*?)</optgroup>', study, re.S)
        self.assertIsNotNone(group)
        questions = [case for unit in practice.load(ROOT)['units'] for case in unit['cases']]
        self.assertEqual([option['value'] for option in Page(group[1]).tags('option')],
                         ['question:' + case['id'] for case in questions])
        for case in questions:
            case_id = case['id']
            with self.subTest(case=case_id):
                plan_id = 'plan-exercise-' + case_id
                panel = re.search(rf'<div class="progress-question-plan" id="{plan_id}">(.*?)</div>', study)
                answer = re.search(rf'<article class="drill-case" id="exercise-{case_id}".*?</article>', room, re.S)
                self.assertIsNotNone(panel)
                self.assertIsNotNone(answer)
                self.assertEqual(Page(panel[1]).tags('a')[0]['href'], practice.ROUTE + '#exercise-' + case_id)
                self.assertEqual(Page(panel[1]).tags('button')[0]['value'], 'question:' + case_id)
                plan = next(link for link in Page(answer[0]).tags('a') if 'data-drill-plan' in link)
                self.assertEqual(plan['href'], '/poker/study/#' + plan_id)
                self.assertEqual(plan['target'], '_blank')

    def test_checkpoint_retries_plan_the_exact_changed_prompt(self):
        study = self.outputs[Path('poker/study/index.html')]
        checkpoint = self.outputs[Path('poker/beginner-checkpoint/index.html')]
        group = re.search(r'<optgroup label="Checkpoint retries">(.*?)</optgroup>', study, re.S)
        self.assertIsNotNone(group)
        labels = ('one', 'two', 'three', 'four', 'five', 'six')
        self.assertEqual([option['value'] for option in Page(group[1]).tags('option')],
                         ['retry:' + label for label in labels])
        for label in labels:
            with self.subTest(label=label):
                plan_id = 'plan-checkpoint-retry-' + label
                prompt_id = f'retry-{label}-question'
                panel = re.search(rf'<div class="progress-question-plan" id="{plan_id}">(.*?)</div>', study)
                feedback = re.search(rf'<details [^>]*id="answer-{label}">.*?</details>', checkpoint, re.S)
                self.assertIsNotNone(panel)
                self.assertIsNotNone(feedback)
                self.assertEqual(Page(panel[1]).tags('a')[0]['href'], '/poker/beginner-checkpoint/#' + prompt_id)
                self.assertEqual(Page(panel[1]).tags('button')[0]['value'], 'retry:' + label)
                self.assertEqual(checkpoint.count(f'id="{prompt_id}"'), 1)
                self.assertIn('/poker/study/#' + plan_id, [link['href'] for link in Page(feedback[0]).tags('a')])

    def test_hand_plans_match_all_eight_decision_stops(self):
        study = self.outputs[Path('poker/study/index.html')]
        checkpoint = self.outputs[Path('poker/beginner-checkpoint/index.html')]
        streets = ('preflop', 'flop', 'turn', 'river')
        for hand in ('a', 'b'):
            group = re.search(rf'<optgroup label="Hand {hand.upper()} decisions">(.*?)</optgroup>', study, re.S)
            self.assertIsNotNone(group)
            self.assertEqual([option['value'] for option in Page(group[1]).tags('option')],
                             [f'hand-{hand}:{street}' for street in streets])
            for street in streets:
                with self.subTest(hand=hand, street=street):
                    plan_id = f'plan-hand-{hand}-{street}'
                    stop_id = f'course-hand-{hand}-{street}'
                    panel = re.search(rf'<div class="progress-question-plan" id="{plan_id}">(.*?)</div>', study)
                    self.assertIsNotNone(panel)
                    self.assertEqual(Page(panel[1]).tags('a')[0]['href'], '/poker/beginner-checkpoint/#' + stop_id)
                    self.assertEqual(Page(panel[1]).tags('button')[0]['value'], f'hand-{hand}:{street}')
                    self.assertIn(f'id="{stop_id}"', checkpoint)
                    self.assertEqual(checkpoint.count(f'href="/poker/study/#{plan_id}"'), 1)

    def test_teaching_review_remains_pending_with_the_same_mechanical_evidence(self):
        folder = '_reports/poker-teaching-review'
        scope = json.loads(at_progress_release(folder + '/scope.json'))
        self.assertEqual(scope['human_review'], 'pending')
        self.assertEqual(set(scope['source_files']), set(self.baseline['teaching_inputs']))
        for path, digest in scope['source_files'].items():
            self.assertEqual(sha256(at_progress_release(path)).hexdigest(), digest, path)
        changes = {p for p, digest in scope['source_files'].items() if digest != self.baseline['teaching_inputs'][p]}
        self.assertEqual(changes, {'_scripts/poker_course.py'})
        self.assertNotEqual(scope['fingerprint'], self.baseline['teaching_fingerprint'])
        form = at_progress_release(folder + '/review-form.md').decode()
        self.assertEqual(form.count('| unreviewed |'), 18)
        evidence = json.loads(at_progress_release(folder + '/mechanics.json'))
        self.assertEqual(len(evidence['cases']), 28)

    def test_search_preserves_all_declared_results_and_passages(self):
        inputs = ('poker/find/index.html', 'assets/poker-finder.js', str(evaluation.FOLDER / 'queries.json'))
        with archived_directory(PROGRESS_RELEASE, inputs) as root:
            current = evaluation.evaluate(root)
            previous = evaluation.evaluate(root, study_list_release=True)
        self.assertEqual(previous, json.loads((ROOT / '_reports/poker-study-list/search-results.json').read_text()))
        self.assertEqual(current, json.loads((ROOT / '_reports/poker-progress/search-results.json').read_text()))
        self.assertEqual(set(current), set(previous))
        for key in current:
            if key != 'index_sha256':
                self.assertEqual(current[key], previous[key], key)
        self.assertNotEqual(current['index_sha256'], previous['index_sha256'])
        self.assertEqual((current['entries'], current['target_hits_top_three'], current['total_queries']), (284, 30, 30))


if __name__ == '__main__':
    unittest.main()
