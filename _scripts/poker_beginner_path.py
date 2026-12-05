"""One native route through the existing beginner lessons. No saved reader state."""
from html import escape
from hashlib import sha256
import poker_course
import poker_foundations_progress
import poker_foundations_v2 as pf
import poker_foundations_overview as expanded_overview
import poker_foundations_legacy_nav as legacy_nav
import poker_foundations_hand_trainers as hand_trainers
import poker_foundations_position_trainer as position_trainer
import poker_foundations_betting_tools as betting_tools
import poker_foundations_guided_replays as guided_replays
import poker_foundations_context_tools as context_tools
import poker_foundations_equity_tools as equity_tools
import poker_foundations_range_explorer as range_explorer
import poker_hand_lab
import poker_round_practice

PATH = '/poker/free-poker-learning-path/#beginner-practice'
DOWNLOAD = '/downloads/poker-beginner-study-card.txt'
CSS = 'assets/poker-beginner-path.css'
LESSONS = poker_course.LESSONS
if tuple('/poker/' + slug + '/' for slug, _ in LESSONS) != legacy_nav.ROUTES:
    raise ValueError('Original navigation route order must match the six-stage course')


def stylesheet(page, root):
    progress_head = poker_foundations_progress.head(page, root) + hand_trainers.head(page, root) + position_trainer.head(page, root) + betting_tools.head(page, root) + guided_replays.head(page, root) + context_tools.head(page, root) + equity_tools.head(page, root) + range_explorer.head(page, root)
    if page['path'] not in {'/poker/' + slug + '/' for slug, _ in LESSONS}:
        return progress_head
    version = sha256((root / CSS).read_bytes()).hexdigest()[:12]
    return '\n  <link rel="stylesheet" href="/' + CSS + '?v=' + version + '">' + progress_head


def decorate(page, body, root):
    if page['path'] in {'/poker/' + slug + '/' for slug, _ in LESSONS}:
        body = poker_course.lesson_support(page, body, root)
        body = legacy_nav.pin_lesson(body, legacy_nav.ROUTES)
        return poker_foundations_progress.decorate_lesson(page, body, root, poker_course.cards)
    if page['path'] != PATH.split('#')[0]:
        return body
    anchor = '<section class="course-later" aria-labelledby="how-to-use">'
    if body.count(anchor) != 1 or 'id="beginner-practice"' in body:
        raise ValueError('Beginner route requires one original study-plan anchor')
    catalog, bank = pf.load(root)
    lessons = poker_course.overview(root, (root / '_source/poker/beginner-learning-path.html').read_text(encoding='utf-8'))
    lessons = legacy_nav.pin_region(lessons, 'map', legacy_nav.ROUTES)
    lessons = expanded_overview.insert(lessons, catalog, bank)
    tools = ('<section class="course-tool-menu" aria-labelledby="practice-tools"><h2 id="practice-tools">Optional practice when you need it.</h2>'
             '<p>The original six-lesson path and the expanded draft course above are alternative study paths. Choose one tool below when it helps with a particular difficulty, then return to the lesson you were studying. You can use paper, a deck or counters. There is no requirement to finish all of these exercises.</p>'
             '<ul class="course-tool-choices"><li><a href="#pf-hand-rankings">Compare two hands (P01)</a><p>Classify both hands and explain kickers or ties in 14 showdowns.</p></li><li><a href="#pf-best-five">Build the strongest five (P02)</a><p>Choose five cards in 12 new hands; equally strong selections count.</p></li><li><a href="#card-basics">Card basics and best-five practice</a><p>Use this when card names, rankings or choosing five cards are unfamiliar. Read the basics and one worked selection, then begin lesson 1; the ten extra hands are available for later practice.</p></li>'
             '<li><a href="#pf-position-trainer">Position and action-order trainer (P04)</a><p>Practice blind positions and opening order with heads-up, six-handed and nine-handed tables.</p></li>'
             '<li><a href="#pf-betting-simulator">Betting simulator (P05)</a><p>Rehearse stack-limited actions, full raises and short all-ins in ten rounds.</p></li>'
             '<li><a href="#pf-side-pot-simulator">Side-pot simulator (P10)</a><p>Compute matched pot layers, split awards and uncalled returns in ten deals.</p></li>'
             '<li><a href="#pf-guided-table">Guided poker table (P03)</a><p>Replay four complete hands, following each street, action and chip ledger.</p></li>'
             '<li><a href="#pf-tournament-simulator">Simulated tournament (P12)</a><p>Follow three connected hands, rising blinds and eliminations with fictional counters.</p></li>'
             '<li><a href="#pf-starting-hand-explorer">Starting-hand explorer (P06)</a><p>Compare twelve card shapes, positions, prior actions and effective stacks without using a universal chart.</p></li>'
             '<li><a href="#pf-board-texture-trainer">Board texture and draw trainer (P07)</a><p>Read sixteen flop, turn and river examples, exact target cards and physically possible holdings.</p></li>'
             '<li><a href="#pf-pot-odds-trainer">Pot odds trainer (P08)</a><p>Calculate exact call-price thresholds and conditional chip EV, with eight worked examples.</p></li>'
             '<li><a href="#pf-equity-visualizer">Equity visualizer (P09)</a><p>Compare exact win, tie, loss and pot-share equity in ten known-hand scenarios.</p></li>'
             '<li><a href="#pf-range-explorer">Range explorer (P11)</a><p>Count combinations across all 169 hand classes, remove known cards and compare two hypothetical weighted classes.</p></li>'
             '<li><a href="#first-hand-practice">A guided hand from deal to result</a><p>Use this when the sequence of a hand is hard to follow. Explain one scripted scene, compare the feedback, then pause or continue.</p></li>'
             '<li><a href="#betting-rehearsal">A betting round with counters</a><p>Use this when you lose track of whose turn it is or how many extra chips to add. Take the seats’ turns in one round, then return to the relevant lesson.</p></li></ul>'
             '<p><a href="#beginner-practice">Return to the six-lesson map</a> or <a href="/poker/beginner-checkpoint/#course-hand">attempt the complete-hand finish after the lessons</a>.</p></section>')
    dashboard = poker_foundations_progress.dashboard(poker_foundations_progress.configuration(root, catalog=catalog))
    addition = dashboard + lessons + tools + hand_trainers.render(root, poker_course.cards) + position_trainer.render(root) + betting_tools.render(root, poker_course.cards) + guided_replays.render(root, poker_course.cards) + context_tools.render(root, poker_course.cards) + equity_tools.render(root, poker_course.cards) + range_explorer.render(root) + legacy_nav.pin_card_basics(poker_hand_lab.render(root), legacy_nav.ROUTES) + poker_course.guided_hand(root) + poker_round_practice.render(root)
    return body.replace(anchor, addition + anchor, 1)


def entry(page, header, body):
    """Keep the original start action distinct after moving it under the title."""
    header, body = poker_course.entry(page, header, body)
    if page['path'] == legacy_nav.HOME:
        header = legacy_nav.pin_region(header, 'entry', legacy_nav.ROUTES)
    return header, body


def navigation(page, pages):
    routes = ['/poker/' + slug + '/' for slug, _ in LESSONS]
    if page['path'] not in routes:
        return ''
    public = {p['path'] for p in pages if not p.get('noindex')}
    if not set(routes + [PATH.split('#')[0]]) <= public:
        raise ValueError('Beginner path requires every public lesson and the study path')
    current = routes.index(page['path'])
    items = []
    for index, ((_, title), route) in enumerate(zip(LESSONS, routes)):
        label = escape(title)
        item = (f'<span aria-current="page">{label} <strong>(this lesson)</strong></span>'
                if index == current else f'<a href="{route}{legacy_nav.FIRST}">{label}</a>')
        items.append('<li>' + item + '</li>')
    return ('<details class="reader-outline beginner-path-nav" id="beginner-path-navigation">'
            f'<summary>Beginner practice path <span class="reader-outline-count">Lesson {current + 1} of 6</span></summary>'
            '<nav aria-label="Beginner practice path"><ol>' + ''.join(items) + '</ol>'
            f'<p><a href="{PATH}">See the goals and readiness checks</a></p>'
            f'<p><a href="{DOWNLOAD}" download>Download your blank study card (TXT)</a></p>'
            '<p><a href="/poker/study/#course-progress">Keep lesson marks and a next task in the Study desk</a></p>'
            '</nav><p>Optional lesson marks stay in this browser only when you choose to remember them. Exercise answers are not saved or sent.</p></details>')
