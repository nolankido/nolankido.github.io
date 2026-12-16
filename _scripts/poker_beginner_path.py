"""One native route through the existing beginner lessons. No saved reader state."""
from html import escape
from hashlib import sha256
import poker_course
import poker_hand_lab
import poker_round_practice

PATH = '/poker/free-poker-learning-path/#beginner-practice'
DOWNLOAD = '/downloads/poker-beginner-study-card.txt'
CSS = 'assets/poker-beginner-path.css'
LESSONS = poker_course.LESSONS
RIVER_SELF_CHECK = ('River call self-check', poker_course.ROUTE + '#river-call-self-check')


def stylesheet(page, root):
    if page['path'] not in {'/poker/' + slug + '/' for slug, _ in LESSONS}:
        return ''
    version = sha256((root / CSS).read_bytes()).hexdigest()[:12]
    return '\n  <link rel="stylesheet" href="/' + CSS + '?v=' + version + '">'


def decorate(page, body, root):
    if page['path'] in {'/poker/' + slug + '/' for slug, _ in LESSONS}:
        return poker_course.lesson_support(page, body, root)
    if page['path'] != PATH.split('#')[0]:
        return body
    anchor = '<section class="course-later" aria-labelledby="how-to-use">'
    if body.count(anchor) != 1 or 'id="beginner-practice"' in body:
        raise ValueError('Beginner route requires one original study-plan anchor')
    lessons = poker_course.overview(root, (root / poker_course.OVERVIEW_SOURCE).read_text(encoding='utf-8'))
    answer = '<details class="poker-details" id="check-river-call-models">'
    if lessons.count(answer) != 1:
        raise ValueError('The river self-check needs one answer panel')
    plan = poker_course.river_plan_anchor(RIVER_SELF_CHECK[1])
    options = ('<nav class="course-quick-links" aria-label="River self-check options">'
               f'<a href="/poker/study/#{plan}">Plan this self-check in the Study Desk</a>'
               '<a href="#river-practice">Review the five river exercises</a></nav>')
    lessons = lessons.replace(answer, options + '\n' + answer, 1)
    tools = ('<section class="course-tool-menu" aria-labelledby="practice-tools"><h2 id="practice-tools">Optional practice and resources</h2>'
             '<p>Choose one tool if you get stuck. You can skip this entire section and still finish the course.</p>'
             '<ul class="course-tool-choices"><li><a href="#card-basics">Card basics and best-five practice</a><p>Use this when card names, rankings or choosing five cards are unfamiliar. Read the basics and one worked selection, then begin lesson 1; the ten extra hands are available for later practice.</p></li>'
             '<li><a href="#first-hand-practice">A guided hand from deal to result</a><p>Use this when the sequence of a hand is hard to follow. Explain one scripted scene, compare the feedback, then pause or continue.</p></li>'
             '<li><a href="#betting-rehearsal">A betting round with counters</a><p>Use this when you lose track of whose turn it is or how many extra chips to add. Take the seats’ turns in one round, then return to the relevant lesson.</p></li></ul>'
             '<nav class="course-quick-links" aria-label="More optional practice"><a href="#return-practice">Review later</a><a href="#river-practice">River decisions</a><a href="#how-to-use">Further study</a></nav>'
             '<p><a href="#beginner-practice">Return to the six-lesson map</a> or <a href="/poker/beginner-checkpoint/#course-hand">finish with Hand A</a>.</p></section>')
    marker = '<!-- Optional practice menu -->'
    if lessons.count(marker) != 1:
        raise ValueError('The course needs one optional practice menu after the finish')
    addition = lessons.replace(marker, tools, 1) + poker_hand_lab.render(root) + poker_course.guided_hand(root) + poker_round_practice.render(root)
    return body.replace(anchor, addition + anchor, 1)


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
                if index == current else f'<a href="{route}">{label}</a>')
        items.append('<li>' + item + '</li>')
    return ('<details class="reader-outline beginner-path-nav" id="beginner-path-navigation">'
            f'<summary>Beginner practice path <span class="reader-outline-count">Lesson {current + 1} of 6</span></summary>'
            '<nav aria-label="Beginner practice path"><ol>' + ''.join(items) + '</ol>'
            f'<p><a href="{PATH}">See the goals and readiness checks</a></p>'
            f'<p><a href="{DOWNLOAD}" download>Download your blank study card (TXT)</a></p>'
            '<p><a href="/poker/study/#course-progress">Keep lesson marks and a next task in the Study desk</a></p>'
            '</nav><p>Optional lesson marks stay in this browser only when you choose to remember them. Exercise answers are not saved or sent.</p></details>')
