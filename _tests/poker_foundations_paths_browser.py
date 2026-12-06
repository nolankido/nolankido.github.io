"""Generated-site native navigation and accessibility check for the two course paths.

Run only on a complete generated repository. Local HTTP, no remote requests.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
from poker_foundations_legacy_nav import ROUTES, FIRST, HOME, MAP, CHECKPOINT

DASH = HOME + '#pf-dashboard'
WIDTHS = (320, 768)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def links(locator):
    return [locator.nth(i).get_attribute('href') for i in range(locator.count())]


def target_arrival(page, url, target_id):
    expect(page).to_have_url(url)
    target = page.locator('[id="' + target_id + '"]')
    expect(target).to_have_count(1)
    expect(target).to_be_visible()
    # A visible element may still be far below the actual viewport.
    expect(target).to_be_in_viewport()
    return target


def follow(page, link, href, url, target_id):
    expect(link).to_have_count(1)
    expect(link).to_have_attribute('href', href)
    expect(link).to_be_visible()
    link.press('Enter')
    return target_arrival(page, url, target_id)


def verify_local_chooser(page, selected):
    """Check every local fragment on an already loaded shared page."""
    chooser = page.locator('#pf-page-paths')
    expect(chooser).to_have_count(1)
    expect(chooser).to_be_visible()
    expect(chooser).to_have_attribute('aria-labelledby', 'pf-page-paths-title')
    expect(chooser.locator('#pf-page-paths-title')).to_be_visible()
    require(chooser.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1'),
            'Course chooser has horizontal overflow')
    expected = [FIRST, DASH] + ['#' + l['anchor'] for l in selected]
    anchors = chooser.locator('a')
    require(links(anchors) == expected, 'Wrong or missing page chooser link')
    for i, href in enumerate(expected):
        box = anchors.nth(i).bounding_box()
        require(box is not None and box['height'] >= 43.9,
                'Course chooser link is too small: ' + href)
    base_url = page.url.split('#', 1)[0]
    follow(page, anchors.nth(0), FIRST, base_url + FIRST, FIRST[1:])
    for i, lesson in enumerate(selected, 2):
        anchor = lesson['anchor']
        section = follow(page, anchors.nth(i), '#' + anchor, base_url + '#' + anchor, anchor)
        expect(section).to_have_attribute('data-lesson-id', lesson['id'])
        expect(section.locator('[id="' + anchor + '-title"]')).to_be_in_viewport()
    return {'local_arrivals':len(selected)+1, 'chooser_links':len(expected)}


def verify_original_controls(page, route):
    i = ROUTES.index(route)
    nxt = ROUTES[i+1]+FIRST if i+1 < len(ROUTES) else CHECKPOINT
    prev = ROUTES[i-1]+FIRST if i else MAP
    require(links(page.locator('.course-lesson-next a')) == [nxt, '#lesson-reference'],
            'Wrong original short-lesson continuation: '+route)
    require(links(page.locator('nav[aria-label="Continue the six-stage course"] a')) == [nxt, prev, MAP],
            'Wrong original stage continuation: '+route)
    menu = page.locator('#beginner-path-navigation')
    expect(menu).to_have_count(1)
    expected = [r+FIRST for r in ROUTES if r != route]+[MAP,
        '/downloads/poker-beginner-study-card.txt','/poker/study/#course-progress']
    require(links(menu.locator('nav a')) == expected, 'Wrong original course menu: '+route)
    return 2+3+len(expected)


def verify_home_entry(page, origin):
    """The two paths have distinct, accessible start and resume controls."""
    expected = [
        ('Start expanded draft course', ROUTES[0]+'#pf-l01', ROUTES[0]+'#pf-l01'),
        ('Start original six-stage course', ROUTES[0]+FIRST, ROUTES[0]+FIRST),
        ('Resume expanded lessons', '#pf-dashboard', DASH),
        ('Original Study Desk', '/poker/study/#course-progress', '/poker/study/#course-progress'),
        ('New to cards?', '#card-basics', HOME+'#card-basics'),
    ]
    for i, (label, href, destination) in enumerate(expected):
        page.goto(origin+HOME)
        entry = page.locator('.course-entry-actions')
        expect(entry).to_have_count(1)
        expect(entry).to_be_visible()
        require(links(entry.locator('a')) == [x[1] for x in expected], 'Wrong course entry paths')
        require(entry.evaluate('(el) => el.scrollWidth <= el.clientWidth + 1'), 'Course entry overflow')
        link = entry.get_by_role('link', name=label, exact=True)
        expect(link).to_have_count(1)
        box = link.bounding_box()
        require(box is not None and box['height'] >= 43.9, 'Course entry link too small: '+label)
        target = follow(page, link, href, origin+destination, destination.split('#')[1])
        if i == 0:
            expect(target).to_have_attribute('data-lesson-id', 'L01')
            expect(target.locator('#pf-l01-title')).to_be_in_viewport()
    return len(expected)


def verify_original_journey(page, origin):
    page.goto(origin+HOME)
    entry = page.locator('.course-entry-actions').get_by_role('link', name='Start original six-stage course', exact=True)
    expect(entry).to_have_attribute('href', ROUTES[0]+FIRST)
    start = page.locator('#beginner-practice .course-start a')
    expect(start).to_have_attribute('href', ROUTES[0]+FIRST)
    require(links(page.locator('#beginner-practice .beginner-practice-lessons h3 a')) ==
            [r+FIRST for r in ROUTES], 'Wrong original course map')
    follow(page, entry, ROUTES[0]+FIRST, origin+ROUTES[0]+FIRST, FIRST[1:])
    for i, route in enumerate(ROUTES):
        expect(page).to_have_url(origin+route+FIRST)
        verify_original_controls(page, route)
        nxt = ROUTES[i+1]+FIRST if i+1<len(ROUTES) else CHECKPOINT
        link = page.locator('.course-lesson-next a.button')
        if nxt == CHECKPOINT:
            expect(link).to_have_attribute('href', nxt)
            link.press('Enter')
            expect(page).to_have_url(origin+nxt)
            expect(page.locator('#course-hand')).to_have_count(1)
        else:
            follow(page, link, nxt, origin+nxt, FIRST[1:])
    page.goto(origin+ROUTES[-1]+FIRST)
    for i in reversed(range(len(ROUTES))):
        prev = ROUTES[i-1]+FIRST if i else MAP
        link = page.locator('nav[aria-label="Continue the six-stage course"] a').nth(1)
        follow(page, link, prev, origin+prev, prev.split('#')[1])
    # The course map's start and the header's start must be independently usable.
    follow(page, page.locator('#beginner-practice .course-start a'), ROUTES[0]+FIRST,
           origin+ROUTES[0]+FIRST, FIRST[1:])
    menu = page.locator('#beginner-path-navigation')
    menu.locator('summary').press('Enter')
    follow(page, menu.locator('nav a').first, ROUTES[1]+FIRST,
           origin+ROUTES[1]+FIRST, FIRST[1:])
    # Preserve the original checkpoint and later-review native handoffs.
    page.goto(origin+HOME+'#beginner-practice')
    follow(page, page.locator('#beginner-practice a[href="#beginner-next-step"]'),
           '#beginner-next-step', origin+HOME+'#beginner-next-step', 'beginner-next-step')
    expect(page.locator('#beginner-next-step-heading')).to_be_in_viewport()
    follow(page, page.locator('#beginner-next-step a[href="#return-practice"]'),
           '#return-practice', origin+HOME+'#return-practice', 'return-practice')
    expect(page.locator('#return-practice-title')).to_be_in_viewport()
    follow(page, page.locator('#return-practice a[href="/poker/beginner-checkpoint/#course-hand"]'),
           CHECKPOINT+'#course-hand', origin+CHECKPOINT+'#course-hand', 'course-hand')
    return 18  # prior fifteen arrivals plus three review handoffs



def verify_reference_handoffs(page, origin):
    """Native same-page and cross-page feedback links plus one optional reference."""
    reference = '#lesson-reference'
    for source, question_id, target in (
            (ROUTES[0]+'#pf-l01', 'pf-l01-q-l01-002', ROUTES[0]),
            (ROUTES[4]+'#pf-l13', 'pf-l13-q-l13-001', ROUTES[1])):
        page.goto(origin+source)
        question = page.locator('[id="'+question_id+'"]')
        feedback = question.locator('details')
        expect(feedback).to_have_count(1)
        feedback.locator('summary').press('Enter')
        link = feedback.get_by_role('link',name='Review the reference',exact=True)
        follow(page, link, target+reference, origin+target+reference, reference[1:])
    page.goto(origin+ROUTES[2]+'#pf-l04')
    optional = page.locator('#pf-l04 > details').filter(
        has=page.get_by_text('Optional references',exact=True))
    expect(optional).to_have_count(1)
    optional.locator('summary').press('Enter')
    link = optional.locator('a[href="'+ROUTES[0]+reference+'"]')
    follow(page, link, ROUTES[0]+reference, origin+ROUTES[0]+reference, reference[1:])
    return 3


def verify(browser, origin, catalog):
    lessons = catalog['lessons']
    require(len(lessons)==30 and all(l['status']=='pilot' for l in lessons),
            'Expected all 30 authored draft lessons')
    require(set(l['canonicalPath'] for l in lessons)==set(ROUTES), 'Unexpected shared route inventory')
    result = {'shared_page_cases':0, 'local_arrivals':0, 'chooser_links':0,
              'original_control_links':0, 'dashboard_arrivals':0, 'original_journey_arrivals':0, 'header_arrivals':0, 'reference_arrivals':0}
    errors = []
    for javascript in (True, False):
        for width in WIDTHS:
            ctx = browser.new_context(viewport={'width':width,'height':900}, java_script_enabled=javascript)
            ctx.route('**/*', lambda r:r.continue_() if urlsplit(r.request.url).netloc==urlsplit(origin).netloc else r.abort())
            try:
                page = ctx.new_page()
                page.on('pageerror', lambda exc: errors.append(str(exc)))
                result['header_arrivals'] += verify_home_entry(page, origin)
                result['reference_arrivals'] += verify_reference_handoffs(page, origin)
                for route in ROUTES:
                    selected = [l for l in lessons if l['canonicalPath']==route]
                    page.goto(origin+route)
                    expect(page).to_have_url(origin+route)
                    counts = verify_local_chooser(page, selected)
                    result['shared_page_cases'] += 1
                    for name, value in counts.items():
                        result[name] += value
                    result['original_control_links'] += verify_original_controls(page, route)
                    follow(page, page.locator('#pf-page-paths a').nth(1), DASH,
                           origin+DASH, 'pf-dashboard')
                    result['dashboard_arrivals'] += 1
                if width == WIDTHS[0]:
                    result['original_journey_arrivals'] += verify_original_journey(page, origin)
            finally:
                ctx.close()
    require(not errors, 'Course page errors: '+repr(errors))
    return result


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    path = ROOT/'_source/poker/foundations-curriculum.json'
    if not path.is_file() or any(not (ROOT/r.strip('/')/'index.html').is_file() for r in (*ROUTES, HOME, CHECKPOINT)):
        raise RuntimeError('Complete generated repository required; fixture mode is not supported')
    catalog = json.loads(path.read_text(encoding='utf-8'))
    server = ThreadingHTTPServer(('127.0.0.1',0), partial(QuietHandler,directory=str(ROOT)))
    thread = Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            options = {'headless':True}
            if os.environ.get('CHROMIUM_PATH'):
                options['executable_path'] = os.environ['CHROMIUM_PATH']
            browser = pw.chromium.launch(**options)
            try:
                print(json.dumps(verify(browser,'http://127.0.0.1:'+str(server.server_port),catalog),sort_keys=True))
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


if __name__ == '__main__':
    main()
