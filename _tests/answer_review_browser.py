"""Native navigation, no-script examples, reflow, accessibility and downloads."""
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
ROUTE = '/technology/check-ai-answers/'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:' + str(server.server_port)
report = {'layouts': 0, 'text_spacing': 0, 'examples': 0, 'picker_journeys': 0, 'entry_journeys': 0, 'summary_journeys': 0, 'downloads': 0, 'axe': [],
          'print_layouts': 0, 'print_state_guards': 0, 'print_static_fallbacks': 0, 'print_pdf_captures': 0,
          'completed_record_layouts': 0, 'completed_record_spacing': 0,
          'completed_record_journeys': 0, 'completed_record_print_layouts': 0}
errors = []
writes = []


def completed_record(page):
    """Keep the evidence finding and human next step legible on every surface."""
    record = page.locator('#review-completed-record')
    expect(record).to_be_visible()
    expect(record.locator('#review-completed-title')).to_be_visible()
    expect(record).to_contain_text('Fictional completed example.')
    finding = record.locator('.review-completed-fields')
    expect(finding.locator('strong')).to_have_text('Unresolved.')
    expect(finding.locator('strong')).to_be_visible()
    expect(finding).to_contain_text('Its silence does not establish that the event is cancelled or unconfirmed.')
    decision = record.locator('.review-completed-decision')
    expect(decision).to_be_visible()
    expect(decision).to_contain_text('Leave the confirmation claim unused.')
    expect(decision).to_contain_text('Record its date and wording, check any conditions, and reassess the status.')
    assert record.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
    return record


try:
    with sync_playwright() as pw:
        opts = {'headless': True}
        if os.environ.get('CHROMIUM_PATH'):
            opts['executable_path'] = os.environ['CHROMIUM_PATH']
        browser = pw.chromium.launch(**opts)
        for scripts in [True, False]:
            ctx = browser.new_context(java_script_enabled=scripts, accept_downloads=True, reduced_motion='reduce')
            def route(r):
                if r.request.method not in {'GET', 'HEAD'}:
                    writes.append(r.request.url)
                r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort()
            ctx.route('**/*', route)
            page = ctx.new_page()
            page.set_default_timeout(15000)
            page.on('pageerror', lambda e: errors.append(str(e)))
            for width in [320, 390, 768, 1440]:
                page.set_viewport_size({'width': width, 'height': 950})
                page.goto(base + ROUTE)
                expect(page.locator('h1')).to_be_visible()
                expect(page.locator('.review-fast-list > li')).to_have_count(4)
                expect(page.locator('#review-fast-method')).to_be_visible()
                start = page.locator('section[aria-labelledby="review-start"]')
                expect(start.locator('#review-outcomes + dl > dt')).to_have_text(
                    ['Supported for a stated purpose', 'Contradicted', 'Unresolved'])
                expect(start.locator('#review-outcomes + dl + p')).to_contain_text(
                    'Send meetup questions to the organizer leaves confirmation unresolved.')
                expect(start.locator('#review-outcomes + dl + p + p')).to_contain_text(
                    'A current organizer update would still be needed to verify the event status.')
                assert page.evaluate('document.documentElement.scrollWidth') <= width
                record = completed_record(page)
                report['completed_record_layouts'] += 1
                record_link = page.locator('a[href="#review-completed-record"]')
                expect(record_link).to_have_count(1)
                record_link.focus(); expect(record_link).to_be_focused()
                page.keyboard.press('Enter')
                expect(page).to_have_url(base + ROUTE + '#review-completed-record')
                expect(record.locator('#review-completed-title')).to_be_in_viewport()
                report['completed_record_journeys'] += 1
                links = page.locator('.review-picker a')
                expect(links).to_have_count(6)
                assert all(a.bounding_box()['height'] >= 44 for a in links.all())
                for detail in page.locator('.review-example').all():
                    expect(detail).not_to_have_attribute('open', '')
                    detail.locator('summary').focus()
                    page.keyboard.press('Enter')
                    expect(detail).to_have_attribute('open', '')
                    report['examples'] += 1
                page.locator('.review-sheet summary').focus()
                page.keyboard.press('Enter')
                assert page.locator('.review-sheet pre').text_content() == (ROOT / 'downloads/ai-answer-review.txt').read_text()
                report['layouts'] += 1
                if scripts and width in [390, 1440] and os.environ.get('SCREENSHOT_DIR'):
                    out = Path(os.environ['SCREENSHOT_DIR']); out.mkdir(parents=True, exist_ok=True)
                    record.screenshot(path=str(out / f'answer-review-completed-{width}.png'))
                    page.evaluate('window.scrollTo(0,0)')
                    page.screenshot(path=str(out / f'answer-review-{width}.png'), full_page=True)
                page.evaluate('css=>{const s=document.createElement("style");s.textContent=css;document.head.appendChild(s)}', '*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}')
                assert page.evaluate('document.documentElement.scrollWidth') <= width
                completed_record(page)
                report['completed_record_spacing'] += 1
                report['text_spacing'] += 1
                if scripts and width == 390 and os.environ.get('AXE_PATH'):
                    page.add_script_tag(path=os.environ['AXE_PATH'])
                    audit = page.evaluate("async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}});return {violations:r.violations.map(v=>v.id),incomplete:r.incomplete.map(v=>v.id)}}")
                    assert not audit['violations'], audit
                    report['axe'].append(audit)
            page.goto(base + ROUTE)
            for a in page.locator('.review-picker a').all():
                target = a.get_attribute('href'); a.focus(); page.keyboard.press('Enter')
                expect(page).to_have_url(base + ROUTE + target)
                expect(page.locator(target)).to_be_visible()
                report['picker_journeys'] += 1
            for width in [390, 1440]:
                page.set_viewport_size({'width': width, 'height': 950})
                page.goto(base + '/technology/check-ai-summary/')
                destination = ROUTE + '#review-outcomes'
                evidence_link = page.locator(f'a[href="{destination}"]')
                evidence_link.focus()
                page.keyboard.press('Enter')
                expect(page).to_have_url(base + destination)
                expect(page.locator('#review-outcomes')).to_be_in_viewport()
                report['summary_journeys'] += 1
            for parent in ['/', '/technology/', '/resources/', '/notes/', '/find/']:
                page.goto(base + parent)
                a = page.locator('a[href="' + ROUTE + '"]').first
                # Open the native disclosure before activating its secondary link.
                if parent == '/':
                    details = page.locator('details.practical-home')
                    expect(details).not_to_have_attribute('open', '')
                    page.locator('#practical-home-title').focus()
                    page.keyboard.press('Enter')
                    expect(details).to_have_attribute('open', '')
                # The site finder intentionally keeps its native browse groups folded.
                if parent == '/find/':
                    if page.locator('#browse-technology').get_attribute('open') is None:
                        page.locator('#browse-technology summary').focus()
                        page.keyboard.press('Enter')
                expect(a).to_be_visible()
                a.focus(); expect(a).to_be_focused(); page.keyboard.press('Enter')
                expect(page).to_have_url(base + ROUTE)
                report['entry_journeys'] += 1
            for parent in [ROUTE, '/resources/']:
                page.goto(base + parent)
                # The redesigned Resources page intentionally offers a quick
                # download and a second link in the detailed guide entry.
                # Test each visible choice, rather than using an ambiguous
                # strict-mode selector that matches both.
                targets = page.locator('a[download][href="/downloads/ai-answer-review.txt"]')
                expect(targets).to_have_count(2 if parent == '/resources/' else 1)
                for target in targets.all():
                    expect(target).to_be_visible()
                    with page.expect_download() as info:
                        target.click()
                    download = info.value
                    assert download.suggested_filename == 'ai-answer-review.txt'
                    assert Path(download.path()).read_bytes() == (ROOT / 'downloads/ai-answer-review.txt').read_bytes()
                    report['downloads'] += 1
            ctx.close()

        # Browser Print now expands every authored example and the complete blank
        # record without changing the disclosure state seen on screen. Test the
        # same result with scripts enabled and disabled.
        for scripts in [True, False]:
            print_ctx = browser.new_context(java_script_enabled=scripts, accept_downloads=True,
                                            reduced_motion='reduce', viewport={'width': 1440, 'height': 950})
            def print_route(r):
                if r.request.method not in {'GET', 'HEAD'}:
                    writes.append(r.request.url)
                r.continue_() if urlsplit(r.request.url).hostname == '127.0.0.1' else r.abort()
            print_ctx.route('**/*', print_route)
            p = print_ctx.new_page(); p.set_default_timeout(15000)
            p.on('pageerror', lambda e: errors.append(str(e)))
            for width in [320, 390, 768, 1440]:
                p.set_viewport_size({'width': width, 'height': 950})
                p.goto(base + ROUTE)
                examples = p.locator('.review-example')
                expect(examples).to_have_count(6)
                sheet = p.locator('.review-sheet')
                details = examples.all() + [sheet]
                for detail in details:
                    assert detail.get_attribute('open') is None
                    for child in detail.locator(':scope > :not(summary)').all():
                        expect(child).to_be_hidden()
                p.emulate_media(media='print')
                expect(p.locator('html')).to_have_css('background-color', 'rgb(255, 255, 255)')
                expect(p.locator('.review-picker')).to_be_hidden()
                expect(p.locator('.review-download-action')).to_be_hidden()
                for hint in p.locator('.project-table-hint').all():
                    expect(hint).to_be_hidden()
                for panel in p.locator('.project-table-scroll').all():
                    expect(panel.locator('table')).to_be_visible()
                    assert panel.evaluate('el => el.scrollWidth <= el.clientWidth + 1'), (
                        scripts, width, panel.get_attribute('aria-label'))
                for detail in details:
                    assert detail.get_attribute('open') is None
                    expect(detail.locator('summary')).to_be_visible()
                    for child in detail.locator(':scope > :not(summary)').all():
                        expect(child).to_be_visible()
                expect(sheet.locator('pre')).to_be_visible()
                assert sheet.locator('pre').text_content() == (ROOT / 'downloads/ai-answer-review.txt').read_text()
                completed_record(p)
                report['completed_record_print_layouts'] += 1
                for selector in ['.site-bar', '.site-header', 'footer']:
                    for element in p.locator(selector).all():
                        expect(element).to_be_hidden()
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (scripts, width)
                assert p.locator('.review-sheet pre').evaluate('el=>el.scrollWidth<=el.clientWidth+1'), (scripts, width)
                report['print_layouts'] += 1
                if not scripts:
                    report['print_static_fallbacks'] += 1
                if scripts and width == 1440 and os.environ.get('SCREENSHOT_DIR'):
                    out = Path(os.environ['SCREENSHOT_DIR']); out.mkdir(parents=True, exist_ok=True)
                    pdf = p.pdf(path=str(out / 'answer-review-print-complete.pdf'), format='A4',
                                print_background=True,
                                margin={'top': '15mm', 'bottom': '15mm', 'left': '15mm', 'right': '15mm'})
                    assert pdf.startswith(b'%PDF-')
                    report['print_pdf_captures'] += 1
                p.emulate_media(media='screen')
                for detail in details:
                    assert detail.get_attribute('open') is None
                    for child in detail.locator(':scope > :not(summary)').all():
                        expect(child).to_be_hidden()
                report['print_state_guards'] += 1
            print_ctx.close()
        browser.close()
    assert not errors, errors
    assert not writes, writes
    report['status'] = 'pass'
    print(json.dumps(report, indent=2))
finally:
    server.shutdown()
    server.server_close()
