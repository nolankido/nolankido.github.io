"""Worked-example practice, changed attempts, mixed sets and honest review notes."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import json
import os
from playwright.sync_api import sync_playwright, expect
from field_guide_browser import QuietHandler, ROOT
from learning_path_browser import SPACING

ROUTE = '/poker/beginner-practice/'
UNITS = json.loads((ROOT / '_source/poker/beginner-practice.json').read_text())['units']
CHECKPOINT_LINKS = {
    lesson['slug']: lesson['practice']
    for lesson in json.loads((ROOT / '_source/poker/beginner-course.json').read_text())['lessons']
}
DIFFERENT_QUESTION = 'Try a different question (new tab)'
REVIEW_LESSON = 'Review this idea (new tab)'


def enter(page, element):
    element.focus()
    page.keyboard.press('Enter')


def choose(page, item, value):
    item.locator('input[value="' + str(value) + '"]').focus()
    page.keyboard.press('Space')


def check_link_tab(page, link, origin, href):
    parent_url = page.url
    expect(link).to_have_attribute('href', href)
    with page.context.expect_page() as opening:
        enter(page, link)
    destination = opening.value
    try:
        expect(destination).to_have_url(origin + href)
        fragment = urlsplit(href).fragment
        if fragment:
            expect(destination.locator('#' + fragment)).to_be_in_viewport()
        assert destination.evaluate('window.opener === null')
    finally:
        destination.close()
    expect(page).to_have_url(parent_url)


def check_different_question(page, link, origin, case):
    fragment = '#exercise-' + case['id']
    expect(link).to_have_attribute('href', ROUTE + fragment)
    parent_url = page.url
    with page.context.expect_page() as opening:
        enter(page, link)
    fresh = opening.value
    try:
        expect(fresh).to_have_url(origin + ROUTE + fragment)
        expect(fresh.locator('[data-drill-room]')).to_have_class('drill-room drills-enhanced')
        expect(fresh.locator('[data-drill-case]:visible')).to_have_id(fragment[1:])
        case_view = fresh.locator(fragment)
        expect(case_view.locator('h3')).to_be_in_viewport()
        expect(fresh.locator('[data-drill-model]:visible')).to_have_count(0)
        expect(fresh.locator('[data-drill-example-button]:visible')).to_be_visible()
        expect(case_view.locator('[data-drill-choices]')).to_be_hidden()
        expect(case_view.locator('[data-drill-answer]')).to_be_hidden()
        expect(case_view.locator('input:checked')).to_have_count(0)
        assert fresh.evaluate('window.opener === null')
        enter(fresh, case_view.locator('[data-drill-choices-button]'))
        choose(fresh, case_view, case['correct'])
        enter(fresh, case_view.locator('[data-drill-check]'))
        expect(case_view.locator('[data-drill-status]')).to_contain_text('Your choice matches')
    finally:
        fresh.close()
    expect(page).to_have_url(parent_url)


def check_checkpoint_handoff(page, link, origin, href):
    parent_url = page.url
    rows = page.locator('[data-drill-review-list] > li')
    results = rows.all_inner_texts()
    with page.context.expect_page() as opening:
        enter(page, link)
    checkpoint = opening.value
    try:
        expect(checkpoint).to_have_url(origin + href)
        question = checkpoint.locator('#' + urlsplit(href).fragment)
        expect(question).to_be_in_viewport()
        scene = question.locator('..')
        expect(scene.locator('details')).to_have_count(2)
        expect(scene.locator('details[open]')).to_have_count(0)
        answer = scene.locator('details').first
        enter(checkpoint, answer.locator('summary'))
        expect(answer.locator('div')).to_be_visible()
        assert checkpoint.evaluate('window.opener === null')
    finally:
        checkpoint.close()
    expect(page).to_have_url(parent_url)
    expect(page.locator('#practice-review-title')).to_be_visible()
    assert rows.all_inner_texts() == results


def check_practice_skips(page, origin):
    mixed_cases = [UNITS[index]['cases'][index % 3] for index in (3, 0, 5, 2, 1, 4)]
    for width, mixed, cases in ((320, False, UNITS[0]['cases']), (1440, True, mixed_cases)):
        page.set_viewport_size({'width': width, 'height': 950})
        page.goto(origin + ROUTE)
        if mixed:
            enter(page, page.locator('[data-drill-mix]'))
        first = page.locator('#exercise-' + cases[0]['id'])
        enter(page, first.locator('[data-drill-choices-button]'))
        choose(page, first, cases[0]['correct'])
        expect(first.locator('input:checked')).to_have_count(1)

        for index, case in enumerate(cases):
            item = page.locator('#exercise-' + case['id'])
            expect(item).to_be_visible()
            if index:
                expect(item.locator('h3')).to_be_focused()
            expect(item.locator('[data-drill-answer]')).to_be_hidden()
            expect(page.locator('[data-drill-next]')).to_be_disabled()
            label = 'Skip to review' if index == len(cases) - 1 else 'Skip for now'
            enter(page, page.get_by_role('button', name=label, exact=True))
            expect(item.locator('[data-drill-answer]')).to_be_hidden()

        title = page.locator('#practice-review-title')
        rows = page.locator('[data-drill-review-list] > li')
        expect(title).to_be_focused()
        expect(rows).to_have_count(len(cases))
        expect(rows.filter(has_text='Skipped for now')).to_have_count(len(cases))
        expect(rows.get_by_role('link', name=REVIEW_LESSON, exact=True)).to_have_count(0)
        expect(rows.get_by_role('link', name=DIFFERENT_QUESTION)).to_have_count(0)
        for row, case in zip(rows.all(), cases):
            plan = row.get_by_role('link', name='Plan this question for later (new tab)')
            expect(plan).to_have_attribute('href', '/poker/study/#plan-exercise-' + case['id'])
            expect(plan).to_have_attribute('target', '_blank')
        expect(page.locator('[data-drill-skip]')).to_be_hidden()

        enter(page, rows.first.get_by_role('button', name='Try question 1', exact=True))
        expect(first.locator('h3')).to_be_focused()
        expect(first.locator('[data-drill-choices]')).to_be_hidden()
        expect(first.locator('[data-drill-answer]')).to_be_hidden()
        expect(first.locator('input:checked')).to_have_count(0)
        expect(page.locator('[data-drill-skip]')).to_be_hidden()
        enter(page, first.locator('[data-drill-choices-button]'))
        choose(page, first, cases[0]['correct'])
        enter(page, first.locator('[data-drill-check]'))
        enter(page, page.get_by_role('button', name='Back to review'))
        expect(title).to_be_focused()
        expect(rows.first).to_contain_text('Choice matched')
        expect(rows.filter(has_text='Skipped for now')).to_have_count(len(cases) - 1)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


def check_recap_retries(page, origin):
    cases = UNITS[0]['cases']
    review_title = page.locator('#practice-review-title')
    rows = page.locator('[data-drill-review-list] > li')
    back = page.get_by_role('button', name='Back to review')
    for width in (320, 1440):
        page.set_viewport_size({'width': width, 'height': 950})
        page.goto('about:blank')
        page.goto(origin + ROUTE + '#exercise-' + cases[2]['id'])
        last = page.locator('#exercise-' + cases[2]['id'])
        skill = page.locator('#practice-calls')
        model = skill.locator('[data-drill-model]')
        worked_example = skill.get_by_role('button', name='See the worked example')
        expect(last).to_be_visible()
        expect(model).to_be_hidden()
        expect(worked_example).to_be_visible()
        enter(page, last.locator('[data-drill-choices-button]'))
        choose(page, last, cases[2]['correct'])
        enter(page, last.locator('[data-drill-check]'))
        enter(page, page.get_by_role('button', name='Review this visit'))
        expect(review_title).to_be_focused()
        expect(rows).to_have_count(3)
        expect(rows.nth(0)).to_contain_text('No answer recorded')
        expect(rows.nth(1)).to_contain_text('No answer recorded')
        expect(rows.nth(2)).to_contain_text('Choice matched without an example shown')

        first = page.locator('#exercise-' + cases[0]['id'])
        enter(page, rows.nth(0).get_by_role('button', name='Try question 1'))
        expect(first.locator('h3')).to_be_focused()
        expect(first.locator('[data-drill-answer]')).to_be_hidden()
        expect(page.locator('[data-drill-next]')).to_be_hidden()
        enter(page, back)
        expect(review_title).to_be_focused()
        expect(rows.nth(0)).to_contain_text('No answer recorded')

        enter(page, rows.nth(0).get_by_role('button', name='Try question 1'))
        enter(page, worked_example)
        expect(model).to_have_attribute('open', '')
        expect(model.locator('summary')).to_be_focused()
        enter(page, first.locator('[data-drill-choices-button]'))
        choose(page, first, cases[0]['correct'])
        enter(page, first.locator('[data-drill-check]'))
        enter(page, back)
        expect(rows.nth(0)).to_contain_text('Choice matched; an example was shown')
        expect(rows.nth(1)).to_contain_text('No answer recorded')

        second = page.locator('#exercise-' + cases[1]['id'])
        enter(page, rows.nth(1).get_by_role('button', name='Try question 2'))
        expect(second.locator('h3')).to_be_focused()
        enter(page, second.locator('[data-drill-unsure]'))
        enter(page, back)
        expect(review_title).to_be_focused()
        expect(rows.nth(1)).to_contain_text('Revisit after an uncertain or different answer')
        expect(rows.nth(2)).to_contain_text('Choice matched')
        expect(rows.get_by_role('button', name='Try question 2', exact=True)).to_have_count(0)

        retry = rows.nth(1).get_by_role('button', name='Retry question 2')
        other_rows = [rows.nth(index).inner_text() for index in (0, 2)]
        repair = rows.nth(1).get_by_role('link', name=REVIEW_LESSON, exact=True)
        expect(repair).to_have_attribute('href', cases[1]['repair'])
        for finish_retry in (False, True):
            enter(page, retry)
            expect(second.locator('h3')).to_be_focused()
            expect(second.locator('[data-drill-answer]')).to_be_hidden()
            expect(second.locator('[data-drill-choices]')).to_be_hidden()
            expect(second.locator('input:checked')).to_have_count(0)
            expect(page.locator('[data-drill-next]')).to_be_hidden()
            if finish_retry:
                enter(page, second.locator('[data-drill-choices-button]'))
                choose(page, second, cases[1]['correct'])
                enter(page, second.locator('[data-drill-check]'))
            enter(page, back)
            expect(review_title).to_be_focused()
            assert [rows.nth(index).inner_text() for index in (0, 2)] == other_rows
            expect(repair).to_have_attribute('href', cases[1]['repair'])
            if finish_retry:
                expect(rows.nth(1)).to_contain_text('Choice matched on the latest attempt')
            else:
                expect(rows.nth(1)).to_contain_text('Revisit after an uncertain or different answer')
        expect(rows.get_by_role('button', name='Retry question 2')).to_have_count(1)
        expect(rows.get_by_role('link', name=DIFFERENT_QUESTION)).to_have_count(0)
        expect(rows.nth(0).get_by_role('button')).to_have_count(0)
        expect(rows.nth(2).get_by_role('button')).to_have_count(0)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = 'http://127.0.0.1:' + str(server.server_port)
    shots = Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    report = {'changed_questions': 0, 'mixed_questions': 0, 'different_questions': 0, 'lesson_tabs': 0,
              'lesson_arrivals': 0, 'checkpoint_handoffs': 0, 'fallbacks': 0, 'axe': []}
    errors = []
    try:
        with sync_playwright() as pw:
            opts = {'headless': True}
            if os.environ.get('CHROMIUM_PATH'):
                opts['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**opts)
            context = browser.new_context(accept_downloads=True, reduced_motion='reduce')
            context.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 950})
                assert page.goto(origin + ROUTE).status == 200
                page.evaluate('()=>document.fonts.ready.then(()=>true)')
                root = page.locator('[data-drill-room]')
                expect(root).to_have_class('drill-room drills-enhanced')
                requests = []
                def listener(request):
                    # Chromium can re-fetch the tab icon during native fragment navigation.
                    if (request.method, request.resource_type, request.url) != ('GET', 'other', origin + '/favicon.svg'):
                        requests.append(request.url)
                page.on('request', listener)
                for unit in UNITS:
                    enter(page, root.locator('[data-drill-skill="' + unit['id'] + '"]'))
                    active = root.locator('#practice-' + unit['id'])
                    expect(page).to_have_url(origin + ROUTE + '#practice-' + unit['id'])
                    expect(active.locator('h2')).to_be_focused()
                    expect(active).to_be_visible()
                    expect(active.locator('[data-drill-model]')).to_have_attribute('open', '')
                    expect(root.locator('[data-drill-case]:visible')).to_have_count(1)
                    for index, case in enumerate(unit['cases']):
                        item = active.locator('#exercise-' + case['id'])
                        expect(item).to_be_visible()
                        expect(item.locator('[data-drill-choices]')).to_be_hidden()
                        expect(item.locator('[data-drill-answer]')).to_be_hidden()
                        expect(root.locator('[data-drill-next]')).to_be_disabled()
                        enter(page, item.locator('[data-drill-choices-button]'))
                        expect(item.locator('input').first).to_be_focused()
                        enter(page, item.locator('[data-drill-check]'))
                        expect(item.locator('[data-drill-status]')).to_contain_text('Choose an answer')
                        if index == 0:
                            wrong = (case['correct'] + 1) % 3
                            choose(page, item, wrong)
                            enter(page, item.locator('[data-drill-check]'))
                            expect(item.locator('[data-drill-note]:visible')).to_have_count(1)
                            expect(item.locator('[data-drill-note]:visible')).to_contain_text(case['choices'][wrong][1])
                            expect(root.locator('[data-drill-next]')).to_be_enabled()
                        choose(page, item, case['correct'])
                        expect(item.locator('[data-drill-answer]')).to_be_hidden()
                        expect(root.locator('[data-drill-next]')).to_be_disabled()
                        enter(page, item.locator('[data-drill-check]'))
                        expect(item.locator('[data-drill-status]')).to_contain_text('Your choice matches')
                        expect(root.locator('[data-drill-skip]')).to_be_hidden()
                        if index == 1:
                            enter(page, root.locator('[data-drill-back]'))
                            previous = active.locator('#exercise-' + unit['cases'][0]['id'])
                            expect(previous.locator('input:checked')).to_have_value(str(unit['cases'][0]['correct']))
                            enter(page, root.locator('[data-drill-next]'))
                            enter(page, item.locator('[data-drill-retry]'))
                            expect(item.locator('input:checked')).to_have_count(0)
                            expect(item.locator('[data-drill-choices]')).to_be_hidden()
                            enter(page, item.locator('[data-drill-choices-button]'))
                            choose(page, item, case['correct'])
                            enter(page, item.locator('[data-drill-check]'))
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (unit['id'], width)
                        if shots and width in [390, 1440] and case['id'] == 'four-hearts':
                            item.evaluate("el=>scrollTo({top:scrollY+el.getBoundingClientRect().top-document.querySelector('.site-header').getBoundingClientRect().height-20,behavior:'instant'})")
                            page.screenshot(path=str(shots / f'beginner-practice-cards-{width}.png'))
                        enter(page, root.locator('[data-drill-next]'))
                        report['changed_questions'] += 1
                    expect(root.locator('[data-drill-summary]')).to_be_visible()
                    expect(root.locator('[data-drill-review-list] > li')).to_have_count(3)
                    expect(root.locator('[data-drill-review-list] > li').first).to_contain_text('Revisit')
                    expect(root.locator('[data-drill-review-list] > li').nth(1)).to_contain_text('an example was shown')
                    checkpoint = root.get_by_role('link', name='Try the checkpoint question for this skill (new tab)')
                    href = CHECKPOINT_LINKS[unit['lesson']]
                    expect(checkpoint).to_have_attribute('href', href)
                    expect(checkpoint).to_have_attribute('target', '_blank')
                    if width == 320:
                        check_checkpoint_handoff(page, checkpoint, origin, href)
                        report['checkpoint_handoffs'] += 1
                    # Reopening the current native fragment must start a new visit too.
                    enter(page, root.locator('[data-drill-skill="' + unit['id'] + '"]'))
                    expect(active.locator('h2')).to_be_focused()
                    expect(root.locator('[data-drill-summary]')).to_be_hidden()
                    expect(root.locator('[data-drill-review-list] > li')).to_have_count(0)
                    expect(active.locator('[data-drill-case]:visible')).to_have_id('exercise-' + unit['cases'][0]['id'])
                    expect(active.locator('input:checked')).to_have_count(0)
                    expect(root.locator('[data-drill-next]')).to_be_disabled()
                assert not requests, requests
                page.remove_listener('request', listener)
                page.add_style_tag(content=SPACING)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if os.environ.get('AXE_PATH') and width in [390, 1440]:
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    bad = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
                    assert not bad, bad
                    report['axe'].append({'width': width, 'violations': bad})
            page.set_viewport_size({'width': 390, 'height': 950})
            page.goto(origin + ROUTE)
            used = []
            for set_number in range(3):
                enter(page, page.locator('[data-drill-mix]'))
                expect(page.locator('[data-drill-progress]')).to_contain_text(f'Mixed set {set_number + 1} of 3')
                for index, unit_index in enumerate([3,0,5,2,1,4]):
                    unit = UNITS[unit_index]
                    case = unit['cases'][(set_number + unit_index) % 3]
                    used.append(case['id'])
                    item = page.locator('#exercise-' + case['id'])
                    expect(item).to_be_visible()
                    expect(page.locator('#practice-' + unit['id'] + ' [data-drill-model]')).to_be_hidden()
                    if index == 0 and set_number == 0:
                        skill = page.locator('#practice-' + unit['id'])
                        enter(page, skill.locator('[data-drill-example-button]'))
                        model = skill.locator('[data-drill-model]')
                        expect(model).to_be_visible()
                        check_link_tab(page, model.get_by_role('link', name='Read the full stage explanation (new tab)'),
                                       origin, '/poker/' + unit['lesson'] + '/')
                        expect(model).to_have_attribute('open', '')
                        expect(page.locator('[data-drill-progress]')).to_contain_text('Mixed set 1 of 3: question 1 of 6')
                        enter(page, item.locator('[data-drill-unsure]'))
                        expect(item.locator('[data-drill-status]')).to_contain_text('idea to revisit')
                        expect(item.locator('[data-drill-note]:visible')).to_have_count(0)
                        enter(page, item.locator('[data-drill-choices-button]'))
                        wrong = (case['correct'] + 1) % 3
                        choose(page, item, wrong)
                        enter(page, item.locator('[data-drill-check]'))
                        expect(item.locator('[data-drill-status]')).to_contain_text('Compare your reason')
                        answer = item.locator('[data-drill-answer]')
                        check_link_tab(page, answer.get_by_role('link', name='Revisit the exact lesson section (new tab)'),
                                       origin, case['repair'])
                        check_different_question(page, answer.get_by_role('link', name=DIFFERENT_QUESTION),
                                                 origin, unit['cases'][1])
                        expect(answer).to_have_attribute('open', '')
                        expect(item.locator('input:checked')).to_have_value(str(wrong))
                        expect(item.locator('[data-drill-note]:visible')).to_contain_text(case['choices'][wrong][1])
                        report['lesson_tabs'] += 2
                        report['different_questions'] += 1
                    elif index == 2 and set_number == 0:
                        enter(page, item.locator('[data-drill-unsure]'))
                    else:
                        enter(page, item.locator('[data-drill-choices-button]'))
                        choose(page, item, case['correct'])
                        enter(page, item.locator('[data-drill-check]'))
                    enter(page, page.locator('[data-drill-next]'))
                    report['mixed_questions'] += 1
                rows = page.locator('[data-drill-review-list] > li')
                expect(rows).to_have_count(6)
                checkpoint = page.get_by_role('link', name='Try the beginner checkpoint (new tab)')
                expect(checkpoint).to_have_attribute('href', '/poker/beginner-checkpoint/')
                if set_number == 0:
                    expect(rows.first).to_contain_text('Revisit')
                    expect(rows.get_by_role('link', name=DIFFERENT_QUESTION)).to_have_count(2)
                    first_case = UNITS[3]['cases'][0]
                    results = rows.all_inner_texts()
                    plan = rows.first.get_by_role('link', name='Plan this question for later (new tab)')
                    expect(plan).to_have_attribute('href', '/poker/study/#plan-exercise-' + first_case['id'])
                    check_link_tab(page, rows.first.get_by_role('link', name=REVIEW_LESSON, exact=True),
                                   origin, first_case['repair'])
                    expect(page.locator('#practice-review-title')).to_be_visible()
                    assert rows.all_inner_texts() == results
                    report['lesson_tabs'] += 1
                    enter(page, rows.first.get_by_role('button', name='Retry question 1'))
                    first_question = page.locator('#exercise-' + first_case['id'])
                    expect(first_question.locator('h3')).to_be_focused()
                    expect(first_question.locator('[data-drill-answer]')).to_be_hidden()
                    expect(page.locator('[data-drill-progress]')).to_contain_text('Mixed set 1 of 3')
                    enter(page, first_question.locator('[data-drill-choices-button]'))
                    choose(page, first_question, first_case['correct'])
                    enter(page, first_question.locator('[data-drill-check]'))
                    enter(page, page.get_by_role('button', name='Back to review'))
                    expect(rows.first).to_contain_text('Choice matched on the latest attempt')
                    assert rows.all_inner_texts()[1:] == results[1:]
                    results = rows.all_inner_texts()
                    for row, alternative in ((rows.first, UNITS[3]['cases'][1]),
                                             (rows.nth(2), UNITS[5]['cases'][0])):
                        check_different_question(page, row.get_by_role('link', name=DIFFERENT_QUESTION),
                                                 origin, alternative)
                        report['different_questions'] += 1
                    expect(page.locator('#practice-review-title')).to_be_visible()
                    assert rows.all_inner_texts() == results
                else:
                    expect(rows.get_by_role('link', name=DIFFERENT_QUESTION)).to_have_count(0)
                    expect(page.locator('[data-drill-review-list]')).to_contain_text('without an example shown')
            assert len(set(used)) == 18
            enter(page, page.locator('[data-drill-mix]'))
            expect(page.locator('[data-drill-progress]')).to_contain_text('Mixed set 1 of 3')
            page.emulate_media(media='print')
            expect(page.locator('[data-drill-case]:visible')).to_have_count(18)
            expect(page.locator('[data-drill-model]:visible')).to_have_count(6)
            expect(page.locator('[data-drill-answer]:visible')).to_have_count(18)
            expect(page.locator('[data-drill-note]:visible')).to_have_count(54)
            expect(page.locator('[data-drill-check]:visible')).to_have_count(0)
            page.emulate_media(media='screen')
            for unit in UNITS:
                page.goto(origin + '/poker/' + unit['lesson'] + '/')
                enter(page, page.locator('.course-lesson-options > summary'))
                href = ROUTE + '#practice-' + unit['id']
                enter(page, page.locator('.course-first-pass a[href="' + href + '"]'))
                expect(page).to_have_url(origin + href)
                expect(page.locator('[data-drill-room]')).to_have_class('drill-room drills-enhanced')
                expect(page.locator('#practice-' + unit['id'])).to_be_visible()
                expect(page.locator('#practice-' + unit['id'] + '-title')).to_be_in_viewport()
                report['lesson_arrivals'] += 1
            page.goto(origin + '/poker/find/')
            page.locator('#finder-search').fill('raises 17 total')
            card = page.locator('[data-finder-card]:visible').filter(has=page.locator('h3 a[href="' + ROUTE + '"]'))
            link = card.locator('.finder-jump a')
            expect(link).to_have_attribute('href', ROUTE + '#exercise-flop-call')
            enter(page, link)
            expect(page.locator('[data-drill-room]')).to_have_class('drill-room drills-enhanced')
            expect(page.locator('[data-drill-case]:visible')).to_have_id('exercise-flop-call')
            expect(page.locator('[data-drill-model]:visible')).to_have_count(0)
            check_recap_retries(page, origin)
            check_practice_skips(page, origin)
            assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0') and context.cookies() == []
            for scripting in [False, True]:
                fallback = browser.new_context(java_script_enabled=scripting, viewport={'width': 390, 'height': 950})
                fallback.route('**/*', lambda r: r.abort() if 'poker-beginner-practice.js' in r.request.url or urlsplit(r.request.url).hostname != '127.0.0.1' else r.continue_())
                native = fallback.new_page()
                native.goto(origin + ROUTE)
                expect(native.locator('[data-drill-case]:visible')).to_have_count(18)
                expect(native.locator('[data-drill-model]:visible')).to_have_count(6)
                expect(native.locator('[data-drill-model][open]')).to_have_count(0)
                model = native.locator('#practice-calls [data-drill-model]')
                enter(native, model.locator('summary'))
                expect(model.locator('div').first).to_be_visible()
                expect(native.locator('[data-drill-check]:visible')).to_have_count(0)
                expect(native.locator('[data-drill-skip]')).to_be_hidden()
                for ident in ['blind-call','four-hearts','winning-proof']:
                    answer = native.locator('#exercise-' + ident + ' [data-drill-answer]')
                    enter(native, answer.locator('summary'))
                    expect(answer.locator('div')).to_be_visible()
                first_answer = native.locator('#exercise-blind-call [data-drill-answer]')
                check_link_tab(native, first_answer.get_by_role('link', name='Revisit the exact lesson section (new tab)'),
                               origin, UNITS[0]['cases'][0]['repair'])
                check_link_tab(native, first_answer.get_by_role('link', name=DIFFERENT_QUESTION),
                               origin, ROUTE + '#exercise-' + UNITS[0]['cases'][1]['id'])
                expect(first_answer).to_have_attribute('open', '')
                report['lesson_tabs'] += 1
                assert native.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                fallback.close()
                report['fallbacks'] += 1
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown(); server.server_close()
    print('PASS: worked examples, 18 changed questions at four widths, three mixed sets, skip and recap retries, practice-preserving lesson tabs, fresh questions from feedback and recaps, matching checkpoint handoffs, lesson/search arrivals, print, native fallbacks and privacy.')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
