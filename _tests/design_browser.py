"""Exercise real local HTTP pages and downloads. All external traffic is blocked; reviewed fonts load locally."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / '_scripts'))
import build
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:' + str(server.server_port)
manifest = build.public_pages()
errors, missing = [], []
with_fonts = True
try:
    with sync_playwright() as p:
        opts = {'headless': True}
        if os.environ.get('CHROMIUM_PATH'):
            opts['executable_path'] = os.environ['CHROMIUM_PATH']
        browser = p.chromium.launch(**opts)
        context = browser.new_context(accept_downloads=True)
        allowed = {'127.0.0.1'}
        context.route('**/*', lambda r: r.continue_() if urlsplit(r.request.url).hostname in allowed else r.abort())
        for width in [320, 390, 768, 1024, 1440]:
            page = context.new_page()
            page.set_viewport_size({'width': width, 'height': 1000})
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('response', lambda r: missing.append(r.url) if r.status >= 400 and urlsplit(r.url).hostname == '127.0.0.1' else None)
            for entry in manifest:
                response = page.goto(base + entry['path'])
                assert response.status == 200, (entry['path'], response.status)
                expect(page.locator('h1')).to_be_visible()
                if with_fonts:
                    page.evaluate('document.fonts.ready')
                    for family in ['Schibsted Grotesk', 'Source Serif 4', 'IBM Plex Mono']:
                        assert page.evaluate("(name) => Array.from(document.fonts).some(f => f.family.includes(name) && f.status === 'loaded')", family), (entry['path'], family)
                assert page.evaluate('document.documentElement.scrollWidth') <= width, (entry['path'], width)
                if entry['id'] == 'resources':
                    for details in page.locator('details').all():
                        details.locator('summary').click()
                    assert page.evaluate('document.documentElement.scrollWidth') <= width
                    expect(page.locator('.worksheet pre').first).to_be_visible()
                if entry.get('poker_guide'):
                    details = page.locator('.viewer-question, .workshop-question')
                    if details.count():
                        summary = details.first.locator('summary')
                        summary.focus()
                        page.keyboard.press('Enter')
                        expect(details.first).to_have_attribute('open', '')
                        details.evaluate_all('(nodes) => nodes.forEach(n => n.open = true)')
                    assert page.evaluate('document.documentElement.scrollWidth') <= width, ('expanded-guide', entry['path'], width)
                    spacing = page.add_style_tag(content='* { line-height:1.5!important; letter-spacing:.12em!important; word-spacing:.16em!important; } p { margin-bottom:2em!important; }')
                    assert page.evaluate('document.documentElement.scrollWidth') <= width, ('expanded-spacing', entry['path'], width)
                    spacing.evaluate('(node) => node.remove()')
                    details.evaluate_all('(nodes) => nodes.forEach(n => n.open = false)')
                if entry['id'] == 'contact':
                    expect(page.locator('#verification-retry')).to_be_visible()
                    expect(page.locator('#contact-submit')).to_be_enabled()
                    expect(page.locator('#form-success')).to_be_hidden()
                if os.environ.get('SCREENSHOT_DIR') and width in [390, 1440] and (entry.get('poker_guide') or entry['id'] in ['home', 'start-here', 'notes', 'about', 'resources', 'contact', 'trustworthy-tools', 'keep-the-judgment', 'poker', 'poker-hand-review', 'technology', 'creative', 'poker-start-here', 'poker-study', 'poker-resources']):
                    out = Path(os.environ['SCREENSHOT_DIR']); out.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(out / f'{entry["id"]}-{width}.png'), full_page=True)
            page.close()
        page = context.new_page()
        page.goto(base + '/resources/')
        for slug in ['decision-record', 'tool-trust-check', 'learning-loop']:
            with page.expect_download() as info:
                page.locator(f'a[href="/downloads/{slug}.md"]').click()
            download = info.value
            assert download.suggested_filename == slug + '.md'
            assert Path(download.path()).read_bytes() == (ROOT / 'downloads' / (slug + '.md')).read_bytes()
        for width in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({'width': width, 'height': 1000})
            page.goto(base)
            page.locator('.destination-section .home-more > summary').press('Enter')
            tech = page.locator('.destination-technology').bounding_box()
            poker = page.locator('.destination-poker').bounding_box()
            creative = page.locator('.destination-creative').bounding_box()
            assert tech['y'] + tech['height'] <= poker['y'], ('technology-first', width)
            if width > 760:
                assert tech['width'] > poker['width'] > creative['width'], ('ranked-widths', width)
                assert poker['x'] < creative['x'], ('secondary-order', width)
            else:
                assert poker['y'] + poker['height'] <= creative['y'], ('mobile-order', width)
            page.locator('.destination-technology .destination-action').click()
            assert page.url.endswith('/technology/')
            page.locator('section[aria-labelledby="working-examples"] a[href="/notes/trustworthy-tools/"]').click()
            assert page.url.endswith('/notes/trustworthy-tools/')
            page.goto(base)
            page.locator('.destination-section .home-more > summary').press('Enter')
            page.locator('.destination-creative .destination-action').click()
            assert page.url.endswith('/creative/')
            page.locator('a[href="/notes/generous-explanations/"]').click()
            assert page.url.endswith('/notes/generous-explanations/')
        page.goto(base)
        page.locator('.destination-section .home-more > summary').press('Enter')
        page.locator('.destination-poker .destination-action').click()
        assert page.url.endswith('/poker/')
        # Hand review now belongs to the homepage's Study task, not the
        # subject navigation. Keep testing the real one-click reader route.
        review_route = page.locator('.poker-goal a[href="/poker/reviewing-a-hand/"]')
        expect(review_route).to_have_count(1)
        expect(review_route).to_contain_text('Work through a hand review')
        review_route.focus()
        page.keyboard.press('Enter')
        expect(page).to_have_url(base + '/poker/reviewing-a-hand/')
        with page.expect_download() as info:
            page.get_by_role('link', name='Download the review sheet').click()
        assert Path(info.value.path()).read_bytes() == (ROOT / 'downloads/poker-hand-review.md').read_bytes()
        page.get_by_role('link', name='Back to poker', exact=True).click()
        assert page.url.endswith('/poker/')
        page.get_by_role('link', name='Nolan Kido home', exact=True).click()
        assert page.url == base + '/'

        # The canonical library owns the complete guide inventory. Start Here
        # and the Study Desk provide task routes rather than duplicate catalogs.
        guide_routes = {entry['route'] for entry in build.poker_library.load(ROOT, manifest)}
        page.goto(base + '/poker/library/')
        cards = page.locator('[data-library-card]')
        routes = cards.evaluate_all('(nodes) => nodes.map(n => n.querySelector("a")?.getAttribute("href"))')
        assert routes and None not in routes, 'empty-or-unlinked-library'
        assert len(routes) == len(set(routes)), 'duplicate-guide'
        assert set(routes) == guide_routes, ('missing-guide', guide_routes - set(routes))
        page.goto(base + '/poker/study/')
        expect(page.locator('#study-routes .viewer-learning-paths article')).to_have_count(3)
        for slug in ['poker-study-cycle', 'poker-short-stack-record', 'poker-results-review', 'poker-episode-plan']:
            with page.expect_download() as info:
                page.locator(f'#creator-workbench a[href="/downloads/{slug}.md"]').click()
            download = info.value
            assert download.suggested_filename == slug + '.md'
            assert Path(download.path()).read_bytes() == (ROOT / 'downloads' / (slug + '.md')).read_bytes()

        page.goto(base + '/poker/start-here/')
        page.locator('.viewer-library a[href="/poker/hand-rankings/"]').click()
        assert page.url.endswith('/poker/hand-rankings/')
        with page.expect_download() as reference:
            page.get_by_role('link', name='Download the viewer reference', exact=True).click()
        assert Path(reference.value.path()).read_bytes() == (ROOT / 'downloads/poker-viewer-reference.md').read_bytes()
        page.get_by_role('link', name='Next: bets, calls, and side pots', exact=True).click()
        assert page.url.endswith('/poker/betting-and-pots/')
        page.goto(base + '/poker/start-here/')
        expect(page.locator('.viewer-learning-paths article')).to_have_count(3)
        page.locator('.viewer-learning-paths a[href="/poker/follow-along/"]').click()
        assert page.url.endswith('/poker/follow-along/')
        scene_answer = page.locator('#scene-2 details').last
        scene_answer.locator('summary').focus()
        page.keyboard.press('Enter')
        expect(scene_answer).to_have_attribute('open', '')
        expect(scene_answer.get_by_text('A wins with', exact=False)).to_be_visible()
        with page.expect_download() as watching:
            page.get_by_role('link', name='Save the watching checklist', exact=True).click()
        assert Path(watching.value.path()).read_bytes() == (ROOT / 'downloads/poker-watch-along.md').read_bytes()
        page.goto(base + '/poker/start-here/')
        for shortcut in page.locator('.viewer-phrase-links a').evaluate_all('(nodes) => nodes.map(n => n.getAttribute("href"))'):
            page.goto(base + shortcut)
            expect(page.locator('#' + shortcut.split('#')[1])).to_be_visible()
        # The actual editorial case is an existing-guide enhancement, not an
        # invented episode. Follow its complete reader path at each breakpoint.
        for width in [320, 390, 768, 1024, 1440]:
            page.set_viewport_size({'width': width, 'height': 1000})
            page.goto(base + '/poker/')
            case_link = page.locator('a[href="/poker/hand-to-vlog/#behind-the-edit"]')
            case_link.focus(); page.keyboard.press('Enter')
            expect(page).to_have_url(base + '/poker/hand-to-vlog/#behind-the-edit')
            expect(page.locator('#behind-the-edit')).to_be_visible()
            expect(page.locator('#behind-the-edit')).to_contain_text('The page edit is real; the hand is fictional.')
            expect(page.locator('#behind-the-edit .reader-verdicts > div')).to_have_count(2)
            inspect = page.locator('#behind-the-edit a[href="/poker/reviewing-a-hand/#decision-summary"]').last
            inspect.focus(); page.keyboard.press('Enter')
            expect(page).to_have_url(base + '/poker/reviewing-a-hand/#decision-summary')
            snapshot = page.locator('#decision-summary')
            expect(snapshot).to_be_visible()
            expect(snapshot.locator('dd')).to_have_text(['Button', '14.5 BB', '5 BB'])
            assert snapshot.bounding_box()['y'] < page.locator('#pot-ledger').bounding_box()['y']
            page.add_style_tag(content='*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), ('decision-snapshot-spacing', width)
            page.emulate_media(media='print')
            expect(snapshot.locator('dd').nth(1)).to_be_visible()
            expect(page.locator('#pot-ledger')).to_be_visible()
            page.emulate_media(media='screen')

        page.goto(base)
        expect(page.locator('.identity-actions a.button')).to_have_attribute('href', '/poker/')
        approach = page.locator('.story-sources a[href*="ai-works-human-decides"]')
        expect(approach).to_have_attribute('href', '/technology/#ai-works-human-decides')
        approach.click()
        expect(page).to_have_url(base + '/technology/#ai-works-human-decides')
        expect(page.locator('#ai-works-human-decides-title')).to_be_visible()
        page.locator('section[aria-labelledby="working-examples"] a[href="/living-well/did-the-tool-actually-help/"]').click()
        page.locator('.utility-start').focus()
        page.keyboard.press('Enter')
        expect(page).to_have_url(base + '/start-here/')
        expect(page.locator('.identity-reading')).to_have_count(3)
        page.get_by_role('link', name='About Nolan', exact=True).click()
        expect(page).to_have_url(base + '/about/')
        plain = browser.new_context(java_script_enabled=False, reduced_motion='reduce')
        plain.route('**/*', lambda route: route.continue_() if urlsplit(route.request.url).hostname == '127.0.0.1' else route.abort())
        plain_page = plain.new_page()
        plain_page.goto(base + '/start-here/')
        plain_page.locator('.identity-reading a').first.click()
        expect(plain_page).to_have_url(base + '/notes/keep-the-judgment/')
        plain_page.get_by_role('link', name='AI-assisted essay', exact=True).click()
        expect(plain_page.locator('#about-this-essay')).to_be_visible()
        plain_page.locator('.utility-writing').focus()
        plain_page.keyboard.press('Enter')
        expect(plain_page).to_have_url(base + '/notes/')
        plain_page.goto(base + '/notes/')
        expect(plain_page.locator('.writing-route')).to_have_count(4)
        plain_page.get_by_role('navigation', name='Writing topics').get_by_role('link', name='Creative Work', exact=True).focus()
        plain_page.keyboard.press('Enter')
        expect(plain_page).to_have_url(base + '/notes/#creative')
        plain_page.locator('#creative a[href="/living-well/rough-idea-to-small-creation/"]').click()
        expect(plain_page).to_have_url(base + '/living-well/rough-idea-to-small-creation/')
        plain.close()

        page.goto(base + '/poker/glossary/#effective-stack')
        expect(page.locator('#effective-stack')).to_be_visible()
        page.goto(base)
        page.keyboard.press('Tab'); page.keyboard.press('Enter')
        assert page.evaluate('document.activeElement.id') == 'main'
        assert not errors, errors
        assert not missing, missing
        print(f'PASS: {len(manifest) * 5} real HTTP page/viewport checks, expanded resource previews, 10 byte-matched downloads, complete guide discovery through the library, expanded viewer/workshop answers and spacing, navigation, keyboard access, blocked-service recovery. Web fonts enabled: {with_fonts}. No real submissions.')
        browser.close()
finally:
    server.shutdown()
