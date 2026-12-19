"""Connected beginner route: native checks, return links, downloads and privacy."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import json
import os
from playwright.sync_api import sync_playwright, expect
from field_guide_browser import QuietHandler, ROOT

ROUTE = '/poker/free-poker-learning-path/'
LESSONS = ['first-decisions', 'starting-hand-decisions', 'first-flop-decisions', 'turn-and-river-decisions', 'ranges-for-beginners', 'betting-with-a-purpose']
CHECKS = ['cards', 'starting', 'flop', 'river', 'ranges', 'purpose']
SPACING = '* {line-height:1.5 !important;letter-spacing:.12em !important;word-spacing:.16em !important} p {margin-bottom:2em !important}'


def enter(page,locator):
    locator.scroll_into_view_if_needed()
    locator.focus()
    expect(locator).to_be_focused()
    expect(locator).to_be_in_viewport()
    page.keyboard.press('Enter')


def first_activity(page, origin, report, enhanced):
    expect(page).to_have_url(origin + ROUTE + '#first-decisions-start')
    panel = page.locator('.course-starter')
    steps = panel.locator('.starter-step').all()
    expect(panel.locator('details[open]')).to_have_count(0)
    expect(panel.locator('.starter-chips:visible')).to_have_count(0)
    expect(panel.locator('.starter-step:visible')).to_have_count(1 if enhanced else 3)
    expect(panel.locator('[data-restart]:visible')).to_have_count(int(enhanced))
    for index, (step, answer) in enumerate(zip(steps, (0, 2, 1), strict=True)):
        expect(step).to_be_visible()
        choices = step.locator(':scope > details').all()
        for option in [i for i in range(3) if i != answer] + [answer]:
            choice = choices[option]
            enter(page, choice.locator(':scope > summary'))
            expect(choice.locator(':scope > div')).to_be_visible()
            expect(step.locator(':scope > details[open]')).to_have_count(1)
            expect(step.locator('[data-match] > div:visible')).to_have_count(int(option == answer))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            diagram = step.locator('.starter-chips:visible')
            expect(diagram).to_have_count(int(index == 2 or (index == 1 and option == answer)))
            if enhanced and diagram.count():
                expect(diagram).to_be_in_viewport()
            retry = choice.locator('[data-retry-choice]')
            expect(retry).to_have_count(int(enhanced and option != answer))
            if enhanced and option != answer:
                expect(retry).to_be_in_viewport()
                enter(page, retry)
                expect(step.locator('h3')).to_be_focused()
                expect(step.locator(':scope > details[open]')).to_have_count(0)
                expect(step.locator('dl')).to_be_in_viewport()
                page.keyboard.press('Tab')
                expect(choices[0].locator('summary')).to_be_focused()
            report['starter_choices'] += 1
        if enhanced and index < 2:
            enter(page, step.locator('[data-advance]'))
            expect(step).to_be_hidden()
            expect(steps[index + 1].locator('h3')).to_be_focused()
    enter(page, panel.locator('.starter-recall summary'))
    expect(panel.locator('.starter-recall p')).to_be_visible()
    expect(panel.locator('.starter-recall p')).to_contain_text('9 − 2 = 7')
    if enhanced:
        expect(panel.locator('.starter-recall p')).to_be_in_viewport()
        enter(page, panel.locator('[data-restart]'))
        expect(panel.locator('h2')).to_be_focused()
        expect(panel.locator('details[open]')).to_have_count(0)
        expect(steps[0]).to_be_visible()
        page.emulate_media(media='print')
        expect(panel.locator('.starter-step:visible')).to_have_count(3)
        expect(panel.locator('.starter-step > details > div:visible')).to_have_count(9)
        expect(panel.locator('.starter-chips:visible')).to_have_count(5)
        expect(panel.locator('[data-retry-choice]:visible')).to_have_count(0)
        page.emulate_media(media='screen')
    else:
        expect(panel.locator('button:visible')).to_have_count(0)
    hand = panel.locator('.first-hand')
    enter(page, hand.locator(':scope > summary'))
    fold, call = hand.locator('li > details').all()
    enter(page, fold.locator('summary'))
    expect(fold.locator('p')).to_contain_text('without showing')
    expect(call.locator('.viewer-cards').first).to_be_hidden()
    enter(page, call.locator(':scope > summary'))
    answer = call.locator('details')
    expect(answer.locator('p').first).to_be_hidden()
    enter(page, answer.locator('summary'))
    expect(answer).to_contain_text('gained 6 chips')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    enter(page, panel.locator('nav a'))


def visit_plan(page, origin, report):
    plan = page.locator('#course-visit-plan')
    expect(plan).to_be_hidden()
    enter(page, page.locator('.course-visits summary'))
    for index in range(4):
        expect(plan).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        enter(page, plan.locator('a').nth(index))
        if index == 3:
            expect(page).to_have_url(origin + '/poker/beginner-checkpoint/#course-hand')
            expect(page.locator('#course-hand')).to_be_in_viewport()
            expect(page.locator('.course-pace')).to_contain_text('Visit 4 of 4')
            report['visit_arrivals'] += 1
            break
        for offset in (0, 1):
            lesson = LESSONS[2 * index + offset]
            expect(page).to_have_url(origin + '/poker/' + lesson + '/#course-first-pass-title')
            expect(page.locator('.course-pace')).to_contain_text(f'Visit {index + 1} of 4')
            expect(page.locator('.course-pace')).to_be_in_viewport()
            if not offset:
                enter(page, page.locator('.course-lesson-next .button'))
        enter(page, page.locator('.course-visit-end a[href$="#course-visit-plan"]'))
        expect(page).to_have_url(origin + ROUTE + '#course-visit-plan')
        expect(plan).to_be_in_viewport()
        report['visit_arrivals'] += 1
    page.goto(origin + ROUTE)


def course_route(page,origin,report,shots=None,width=390,enhanced=True):
    page.evaluate('()=>document.fonts.ready.then(()=>true)')
    expect(page.locator('.course-entry-actions .button')).to_be_in_viewport(ratio=1)
    expect(page.locator('.course-entry-actions a[href="#card-basics"]')).to_be_in_viewport(ratio=1)
    expect(page.locator('.course-extra')).to_have_count(8)
    expect(page.locator('.course-extra[open]')).to_have_count(0)
    expect(page.locator('#course-finish')).to_be_visible()
    expect(page.locator('#course-hand-title')).to_be_hidden()
    welcome = page.locator('.course-welcome')
    expect(welcome.locator('.button')).to_have_count(1)
    expect(welcome.locator('.course-promise')).to_be_in_viewport(ratio=1)
    links = welcome.locator('ol li a')
    assert links.evaluate_all('items => items.map(link => link.getAttribute("href"))') == [
        '/poker/' + slug + '/' for slug in LESSONS]
    assert links.locator('span').evaluate_all(
        'nums => nums.every(n => n.offsetHeight <= Math.ceil(parseFloat(getComputedStyle(n).lineHeight)))')
    if width == 390:
        visit_plan(page, origin, report)
    enter(page, links.last)
    expect(page).to_have_url(origin + '/poker/' + LESSONS[-1] + '/')
    page.goto(origin + ROUTE)
    enter(page, welcome.locator('.course-syllabus-finish'))
    expect(page).to_have_url(origin + '/poker/beginner-checkpoint/#course-hand')
    expect(page.locator('#course-hand')).to_be_in_viewport()
    page.goto(origin + ROUTE)
    enter(page,page.locator('.course-entry-actions .button'))
    first_activity(page, origin, report, enhanced)
    expect(page).to_have_url(origin+'/poker/first-decisions/#course-first-pass-title')
    page.wait_for_load_state('domcontentloaded')
    expect(page.locator('#course-first-pass-title')).to_be_in_viewport()
    expect(page.locator('#course-first-pass-title')).to_have_text('Start with the short lesson.')
    enter(page,page.locator('#beginner-path-navigation > summary'))
    enter(page,page.locator('#beginner-path-navigation a[href="'+ROUTE+'#beginner-practice"]'))
    expect(page).to_have_url(origin+ROUTE+'#beginner-practice')
    page.wait_for_load_state('domcontentloaded')
    page.evaluate('()=>document.fonts.ready.then(()=>true)')
    expect(page.locator('#beginner-practice-heading')).to_be_in_viewport()
    if shots and width in [390,1440]:
        position(page,page.locator('#beginner-practice-heading'))
        page.screenshot(path=str(shots/f'course-route-map-{width}.png'))
    report['course_entries']+=1
    for target,heading in [('#card-basics','#card-basics-title'),('#first-hand-practice','#course-hand-title'),('#betting-rehearsal','#round-practice-title')]:
        enter(page,page.locator('.course-quick-links a[href="#practice-tools"]'))
        expect(page.locator('#practice-tools')).to_be_in_viewport()
        if shots and width in [390,1440] and target=='#card-basics':
            position(page,page.locator('#practice-tools'))
            page.screenshot(path=str(shots/f'course-route-tools-{width}.png'))
        enter(page,page.locator('.course-tool-menu a[href="'+target+'"]'))
        expect(page.locator(heading)).to_be_in_viewport()
        report['optional_arrivals']+=1
        if target=='#card-basics':
            enter(page,page.locator('.hand-basics-ready a'))
            expect(page).to_have_url(origin+'/poker/first-decisions/')
            page.wait_for_load_state('domcontentloaded')
            page.goto(origin+ROUTE)
            page.evaluate('()=>document.fonts.ready.then(()=>true)')
        elif target=='#first-hand-practice':
            enter(page,page.locator('.course-practice-return a'))
            expect(page.locator('#beginner-practice-heading')).to_be_in_viewport()
        else:
            enter(page,page.locator('#betting-rehearsal a[href="#beginner-practice"]'))
            expect(page.locator('#beginner-practice-heading')).to_be_in_viewport()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    page.goto(origin+ROUTE)
    page.evaluate('()=>document.fonts.ready.then(()=>true)')


def position(page, locator):
    locator.evaluate("el=>{const h=document.querySelector('.site-header').getBoundingClientRect().height;window.scrollTo({top:scrollY+el.getBoundingClientRect().top-h-16,behavior:'instant'});}")
    expect(locator).to_be_in_viewport()
    assert locator.evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")


def course_menu(browser, origin, errors, report):
    routes = [ROUTE, *[f'/poker/{slug}/#course-first-pass-title' for slug in LESSONS],
              '/poker/beginner-checkpoint/#course-hand']
    report['course_menu'] = 0
    for width, height, scripting in [(320, 568, True), (390, 844, False), (1440, 900, True)]:
        ctx = browser.new_context(viewport={'width': width, 'height': height},
                                  java_script_enabled=scripting, reduced_motion='reduce')
        ctx.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
        page = ctx.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        try:
            page.goto(origin + ROUTE)
            start = page.locator('.course-entry-actions .button')
            expect(start).to_be_in_viewport(ratio=1)
            enter(page, start)
            page.evaluate('document.fonts.ready')
            for action in page.locator('.starter-step').first.locator('summary').all():
                expect(action).to_be_in_viewport(ratio=1)
            trigger = page.locator('.course-mast-row button')
            menu = page.locator('#course-menu')
            for index, route in enumerate(routes):
                expect(menu).to_be_hidden()
                enter(page, trigger)
                expect(menu).to_be_visible()
                expect(menu.locator('button')).to_be_focused()
                assert menu.evaluate('e=>e.scrollWidth <= e.clientWidth + 1')
                items = menu.locator('ol li')
                expect(items).to_have_count(len(routes))
                expect(items.nth(index).locator('strong')).to_have_attribute('aria-current', 'page')
                expect(menu.locator('.subsite-links')).to_be_visible()
                if index == 0:
                    page.keyboard.press('Escape')
                    expect(trigger).to_be_focused()
                    enter(page, trigger)
                if index + 1 < len(routes):
                    enter(page, items.nth(index + 1).locator('a'))
                    expect(page).to_have_url(origin + routes[index + 1])
                    title = page.locator('#course-hand' if index == 6 else '#course-first-pass-title')
                    expect(title).to_be_in_viewport()
                    assert title.bounding_box()['y'] >= page.locator('.course-mast').bounding_box()['height'] - 1
                else:
                    enter(page, menu.locator('button'))
                    expect(menu).to_be_hidden()
                report['course_menu'] += 1
        finally:
            ctx.close()


def phone_walkthrough(page, origin):
    """Stay in one tab through mistakes, the six short lessons and Hand A."""
    page.goto(origin + ROUTE)
    page.locator('.course-entry-actions .button').tap()
    for i, step in enumerate(page.locator('.starter-step').all()):
        step.locator(':scope > details:not([data-match]) > summary').first.tap()
        step.locator('[data-retry-choice]:visible').tap()
        expect(step.locator('details[open]')).to_have_count(0)
        step.locator(':scope > [data-match] > summary').tap()
        if i < 2:
            step.locator('[data-advance]').tap()
    page.locator('.starter-recall summary').tap()
    page.locator('.course-starter nav a').tap()
    for slug in LESSONS:
        expect(page).to_have_url(origin + '/poker/' + slug + '/#course-first-pass-title')
        page.locator('.lesson-steps a[href="#step-idea"]').tap()
        page.locator('#step-idea a[href="#step-example"]').tap()
        page.locator('#step-example a[href="#step-practice"]').tap()
        rows = page.locator('.lesson-questions > details:has(details)')
        expect(rows.first.locator('details summary')).to_be_visible()
        for i, row in enumerate(rows.all()):
            if i:
                row.locator(':scope > summary').tap()
            row.locator('details summary').tap()
            expect(row.locator('details p')).to_be_visible()
            # A single question and its explanation must fit below the fixed header.
            assert row.evaluate("""el => el.offsetHeight <= innerHeight -
                document.querySelector('.site-header').offsetHeight"""), (slug, i)
        page.locator('#course-lesson-retry > summary').tap()
        page.locator('.retry-miss summary').first.tap()
        page.locator('.retry-miss[open] a').tap()
        page.locator('.review-return:visible').tap()
        expect(page.locator('.retry-miss[open] p')).to_be_visible()
        page.locator('.retry-match summary').tap()
        expect(page.locator('.retry-match p')).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), slug
        page.locator('.course-lesson-next .button').tap()
    expect(page.locator('#course-hand')).to_be_in_viewport()
    for street in ('preflop', 'flop', 'turn', 'river'):
        stop = '#course-hand-a-' + street
        if street != 'preflop':
            page.locator(stop + ' > summary').tap()
        page.locator(stop + '-answer > summary').tap()
        expect(page.locator(stop + '-answer > div')).to_be_visible()
    page.locator('#course-hand-a-ending > summary').tap()
    page.locator('#course-hand-a-ending a[href="#course-hand-review"]').tap()
    expect(page.locator('#course-hand-review')).to_be_in_viewport()
    page.locator('#finish-practice summary').tap()
    expect(page.locator('#finish-practice a:visible')).to_have_count(6)
    expect(page.locator('#course-hand-b > div')).to_be_hidden()


def shared_starter(context, origin, enhanced):
    page = context.new_page()
    start = origin + ROUTE + '#first-decisions-start'
    page.goto(origin + ROUTE + '?ref=private')
    link = page.locator('[data-starter-link]')
    expect(link).to_have_attribute('href', ROUTE + '#first-decisions-start')
    if enhanced:
        # Capture only the outgoing text without touching the system clipboard.
        page.evaluate("""Object.defineProperty(navigator, 'clipboard', {value: {
            writeText: async text => { window.copiedLesson = text; }
        }})""")
        enter(page, page.locator('[data-copy-starter]'))
        expect(page.locator('[data-copy-status]')).to_contain_text('copied')
        assert page.evaluate('window.copiedLesson') == start
        page.evaluate("navigator.clipboard.writeText = async () => { throw Error('denied'); }; void 0")
        enter(page, page.locator('[data-copy-starter]'))
        expect(page.locator('[data-copy-status]')).to_contain_text('link menu')
    else:
        expect(page.locator('[data-copy-starter]')).to_be_hidden()
    with context.expect_page() as shared:
        enter(page, link)
    page.close()
    page = shared.value
    expect(page).to_have_url(start)
    expect(page.locator('#first-decisions-start')).to_be_in_viewport()
    expect(page.locator('.course-starter details[open]')).to_have_count(0)
    for i, step in enumerate(page.locator('.starter-step').all()):
        enter(page, step.locator('[data-match] > summary'))
        if enhanced and i < 2:
            enter(page, step.locator('[data-advance]'))
    recall = page.locator('.starter-recall')
    enter(page, recall.locator('summary'))
    expect(recall).to_contain_text('Five-minute practice complete.')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    enter(page, recall.locator('a[href^="/poker/study/"]'))
    expect(page.locator('#progress-title-first-decisions')).to_be_in_viewport()
    if enhanced:
        enter(page, page.locator('[data-save-lesson][value="read:first-decisions"]'))
        expect(page.locator('#progress-remember')).to_be_checked()
        page.close()
        page = context.new_page()
        page.goto(origin + ROUTE)
        enter(page, page.locator('.course-entry-actions a[href$="#progress-resume"]'))
        expect(page.locator('#progress-remember')).to_be_checked()
        resume = page.locator('#progress-resume')
    else:
        resume = page.locator('[data-progress-read="first-decisions"]')
    with context.expect_page() as resumed:
        enter(page, resume)
    expect(resumed.value).to_have_url(origin + '/poker/first-decisions/#course-first-pass-title')
    expect(resumed.value.locator('#course-first-pass-title')).to_be_in_viewport()
    resumed.value.close()
    page.close()


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = 'http://127.0.0.1:' + str(server.server_port)
    shots = Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if shots: shots.mkdir(parents=True, exist_ok=True)
    report = {'visit_arrivals': 0, 'starter_choices': 0, 'viewport_checks': 0, 'keyboard_answers': 0, 'path_menus': 0, 'lesson_arrivals': 0, 'return_arrivals': 0, 'course_entries':0,'optional_arrivals':0,'axe': []}
    errors = []
    try:
        with sync_playwright() as pw:
            opts = {'headless': True}
            if os.environ.get('CHROMIUM_PATH'): opts['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**opts)
            for enhanced in (True, False):
                practice = browser.new_context(viewport={'width': 390, 'height': 844},
                                               java_script_enabled=enhanced, reduced_motion='reduce')
                practice.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin + '/') else r.abort())
                shared_starter(practice, origin, enhanced)
                practice.close()
            phone = browser.new_context(viewport={'width': 320, 'height': 568}, has_touch=True, reduced_motion='reduce')
            phone.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            mobile = phone.new_page()
            mobile.on('pageerror', lambda error: errors.append(str(error)))
            phone_walkthrough(mobile, origin)
            phone.close()
            course_menu(browser, origin, errors, report)
            context = browser.new_context(accept_downloads=True)
            context.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            page = context.new_page(); page.on('pageerror', lambda e: errors.append(str(e)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 900})
                response = page.goto(origin + ROUTE)
                assert response and response.status == 200
                page.evaluate('()=>document.fonts.ready.then(()=>true)')
                if shots and width in [390,1440]:
                    page.screenshot(path=str(shots/f'course-route-entry-{width}.png'))
                course_route(page,origin,report,shots,width)
                enter(page, page.locator('[data-extra="goals"] > summary'))
                expect(page.locator('#beginner-practice .viewer-question')).to_have_count(6)
                expect(page.locator('#beginner-practice .viewer-question[open]')).to_have_count(0)
                expect(page.locator('#session-one')).to_have_text('1. Tell the story of one hand.')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                if shots and width in [390, 1440]:
                    position(page, page.locator('#beginner-practice-heading'))
                    page.screenshot(path=str(shots / f'learning-path-overview-{width}.png'))
                for name in CHECKS:
                    q = page.locator('#path-check-' + name)
                    q.locator('summary').focus(); page.keyboard.press('Enter')
                    expect(q.locator('div')).to_be_visible(); report['keyboard_answers'] += 1
                    if name == 'cards' and shots and width in [390, 1440]:
                        position(page, q)
                        page.screenshot(path=str(shots / f'learning-path-answer-{width}.png'))
                expect(page.locator('#path-check-river')).to_contain_text('10 / 50 = 20%')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                enter(page, page.locator('.course-visits summary'))
                page.add_style_tag(content=SPACING)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                report['viewport_checks'] += 3
                if os.environ.get('AXE_PATH') and width in [390, 1440]:
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    violations = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
                    assert not violations, (width, violations)
                    report['axe'].append({'width': width, 'violations': violations})
                for index, slug in enumerate(LESSONS, 1):
                    page.goto(origin + '/poker/' + slug + '/')
                    menu = page.locator('#beginner-path-navigation')
                    expect(menu).not_to_have_attribute('open', '')
                    menu.locator('summary').focus(); page.keyboard.press('Enter')
                    expect(menu.locator('nav')).to_be_visible()
                    expect(menu).to_contain_text('Lesson ' + str(index) + ' of 6')
                    expect(menu.locator('span[aria-current="page"]')).to_have_count(1)
                    expect(menu.locator('a[href="/poker/' + slug + '/"]')).to_have_count(0)
                    report['path_menus'] += 1
                    check = page.locator('#course-visit-check')
                    if index % 2 == 0:
                        enter(page, check.locator(':scope > summary'))
                        answers = check.locator('details')
                        expect(check.locator('details[open]')).to_have_count(0)
                        for part in (1, 0):
                            enter(page, answers.nth(part).locator('summary'))
                            expect(check.locator('details[open]')).to_have_count(1)
                            expect(answers.nth(part).locator('a')).to_be_visible()
                            enter(page, answers.nth(part).locator('summary'))
                    else:
                        expect(check).to_have_count(0)
                    terms = page.locator('#course-lesson-terms')
                    expect(terms.locator('dl')).to_be_hidden()
                    enter(page, terms.locator('summary'))
                    expect(terms.locator('dd:visible')).to_have_count(4)
                    expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                    page.add_style_tag(content=SPACING)
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                    report['viewport_checks'] += 2
                    if index == 3 and shots and width in [390, 1440]:
                        page.goto(origin + '/poker/' + slug + '/')
                        page.evaluate('()=>document.fonts.ready.then(()=>true)')
                        menu.locator('summary').focus(); page.keyboard.press('Enter')
                        position(page, menu)
                        page.screenshot(path=str(shots / f'learning-path-menu-{width}.png'))
            page.goto(origin + '/poker/topics/learn/')
            page.locator('main a[href="' + ROUTE + '#beginner-practice"]').click()
            expect(page).to_have_url(origin + ROUTE + '#beginner-practice')
            for slug in LESSONS:
                page.goto(origin + ROUTE)
                enter(page, page.locator('[data-extra="goals"] > summary'))
                link = page.locator('#beginner-practice li h3 a[href="/poker/' + slug + '/"]')
                link.focus(); page.keyboard.press('Enter')
                expect(page).to_have_url(origin + '/poker/' + slug + '/')
                report['lesson_arrivals'] += 1
                menu = page.locator('#beginner-path-navigation')
                menu.locator('summary').focus(); page.keyboard.press('Enter')
                menu.locator('a[href="' + ROUTE + '#beginner-practice"]').focus(); page.keyboard.press('Enter')
                expect(page).to_have_url(origin + ROUTE + '#beginner-practice')
                report['return_arrivals'] += 1
            for slug in LESSONS[1:]:
                page.goto(origin + '/poker/first-decisions/')
                page.locator('#beginner-path-navigation summary').click()
                page.locator('#beginner-path-navigation a[href="/poker/' + slug + '/"]').click()
                expect(page).to_have_url(origin + '/poker/' + slug + '/')
                report['lesson_arrivals'] += 1
            page.goto(origin + ROUTE)
            for selector, filename in [('.course-sheets', 'poker-lesson-sheets.html'),
                                       ('.course-sheet-key', 'poker-lesson-answers.html')]:
                enter(page, page.locator('[data-extra="paper"] > summary'))
                with page.expect_download() as sheets_event:
                    enter(page, page.locator(selector + ' a[download]'))
                sheets = sheets_event.value
                assert sheets.suggested_filename == filename
                assert Path(sheets.path()).read_bytes() == (ROOT / 'downloads' / filename).read_bytes()
                enter(page, page.locator(selector + ' a:not([download])'))
                expect(page).to_have_url(origin + '/downloads/' + filename)
                original_size = page.viewport_size
                page.set_viewport_size({'width': 320, 'height': 800})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                page.emulate_media(media='print')
                expect(page.locator('main section:visible')).to_have_count(3)
                expect(page.locator('article:visible')).to_have_count(6)
                expect(page.locator('.retry:visible')).to_have_count(6 if selector == '.course-sheet-key' else 0)
                page.emulate_media(media='screen')
                page.set_viewport_size(original_size)
                page.goto(origin + ROUTE)
            enter(page, page.locator('[data-extra="paper"] > summary'))
            with page.expect_download() as hand_event:
                enter(page, page.locator('.course-hand-sheets a[download]'))
            assert Path(hand_event.value.path()).read_bytes() == (ROOT / 'downloads/poker-hand-a.html').read_bytes()
            enter(page, page.locator('.course-hand-sheets a:not([download])'))
            expect(page).to_have_url(origin + '/downloads/poker-hand-a.html')
            page.set_viewport_size({'width': 320, 'height': 800})
            rounds = page.locator('.screen-only section')
            expect(rounds).to_have_count(5)
            for index in range(4):
                current = rounds.nth(index)
                if index:
                    expect(current.locator('.groups')).to_be_hidden()
                    enter(page, current.locator(':scope > details > summary'))
                expect(current.locator('.groups')).to_be_visible()
                for label in ('Hint', 'Check my reasoning'):
                    toggle = current.locator('summary').filter(has_text=label)
                    feedback = toggle.locator('+ p')
                    expect(feedback).to_be_hidden()
                    enter(page, toggle)
                    expect(feedback).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            expect(rounds.last.locator('li:visible')).to_have_count(0)
            enter(page, rounds.last.locator('summary'))
            expect(rounds.last.locator('li:visible')).to_have_count(4)
            seat = page.locator('#hand-a-seat')
            expect(seat.locator(':scope > div')).to_be_hidden()
            enter(page, seat.locator(':scope > summary'))
            expect(page.locator('#hand-a-seat-answer > div')).to_be_hidden()
            enter(page, page.locator('#hand-a-seat-answer > summary'))
            expect(page.locator('#hand-a-seat-answer > div')).to_contain_text('6 − 2 = 4')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            page.emulate_media(media='print')
            expect(page.locator('main section:visible')).to_have_count(6)
            page.emulate_media(media='screen')
            page.set_viewport_size(original_size)
            page.goto(origin + ROUTE)
            enter(page, page.locator('.course-after > summary'))
            expect(page.locator('.course-after li')).to_have_count(5)
            expect(page.locator('.course-after a[href="/poker/10bb/#six-checks"]')).to_be_visible()
            enter(page, page.locator('[data-extra="paper"] > summary'))
            enter(page, page.locator('.course-notes > summary'))
            with page.expect_download() as event:
                page.locator('.course-notes a[download]').click()
            download = event.value
            assert download.suggested_filename == 'poker-beginner-study-card.txt'
            assert Path(download.path()).read_bytes() == (ROOT / 'downloads/poker-beginner-study-card.txt').read_bytes()
            page.emulate_media(media='print')
            expect(page.locator('#beginner-practice-heading')).to_be_visible()
            expect(page.locator('#how-to-use')).to_be_visible()
            expect(page.locator('#course-visit-plan a:visible')).to_have_count(4)
            page.emulate_media(media='screen')
            assert context.cookies() == []
            assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
            offline = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 900})
            offline.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            static = offline.new_page(); static.goto(origin + ROUTE)
            course_route(static,origin,report,enhanced=False)
            static.goto(origin + '/poker/starting-hand-decisions/')
            enter(static, static.locator('#course-visit-check > summary'))
            enter(static, static.locator('#course-visit-check details summary').first)
            enter(static, static.locator('#course-visit-check details a').first)
            expect(static.locator('#course-lesson-model')).to_be_in_viewport()
            static.goto(origin + '/poker/first-decisions/')
            enter(static, static.locator('#course-lesson-terms summary'))
            expect(static.locator('#course-lesson-terms dl')).to_contain_text('practice chip')
            static.goto(origin + ROUTE)
            enter(static, static.locator('[data-extra="goals"] > summary'))
            static.locator('#path-check-flop summary').focus(); static.keyboard.press('Enter')
            expect(static.locator('#path-check-flop div')).to_contain_text('9-9-A-6-2')
            static.locator('#path-flop h3 a').focus(); static.keyboard.press('Enter')
            expect(static).to_have_url(origin + '/poker/first-flop-decisions/')
            static.locator('#beginner-path-navigation summary').focus(); static.keyboard.press('Enter')
            expect(static.locator('#beginner-path-navigation nav')).to_be_visible()
            static.locator('#beginner-path-navigation a[href="' + ROUTE + '#beginner-practice"]').focus(); static.keyboard.press('Enter')
            expect(static).to_have_url(origin + ROUTE + '#beginner-practice')
            blocked=browser.new_context(viewport={'width':390,'height':900})
            blocked.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' and r.request.resource_type!='script' else r.abort())
            native=blocked.new_page();native.goto(origin+ROUTE)
            course_route(native,origin,report,enhanced=False)
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown(); server.server_close()
    print('PASS: connected beginner route, six readiness checks, six current-page menus, exact private worksheet, print, no-JavaScript and privacy checks.')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
