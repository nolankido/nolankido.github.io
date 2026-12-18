"""Real beginner arrival, keyboard answers, reflow and no-script reading."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import json
import os
from playwright.sync_api import sync_playwright, expect
from field_guide_browser import QuietHandler, ROOT

ROUTE = '/poker/betting-with-a-purpose/'
SPACING = '* {line-height:1.5 !important;letter-spacing:.12em !important;word-spacing:.16em !important} p {margin-bottom:2em !important}'


def tie_response_practice(page, origin):
    destination = ROUTE + '#when-a-tie-folds'
    for width in (320, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        page.goto(origin + '/poker/ranges-for-beginners/#weight-a-tie')
        source = page.locator('#check-tie-weight')
        source.locator('summary').focus()
        page.keyboard.press('Enter')
        link = source.locator(f'a[href="{destination}"]')
        page.keyboard.press('Tab')
        expect(link).to_be_focused()
        page.keyboard.press('Enter')
        page.wait_for_url(origin + destination, wait_until='load')
        expect(page.locator('#when-a-tie-folds')).to_be_in_viewport()
        expect(page.locator('#when-a-tie-folds + p + p')).to_contain_text('Q♦ J♣ calls with one where it folds')
        answer = page.locator('#check-tie-response')
        expect(answer.locator('div')).to_be_hidden()
        page.keyboard.press('Tab')
        expect(answer.locator('summary')).to_be_focused()
        page.keyboard.press('Enter')
        expect(answer.locator('div')).to_be_visible()
        for result in ('25 chips', '22.5 chips', '27.5 chips'):
            expect(answer.locator('div')).to_contain_text('= ' + result)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.keyboard.press('Enter')
        expect(answer.locator('div')).to_be_hidden()
        retry = page.locator('#check-half-tie-folds')
        expect(retry.locator('div')).to_be_hidden()
        page.keyboard.press('Tab')
        expect(retry.locator('summary')).to_be_focused()
        page.keyboard.press('Enter')
        expect(retry.locator('div')).to_contain_text('= 25 chips')
        expect(retry.locator('div')).to_contain_text('one eighth of all cases')
        expect(retry.locator('div')).to_be_visible()
        expect(answer.locator('div')).to_be_hidden()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = 'http://127.0.0.1:' + str(server.server_port)
    shots = Path(os.environ['SCREENSHOT_DIR']) if os.environ.get('SCREENSHOT_DIR') else None
    if shots: shots.mkdir(parents=True, exist_ok=True)
    report = {'viewport_checks': 0, 'keyboard_answers': 0, 'arrivals': 0, 'axe': []}
    errors = []
    try:
        with sync_playwright() as pw:
            opts = {'headless': True}
            if os.environ.get('CHROMIUM_PATH'): opts['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**opts)
            context = browser.new_context()
            context.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            page = context.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 900})
                response = page.goto(origin + ROUTE)
                assert response and response.status == 200
                page.evaluate('()=>document.fonts.ready.then(()=>true)')
                expect(page.locator('h1')).to_have_text('Give your bet a purpose.')
                expect(page.locator('details.viewer-question')).to_have_count(7)
                expect(page.locator('details.viewer-question[open]')).to_have_count(0)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), width
                if shots and width in [390, 1440]:
                    page.screenshot(path=str(shots / f'betting-opening-{width}.png'))
                    card_case = page.locator('[data-example="value"]')
                    card_case.evaluate("el=>{const h=document.querySelector('.site-header').getBoundingClientRect().height;window.scrollTo({top:scrollY+el.getBoundingClientRect().top-h-16,behavior:'instant'});}")
                    assert card_case.evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")
                    # The teaching prose can continue below a mobile fold.
                    # Every displayed card must fit fully in this actual view.
                    cards = card_case.locator('[role="img"]')
                    expect(cards).to_have_count(7)
                    for card in cards.all():
                        expect(card).to_be_in_viewport(ratio=1)
                        assert card.evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")
                    page.screenshot(path=str(shots / f'betting-cards-{width}.png'))
                for q in page.locator('details.viewer-question').all():
                    summary = q.locator('summary')
                    summary.focus(); page.keyboard.press('Enter')
                    expect(q.locator('div')).to_be_visible()
                    report['keyboard_answers'] += 1
                    if q.get_attribute('id') == 'check-targets' and shots and width in [390, 1440]:
                        # Cancel smooth motion before recording a viewport.
                        # Center the actual answer, leaving the sticky header clear.
                        q.evaluate('''el=>{const r=el.getBoundingClientRect();
                            const header=document.querySelector('.site-header').getBoundingClientRect().height;
                            const top=Math.max(header+16,(innerHeight-r.height)/2);
                            window.scrollTo({top:scrollY+r.top-top,behavior:'instant'});}''')
                        expect(q.locator('summary')).to_be_in_viewport()
                        expect(q.locator('div')).to_be_in_viewport()
                        assert q.evaluate("el=>el.getBoundingClientRect().top >= document.querySelector('.site-header').getBoundingClientRect().bottom")
                        page.screenshot(path=str(shots / f'betting-answer-{width}.png'))
                expect(page.locator('#check-size')).to_contain_text('/ 4 = 25')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), ('open', width)
                page.add_style_tag(content=SPACING)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), ('spacing', width)
                report['viewport_checks'] += 3
                if os.environ.get('AXE_PATH') and width in [390, 1440]:
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    result = page.evaluate('''async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)}))}''')
                    assert not result, (width, result)
                    report['axe'].append({'width': width, 'violations': result})
            for source, selector in [('/poker/ranges-for-beginners/', 'main a'),
                                     ('/poker/topics/learn/', 'main a')]:
                page.goto(origin + source)
                if source == '/poker/topics/learn/':
                    group = page.locator('#learn .topic-guides')
                    expect(group).not_to_have_attribute('open', '')
                    group.locator('summary').focus(); page.keyboard.press('Enter')
                    expect(group.locator('ul')).to_be_visible()
                link = page.locator(selector + '[href="' + ROUTE + '"]:visible').first
                expect(link).to_be_visible()
                link.focus(); page.keyboard.press('Enter')
                expect(page).to_have_url(origin + ROUTE)
                expect(page.locator('h1')).to_be_visible()
                report['arrivals'] += 1
            for route, field, result in [('/poker/library/', '#library-search', '#library-grid'),
                                         ('/poker/find/', '#finder-search', 'main'),
                                         ('/find/', '#find-query', 'main')]:
                page.goto(origin + route)
                page.locator(field).fill('bet purpose'); page.locator(field).press('Enter')
                link = page.locator(result + ' a[href="' + ROUTE + '"]:visible').first
                expect(link).to_be_visible()
                link.focus(); page.keyboard.press('Enter')
                expect(page).to_have_url(origin + ROUTE)
                report['arrivals'] += 1
            assert context.cookies() == []
            assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')
            tie_response_practice(page, origin)
            offline = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 900})
            offline.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort())
            static = offline.new_page()
            static.goto(origin + '/poker/ranges-for-beginners/')
            static.locator('.reader-related a[href="' + ROUTE + '"]').focus(); static.keyboard.press('Enter')
            expect(static).to_have_url(origin + ROUTE)
            expect(static.locator('details.viewer-question')).to_have_count(7)
            static.locator('#check-targets summary').focus(); static.keyboard.press('Enter')
            expect(static.locator('#check-targets div')).to_contain_text('only two supply a worse call')
            assert static.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            tie_response_practice(static, origin)
            assert not errors, errors
            browser.close()
    finally:
        server.shutdown(); server.server_close()
    print('PASS: beginner betting-purpose practice works at four widths, with keyboard answers, five discovery routes and no JavaScript.')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
