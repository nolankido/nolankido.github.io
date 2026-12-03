"""Optional isolated browser fixture; not the complete-site browser/release gate.

Run with PF_CHROMIUM pointing at a system Chromium if necessary. No network.
The mock storage persists between set_content calls, not real HTTP navigation.
"""
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_progress as progress
import poker_foundations_v2 as pf
legacy=json.loads((ROOT/'_tests/fixtures/pf-progress-v1-config.json').read_text(encoding='utf-8'))
with patch.dict(sys.modules,{'poker_progress':SimpleNamespace(config=lambda root:legacy)}):
    config=progress.configuration(ROOT)
    catalog,bank=pf.load(ROOT)
    panel=progress.panel(config,catalog['lessons'][0])
    dashboard=progress.dashboard(config)
css=(ROOT/progress.CSS).read_text(encoding='utf-8')
js=(ROOT/progress.SCRIPT).read_text(encoding='utf-8')
key='nolan-kido:poker-foundations:progress:v2'
old='nolan-kido:poker-foundations:progress:v1'
old_record={'format':'nolan-kido-poker-progress','version':1,'course':'poker-foundations','revision':legacy['revision'],'next':'read:first-decisions','lessons':{x['id']:'practiced' for x in legacy['lessons']}}
mock=r'''window.pfFixture = window.pfFixture || new Map();
Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.pfFixture.get(k)??null,setItem:(k,v)=>window.pfFixture.set(k,v),removeItem:k=>window.pfFixture.delete(k)}});'''

def document(body, fake=True):
    # Illustrative shell/theme, not the real site CSS or header.
    return '<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>:root{--paper-light:#faf9f6;--basalt:#17211d;--line-dark:#9b9b9b;--red:#a82830;--sans:Arial,sans-serif;}*{box-sizing:border-box}body{font:16px/1.5 Arial,sans-serif;margin:12px;}a.button{display:inline-flex;align-items:center;padding:10px;min-height:44px;color:white;background:#26382e;}a:focus-visible{outline:3px solid #a82830;}'+css+'</style></head><body>'+body+('<script>'+mock+'</script>' if fake else '')+'<script>'+js+'</script></body></html>'

with sync_playwright() as p:
    args={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('PF_CHROMIUM'): args['executable_path']=os.environ['PF_CHROMIUM']
    b=p.chromium.launch(**args)
    cases=0
    for width in (320,390,768,1440):
        for enabled in (True,False):
            context=b.new_context(viewport={'width':width,'height':900},java_script_enabled=enabled)
            page=context.new_page(); errors=[]; page.on('pageerror',lambda exc:errors.append(str(exc)))
            page.set_content(document(dashboard+panel))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            expect(page.locator('[data-pf-resume]')).to_be_visible()
            expect(page.locator('[data-pf-resume]')).to_have_attribute('href','/poker/first-decisions/#pf-l01')
            if enabled:
                complete=page.locator('[data-pf-action="complete"]');expect(complete).to_be_visible();assert complete.bounding_box()['height']>=44
                complete.focus();page.keyboard.press('Enter');expect(page.locator('[data-pf-summary]')).to_contain_text('1 of 30')
                expect(page.locator('[data-pf-resume]')).to_contain_text('Start L02')
                assert page.evaluate('localStorage.getItem('+json.dumps(key)+')') is None
                expect(page.locator('[data-pf-remember]').first).not_to_be_checked()
            else:
                expect(page.locator('[data-pf-action="complete"]')).to_be_hidden()
                expect(page.locator('[data-pf-fallback]').first).to_be_visible()
            assert not errors,errors
            context.close();cases+=1
    # Cross-document state reconstruction within one tab using the injected mock.
    context=b.new_context(viewport={'width':390,'height':900}); page=context.new_page(); page.set_content(document(panel))
    page.locator('[data-pf-remember]').check();page.locator('[data-pf-action="complete"]').click()
    page.evaluate('(record)=>localStorage.setItem(record.key,record.raw)',{'key':old,'raw':json.dumps(old_record)})
    page.set_content(document(dashboard))
    expect(page.locator('[data-pf-summary]')).to_contain_text('1 of 30')
    page.locator('[data-pf-action="legacy"]').click();expect(page.locator('[data-pf-legacy]')).to_contain_text('Practiced');expect(page.locator('[data-pf-legacy-next]')).to_have_attribute('href','/poker/first-decisions/#course-first-pass-title')
    page.locator('[data-pf-action="ask-reset"]').click();page.locator('[data-pf-action="cancel-reset"]').click();expect(page.locator('[data-pf-summary]')).to_contain_text('1 of 30')
    page.locator('[data-pf-action="ask-reset"]').click();page.locator('[data-pf-action="reset"]').click();expect(page.locator('[data-pf-summary]')).to_contain_text('0 of 30');assert page.evaluate('localStorage.getItem('+json.dumps(old)+')') is not None
    assert page.evaluate('localStorage.getItem('+json.dumps(key)+')') is None
    context.close()
    # Opaque about:blank has unavailable native storage in this environment.
    context=b.new_context(viewport={'width':390,'height':900});page=context.new_page();page.set_content(document(dashboard+panel,fake=False));expect(page.locator('[data-pf-remember]').first).to_be_disabled();page.locator('[data-pf-action="complete"]').click();expect(page.locator('[data-pf-summary]')).to_contain_text('1 of 30');context.close()
    b.close()
print(f'{cases}/8 isolated responsive/JS-mode checks; 2/2 additional UI flows passed (mock-storage reconstruction, unavailable storage).')
