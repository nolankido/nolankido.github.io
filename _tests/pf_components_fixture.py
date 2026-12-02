"""Isolated native-markup fixture. Not a full-site browser or accessibility audit."""
import os
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_scripts'))
from poker_foundations_components import scenario_view, table_summary, choices_feedback


def card_faces(values):
    # Existing poker_course.cards rendering contract, duplicated only for this isolated fixture.
    ranks = {'A':'Ace', 'K':'King', 'Q':'Queen', 'J':'Jack', 'T':'Ten', **dict(zip('23456789', ['Two','Three','Four','Five','Six','Seven','Eight','Nine']))}
    suits = {'s':('spades','♠'), 'h':('hearts','♥'), 'd':('diamonds','♦'), 'c':('clubs','♣')}
    return '<span class="viewer-cards">' + ''.join(
        f'<span class="viewer-card{" viewer-card-red" if c[1] in "hd" else ""}" role="img" aria-label="{ranks[c[0]]} of {suits[c[1]][0]}"><span aria-hidden="true">{c[0]}<small>{suits[c[1]][1]}</small></span></span>' for c in values) + '</span>'


# Selected existing poker.css/course.css rules and fixture-only color/font variables.
CSS = '''* {box-sizing:border-box} :root {--line-dark:#7b7b75;--paper-light:#fff;--basalt:#171717;--red:#a52832;--sans:Arial,sans-serif}
body {margin:12px;font:1rem/1.55 var(--sans);color:#171717} main {max-width:760px;margin:auto}
.viewer-cards {display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 14px}
.viewer-card {display:inline-flex;justify-content:center;width:44px;min-height:62px;padding:5px 3px;border:1px solid var(--line-dark);border-radius:4px;background:var(--paper-light);color:var(--basalt);font:700 1.25rem/1.15 var(--sans);text-align:center}
.viewer-card small {display:block;font-size:1rem;margin-top:4px}.viewer-card-red {color:var(--red)}
.course-lesson-cards {display:flex;flex-wrap:wrap;gap:16px 24px;margin:20px 0}
.course-lesson-cards > div {min-width:0;max-width:100%}.course-lesson-cards .viewer-cards {flex-wrap:wrap}
.poker-details {border:1px solid var(--line-dark);background:var(--paper-light);margin:24px 0}
.poker-details summary {cursor:pointer;padding:18px;font:600 .95rem/1.6 var(--sans);min-height:44px}.poker-details > div {padding:0 22px 6px}
:focus-visible {outline:3px solid #075e9a;outline-offset:2px}'''
SCENARIO = {'kind':'showdown','hero':['2h','2s'],'opponent':['9c','8c'],'board':['Ac','Kc','Qc','Jc','Tc']}
SEATS = [{'label':'A','position':'Button','stack':100,'committed':100,'status':'active'}, {'label':'B','position':'Big blind','stack':0,'committed':100,'status':'all-in'}]
QUESTION = {'options':[{'text':'Player A','feedback':'Both players use the board.'},{'text':'Split','feedback':'Correct: the shared royal flush is best for both.'}], 'explanation':'Both players have the same strongest five cards.', 'sourceOrDerivation':'/poker/hand-rankings/'}


def html(zoom=False):
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Component fixture</title><style>'+CSS+('html {font-size:200%}' if zoom else '')+'</style><main><h1>Fictional exercise</h1>'+scenario_view(SCENARIO,card_faces)+table_summary(SEATS,200)+choices_feedback(QUESTION,lambda href,label:f'<a href="{href}">{label}</a>')+'</main></html>'


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('PF_CHROMIUM') or None, args=['--no-sandbox'])
        cases = 0
        for width in (320,390,768,1440):
            for enabled in (True,False):
                page = browser.new_page(viewport={'width':width,'height':900}, java_script_enabled=enabled, reduced_motion='reduce')
                page.set_content(html())
                assert page.get_by_role('group',name='Shared board').count()==1
                assert page.get_by_role('img',name='Ace of clubs',exact=True).count()==1
                assert page.get_by_role('img',name='Two of hearts',exact=True).count()==1
                assert page.get_by_text('Pot: 200 counters.',exact=False).count()==1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.locator('summary').bounding_box()['height']>=44
                assert not page.locator('details > div').is_visible()
                page.keyboard.press('Tab')
                assert page.locator('summary').evaluate('(el) => el === document.activeElement')
                page.keyboard.press('Enter')
                assert page.locator('details > div').is_visible()
                page.keyboard.press('Space')
                assert not page.locator('details > div').is_visible()
                page.close();cases+=1
                print(f'PASS {width}px JS={enabled} reduced-motion')
        for width in (320,390):
            page=browser.new_page(viewport={'width':width,'height':900}, reduced_motion='reduce')
            page.set_content(html(True))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.get_by_role('img',name='Ace of clubs',exact=True).is_visible()
            page.close();cases+=1
            print(f'PASS {width}px 200% root text')
        browser.close()
    print(f'{cases}/{cases} isolated component cases passed')


if __name__=='__main__': main()
