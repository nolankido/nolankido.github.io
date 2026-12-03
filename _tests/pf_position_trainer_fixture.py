"""Opt-in isolated browser check using actual generated P04 markup.

Run python _tests/pf_position_trainer_fixture.py from a complete checkout
with Playwright and Chromium installed. P04 only; not the full site gate.
"""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_position_trainer as p

html=('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Scoped position trainer</title>'
      '<style>body{font:1rem/1.5 system-ui;margin:12px;color:#222}*{box-sizing:border-box}'
      +(ROOT/p.CSS).read_text(encoding='utf-8')+'</style><main>'+p.render(ROOT)+'</main><script>'
      +(ROOT/p.JS).read_text(encoding='utf-8')+'</script></html>')
CASES=[('position-01',['A','B','A','B'],'Initial order: A, B.'),
       ('position-10',['A','B','A','F'],'Initial order: A, C, D, F.'),
       ('position-16',['A','B','C','I'],'Initial order: C, D, F, H, I.'),
       ('position-18',['H','I','none','none'],'No new betting round.')]

def run():
    checks=0
    with sync_playwright() as pw:
        # Optional explicit local Chromium executable (e.g. /usr/bin/chromium).
        kwargs={'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}
        browser=pw.chromium.launch(headless=True,**kwargs)
        for width in (320,390,768,1440):
            for enabled in (True,False):
                page=browser.new_page(viewport={'width':width,'height':900},java_script_enabled=enabled)
                errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.set_content(html)
                assert page.locator('[data-pfpos-case]').count()==18
                for cid,choices,expected in CASES:
                    case=page.locator('#pf-'+cid)
                    summary=case.locator(':scope > summary')
                    summary.focus();page.keyboard.press('Enter')
                    assert case.get_attribute('open') is not None
                    assert case.locator('.pfpos-roster li').count() in (2,6,9)
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
                    answer=case.locator('[data-pfpos-answer]')
                    if enabled:
                        inputs=[case.locator('[data-pfpos-'+k+']') for k in ('sb','bb','first','last')]
                        check=case.locator('[data-pfpos-check]')
                        reset=case.locator('[data-pfpos-reset]')
                        status=case.locator('[data-pfpos-status]')
                        for ctl in [*inputs,check,reset]:
                            assert ctl.bounding_box()['height']>=44
                        check.focus();page.keyboard.press('Enter')
                        assert 'Choose an answer' in status.inner_text() and answer.get_attribute('open') is None
                        for ctl,value in zip(inputs,choices):
                            ctl.select_option(value)
                        check.focus();page.keyboard.press('Enter')
                        assert 'All four answers match.' in status.inner_text() and expected in status.inner_text()
                        assert answer.get_attribute('open') is not None
                        inputs[0].select_option('B' if choices[0]=='A' else 'A')
                        check.focus();page.keyboard.press('Enter')
                        assert 'Review the marked fields.' in status.inner_text()
                        reset.focus();page.keyboard.press('Enter')
                        assert all(ctl.input_value()=='' for ctl in inputs)
                        assert answer.get_attribute('open') is None
                        assert inputs[0].evaluate('(el)=>document.activeElement===el')
                    else:
                        assert not case.locator('[data-pfpos-controls]').is_visible()
                        answer.locator('summary').focus();page.keyboard.press('Space')
                        assert answer.get_attribute('open') is not None
                    assert not errors
                    summary.focus();page.keyboard.press('Enter')
                checks+=1
                page.close()
        browser.close()
    assert checks==8
    print('8 viewport/JS configurations; 32 case interactions passed.')

if __name__=='__main__':
    run()
