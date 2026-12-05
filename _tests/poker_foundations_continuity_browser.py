"""Real browser release check for the expanded lesson sequence and local progress.

Use a complete generated checkout. The cache-return event is dispatched
explicitly because headless browsers need not enable the real back/forward cache.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
HOME = '/poker/free-poker-learning-path/#pf-dashboard'
KEY = 'nolan-kido:poker-foundations:progress:v2'
OLD = 'nolan-kido:poker-foundations:progress:v1'
LEGACY_SENTINEL = 'fixture legacy record: must not be changed'
OTHER = 'pf-continuity-unrelated-fixture'


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def arrive(page, origin, href):
    expected = urlsplit(origin + href)
    expect(page).to_have_url(origin + href)
    target = page.locator('#' + expected.fragment)
    expect(target).to_be_visible()
    return target


def verify(browser, origin, lessons):
    hrefs = [l['canonicalPath'] + '#' + l['anchor'] for l in lessons]
    assert len(hrefs) == len(set(hrefs)) == 30
    errors = []
    def watch(page):
        page.on('pageerror', lambda exc: errors.append(str(exc)))
        return page
    def context(**options):
        ctx = browser.new_context(viewport={'width':390,'height':900}, **options)
        ctx.route('**/*', lambda r:r.continue_() if urlsplit(r.request.url).hostname=='127.0.0.1' else r.abort())
        return ctx
    ctx = context()
    try:
        page = watch(ctx.new_page())
        page.goto(origin + HOME)
        dashboard = arrive(page,origin,HOME)
        resume = dashboard.locator('[data-pf-resume]')
        expect(resume).to_have_attribute('href',hrefs[0])
        assert page.evaluate('(k)=>localStorage.getItem(k)',KEY) is None
        page.evaluate('([old,other,value])=>{localStorage.setItem(old,value);localStorage.setItem(other,"keep")}',[OLD,OTHER,LEGACY_SENTINEL])
        resume.click()
        first = arrive(page,origin,hrefs[0])
        first.locator('[data-pf-remember]').check()
        first.locator('[data-pf-action="complete"]').click()
        expect(first.locator('[data-pf-mark="L01"]')).to_have_text('Marked complete')
        # Another same-origin page advances the saved state. The first document
        # remains alive to exercise its pageshow listener, not browser cache policy.
        other = watch(ctx.new_page())
        other.goto(origin + hrefs[1])
        second = arrive(other,origin,hrefs[1])
        expect(second.locator('[data-pf-remember]')).to_be_checked()
        second.locator('[data-pf-action="complete"]').click()
        expect(first.locator('[data-pf-remember]')).to_be_disabled()
        raw = other.evaluate('(k)=>localStorage.getItem(k)',KEY)
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))")
        expect(first.locator('[data-pf-remember]')).to_be_enabled()
        expect(first.locator('[data-pf-remember]')).to_be_checked()
        expect(page.locator('#pf-l02 [data-pf-mark="L02"]')).to_have_text('Marked complete')
        assert page.evaluate('(k)=>localStorage.getItem(k)',KEY) == raw
        other.close()
        # Exercise every sequential lesson link, including cross-page fragments.
        for i, lesson in enumerate(lessons):
            current = arrive(page,origin,hrefs[i])
            ident = lesson['id']
            current.locator('[data-pf-action="complete"]').click()
            expect(current.locator(f'[data-pf-mark="{ident}"]')).to_have_text('Marked complete')
            next_href = hrefs[i+1] if i+1<len(hrefs) else HOME
            link = current.locator('.pf-lesson-next a.button')
            expect(link).to_have_attribute('href',next_href)
            link.click()
        dashboard = arrive(page,origin,HOME)
        expect(dashboard.locator('[data-pf-summary]')).to_contain_text('30 of 30')
        expect(dashboard.locator('[data-pf-resume]')).to_have_attribute('href',hrefs[0])
        state = json.loads(page.evaluate('(k)=>localStorage.getItem(k)',KEY))
        assert len(state['lessons'])==30 and all(v['state']=='complete' for v in state['lessons'].values())
        assert page.evaluate('(k)=>localStorage.getItem(k)',OLD)==LEGACY_SENTINEL
        assert page.evaluate('(k)=>localStorage.getItem(k)',OTHER)=='keep'
        dashboard.locator('[data-pf-action="ask-reset"]').click()
        dashboard.locator('[data-pf-action="reset"]').click()
        expect(dashboard.locator('[data-pf-summary]')).to_contain_text('0 of 30')
        assert page.evaluate('(k)=>localStorage.getItem(k)',KEY) is None
        assert page.evaluate('(k)=>localStorage.getItem(k)',OLD)==LEGACY_SENTINEL
        assert page.evaluate('(k)=>localStorage.getItem(k)',OTHER)=='keep'
    finally:
        ctx.close()
    ctx = context(java_script_enabled=False)
    try:
        page = watch(ctx.new_page())
        page.goto(origin + HOME)
        dashboard = arrive(page,origin,HOME)
        for href in hrefs:
            expect(dashboard.locator(f'a[href="{href}"]').first).to_be_visible()
        # Traverse every expanded previous link in reverse, without scripts.
        page.goto(origin + hrefs[-1])
        for i in reversed(range(len(lessons))):
            current = arrive(page, origin, hrefs[i])
            expect(current).to_have_attribute('data-lesson-id', lessons[i]['id'])
            prev_href = hrefs[i-1] if i else HOME
            prev_label = ('Previous: '+lessons[i-1]['id']+' '+lessons[i-1]['title']
                          if i else 'Return to expanded learning dashboard')
            controls = current.locator('.pf-lesson-next a')
            expect(controls).to_have_count(3)
            previous = controls.nth(1)
            expect(previous).to_have_attribute('href', prev_href)
            expect(previous).to_have_text(prev_label)
            expect(controls.nth(2)).to_have_text('Open original six-stage Study Desk')
            previous.press('Enter')
            arrive(page, origin, prev_href)
        assert page.evaluate('(k)=>localStorage.getItem(k)',KEY) is None
        # A question in optional practice must be reachable by its native
        # fragment, without opening the nested answer feedback disclosure.
        lesson = lessons[2]
        question = lesson['practiceIds'][-1]
        anchor = lesson['anchor']+'-'+question.replace('.','-')
        href = lesson['canonicalPath']+'#'+anchor
        page.goto(origin+href)
        target = arrive(page,origin,href)
        expect(target.locator('details')).to_have_count(1)
        assert target.locator('details').get_attribute('open') is None
        expect(page.locator('#'+lesson['anchor']+' [data-pf-action="complete"]')).to_be_hidden()
        assert page.evaluate('(k)=>localStorage.getItem(k)',KEY) is None
    finally:
        ctx.close()
    assert not errors,errors
    return {'sequential_lessons':30,'native_dashboard_links':30,'reverse_arrivals_without_js':30,'cached_event_cases':1,'optional_question_arrivals_without_js':1,'legacy_and_unrelated_storage_preserved':True}


def main():
    if not (ROOT/'_source/poker/foundations-curriculum.json').is_file():
        raise RuntimeError('Complete generated repository is required')
    catalog = json.loads((ROOT/'_source/poker/foundations-curriculum.json').read_text(encoding='utf-8'))
    lessons = catalog['lessons']
    assert len(lessons)==30 and all(l['status']=='pilot' for l in lessons)
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT)))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            options = {'headless':True}
            if os.environ.get('CHROMIUM_PATH'):
                options['executable_path']=os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**options)
            try:
                print(json.dumps(verify(browser,'http://127.0.0.1:'+str(server.server_port),lessons),sort_keys=True))
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__=='__main__':
    main()
