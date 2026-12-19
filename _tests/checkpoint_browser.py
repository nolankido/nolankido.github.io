"""Real checkpoint arrivals, native answer/repair/retry paths and private workbook."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import json
import os
from playwright.sync_api import sync_playwright, expect
from field_guide_browser import QuietHandler, ROOT
from learning_path_browser import position, SPACING

ROUTE = '/poker/beginner-checkpoint/'
LESSONS = ['first-decisions','starting-hand-decisions','first-flop-decisions',
           'turn-and-river-decisions','ranges-for-beginners','betting-with-a-purpose']
REPAIRS = ('chips-owed', 'position', 'made-and-drawing', 'catching-a-bluff',
           'known-and-possible', 'value')
LABELS = ('one', 'two', 'three', 'four', 'five', 'six')


def enter(page, locator):
    locator.scroll_into_view_if_needed()
    locator.focus()
    expect(locator).to_be_focused()
    expect(locator).to_be_in_viewport()
    page.keyboard.press('Enter')


def checkpoint_from_overview(page, origin):
    page.goto(origin + '/poker/free-poker-learning-path/')
    review = page.locator('[data-extra="review"]')
    link = review.locator('#beginner-next-step a[href="' + ROUTE + '"]')
    expect(link).to_be_hidden()
    enter(page, review.locator(':scope > summary'))
    expect(link).to_be_visible()
    enter(page, link)
    expect(page).to_have_url(origin + ROUTE)


def repair_retries(page, origin, report):
    for width in (320, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        for slug, fragment, label in zip(LESSONS, REPAIRS, LABELS):
            page.goto(origin + ROUTE + '#situation-' + label)
            feedback = page.locator('#answer-' + label)
            enter(page, feedback.locator('summary'))
            plan = feedback.get_by_role('link', name='Plan the changed question for later (new tab)')
            expect(plan).to_have_attribute('href', '/poker/study/#plan-checkpoint-retry-' + label)
            expect(plan).to_have_attribute('target', '_blank')
            expect(page.locator('#retry-' + label + ' > div')).to_be_hidden()
            repair = f'/poker/{slug}/#{fragment}'
            enter(page, feedback.locator(f'a[href="{repair}"]'))
            page.wait_for_url(origin + repair, wait_until='load')
            expect(page.locator('#' + fragment)).to_be_in_viewport()

            answer_id = 'retry-' + label
            prompt_id = answer_id + '-question'
            retry = ROUTE + '#' + prompt_id
            enter(page, page.locator(f'main a[href="{retry}"]'))
            page.wait_for_url(origin + retry, wait_until='load')
            prompt = page.locator('#' + prompt_id)
            expect(prompt).to_be_in_viewport()
            expect(prompt).to_be_focused()
            expect(prompt).to_contain_text('Changed situation')
            answer = page.locator('#' + answer_id)
            expect(answer.locator('div')).to_be_hidden()
            page.keyboard.press('Tab')
            expect(answer.locator('summary')).to_be_focused()
            page.keyboard.press('Enter')
            expect(answer.locator('div')).to_be_visible()
            report['repair_retry'] += 1

            hand_a = answer.get_by_role('link', name='Start Hand A (new tab)', exact=True)
            expect(hand_a).to_have_attribute('href', ROUTE + '#course-hand')
            expect(hand_a).to_have_attribute('target', '_blank')

            review = answer.get_by_role('link', name='Review this step in the lesson')
            expect(review).to_have_attribute('href', repair)
            enter(page, review)
            page.wait_for_url(origin + repair, wait_until='load')
            expect(page.locator('#' + fragment)).to_be_in_viewport()
            enter(page, page.locator(f'main a[href="{retry}"]'))
            page.wait_for_url(origin + retry, wait_until='load')
            expect(prompt).to_be_in_viewport()
            expect(prompt).to_be_focused()
            expect(page.locator('#answer-' + label + ' > div')).to_be_hidden()
            expect(answer.locator('div')).to_be_hidden()
            report['retry_repair'] += 1


def retry_to_hand_a(page, origin, report):
    source_url = origin + ROUTE + '#retry-four-question'
    destination = origin + ROUTE + '#course-hand'
    page.goto(source_url)
    # The next attempt should begin clean even if this tab already revealed a hand.
    preflop = page.locator('#course-hand-a-preflop-answer')
    enter(page, preflop.locator('summary'))
    expect(preflop.locator(':scope > div')).to_be_visible()
    retry = page.locator('#retry-four')
    expect(retry.locator(':scope > div')).to_be_hidden()
    enter(page, retry.locator('summary'))
    with page.context.expect_page() as opening:
        enter(page, retry.get_by_role('link', name='Start Hand A (new tab)', exact=True))
    fresh = opening.value
    try:
        expect(fresh).to_have_url(destination)
        expect(fresh.locator('#course-hand')).to_be_in_viewport()
        expect(fresh.locator('#course-hand-a-preflop')).to_be_visible()
        expect(fresh.locator('.course-final details[open]')).to_have_count(0)
        expect(fresh.locator('#course-hand-a-ending > div')).to_be_hidden()
        assert fresh.evaluate('window.opener === null')
        enter(fresh, fresh.locator('#course-hand-a-preflop-answer > summary'))
        expect(fresh.locator('#course-hand-a-preflop-answer > div')).to_be_visible()
        expect(fresh.locator('#course-hand-a-flop > div')).to_be_hidden()
        expect(fresh.locator('#course-hand-a-ending > div')).to_be_hidden()
    finally:
        fresh.close()
    expect(page).to_have_url(source_url)
    expect(retry.locator(':scope > div')).to_be_visible()
    report['retry_to_hand_a'] += 1


def review_and_retry(page, origin, report, hands):
    page.goto(origin + ROUTE)
    for hand in hands:
        if hand == 'b':
            enter(page, page.locator('#course-hand-b > summary'))
        for street in ('preflop', 'flop', 'turn', 'river'):
            sid = f'#course-hand-{hand}-{street}'
            if street != 'preflop':
                enter(page, page.locator(sid + ' > summary'))
            answer = page.locator(sid + '-answer')
            enter(page, answer.locator('summary'))
            links = answer.locator('a').all()
            if hand == 'a':
                links.append(page.locator(f'.course-stop a[href="{ROUTE}{sid}-decision"]'))
            for link in links:
                href = link.get_attribute('href')
                with page.context.expect_page() as opening:
                    enter(page, link)
                tab = opening.value
                try:
                    expect(tab).to_have_url(origin + href)
                    target = tab.locator('#' + href.split('#')[1])
                    expect(target).to_be_in_viewport()
                    assert tab.evaluate('window.opener === null')
                    if href.startswith(ROUTE):
                        expect(target).to_be_focused()
                        expect(tab.locator(sid + '-hint > summary')).to_be_visible()
                        expect(tab.locator('.course-final-hint[open], .step-clue[open], .course-final-answer[open], .course-final-ending[open]')).to_have_count(0)
                        expect(tab.locator('.course-final-street[open]')).to_have_count(int(street != 'preflop'))
                        report['fresh_decisions'] += 1
                    else:
                        report['lesson_reviews'] += 1
                finally:
                    tab.close()
                expect(page).to_have_url(origin + ROUTE)
                expect(answer.locator('div')).to_be_visible()


def finish_paths(page, origin, *, touch=False):
    page.goto('about:blank')
    page.goto(origin + ROUTE + '#course-hand-review')
    menu = page.locator('#finish-practice')
    expect(menu.locator('nav')).to_be_hidden()
    expect(page.locator('.course-wrap')).to_contain_text('You can stop here.')

    def activate(link):
        if touch:
            link.tap()
        else:
            enter(page, link)

    activate(menu.locator('summary'))
    expect(menu.locator('nav a')).to_have_count(6)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    for label, link in zip(LABELS, menu.locator('nav a').all(), strict=True):
        with page.context.expect_page() as popup:
            activate(link)
        tab = popup.value
        try:
            expect(tab).to_have_url(origin + ROUTE + '#situation-' + label)
            expect(tab.locator('#situation-' + label)).to_be_in_viewport()
            expect(tab.locator('#answer-' + label + ' > div')).to_be_hidden()
        finally:
            tab.close()
        expect(menu.locator('nav')).to_be_visible()
    expect(page.locator('#course-hand-b > div')).to_be_hidden()
    # A learner who has already reviewed Hand B should also get a fresh attempt.
    for returning in (False, True):
        if returning:
            for anchor in ('course-hand-b', 'course-hand-b-preflop-answer', 'course-hand-b-ending'):
                activate(page.locator('#' + anchor + ' > summary'))
            expect(page.locator('#course-hand-b-ending > div')).to_be_visible()
        with page.context.expect_page() as popup:
            activate(page.locator('.course-wrap a'))
        hand = popup.value
        try:
            expect(hand).to_have_url(origin + ROUTE + '#course-hand-b-title')
            expect(hand.locator('#course-hand-b-title')).to_be_in_viewport()
            expect(hand.locator('#course-hand-b-preflop-answer > div')).to_be_hidden()
            expect(hand.locator('#course-hand-b-flop > div')).to_be_hidden()
            expect(hand.locator('#course-hand-b-ending > div')).to_be_hidden()
            assert hand.evaluate('window.opener === null')
        finally:
            hand.close()
        expect(menu.locator('nav')).to_be_visible()


def final_hands(page, report, shots=None, width=390):
    expect(page.locator('.course-final details[open]')).to_have_count(0)
    for hand in ['a','b']:
        if hand=='b':
            enter(page,page.locator('#course-hand-b > summary'))
        for number,street in enumerate(['preflop','flop','turn','river']):
            stop=page.locator('#course-hand-'+hand+'-'+street)
            if number:
                enter(page,stop.locator(':scope > summary'))
            answer=stop.locator('.course-final-answer')
            pot = stop.locator('.course-pot')
            expect(pot.locator(':scope > div')).to_be_hidden()
            enter(page, pot.locator('summary'))
            expect(pot.locator(':scope > div')).to_be_visible()
            expect(pot.locator('ul > li')).to_have_count(3)
            expect(pot.locator('ul > li').filter(has_text='(folded)')).to_have_count(int(number > 0))
            expect(pot.locator('.course-position-seat')).to_have_count(6)
            expect(pot.locator('.is-acting.is-you')).to_have_count(1)
            expect(pot.locator('.is-folded')).to_have_count(4 if number else 3)
            expect(answer.locator('div')).to_be_hidden()
            expect(page.locator(f'#course-hand-{hand}-ending > div')).to_be_hidden()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            enter(page, pot.locator('summary'))
            expect(pot.locator(':scope > div')).to_be_hidden()
            hints = stop.locator('.step-clue, .course-final-hint')
            expect(hints).to_have_count([3, 4, 3, 5][number] if hand == 'a' else 1)
            expect(stop.locator('.hand-steps')).to_have_count(int(hand == 'a'))
            for hint in hints.all():
                expect(hint.locator('div')).to_be_hidden()
                enter(page, hint.locator('summary'))
                expect(hint.locator('div')).to_be_visible()
                expect(hints.locator('div:visible')).to_have_count(1)
                expect(answer.locator('div')).to_be_hidden()
                expect(page.locator(f'#course-hand-{hand}-ending > div')).to_be_hidden()
                expect(page.locator(f'#course-hand-{hand}-title').locator('..').locator('.course-final-street[open]')).to_have_count(number)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                enter(page, hint.locator('summary'))
                expect(hint.locator('div')).to_be_hidden()
                expect(answer.locator('div')).to_be_hidden()
            expect(stop.locator('h4')).to_be_visible()
            plan = stop.get_by_role('link', name='Plan this decision (new tab)')
            expect(plan).to_have_attribute('href', f'/poker/study/#plan-hand-{hand}-{street}')
            expect(plan).to_have_attribute('target', '_blank')
            if hand == 'b' and street == 'turn':
                change = stop.locator('#hand-b-turn-change')
                expect(change.locator(':scope > div')).to_be_hidden()
                enter(page, change.locator(':scope > summary'))
                compare = change.locator('#hand-b-turn-change-answer')
                expect(compare.locator('div')).to_be_hidden()
                expect(change.locator('.viewer-card[aria-label="Ace of hearts"]')).to_have_count(2)
                enter(page, compare.locator('summary'))
                expect(compare.locator('div')).to_contain_text('king beats the jack')
                expect(change).to_contain_text('Return to the original five of hearts')
                expect(answer.locator('div')).to_be_hidden()
                expect(page.locator('#course-hand-b-river > div')).to_be_hidden()
                expect(page.locator('#course-hand-b-ending > div')).to_be_hidden()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            if shots and hand=='a' and street=='flop' and width in [390,1440]:
                position(page,stop.locator('h4'))
                page.screenshot(path=str(shots/f'final-hand-cards-{width}.png'))
            if street == 'river':
                expect(answer.locator('.call-price')).to_be_hidden()
            enter(page,answer.locator('summary'))
            expect(answer.locator('div')).to_be_visible()
            if street == 'river':
                expect(answer.locator('.call-price')).to_be_visible()
                expect(answer.locator('.call-price')).to_contain_text('7 ÷ 35 = 20%' if hand == 'a' else '14 ÷ 56 = 25%')
            if width < 600:
                readable=answer.locator('div').evaluate("el=>el.clientWidth-parseFloat(getComputedStyle(el).paddingLeft)-parseFloat(getComputedStyle(el).paddingRight)")
                panel=page.locator('.course-final').bounding_box()['width']
                assert readable >= panel * .70, ('readable answer width',width,hand,street,readable,panel)
            if shots and hand=='b' and street=='river' and width in [390,1440]:
                position(page,answer)
                page.screenshot(path=str(shots/f'final-hand-feedback-{width}.png'))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            report['connected_stops']+=1
        ending=page.locator('#course-hand-'+hand+'-ending')
        expect(ending.locator('div')).to_be_hidden()
        enter(page,ending.locator('summary'))
        expect(ending.locator('div')).to_contain_text('600 counters')
        expect(ending.locator('div')).to_contain_text('does not')
        if hand == 'a':
            enter(page, ending.locator('a[href="#course-hand-review"]'))
            expect(page.locator('#course-hand-review')).to_be_focused()
            expect(page.locator('#course-hand-review')).to_be_in_viewport()
            expect(page.locator('.course-stop li')).to_have_count(4)
            seat = page.locator('#hand-a-seat')
            expect(seat.locator(':scope > div')).to_be_hidden()
            enter(page, seat.locator(':scope > summary'))
            expect(page.locator('#hand-a-seat-answer > div')).to_be_hidden()
            enter(page, page.locator('#hand-a-seat-answer > summary'))
            expect(page.locator('#hand-a-seat-answer > div')).to_contain_text('6 − 2 = 4')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            expect(page.locator('#course-hand-b > div')).to_be_hidden()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    outcomes = page.locator('#river-outcomes')
    expect(outcomes.locator(':scope > div')).to_be_hidden()
    enter(page, ending.locator('a[href="#river-outcomes-question"]'))
    expect(page.locator('#river-outcomes-question')).to_be_focused()
    expect(page.locator('#river-outcomes-question')).to_be_in_viewport()
    answer = page.locator('#river-outcomes-answer')
    enter(page, page.locator('#river-outcomes-hint > summary'))
    expect(answer.locator('div')).to_be_hidden()
    enter(page, answer.locator('summary'))
    expect(answer).to_contain_text('+35 chips')
    expect(answer).to_contain_text('-56 chips')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    split = page.locator('#split-pot')
    expect(split.locator(':scope > div')).to_be_hidden()
    enter(page, split.locator(':scope > summary'))
    ranks = page.locator('#split-pot-1')
    chips = page.locator('#split-pot-2')
    expect(ranks.locator('div')).to_be_hidden()
    enter(page, ranks.locator('summary'))
    expect(ranks).to_contain_text('Suits do not break the tie')
    expect(chips.locator('div')).to_be_hidden()
    enter(page, chips.locator('summary'))
    expect(chips).to_contain_text('You break even')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    comparison = page.locator('#course-hand-call-comparison-answer')
    solution = comparison.locator(':scope > div')
    expect(solution).to_be_hidden()
    enter(page, comparison.locator('summary'))
    expect(solution).to_contain_text('7 ÷ 35, or 20%')
    expect(solution).to_contain_text('7 ÷ 42, or about 16.7%')
    expect(solution.get_by_role('link', name='Revisit the river call explanation')).to_have_attribute(
        'href', '/poker/turn-and-river-decisions/#catching-a-bluff')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
    report['river_comparisons'] += 1


def hand_b_comparison_plan(page, origin, report, *, scripting=True):
    comparison = ROUTE + '#course-hand-call-comparison'
    plan_id = '#plan-river-course-hand-call-comparison'
    page.set_viewport_size({'width': 1440 if scripting else 320, 'height': 900})
    page.goto('about:blank')
    page.goto(origin + ROUTE + '#course-hand-b-ending')
    ending = page.locator('#course-hand-b-ending')
    expect(ending.locator(':scope > div')).to_be_hidden()
    enter(page, ending.locator(':scope > summary'))
    enter(page, ending.get_by_role('link', name='Compare the two river call prices', exact=True))
    expect(page).to_have_url(origin + comparison)
    expect(page.locator('#course-hand-call-comparison')).to_be_in_viewport()
    expect(page.locator('#course-hand-call-comparison-answer > div')).to_be_hidden()

    with page.context.expect_page() as opening:
        enter(page, page.get_by_role('link', name='Plan this comparison (new tab)', exact=True))
    desk = opening.value
    try:
        expect(desk).to_have_url(origin + '/poker/study/' + plan_id)
        plan = desk.locator(plan_id)
        expect(plan).to_be_in_viewport()
        expect(plan.get_by_role('link')).to_have_attribute('href', comparison)
        assert desk.evaluate('window.opener === null')
        choose = plan.get_by_role('button', name='Choose as my next task')
        if scripting:
            expect(choose).to_have_attribute('value', 'river:course-hand-call-comparison')
            enter(desk, choose)
            expect(desk.locator('#progress-resume')).to_have_attribute('href', comparison)
            assert desk.evaluate('localStorage.length === 0')
        else:
            expect(choose).to_have_count(0)
    finally:
        desk.close()
    expect(page).to_have_url(origin + comparison)
    expect(ending.locator(':scope > div')).to_be_visible()
    expect(page.locator('#course-hand-call-comparison-answer > div')).to_be_hidden()
    report['hand_b_comparison_plans'] += 1


def comparison_arrivals(page, origin):
    anchor = '#course-hand-call-comparison'
    destination = ROUTE + anchor
    for width in (320, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        for route, field, result in (
            ('/poker/find/', '#finder-search', '.finder-jump'),
            ('/find/', '#find-query', '.find-section-matches'),
        ):
            page.goto(origin + route)
            query = page.locator(field)
            query.fill('river call prices')
            query.press('Enter')
            link = page.locator(f'{result} a[href="{destination}"]:visible')
            expect(link).to_be_visible()
            enter(page, link)
            expect(page).to_have_url(origin + destination)
            expect(page.get_by_role('heading', name='Compare the two river call prices', level=2)).to_be_in_viewport()
            expect(page.locator(anchor + '-answer > div')).to_be_hidden()


def river_comparison_repair(page, origin):
    comparison = ROUTE + '#course-hand-call-comparison'
    repair = '/poker/turn-and-river-decisions/#catching-a-bluff'
    page.goto(origin + comparison)
    answer = page.locator('#course-hand-call-comparison-answer')
    enter(page, answer.locator('summary'))
    enter(page, answer.locator(f'a[href="{repair}"]'))
    page.wait_for_url(origin + repair, wait_until='load')
    expect(page.locator('#catching-a-bluff')).to_be_in_viewport()
    practice = page.locator('#catching-a-bluff + p')
    expect(practice.locator(f'a[href="{ROUTE}#retry-four-question"]')).to_be_visible()
    enter(page, practice.get_by_role('link', name='compare the two river call prices'))
    page.wait_for_url(origin + comparison, wait_until='load')
    expect(page.locator('#course-hand-call-comparison')).to_be_in_viewport()
    expect(answer.locator(':scope > div')).to_be_hidden()
    page.keyboard.press('Tab')
    expect(answer.locator('summary')).to_be_focused()
    page.keyboard.press('Enter')
    expect(answer.locator(':scope > div')).to_contain_text('7 ÷ 42, or about 16.7%')


def river_raise_practice(page, origin):
    comparison = ROUTE + '#course-hand-call-comparison'
    practice = '/poker/practice-room/#price-after-raise'
    for width in (320, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        page.goto(origin + comparison)
        # A same-document fragment jump retains any panels opened by the previous check.
        page.reload()
        answer = page.locator('#course-hand-call-comparison-answer')
        expect(answer.locator(':scope > div')).to_be_hidden()
        enter(page, answer.locator('summary'))
        link = answer.locator(f'a[href="{practice}"]')
        expect(link).to_be_visible()
        enter(page, link)
        page.wait_for_url(origin + practice, wait_until='load')
        expect(page.locator('#price-after-raise')).to_be_in_viewport()
        expect(page.locator('#price-after-raise + p')).to_contain_text('what pot share makes a call break even?')
        feedback = page.locator('#price-after-raise + p + details')
        retry = page.locator('#price-after-raise-retry')
        ledger = retry.get_by_role('table', name='How the raise wording changes the call')
        expect(feedback.locator('div')).to_be_hidden()
        expect(retry.locator('summary')).to_be_visible()
        expect(retry.locator('div')).to_be_hidden()
        expect(ledger).to_be_hidden()
        page.keyboard.press('Tab')
        expect(feedback.locator('summary')).to_be_focused()
        page.keyboard.press('Enter')
        expect(feedback.locator('div')).to_be_visible()
        expect(feedback.locator('div')).to_contain_text('8 / 34 = 23.5%')
        page.keyboard.press('Tab')
        back = feedback.locator(f'a[href="{comparison}"]')
        expect(back).to_be_focused()
        expect(back).to_be_in_viewport()
        page.keyboard.press('Tab')
        expect(retry.locator('summary')).to_be_focused()
        expect(retry.locator('div')).to_be_hidden()
        page.keyboard.press('Enter')
        expect(retry.locator('div')).to_be_visible()
        expect(ledger).to_be_visible()
        expect(ledger.get_by_role('columnheader')).to_have_text(['Step', 'Raise to 11 BB', 'Raise by 11 BB'])
        break_even = ledger.get_by_role('row').last
        expect(break_even.get_by_role('cell')).to_have_text(['8 / 34 ≈ 23.5%', '11 / 40 = 27.5%'])
        assert ledger.evaluate('(table) => table.scrollWidth <= table.clientWidth + 1')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.keyboard.press('Enter')
        expect(retry.locator('div')).to_be_hidden()
        page.keyboard.press('Shift+Tab')
        expect(back).to_be_focused()
        page.keyboard.press('Enter')
        page.wait_for_url(origin + comparison, wait_until='load')
        expect(page.locator('#course-hand-call-comparison')).to_be_in_viewport()
        expect(answer.locator(':scope > div')).to_be_hidden()


def main():
    server = ThreadingHTTPServer(('127.0.0.1',0), partial(QuietHandler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    origin = 'http://127.0.0.1:' + str(server.server_port)
    shots = Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if shots: shots.mkdir(parents=True,exist_ok=True)
    report = {'fresh_decisions':0,'lesson_reviews':0,'viewport_checks':0,'keyboard_answers':0,'lesson_arrivals':0,'search_arrivals':0,'repair_retry':0,'retry_repair':0,'retry_to_hand_a':0,'connected_stops':0,'river_comparisons':0,'hand_b_comparison_plans':0,'axe':[]}
    errors = []
    try:
        with sync_playwright() as pw:
            opts = {'headless':True}
            if os.environ.get('CHROMIUM_PATH'): opts['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**opts)
            context = browser.new_context(accept_downloads=True)
            context.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' else r.abort())
            page = context.new_page(); page.on('pageerror',lambda e:errors.append(str(e)))
            for width in [320,390,768,1440]:
                page.set_viewport_size({'width':width,'height':900})
                response = page.goto(origin+ROUTE); assert response and response.status==200
                page.evaluate('()=>document.fonts.ready.then(()=>true)')
                expect(page.locator('h1')).to_have_text('Can you explain the next hand?')
                expect(page.locator('details.viewer-question')).to_have_count(12)
                expect(page.locator('details.viewer-question[open]')).to_have_count(0)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),width
                final_hands(page,report,shots,width)
                if shots and width in [390,1440]:
                    page.screenshot(path=str(shots/f'checkpoint-opening-{width}.png'))
                    example = page.locator('[data-case="draw"] .viewer-example'); position(page,example)
                    cards = example.locator('[role="img"]'); expect(cards).to_have_count(5)
                    for card in cards.all(): expect(card).to_be_in_viewport(ratio=1)
                    page.screenshot(path=str(shots/f'checkpoint-cards-{width}.png'))
                for q in page.locator('details.viewer-question').all():
                    q.locator('summary').focus();page.keyboard.press('Enter')
                    expect(q.locator('div')).to_be_visible();report['keyboard_answers']+=1
                    if q.get_attribute('id')=='answer-four' and shots and width in [390,1440]:
                        position(page,q);expect(q.locator('summary')).to_be_in_viewport()
                        page.screenshot(path=str(shots/f'checkpoint-answer-{width}.png'))
                expect(page.locator('#retry-six')).to_contain_text('(20 - 6) / 2 = 7')
                preview = page.locator('#checkpoint-workbook-preview')
                preview.locator('summary').focus();page.keyboard.press('Enter')
                assert preview.locator('pre').text_content()==(ROOT/'downloads/poker-beginner-checkpoint.txt').read_text()
                expect(preview.locator('pre')).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),('open',width)
                page.add_style_tag(content=SPACING)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),('spacing',width)
                report['viewport_checks']+=3
                if os.environ.get('AXE_PATH') and width in [390,1440]:
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    violations=page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
                    assert not violations,(width,violations);report['axe'].append({'width':width,'violations':violations})
            for slug in LESSONS:
                page.goto(origin+'/poker/'+slug+'/')
                link=page.locator('aside[aria-labelledby="beginner-checkpoint-invite"] a[href="'+ROUTE+'"]')
                link.focus();page.keyboard.press('Enter');expect(page).to_have_url(origin+ROUTE)
                report['lesson_arrivals']+=1
            checkpoint_from_overview(page, origin)
            report['lesson_arrivals']+=1
            repair_retries(page, origin, report)
            retry_to_hand_a(page, origin, report)
            for route,field,result in [('/poker/library/','#library-search','#library-grid'),('/poker/find/','#finder-search','main'),('/find/','#find-query','main')]:
                page.goto(origin+route);page.locator(field).fill('beginner checkpoint');page.locator(field).press('Enter')
                link=page.locator(result+' a[href="'+ROUTE+'"]:visible').first
                link.focus();page.keyboard.press('Enter');expect(page).to_have_url(origin+ROUTE)
                report['search_arrivals']+=1
            comparison_arrivals(page, origin)
            hand_b_comparison_plan(page, origin, report)
            river_comparison_repair(page, origin)
            river_raise_practice(page, origin)
            page.goto(origin + ROUTE)
            with page.expect_download() as event:page.locator('main a[download][href="/downloads/poker-beginner-checkpoint.txt"]').click()
            download=event.value
            assert download.suggested_filename=='poker-beginner-checkpoint.txt'
            assert Path(download.path()).read_bytes()==(ROOT/'downloads/poker-beginner-checkpoint.txt').read_bytes()
            page.locator('#study-with-friend summary').focus();page.keyboard.press('Enter')
            expect(page.locator('#study-with-friend div')).to_be_visible()
            expect(page.locator('#feedback')).to_have_text('Help make the next explanation clearer')
            expect(page.locator('main a[href="/contact/"]').first).to_be_visible()
            assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
            assert context.cookies()==[]
            page.goto(origin+ROUTE)
            expect(page.locator('#course-hand-b-ending > div')).to_be_hidden()
            page.emulate_media(media='print');expect(page.locator('#try')).to_be_visible()
            expect(page.locator('#course-hand-b-ending > div')).to_be_visible()
            page.emulate_media(media='screen')
            review_and_retry(page, origin, report, 'ab')
            finish_paths(page, origin)
            offline=browser.new_context(java_script_enabled=False,accept_downloads=True,viewport={'width':390,'height':900})
            offline.route('**/*',lambda r:r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' else r.abort())
            static = offline.new_page()
            checkpoint_from_overview(static, origin)
            final_hands(static,report)
            review_and_retry(static, origin, report, 'ab')
            repair_retries(static, origin, report)
            retry_to_hand_a(static, origin, report)
            finish_paths(static, origin)
            hand_b_comparison_plan(static, origin, report, scripting=False)
            river_comparison_repair(static, origin)
            river_raise_practice(static, origin)
            static.goto(origin + ROUTE)
            outline = static.locator('.reader-outline').first
            enter(static, outline.locator('summary'))
            enter(static, outline.locator('a[href="#course-hand-call-comparison"]'))
            expect(static).to_have_url(origin + ROUTE + '#course-hand-call-comparison')
            expect(static.locator('#course-hand-call-comparison')).to_be_in_viewport()
            expect(static.locator('#course-hand-call-comparison-answer > div')).to_be_hidden()
            static.locator('#answer-four summary').focus();static.keyboard.press('Enter')
            expect(static.locator('#answer-four div')).to_contain_text('8 / 40 = 20%')
            static.locator('#retry-four summary').focus();static.keyboard.press('Enter')
            expect(static.locator('#retry-four div')).to_contain_text('15 / 60 = 25%')
            static.locator('#checkpoint-workbook-preview summary').focus();static.keyboard.press('Enter')
            assert static.locator('#checkpoint-workbook-preview pre').text_content()==(ROOT/'downloads/poker-beginner-checkpoint.txt').read_text()
            assert static.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            assert not errors,errors;browser.close()
    finally:server.shutdown();server.server_close()
    print('PASS: twelve native answers, six lesson invitations, course/search discovery, retry-to-lesson returns, fresh Hand A, Hand B comparison plans, exact private workbook, feedback prompts and no-JavaScript reading.')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
