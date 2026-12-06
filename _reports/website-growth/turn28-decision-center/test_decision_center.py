"""Offline, isolated Chromium regression for the staged Turn 28 hub.
Run: python test_decision_center.py (requires playwright and local Chromium).
Does not test the website, sibling calculators, actual printing or public HTTP.
"""
from pathlib import Path
import os
import shutil
from playwright.sync_api import sync_playwright

HTML = Path(__file__).with_name('index.html').read_text(encoding='utf-8')
CHROMIUM = os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('chromium-browser')


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    count = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM, headless=True)
        for js in (True, False):
            for width in (320, 390, 768, 1280):
                for scale in (100, 125):
                    print(f"Checking JS={js} width={width} scale={scale}", flush=True)
                    page = browser.new_page(java_script_enabled=js, viewport={'width': width, 'height': 800})
                    requests, errors = [], []
                    page.on('request', lambda r: requests.append(r.url))
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.set_default_timeout(3500)
                    page.set_content(HTML.replace("<style>", "<style>html{font-size:125%}") if scale == 125 else HTML, timeout=5000)
                    check(page.evaluate('document.documentElement.scrollWidth') <= width, 'horizontal overflow')
                    check(page.locator('meta[name=robots]').get_attribute('content') == 'noindex', 'noindex')
                    check(page.locator('#decision option').nth(4).is_disabled(), 'initial authorization hold')
                    check(page.locator('#gate').inner_text().startswith('QUALITY HOLD:'), 'visible default hold')
                    check(page.locator('#print-record').is_hidden(), 'print record visible on screen')
                    check(page.locator('#print').is_visible() == js, 'print button availability')
                    for link in page.locator('nav a,.action').all():
                        check(link.bounding_box()['height'] >= 44, 'target too short')
                    page.keyboard.press('Tab')
                    check(page.evaluate('document.activeElement.classList.contains("skip")'), 'skip focus')
                    page.keyboard.press('Enter')
                    check(page.evaluate('document.activeElement.id') == 'main', 'skip activation')
                    for fragment in ('measure', 'cost', 'compare', 'risk', 'decide'):
                        check(page.locator('#'+fragment).count() == 1, 'fragment missing')
                    if js:
                        quality, decision = page.locator('#quality'), page.locator('#decision')
                        for hold in (0, 2):
                            quality.select_option(index=1)
                            check(not decision.locator('option').nth(4).is_disabled(), 'reviewed quality did not unlock record')
                            decision.select_option(index=4)
                            check('No automatic approval' in page.locator('#gate').inner_text(), 'authority disclaimer')
                            quality.select_option(index=hold)
                            check(decision.input_value() == 'Not decided', 'stale authorization')
                            check(decision.locator('option').nth(4).is_disabled(), 'hold not restored')
                        notes = 'A long note <script>not executable</script>\n' * 30 + 'END OF NOTE ' + 'X'*120
                        for id_ in ('evidence','risk-notes','owner'):
                            page.locator('#'+id_).fill(notes)
                        page.evaluate('window.print=()=>{window.__printed=true}')
                        page.locator('#print').click()
                        check(page.evaluate('window.__printed === true'), 'print invocation')
                        page.emulate_media(media='print')
                        check(page.locator('#print-record').is_visible(), 'print record hidden')
                        check(page.locator('#worksheet-inputs').is_hidden(), 'clipping-prone input visible in print')
                        for id_ in ('evidence','risk-notes','owner'):
                            field = page.locator('#print-'+id_)
                            check(field.text_content() == notes, 'print text lost')
                            check(field.locator('script').count() == 0, 'unsafe text rendering')
                            check(field.evaluate('(e)=>e.scrollHeight<=e.clientHeight+1 && e.scrollWidth<=e.clientWidth+1'), 'print note clipped')
                        check(page.locator('#print-decision').text_content() == 'Not decided', 'print decision stale')
                        check(page.locator('#print-gate').text_content().startswith('QUALITY HOLD:'), 'print gate stale')
                    else:
                        page.locator('#quality').select_option(index=1)
                        check(page.locator('#decision option').nth(4).is_disabled(), 'no-JS authorization enabled')
                        check('manual record only' in page.locator('noscript').inner_text(), 'no-JS guidance missing')
                        page.emulate_media(media='print')
                        check(page.locator('#worksheet-inputs').is_visible(), 'manual worksheet hidden')
                    check(not requests and not errors, f'unexpected requests/errors: {requests}, {errors}')
                    count += 1
                    page.close()
        browser.close()
    print(f'PASS: {count} isolated Chromium configurations')


if __name__ == '__main__':
    main()
