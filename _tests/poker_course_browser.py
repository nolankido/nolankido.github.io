"""A beginner can practice, recover, continue, revisit and read without scripts."""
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
DATA = json.loads((ROOT / '_source/poker/beginner-course.json').read_text())
SHORT = json.loads((ROOT / '_source/poker/course-lessons.json').read_text())['lessons']
SPACING = '* {line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p {margin-bottom:2em!important}'


def enter(page, locator):
    locator.scroll_into_view_if_needed()
    locator.focus()
    expect(locator).to_be_focused()
    expect(locator).to_be_in_viewport()
    page.keyboard.press('Enter')


def select(page, scene, value):
    scene.locator('input[value="' + str(value) + '"]').focus()
    page.keyboard.press('Space')


def reflow(page):
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


def check_lesson_steps(page):
    first = page.locator('.course-first-pass')
    steps = first.locator('.lesson-step:visible')
    expect(steps).to_have_count(3)
    enter(page, first.locator('.lesson-steps a').first)
    for number, name in enumerate(('idea', 'example', 'practice')):
        expect(steps).to_have_count(1)
        expect(steps).to_have_id('step-' + name)
        expect(steps).to_be_focused()
        expect(steps.locator('h3').first).to_be_in_viewport()
        expect(first.locator('.course-lesson-next a[href*="progress-title"]')).to_be_visible()
        reflow(page)
        if number < 2:
            expect(first.locator('.course-lesson-next .button')).to_be_hidden()
            enter(page, steps.locator('.step-links a').first)
    expect(first.locator('.course-lesson-next .button')).to_be_visible()
    expect(first.locator('#course-lesson-answer > div')).to_be_hidden()
    enter(page, steps.locator('.step-links a[href="#step-example"]'))
    expect(steps).to_have_id('step-example')
    page.emulate_media(media='print')
    expect(steps).to_have_count(3)
    expect(first.locator('.step-links:visible')).to_have_count(0)
    page.emulate_media(media='screen')
    enter(page, steps.get_by_role('link', name='Show all steps'))
    expect(steps).to_have_count(3)
    expect(first.locator('#course-first-pass-title')).to_be_in_viewport()


def check_best_five(page):
    guide = page.locator('#course-ranks')
    enter(page, guide.locator('summary'))
    expect(guide.locator('.viewer-card:visible')).to_have_count(50)
    reflow(page)
    enter(page, guide.locator('summary'))
    compare = page.locator('#course-compare')
    expect(compare.locator('.viewer-card:visible')).to_have_count(10)
    expect(compare.locator('details > div')).to_be_hidden()
    enter(page, compare.locator('summary'))
    expect(compare.locator('details > div')).to_contain_text('jack beats the ten')
    enter(page, compare.locator('summary'))
    panel = page.locator('#course-best-five')
    summaries = panel.locator('summary').all()
    results = panel.locator('.best-five-result:visible')
    expect(panel.locator('.viewer-card:visible')).to_have_count(0)
    for summary, answers, cards in zip(summaries, [0, 1, 2], [6, 21, 31], strict=True):
        enter(page, summary)
        expect(results).to_have_count(answers)
        expect(panel.locator('.viewer-card:visible')).to_have_count(cards)
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
    expect(results.last).to_contain_text('split the pot')
    enter(page, summaries[0])
    expect(results).to_have_count(0)


def check_river_math(page, origin, width):
    page.set_viewport_size({'width': width, 'height': 850})
    page.goto('about:blank')
    page.goto(origin + ROUTE + '#river-call-self-check')
    panel = page.locator('#river-math')
    enter(page, panel.locator('summary'))
    price, a, b = panel.locator('fieldset').all()
    solution = page.locator('#check-river-call-models > div')
    done = panel.locator('[data-river-complete]')
    requests = []
    watch = lambda request: requests.append(request.url)
    page.on('request', watch)

    def check(row, expected):
        enter(page, row.get_by_role('button'))
        expect(row.get_by_role('status')).to_contain_text(expected)
        expect(solution).to_be_hidden()
        reflow(page)

    check(price, 'still need to add')
    extra, percent = price.locator('input').all()
    extra.fill('18')
    check(price, 'Subtract the 6')
    extra.fill('12')
    percent.fill('31.6')
    check(price, 'pot after calling')
    percent.fill('24%')
    percent.press('Enter')
    expect(price.get_by_role('status')).to_contain_text('applies to both models')
    for row, share, direction, amount in [(b, '25', 'gain', '0,5'), (a, '20', 'loss', '2')]:
        equity, chips = row.locator('input').all()
        equity.fill('24')
        check(row, 'price of the call')
        if row is b:
            equity.fill('30')
            check(row, 'total weight also rises')
        equity.fill(share)
        row.locator('select').select_option('even')
        check(row, 'below the break-even price')
        row.locator('select').select_option(direction)
        chips.fill('-2')
        check(row, 'without a plus or minus sign')
        chips.fill('10')
        check(row, 'difference between')
        chips.fill(amount)
        check(row, 'Correct')
    expect(done).to_contain_text('All three checks match')
    extra.fill('0xC')
    expect(done).to_be_empty()
    expect(price.get_by_role('status')).to_be_empty()
    expect(b.get_by_role('status')).to_contain_text('Correct')
    check(price, 'still need to add')
    page.emulate_media(media='print')
    expect(panel).to_be_hidden()
    page.emulate_media(media='screen')
    enter(page, panel.get_by_role('button', name='Clear my work'))
    expect(extra).to_be_focused()
    for field in panel.locator('input, select').all():
        expect(field).to_have_value('')
    for status in panel.get_by_role('status').all():
        expect(status).to_be_empty()
    expect(solution).to_be_hidden()
    page.remove_listener('request', watch)
    assert not requests, requests


def river_practice_route(page, origin, width):
    exercises = (
        ('/poker/beginner-checkpoint/#course-hand-call-comparison', '#course-hand-call-comparison-answer'),
        ('/poker/practice-room/#price-after-raise', '#price-after-raise + p + details'),
        ('/poker/turn-and-river-decisions/#mixed-pot-share', '#check-mixed-share'),
        ('/poker/ranges-for-beginners/#weight-a-tie', '#check-tie-weight'),
        ('/poker/betting-with-a-purpose/#when-a-tie-folds', '#check-tie-response'),
    )
    page.set_viewport_size({'width': width, 'height': 900})
    course_url = origin + ROUTE + '#river-practice'
    page.goto(origin + ROUTE + '#course-finish')
    enter(page, page.locator('.course-after > summary'))
    enter(page, page.locator('section[aria-labelledby="course-finish"] a[href="#river-practice"]'))
    expect(page).to_have_url(course_url)
    links = page.locator('section[aria-labelledby="river-practice"] ol > li > a')
    expect(links).to_have_count(5)
    for index, (href, answer_selector) in enumerate(exercises):
        page.goto(course_url)
        expect(page.locator('#river-practice')).to_be_in_viewport()
        reflow(page)
        link = links.nth(index)
        expect(link).to_have_attribute('href', href)
        enter(page, link)
        page.wait_for_url(origin + href, wait_until='load')
        expect(page.locator('#' + href.split('#', 1)[1])).to_be_in_viewport()
        answer = page.locator(answer_selector)
        expect(answer.locator('summary')).to_be_visible()
        expect(answer.locator(':scope > div')).to_be_hidden()
    enter(page, answer.locator('summary'))
    enter(page, answer.locator(f'a[href="{ROUTE}#river-practice"]'))
    expect(page).to_have_url(course_url)
    expect(page.locator('#river-practice')).to_be_in_viewport()

    # The last answer also leads to a fresh problem, with its own answer closed.
    enter(page, links.last)
    page.wait_for_url(origin + exercises[-1][0], wait_until='load')
    enter(page, answer.locator('summary'))
    enter(page, answer.locator(f'a[href="{ROUTE}#river-call-self-check"]'))
    expect(page).to_have_url(origin + ROUTE + '#river-call-self-check')
    expect(page.locator('#river-call-self-check')).to_be_in_viewport()
    mixed = page.locator('#check-river-call-models')
    expect(mixed.locator(':scope > div')).to_be_hidden()
    with page.expect_download() as event:
        enter(page, page.locator('section[aria-labelledby="river-call-self-check"] a[download]'))
    card = event.value
    assert card.suggested_filename == 'poker-beginner-study-card.txt'
    assert Path(card.path()).read_bytes() == (ROOT / 'downloads/poker-beginner-study-card.txt').read_bytes()
    expect(mixed.locator(':scope > div')).to_be_hidden()
    enter(page, mixed.locator('summary'))
    expect(mixed.locator(':scope > div')).to_be_visible()
    expect(mixed.locator(':scope > div')).to_contain_text('compared with folding')
    reflow(page)
    enter(page, mixed.get_by_role('link', name='review the weight of a tying hand'))
    expect(page).to_have_url(origin + '/poker/ranges-for-beginners/#weight-a-tie')
    expect(page.locator('#check-tie-weight > div')).to_be_hidden()

    page.goto(origin + ROUTE + '#river-raise-retry')
    expect(page.locator('#river-raise-retry')).to_be_in_viewport()
    expect(mixed.locator(':scope > div')).to_be_hidden()
    retry = page.locator('#check-river-raise-retry')
    boundary = page.locator('#check-river-break-even')
    expect(page.locator('#river-raise-retry-prompt')).to_contain_text('Compare a raise to 18 with a raise to 22')
    expect(retry.locator(':scope > div')).to_be_hidden()
    expect(boundary.locator('div')).to_be_hidden()
    enter(page, retry.locator('summary'))
    expect(retry.locator(':scope > div')).to_contain_text('gain 0.5 chips')
    expect(retry.locator(':scope > div')).to_contain_text('lose 1.5 chips')
    expect(boundary.locator('div')).to_be_hidden()
    page.keyboard.press('Tab')
    expect(boundary.locator('summary')).to_be_focused()
    page.keyboard.press('Enter')
    expect(boundary.locator('div')).to_be_visible()
    expect(boundary.locator('div')).to_contain_text('0.25 × 52 − 13 = 0 chips')
    expect(mixed.locator(':scope > div')).to_be_hidden()
    reflow(page)
    next_check = '/poker/beginner-checkpoint/#course-hand-same-share'
    page.keyboard.press('Tab')
    expect(page.locator(f'a[href="{next_check}"]')).to_be_focused()
    page.keyboard.press('Enter')
    page.wait_for_url(origin + next_check, wait_until='load')
    expect(page.locator('#course-hand-same-share')).to_be_in_viewport()
    prompt = page.locator('#course-hand-same-share + p')
    for fact in ('21 chips', 'Hand B starts with 28', 'Calling costs 7 chips', '18%'):
        expect(prompt).to_contain_text(fact)
    expect(page.locator('#course-hand-call-comparison-answer > div')).to_be_hidden()
    transfer = page.locator('#course-hand-same-share-answer')
    expect(transfer.locator(':scope > div')).to_be_hidden()
    hint = page.locator('#course-hand-same-share-hint')
    expect(hint.locator('div')).to_be_hidden()
    page.keyboard.press('Tab')
    expect(hint.locator('summary')).to_be_focused()
    page.keyboard.press('Enter')
    expect(hint.locator('div')).to_be_visible()
    expect(transfer.locator(':scope > div')).to_be_hidden()
    page.keyboard.press('Tab')
    expect(transfer.locator('summary')).to_be_focused()
    page.keyboard.press('Enter')
    expect(transfer.locator(':scope > div')).to_be_visible()
    expect(transfer.locator('tbody tr').last.locator('td')).to_have_text(['−0.70', '+0.56'])
    expect(transfer.locator(':scope > div')).to_contain_text('0.18 × 7 = 1.26 chips')
    expect(page.locator('#course-hand-call-comparison-answer > div')).to_be_hidden()
    reflow(page)


def check_retry(page, index):
    retry = page.locator('#course-lesson-retry')
    case = SHORT[index]['attempt']['retry']
    expect(retry.locator('p:visible')).to_have_count(0)
    enter(page, retry.locator(':scope > summary'))
    expect(retry.locator(':scope > div > p')).to_have_text(case['prompt'])
    if 'swap' in case:
        groups = retry.locator('.viewer-cards')
        expect(groups).to_have_count(2 + len(SHORT[index]['attempt'].get('candidates', [])))
        assert groups.evaluate_all('rows => rows.every(row => [...row.children].every(card => card.offsetWidth >= 30 && card.scrollWidth <= card.clientWidth + 1))')
    options = retry.locator('details[name="lesson-retry"]')
    expect(options).to_have_count(3)
    expect(options.locator('div:visible')).to_have_count(0)
    # Try each misconception before finding the right explanation.
    order = sorted(range(3), key=lambda i: 'correct' in case['choices'][i])
    for i in order:
        option, choice = options.nth(i), case['choices'][i]
        expect(option.locator('summary')).to_have_text(choice['label'])
        enter(page, option.locator('summary'))
        expect(options.locator('div:visible')).to_have_count(1)
        expect(option.locator('strong')).to_have_text('Correct.' if choice.get('correct') else 'Try again.')
        expect(option.locator('p')).to_have_text(choice.get('feedback', case['answer']))
        expect(page.locator('#course-lesson-answer > div')).to_be_visible()
        reflow(page)
    enter(page, options.nth(order[-1]).locator('summary'))
    expect(options.locator('div:visible')).to_have_count(0)
    enter(page, retry.locator(':scope > summary'))


def check_guided_questions(page, index):
    attempt = SHORT[index]['attempt']
    rows = page.locator('.lesson-questions > details')
    for n, part in enumerate(attempt['guide']):
        row = rows.nth(n)
        if n:
            enter(page, row.locator(':scope > summary'))
        expect(page.locator('.lesson-questions > details[open]')).to_have_count(1)
        expect(row.locator(':scope > div > p')).to_be_visible()
        answer = row.locator('details p')
        expect(answer).to_be_hidden()
        enter(page, row.locator('details summary'))
        expect(answer).to_be_visible()
        expect(answer).to_have_text(part['answer'])
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
        enter(page, row.locator('details summary'))
    enter(page, rows.last.locator('summary'))
    expect(rows.last.locator('p')).to_be_visible()
    expect(rows.last.locator('p')).to_have_text(attempt['prompt'])
    enter(page, rows.first.locator(':scope > summary'))


def check_self_review(page, index):
    panel = page.locator('#lesson-self-check')
    expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
    for anchor, question in SHORT[index]['recall'].items():
        link = panel.get_by_role('link', name=question, exact=True)
        enter(page, link)
        expect(page.locator('#' + anchor)).to_be_in_viewport()
        enter(page, page.locator('.review-return:visible'))
        expect(panel).to_be_in_viewport()
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)


def check_hints(page, index):
    check_guided_questions(page, index)
    hint = page.locator('.course-hint')
    first, second = SHORT[index]['attempt']['hints']
    expect(hint.locator('p:visible')).to_have_count(0)
    enter(page, hint.locator(':scope > summary'))
    expect(hint.locator('p:visible')).to_have_text(first)
    expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
    enter(page, hint.locator('details summary'))
    expect(hint.locator('p:visible')).to_have_text([first, second])
    expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
    reflow(page)
    enter(page, hint.locator(':scope > summary'))


def reveal_short_answer(page):
    # Same-document section navigation preserves native disclosure state.
    answer = page.locator('#course-lesson-answer')
    if answer.get_attribute('open') is None:
        enter(page, answer.locator('summary'))
    expect(answer.locator(':scope > div')).to_be_visible()


def check_bet_practice(page):
    panel = page.locator('#course-bet-practice')
    toggle = panel.locator(':scope > summary')
    enter(page, toggle)
    answers = panel.locator('details > div:visible')
    expect(answers).to_have_count(0)
    labels = ['Same result', '4 chips more', '4 chips fewer', '12 chips more', 'no assigned probabilities']
    for count, label in enumerate(labels, 1):
        choice = panel.locator('details').nth(count - 1)
        enter(page, choice.locator('summary'))
        expect(answers).to_have_count(count)
        expect(choice.locator(':scope > div')).to_contain_text(label)
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
    enter(page, toggle)
    expect(answers).to_have_count(0)
    page.emulate_media(media='print')
    expect(answers).to_have_count(5)
    page.emulate_media(media='screen')


def check_range_practice(page):
    panel = page.locator('#course-range-practice')
    toggle = panel.locator(':scope > summary')
    enter(page, toggle)
    answers = panel.locator('details > div:visible')
    expect(answers).to_have_count(0)
    labels = ['Impossible', 'You lose', 'You win', 'You split the pot', 'one-in-three']
    for count, label in enumerate(labels, 1):
        choice = panel.locator('details').nth(count - 1)
        enter(page, choice.locator('summary'))
        expect(answers).to_have_count(count)
        expect(choice.locator('div').first).to_contain_text(label)
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
    enter(page, toggle)
    expect(answers).to_have_count(0)
    page.emulate_media(media='print')
    expect(answers).to_have_count(5)
    page.emulate_media(media='screen')


def check_price_practice(page):
    worked = page.locator('.course-lesson-model')
    expect(worked.locator('.call-price')).to_contain_text('12 ÷ 48 = 25%')
    expect(page.locator('#course-lesson-answer .call-price')).to_be_hidden()
    toggle = worked.locator('.break-even-example summary')
    enter(page, toggle)
    expect(worked.locator('.call-outcomes span')).to_have_text(['+36', '−12', '−12', '−12'])
    reflow(page)
    enter(page, toggle)
    panel = page.locator('#course-price-practice')
    toggle = panel.locator(':scope > summary')
    enter(page, toggle)
    rows = panel.locator('.pot-parts:visible')
    expect(rows).to_have_count(0)
    for count, bet in enumerate([6, 12, 24], 1):
        enter(page, panel.get_by_text(f'Opponent bets {bet} chips', exact=True))
        expect(rows).to_have_count(count)
        expect(rows.last.locator('span')).to_have_count(24 // bet + 2)
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
    enter(page, toggle)
    expect(rows).to_have_count(0)
    page.emulate_media(media='print')
    expect(rows).to_have_count(3)
    page.emulate_media(media='screen')


def check_draw_practice(page):
    panel = page.locator('#course-draw-practice')
    toggle = panel.locator(':scope > summary')
    enter(page, toggle)
    results = panel.locator('.best-five-result:visible')
    expect(results).to_have_count(0)
    for count, name in enumerate(['Nine of diamonds', 'Nine of hearts', 'Ten of spades'], 1):
        summary = panel.locator('details summary').nth(count - 1)
        expect(summary).to_have_accessible_name(name)
        enter(page, summary)
        expect(results).to_have_count(count)
        expect(results.last.locator('.viewer-card')).to_have_count(5)
        expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
        reflow(page)
    enter(page, toggle)
    expect(results).to_have_count(0)
    page.emulate_media(media='print')
    expect(results).to_have_count(3)
    page.emulate_media(media='screen')


def check_action_practice(page):
    panel = page.locator('#course-action-practice')
    toggle = panel.locator(':scope > summary')
    expect(panel.locator(':scope > div')).to_be_hidden()
    enter(page, toggle)
    expect(panel.locator('details > div:visible')).to_have_count(0)
    for group, answers in [('flop-first', ['You acted before', 'Right.']),
                           ('raise-price', ['Your first call', 'Right. 8 − 2 = 6.', 'bring you to 10'])]:
        options = panel.locator(f'details[name="{group}"]')
        for option, answer in zip(options.all(), answers, strict=True):
            enter(page, option.locator('summary'))
            expect(options.locator(':scope > div:visible')).to_have_count(1)
            expect(option.locator(':scope > div')).to_contain_text(answer)
            expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
            reflow(page)
    expect(panel.locator('details > div:visible')).to_have_count(2)
    diagrams = panel.locator('.course-table-step')
    expect(diagrams.locator('.table-pot b')).to_have_text(['Pot · 5 chips', 'Pot · 5 chips', 'Pot · 11 chips'])
    expect(diagrams.locator('.is-acting strong')).to_have_text(['Big blind', 'Big blind', 'Button'])
    enter(page, toggle)
    page.emulate_media(media='print')
    expect(panel.locator('details > div:visible')).to_have_count(5)
    page.emulate_media(media='screen')


def check_position_maps(page, shots=None, width=390):
    maps = page.locator('.course-position-map')
    expect(maps).to_have_count(2)
    expect(page.locator('.course-lesson-model .course-position-orders')).to_be_visible()
    expect(page.locator('#course-lesson-answer .course-position-orders')).to_be_hidden()
    for i, kind in enumerate(['model', 'attempt']):
        fig = maps.nth(i)
        seats = fig.locator('.course-position-seat')
        expect(seats).to_have_count(6)
        expect(seats.locator('strong')).to_have_text(['First seat', 'Next seat', 'Cutoff', 'Button', 'Small blind', 'Big blind'])
        expect(fig.locator('.is-you')).to_contain_text('Button' if i == 0 else 'Small blind')
        expect(fig.locator('.is-you')).to_contain_text('You: your turn')
        expect(fig.locator('.course-position-button')).to_have_text('Dealer button')
        boxes = seats.evaluate_all('els=>els.map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,fits:e.scrollWidth<=e.clientWidth+1}})')
        assert all(b['fits'] for b in boxes), boxes
        # Read clockwise around the visible table, with matching rows on each side.
        assert boxes[0]['x'] < boxes[1]['x'] and abs(boxes[0]['y'] - boxes[1]['y']) < 1, boxes
        assert boxes[1]['y'] < boxes[2]['y'] < boxes[3]['y'], boxes
        assert boxes[4]['x'] < boxes[3]['x'] and abs(boxes[4]['y'] - boxes[3]['y']) < 1, boxes
        assert boxes[0]['y'] < boxes[5]['y'] < boxes[4]['y'] and abs(boxes[5]['y'] - boxes[2]['y']) < 1, boxes
        if shots and width in [390, 1440]:
            fig.screenshot(path=str(shots / f'position-map-{kind}-{width}.png'))
    reflow(page)
    if width == 320:
        spacing = page.add_style_tag(content=SPACING)
        reflow(page)
        assert maps.locator('.course-position-seat').evaluate_all('els=>els.every(e=>e.scrollWidth<=e.clientWidth+1)')
        spacing.evaluate('el=>el.remove()')


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = 'http://127.0.0.1:' + str(server.server_port)
    shots = Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    report = {'guided_hands': 0, 'short_lessons': 0, 'position_maps': 0, 'fresh_lesson_arrivals': 0, 'fallbacks': 0, 'axe': []}
    errors = []
    try:
        with sync_playwright() as pw:
            options = {'headless': True}
            if os.environ.get('CHROMIUM_PATH'):
                options['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**options)
            context = browser.new_context(accept_downloads=True)
            context.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            page = context.new_page()
            page.on('pageerror', lambda error: errors.append(str(error)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 900})
                response = page.goto(origin + ROUTE)
                assert response and response.status == 200
                page.evaluate('()=>document.fonts.ready.then(()=>true)')
                enter(page, page.locator('[data-extra="guided"] > summary'))
                root = page.locator('[data-course-hand]')
                expect(root).to_have_class('course-hand course-enhanced')
                expect(root.locator('[data-course-scene]:visible')).to_have_count(1)
                expect(root.locator('[data-course-back]')).to_be_disabled()
                requests = []
                listener = lambda request: requests.append(request.url)
                page.on('request', listener)
                for index, scene_data in enumerate(DATA['hand']['scenes']):
                    scene = root.locator('#course-scene-' + scene_data['id'])
                    expect(scene).to_be_visible()
                    expect(scene.locator('[data-course-solution]')).to_be_hidden()
                    expect(root.locator('[data-course-progress]')).to_contain_text(f'Scene {index + 1} of 6')
                    expect(scene.locator('.course-counters dd')).to_have_text([str(scene_data[k]) for k in ['pot', 'hero_behind', 'opponent_behind']])
                    if index:
                        expect(scene.locator('h3')).to_be_focused()
                        assert scene.locator('h3').evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")
                    enter(page, scene.locator('[data-course-check]'))
                    expect(scene.locator('[data-course-status]')).to_contain_text('Choose one answer first')
                    if index < 5:
                        expect(root.locator('[data-course-next]')).to_be_disabled()
                    wrong = (scene_data['correct'] + 1) % 3
                    select(page, scene, wrong)
                    enter(page, scene.locator('[data-course-check]'))
                    expect(scene.locator('[data-course-status]')).to_contain_text('You can retry or continue')
                    expect(scene.locator('[data-choice-note]:visible')).to_have_count(1)
                    expect(scene.locator('[data-choice-note]:visible')).to_contain_text(scene_data['choices'][wrong][1])
                    if index < 5:
                        expect(root.locator('[data-course-next]')).to_be_enabled()
                    select(page, scene, scene_data['correct'])
                    expect(scene.locator('[data-course-solution]')).to_be_hidden()
                    if index < 5:
                        expect(root.locator('[data-course-next]')).to_be_disabled()
                    enter(page, scene.locator('[data-course-check]'))
                    expect(scene.locator('[data-course-status]')).to_contain_text('That matches the explanation')
                    expect(scene.locator('[data-choice-note]:visible')).to_have_count(1)
                    reflow(page)
                    if index == 2:
                        enter(page, root.locator('[data-course-back]'))
                        expect(root.locator('#course-scene-call input:checked')).to_have_value('2')
                        expect(root.locator('#course-scene-call [data-course-solution]')).to_be_visible()
                        enter(page, root.locator('[data-course-next]'))
                        enter(page, scene.locator('[data-course-retry]'))
                        expect(scene.locator('input:checked')).to_have_count(0)
                        expect(scene.locator('input').first).to_be_focused()
                        expect(scene.locator('[data-course-solution]')).to_be_hidden()
                        select(page, scene, scene_data['correct'])
                        enter(page, scene.locator('[data-course-check]'))
                    if index == 4 and shots and width in [390, 1440]:
                        scene.evaluate("el=>scrollTo({top:scrollY+el.getBoundingClientRect().top-document.querySelector('.site-header').getBoundingClientRect().height-20,behavior:'instant'})")
                        page.screenshot(path=str(shots / f'poker-course-river-{width}.png'))
                    if index < 5:
                        enter(page, root.locator('[data-course-next]'))
                expect(root.locator('[data-course-finish]')).to_be_visible()
                expect(root.locator('[data-course-next]')).to_be_hidden()
                assert not requests, requests
                page.remove_listener('request', listener)
                page.add_style_tag(content=SPACING)
                reflow(page)
                if os.environ.get('AXE_PATH') and width in [390, 1440]:
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    violations = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
                    assert not violations, violations
                    report['axe'].append({'width': width, 'violations': violations})
                report['guided_hands'] += 1
            page.goto(origin + ROUTE + '#course-scene-river')
            expect(page.locator('[data-course-scene]:visible')).to_have_id('course-scene-river')
            expect(page.locator('[data-course-finish]')).to_be_hidden()
            page.evaluate("location.hash = 'course-scene-call'")
            expect(page.locator('[data-course-scene]:visible')).to_have_id('course-scene-call')
            page.goto(origin + '/poker/find/')
            page.locator('#finder-search').fill('current pot 47')
            card = page.locator('[data-finder-card]:visible').filter(has=page.locator('h3 a[href="' + ROUTE + '"]'))
            expect(card).to_have_count(1)
            link = card.locator('.finder-jump a')
            expect(link).to_have_attribute('href', ROUTE + '#course-scene-river')
            enter(page, link)
            expect(page.locator('[data-course-hand]')).to_have_class('course-hand course-enhanced')
            expect(page.locator('[data-course-scene]:visible')).to_have_id('course-scene-river')
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 900})
                for index, lesson in enumerate(DATA['lessons']):
                    route = '/poker/' + lesson['slug'] + '/'
                    page.goto(origin + route + '#course-first-pass-title')
                    page.evaluate('()=>document.fonts.ready.then(()=>true)')
                    first = page.locator('.course-first-pass')
                    assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior === 'auto'")
                    expect(first).to_contain_text(f'Stage {index + 1} of 6')
                    expect(first.locator('#course-lesson-answer > div')).to_be_hidden()
                    expect(first.locator('.course-lesson-options > div')).to_be_hidden()
                    expect(first.locator('input,textarea,button')).to_have_count(0)
                    expect(first.locator('#course-first-pass-title')).to_be_in_viewport()
                    reflow(page)
                    if width == 320 or (index == 1 and width == 1440):
                        check_lesson_steps(page)
                    if shots and index == 0 and width in [390, 1440]:
                        page.screenshot(path=str(shots / f'short-lesson-start-{width}.png'))
                    if index == 0:
                        check_best_five(page)
                    if index == 1:
                        check_position_maps(page, shots, width)
                        check_action_practice(page)
                        report['position_maps'] += 1
                    if index == 2:
                        check_draw_practice(page)
                    if index == 3:
                        check_price_practice(page)
                    if index == 4:
                        check_range_practice(page)
                    if index == 5:
                        check_bet_practice(page)
                    check_self_review(page, index)
                    check_hints(page, index)
                    enter(page, first.locator('#course-lesson-answer > summary'))
                    expect(first.locator('#course-lesson-answer > div')).to_be_visible()
                    check_retry(page, index)
                    if index == 1:
                        expect(first.locator('#course-lesson-answer .course-position-orders')).to_be_visible()
                        if shots and width in [390, 1440]:
                            first.locator('#course-lesson-answer').screenshot(path=str(shots / f'position-map-explanation-{width}.png'))
                    expect(first.locator('#course-lesson-answer a')).to_have_attribute('href', SHORT[index]['attempt']['repair'])
                    if width == 390:
                        enter(page, first.locator('#course-lesson-answer a'))
                        repair = SHORT[index]['attempt']['repair']
                        expect(page).to_have_url(origin + repair)
                        target = page.locator('#' + repair.split('#')[1])
                        expect(target).to_be_in_viewport()
                        assert target.evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")
                        page.goto(origin + route + '#course-lesson-try')
                        reveal_short_answer(page)
                    if shots and index in [0, 4] and width in [390, 1440]:
                        page.goto(origin + route + '#course-lesson-try')
                        reveal_short_answer(page)
                        page.locator('#course-lesson-try').evaluate("el=>scrollTo({top:scrollY+el.getBoundingClientRect().top-document.querySelector('.site-header').getBoundingClientRect().height-20,behavior:'instant'})")
                        page.screenshot(path=str(shots / f'short-lesson-task-{index + 1}-{width}.png'))
                    if os.environ.get('AXE_PATH') and width in [390, 1440]:
                        page.add_script_tag(path=os.environ['AXE_PATH'])
                        violations = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}")
                        assert not violations, violations
                    page.add_style_tag(content=SPACING)
                    reflow(page)
                    enter(page, page.locator('#course-lesson-answer > summary'))
                    expect(page.locator('#course-lesson-answer > div')).to_be_hidden()
                    page.emulate_media(media='print')
                    expect(page.locator('#course-lesson-answer > div')).to_be_visible()
                    if index == 1:
                        expect(page.locator('.course-position-map')).to_have_count(2)
                        expect(page.locator('#course-lesson-answer .course-position-orders')).to_be_visible()
                    page.emulate_media(media='screen')
                    enter(page, page.locator('.course-lesson-next a.button'))
                    expected = '/poker/' + DATA['lessons'][index + 1]['slug'] + '/#course-first-pass-title' if index < 5 else '/poker/beginner-checkpoint/#course-hand'
                    expect(page).to_have_url(origin + expected)
                    expect(page.locator('#' + expected.split('#')[1])).to_be_in_viewport()
                    report['short_lessons'] += 1
            for index, lesson in enumerate(DATA['lessons']):
                page.goto(origin + '/poker/' + lesson['slug'] + '/')
                first = page.locator('.course-first-pass')
                expect(first).to_contain_text(f'Stage {index + 1} of 6')
                enter(page, first.locator('.course-lesson-options > summary'))
                enter(page, first.locator('a[href="#lesson-reference"]'))
                expect(page.locator('#lesson-reference')).to_be_in_viewport()
                enter(page, page.locator('.course-reference-note a'))
                expect(page.locator('#course-lesson-try')).to_be_in_viewport()
                enter(page, first.locator('.course-lesson-options a[href="#' + lesson['first_pass'][0][0] + '"]'))
                expect(page).to_have_url(origin + '/poker/' + lesson['slug'] + '/#' + lesson['first_pass'][0][0])
                expect(page.locator('#' + lesson['first_pass'][0][0])).to_be_in_viewport()
                enter(page, first.locator('a[href="' + lesson['practice'] + '"]'))
                expect(page).to_have_url(origin + lesson['practice'])
                expect(page.locator('#' + lesson['practice'].split('#')[1])).to_be_in_viewport()
                report['fresh_lesson_arrivals'] += 1
                page.goto(origin + '/poker/' + lesson['slug'] + '/')
                enter(page, page.locator('.course-stage-end a.button'))
                expected = '/poker/' + DATA['lessons'][index + 1]['slug'] + '/' if index < 5 else '/poker/beginner-checkpoint/'
                expect(page).to_have_url(origin + expected)
            page.goto(origin + ROUTE)
            enter(page, page.locator('[data-extra="paper"] > summary'))
            enter(page, page.locator('#course-workbook-preview summary'))
            preview = page.locator('#course-workbook-preview pre').inner_text()
            enter(page, page.locator('.course-notes > summary'))
            with page.expect_download() as event:
                enter(page, page.locator('.course-notes a[download]'))
            assert Path(event.value.path()).read_text() == preview == (ROOT / 'downloads/poker-beginner-study-card.txt').read_text()
            page.emulate_media(media='print')
            expect(page.locator('[data-course-scene]:visible')).to_have_count(6)
            expect(page.locator('[data-course-solution]:visible')).to_have_count(6)
            expect(page.locator('[data-choice-note]:visible')).to_have_count(18)
            expect(page.locator('[data-course-check]:visible')).to_have_count(0)
            page.emulate_media(media='screen')
            for width in (320, 390, 768, 1440):
                check_river_math(page, origin, width)
            river_practice_route(page, origin, 1440)
            assert context.cookies() == []
            assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
            for scripting in [False, True]:
                fallback = browser.new_context(java_script_enabled=scripting, viewport={'width': 390, 'height': 900})
                fallback.route('**/*', lambda r: r.abort() if 'poker-course.js' in r.request.url or urlsplit(r.request.url).hostname != '127.0.0.1' else r.continue_())
                native = fallback.new_page()
                native.goto(origin + ROUTE)
                for group in ('goals', 'river', 'guided'):
                    enter(native, native.locator(f'[data-extra="{group}"] > summary'))
                expect(native.locator('#river-math')).to_be_hidden()
                expect(native.locator('#check-river-call-models summary')).to_be_visible()
                expect(native.locator('[data-course-scene]:visible')).to_have_count(6)
                expect(native.locator('[data-course-check]:visible')).to_have_count(0)
                for scene in DATA['hand']['scenes']:
                    solution = native.locator('#course-scene-' + scene['id'] + ' [data-course-solution]')
                    enter(native, solution.locator('summary'))
                    expect(solution.locator('div')).to_be_visible()
                    expect(solution).to_contain_text(scene['solution'])
                reflow(native)
                enter(native, native.locator('#path-cards h3 a'))
                expect(native.locator('.course-first-pass')).to_be_visible()
                check_best_five(native)
                enter(native, native.locator('.course-stage-end a.button'))
                expect(native).to_have_url(origin + '/poker/starting-hand-decisions/')
                for index, lesson in enumerate(DATA['lessons']):
                    native.goto(origin + '/poker/' + lesson['slug'] + '/#course-lesson-try')
                    if index == 1:
                        native.evaluate('()=>document.fonts.ready.then(()=>true)')
                        check_lesson_steps(native)
                        native.goto(origin + "/poker/" + lesson["slug"] + "/#course-lesson-try")
                        check_position_maps(native)
                        check_action_practice(native)
                        report['position_maps'] += 1
                    expect(native.locator('#course-lesson-answer > div')).to_be_hidden()
                    if index == 2:
                        check_draw_practice(native)
                    if index == 3:
                        check_price_practice(native)
                    if index == 4:
                        check_range_practice(native)
                    if index == 5:
                        check_bet_practice(native)
                    check_self_review(native, index)
                    check_hints(native, index)
                    enter(native, native.locator('#course-lesson-answer > summary'))
                    expect(native.locator('#course-lesson-answer > div')).to_be_visible()
                    check_retry(native, index)
                    enter(native, native.locator('.course-lesson-next a.button'))
                    expected = '/poker/' + DATA['lessons'][index + 1]['slug'] + '/#course-first-pass-title' if index < 5 else '/poker/beginner-checkpoint/#course-hand'
                    expect(native).to_have_url(origin + expected)
                    expect(native.locator('#' + expected.split('#')[1])).to_be_in_viewport()
                    native.wait_for_load_state('domcontentloaded')
                    reflow(native)
                if not scripting:
                    river_practice_route(native, origin, 320)
                fallback.close()
                report['fallbacks'] += 1
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print('PASS: six-scene keyboard practice, mistake feedback, retry, revisit, six-stage progression, exact worksheet, search, print, no-script and privacy.')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
