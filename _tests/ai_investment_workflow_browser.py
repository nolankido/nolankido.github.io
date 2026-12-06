"""Offline set_content browser regression; no live site or native file navigation."""
import os
import shutil
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PATHS = ['downloads/ai-investment-decision-center/' + name for name in ('economics.html', 'scenarios.html', 'risk.html', 'decision-worksheet.html')]
HTML = [(ROOT / p).read_text(encoding='utf-8') for p in PATHS]


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


class Inventory(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.labels = [], [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
        if tag == 'label' and 'for' in a:
            self.labels.append(a['for'])


def links():
    docs = dict(zip(PATHS, map(Inventory, HTML)))
    n = 0
    for path, doc in docs.items():
        check(len(doc.ids) == len(set(doc.ids)), 'duplicate ID')
        check(all(x in doc.ids for x in doc.labels), 'orphan label')
        for link in doc.links:
            u = urlsplit(link)
            if u.scheme:
                check(u.scheme == 'https' and u.netloc == 'nolankido.com', 'unexpected external link')
                continue
            target = ((ROOT / path).parent / u.path).resolve() if u.path else ROOT / path
            rel = target.relative_to(ROOT).as_posix()
            check(rel in docs and (not u.fragment or u.fragment in docs[rel].ids), 'broken link: ' + link)
            n += 1
    print(f'PASS {n} internal link occurrences, IDs and labels', flush=True)


def run(page, i, js):
    if i == 3:
        q, d = page.locator('#quality'), page.locator('#decision')
        a = d.locator('option').nth(4)
        check(a.is_disabled(), 'initial authorization')
        q.select_option(index=1)
        check(a.is_enabled() == js, 'quality gate')
        if js:
            d.select_option(index=4)
            q.select_option(index=2)
            check(a.is_disabled() and d.input_value() == 'Not decided', 'reverted authorization')
            note = 'Synthetic <script>text</script>\n' * 30 + 'END ' + 'X' * 120
            page.locator('#evidence').fill(note)
            page.emulate_media(media='print')
            check(page.locator('#print-record').is_visible() and page.locator('#worksheet-inputs').is_hidden(), 'print visibility')
            check(page.locator('#print-evidence').text_content() == note, 'print note lost')
            check(page.locator('#print-evidence script').count() == 0, 'markup interpretation')
        return
    r, s = page.locator('#results'), page.locator('#workflow-status')
    submit, reset = page.locator('button[type=submit]'), page.locator('button[type=reset]')
    check(submit.is_enabled() == js and reset.is_enabled() == js, 'activation')
    if not js:
        check(r.is_hidden() and page.locator('form input').first.is_disabled(), 'no-JS state')
        return
    q = page.locator('#s1-quality' if i == 1 else '#quality')
    check(r.is_visible() and 'HOLD' in r.inner_text() and q.input_value() == 'unknown', 'default hold')
    initial = r.inner_text()
    f = page.locator(['#manual', '#s1-volume', '#trials'][i])
    original = f.input_value()
    f.fill('1.234')
    check(r.is_hidden() and 'Inputs changed' in s.inner_text(), 'stale result')
    submit.click()
    check(r.is_hidden() and page.locator('#error').is_visible(), 'invalid input')
    check(page.evaluate('document.activeElement.id') == 'error', 'error focus')
    f.fill(original)
    q.select_option('equal')
    submit.click()
    check(r.is_visible() and page.locator('#error').is_hidden(), 'valid input')
    check(page.evaluate('document.activeElement.id') == r.locator('h2').first.get_attribute('id'), 'result focus')
    q.select_option('failed')
    check(r.is_hidden(), 'stale quality')
    submit.click()
    check('HOLD' in r.inner_text(), 'failed quality')
    reset.click()
    r.wait_for(state='visible')
    check(f.input_value() == original and q.input_value() == 'unknown' and r.inner_text() == initial, 'reset parity')


def privacy_probe(browser, html):
    """Use only synthetic URLs; abort every request before network transmission."""
    page = browser.new_page()
    try:
        requests = []
        page.route('**/*', lambda route: (requests.append(route.request.url), route.abort()))
        page.set_content(html, wait_until='domcontentloaded', timeout=5000)
        page.evaluate("""() => {
            window.privacyViolations = [];
            document.addEventListener('securitypolicyviolation', e => {
                window.privacyViolations.push(e.effectiveDirective);
            });
            fetch('https://example.invalid/probe-fetch').catch(() => {});
            const img = document.createElement('img');
            img.src = 'https://example.invalid/probe-image'; document.body.append(img);
            const script = document.createElement('script');
            script.src = 'https://example.invalid/probe-script'; document.head.append(script);
            const form = document.createElement('form');
            form.action = 'https://example.invalid/probe-form'; document.body.append(form); form.submit();
        }""")
        deadline = time.monotonic() + 5
        required = {'connect-src', 'img-src', 'script-src-elem', 'form-action'}
        directives = set(page.evaluate('window.privacyViolations'))
        while not required <= directives and time.monotonic() < deadline:
            page.wait_for_timeout(50)
            directives = set(page.evaluate('window.privacyViolations'))
        check({'connect-src', 'img-src', 'script-src-elem', 'form-action'} <= directives,
              f'missing CSP blocks: {directives}')
        check(not requests, f'CSP allowed request: {requests}')
    finally:
        page.close()


def main():
    links()
    n = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'), headless=True)
        for width in (320, 1280):
            for js in (True, False):
                for i, html in enumerate(HTML):
                    page = b.new_page(java_script_enabled=js, viewport={'width': width, 'height': 800})
                    page.set_default_timeout(3000)
                    errors, requests = [], []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.on('request', lambda r: requests.append(r.url))
                    page.set_content(html, wait_until='domcontentloaded', timeout=5000)
                    check(page.evaluate('document.documentElement.scrollWidth') <= width, 'overflow')
                    check(page.locator('meta[name=robots]').get_attribute('content') == 'noindex', 'noindex')
                    page.keyboard.press('Tab')
                    check(page.evaluate('document.activeElement.classList.contains("skip")'), 'skip focus')
                    page.keyboard.press('Enter')
                    check(page.evaluate('document.activeElement.id') == 'main', 'skip activation')
                    run(page, i, js)
                    check(not errors and not requests, f'errors or requests: {errors}, {requests}')
                    page.close()
                    n += 1
                    print(f'PASS {PATHS[i]} {width}px JS={js}', flush=True)
        for html in HTML:
            privacy_probe(b, html)
        print("PASS four CSP probes (fetch, image, script and form)", flush=True)
        b.close()
    print(f'PASS {n} isolated browser configurations', flush=True)


if __name__ == '__main__':
    main()
