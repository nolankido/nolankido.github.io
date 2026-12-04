"""Offline representative fragment fixture, not a generated-site browser result."""
import os
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_lesson_access as access

# Selected existing declarations from poker.css/course.css/styles.css, plus fixture shell.
BASE='''* {box-sizing:border-box} :root {--line-dark:#7b7b75;--paper-light:#fff;--basalt:#171717;--red:#a52832;--sans:Arial,sans-serif;--panel:#f5f4ef}
html {scroll-padding-top:100px} body {margin:12px;font:1rem/1.55 var(--sans);color:var(--basalt)} main {max-width:720px;margin:auto}
.viewer-example {padding:24px;margin-block:26px;background:var(--panel);border-left:3px solid var(--red)}
.viewer-cards {display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 14px}
.viewer-card {display:inline-flex;justify-content:center;width:44px;min-height:62px;padding:5px 3px;border:1px solid var(--line-dark);border-radius:4px;background:var(--paper-light);color:var(--basalt);font:700 1.25rem/1.15 var(--sans);text-align:center}
.viewer-card small {display:block;font-size:1rem;margin-top:4px}.viewer-card-red {color:var(--red)}
.course-lesson-cards {display:flex;flex-wrap:wrap;gap:16px 24px;margin:20px 0}
.course-lesson-cards > div {min-width:0;max-width:100%}.course-lesson-cards .viewer-cards {flex-wrap:wrap}
.poker-details {border:1px solid var(--line-dark);background:var(--paper-light);margin:24px 0}
.poker-details summary {cursor:pointer;padding:18px;font:600 .95rem/1.6 var(--sans);min-height:44px}.poker-details > div {padding:0 22px 6px}
.link-row {display:flex;flex-wrap:wrap;align-items:center;gap:14px 24px}
.button {background:var(--basalt);color:var(--paper-light);padding:13px 19px;border:1px solid var(--basalt);text-decoration:none}
@media(max-width:760px){.viewer-example {padding:18px}}'''
CSS=(ROOT/'assets/poker-foundations-progress.css').read_text(encoding='utf-8')
STRESS='html {font-size:200%} * {line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important} p {margin-bottom:2em!important}'


def cards():
    return '<span class="viewer-cards">'+''.join('<span class="viewer-card'+(' viewer-card-red' if suit=='♥' else '')+'" role="img" aria-label="'+rank+' of '+name+'"><span aria-hidden="true">'+code+'<small>'+suit+'</small></span></span>' for code,suit,rank,name in [('A','♣','Ace','clubs'),('K','♥','King','hearts'),('Q','♣','Queen','clubs'),('J','♥','Jack','hearts'),('T','♣','Ten','clubs')])+'</span>'


def question(i,prompt):
    anchor=f'pf-l04-q-l04-{i:03}'
    return (access.question_open(anchor,i,prompt)+'<figure class="pf-table"><figcaption>Shared board</figcaption><div class="course-lesson-cards"><div>'+cards()+'</div></div></figure>'
            '<p>Only the displayed cards are known. Compare the strongest five cards.</p><ol><li>Player A</li><li>Player B</li><li>Both use the board</li></ol>'
            '<details class="poker-details">'+access.feedback_summary(anchor+'-prompt')+'<div><p>Both players can use the same five shared cards.</p><ul><li>Compare the exact modeled fraction 378/1081.</li></ul><a href="#pf-l04-idea">Review the reference</a></div></details></section>')


def document(stress=False, revised=True):
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lesson access fixture</title><style>'+BASE+(CSS if revised else CSS.split('/* Long draft lessons')[0])+(STRESS if stress else '')+'</style></head><body><main><section class="viewer-example pf-lesson" id="pf-l04"><h2>Choosing the best five cards</h2>'
            +access.jump_navigation('pf-l04',has_extra=True,has_progress=True)+'<h3 id="pf-l04-idea" tabindex="-1">1. Learn the idea</h3><p>Build the strongest available five cards.</p><h3 id="pf-l04-worked" tabindex="-1">2. Worked example</h3><p>Compare the categories.</p><h3 id="pf-l04-practice" tabindex="-1">3. Practice before opening feedback</h3>'
            +question(1,'Which player has the strongest five-card hand?')+'<details class="poker-details pf-extra-practice"><summary id="pf-l04-extra-practice">Optional extra practice (1 question)</summary><div>'+question(2,'Which player has the strongest five-card hand?')+'</div></details>'
            '<h3 id="pf-l04-misconceptions" tabindex="-1">4. Common misconceptions</h3><p>Do not require both private cards.</p><h3 id="pf-l04-recall" tabindex="-1">5. Self-check and next step</h3><p>Review any missed explanation.</p><section class="pf-progress"><h3 id="pf-l04-progress" tabindex="-1">Keep your place</h3><p>Paper notes work without scripts.</p></section><nav class="link-row pf-lesson-next"><a class="button" href="#pf-l04-idea">Next: Follow your first complete poker hand</a></nav></section></main></body></html>')


def verify(page,stress):
    page.set_content(document(stress))
    nav=page.get_by_role('navigation',name='Jump within lesson L04')
    expect(nav.locator('a')).to_have_count(7)
    assert all(x['height']>=44 for x in nav.locator('a').evaluate_all('els=>els.map(e=>({height:e.getBoundingClientRect().height}))'))
    for link in nav.locator('a').all():
        assert page.locator(link.get_attribute('href')).count()==1
    cdp=page.context.new_cdp_session(page)
    def names():
        return [n.get('name',{}).get('value') for n in cdp.send('Accessibility.getFullAXTree')['nodes'] if n.get('role',{}).get('value')=='DisclosureTriangle' and not n.get('ignored')]
    assert 'Check your explanation Question 1: Which player has the strongest five-card hand?' in names()
    first=page.locator('#pf-l04-q-l04-001 summary')
    expect(first).to_be_visible()
    assert first.bounding_box()['height']>=44
    answer=page.locator('#pf-l04-q-l04-001 details > div')
    expect(answer).to_be_hidden()
    first.focus(); expect(first).to_be_focused()
    page.keyboard.press('Enter'); expect(answer).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    page.keyboard.press('Space'); expect(answer).to_be_hidden()
    extra=page.locator('#pf-l04-extra-practice')
    extra.focus(); page.keyboard.press('Enter')
    assert 'Check your explanation Question 2: Which player has the strongest five-card hand?' in names()
    second=page.locator('#pf-l04-q-l04-002 summary')
    expect(second).to_be_visible()
    assert second.bounding_box()['height']>=44
    second.focus(); page.keyboard.press('Enter')
    expect(page.locator('#pf-l04-q-l04-002 details > div')).to_be_visible()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    assert page.locator('.viewer-card').evaluate_all('els=>els.every(e=>e.scrollWidth<=e.clientWidth+1)')
    assert page.get_by_role('img',name='Ace of clubs',exact=True).count()==2
    assert second.evaluate("e=>getComputedStyle(e).outlineStyle==='solid'")
    page.keyboard.press('Space')
    expect(page.locator('#pf-l04-q-l04-002 details > div')).to_be_hidden()
    cdp.detach()


def main():
    cases=0
    with sync_playwright() as pw:
        options={'headless':True,'args':['--no-sandbox']}
        if os.environ.get('PF_CHROMIUM'):options['executable_path']=os.environ['PF_CHROMIUM']
        browser=pw.chromium.launch(**options)
        print('Chromium '+browser.version)
        for width,stress in [(320,False),(390,False),(768,False),(1440,False),(320,True),(390,True)]:
            for enabled in (True,False):
                page=browser.new_page(viewport={'width':width,'height':900},java_script_enabled=enabled,reduced_motion='reduce')
                try:verify(page,stress)
                finally:page.close()
                cases+=1
                print(f'PASS {width}px JS={enabled} enlarged-text-and-spacing={stress}')
        browser.close()
    print(f'{cases}/{cases} isolated lesson access cases passed')


if __name__=='__main__':main()
