"""A coherent beginner route and one progressively revealed fictional hand."""
from html import escape
from hashlib import sha256
from pathlib import Path
from textwrap import fill
import json
import re
import poker_practice
import poker_lessons
import poker_hand_lab
import poker_final_hands
from poker_read_time import PlainText

ROUTE = '/poker/free-poker-learning-path/'
DATA = '_source/poker/beginner-course.json'
OVERVIEW_SOURCE = '_source/poker/beginner-learning-path.html'
CSS = 'assets/poker-course.css'
SCRIPT = 'assets/poker-course.js'
LESSONS = (
    ('first-decisions', 'Cards, actions and the pot'),
    ('starting-hand-decisions', 'Your starting hand in context'),
    ('first-flop-decisions', 'Your first decisions after the flop'),
    ('turn-and-river-decisions', 'The turn, river and showdown'),
    ('ranges-for-beginners', 'Your first range'),
    ('betting-with-a-purpose', 'Betting with a purpose'),
)
# Suggested time for reading, working through the cards and explaining an answer.
# The library estimates reading time separately for the full article.
LESSON_MINUTES = 10
VISIT_GOALS = (
    'Work out the cost of a call and who acts next.',
    'Read the flop and rebuild your hand on the river.',
    'List possible hands and explain the purpose of a bet.',
)
RIVER_PRACTICE = (
    ('Compare two river call prices', '/poker/beginner-checkpoint/#course-hand-call-comparison'),
    ('Price a call after a raise', '/poker/practice-room/#price-after-raise'),
    ('Count wins and ties in a river call', '/poker/turn-and-river-decisions/#mixed-pot-share'),
    ('Change the weight of a tying hand', '/poker/ranges-for-beginners/#weight-a-tie'),
    ('Compare betting and checking against a tying hand', '/poker/betting-with-a-purpose/#when-a-tie-folds'),
)
RIVER_RETRY = ('Retry with a larger raise', ROUTE + '#river-raise-retry')


def river_plan_anchor(href):
    return 'plan-river-' + href.split('#', 1)[1].removeprefix('river-')


def load(root):
    data = json.loads((root / DATA).read_text(encoding='utf-8'))
    if data.get('version') != 1 or [(r['slug'], r['title']) for r in data['lessons']] != list(LESSONS):
        raise ValueError('Beginner course must contain the six published stages in order')
    for lesson in data['lessons']:
        source = (root / '_source/poker' / (lesson['slug'] + '.html')).read_text(encoding='utf-8')
        ids = set(re.findall(r'\bid="([^"]+)"', source))
        if not lesson['goal'].strip() or not lesson['recall'].strip():
            raise ValueError('Every stage needs an observable goal and a recall prompt')
        for anchor, label in lesson['first_pass']:
            if anchor not in ids or not label.strip():
                raise ValueError('First-pass links must reach existing lesson sections')
        route, anchor = lesson['practice'].split('#')
        if route != '/poker/beginner-checkpoint/' or 'id="' + anchor + '"' not in (root / '_source/poker/beginner-checkpoint.html').read_text():
            raise ValueError('Every stage needs a specific published practice situation')
    hand = data['hand']
    cards = hand['hero'] + hand['opponent'] + hand['board']
    if len(cards) != 9 or len(set(cards)) != 9 or any(not re.fullmatch(r'[2-9TJQKA][shdc]', c) for c in cards):
        raise ValueError('The practice hand needs nine distinct standard cards')
    ids = set()
    for scene in hand['scenes']:
        if not re.fullmatch(r'[a-z]+', scene['id']) or scene['id'] in ids:
            raise ValueError('Practice scenes need unique stable IDs')
        ids.add(scene['id'])
        if len(scene['choices']) != 3 or type(scene['correct']) is not int or scene['correct'] not in range(3):
            raise ValueError('A practice scene needs three explained choices and one answer')
        if scene['board_count'] not in [0, 3, 4, 5] or any(type(scene[k]) is not int or scene[k] < 0 for k in ['pot', 'hero_behind', 'opponent_behind']):
            raise ValueError('Practice states need valid cards and nonnegative counters')
        route, anchor = scene['repair'].split('#')
        slug = route.removeprefix('/poker/').strip('/')
        if slug not in dict(LESSONS) or 'id="' + anchor + '"' not in (root / '_source/poker' / (slug + '.html')).read_text():
            raise ValueError('Practice repairs must reach published lesson sections')
    if len(ids) != 6:
        raise ValueError('The guided hand requires six scenes')
    return data


def cards(values):
    ranks = {'A':'Ace', 'K':'King', 'Q':'Queen', 'J':'Jack', 'T':'Ten', **dict(zip('23456789', ['Two','Three','Four','Five','Six','Seven','Eight','Nine']))}
    suits = {'s':('spades','♠'), 'h':('hearts','♥'), 'd':('diamonds','♦'), 'c':('clubs','♣')}
    return '<span class="viewer-cards">' + ''.join(
        f'<span class="viewer-card{" viewer-card-red" if c[1] in "hd" else ""}" role="img" aria-label="{ranks[c[0]]} of {suits[c[1]][0]}"><span aria-hidden="true">{c[0]}<small>{suits[c[1]][1]}</small></span></span>' for c in values) + '</span>'


def syllabus(root):
    """The homepage uses the same lesson order and goals as the course itself."""
    return '<ol class="poker-foundations-syllabus">' + ''.join(
        '<li><a href="/poker/' + lesson['slug'] + '/">' + escape(lesson['title']) + '</a>'
        '<p>' + escape(lesson['goal']) + '</p></li>'
        for lesson in load(root)['lessons']) + '</ol>'


def guided_hand(root):
    data = load(root)['hand']
    scenes = []
    for number, scene in enumerate(data['scenes'], 1):
        sid = 'course-scene-' + scene['id']
        board = cards(data['board'][:scene['board_count']]) if scene['board_count'] else '<span>No shared cards yet.</span>'
        opponent = '<div><p class="course-state-label">Opponent at showdown</p>' + cards(data['opponent']) + '</div>' if scene.get('show_opponent') else ''
        options = ''.join(f'<li><label for="{sid}-{i}"><input hidden type="radio" id="{sid}-{i}" name="{sid}" value="{i}"> <span>{escape(label)}</span></label></li>' for i, (label, _) in enumerate(scene['choices']))
        notes = ''.join(f'<p class="course-choice-note" data-choice-note="{i}"><strong>{chr(65+i)}.</strong> {escape(feedback)}</p>' for i, (_, feedback) in enumerate(scene['choices']))
        extra = '<p>' + escape(scene['extra']) + '</p>' if scene.get('extra') else ''
        seats = ('<ol class="course-seat-order" aria-label="Initial preflop order"><li>First seat: folded</li><li>Next seat: folded</li><li>Cutoff: folded</li><li><strong>Button: you</strong></li><li>Small blind: posted 1</li><li>Big blind: posted 2</li></ol>' if number == 1 else '')
        scenes.append(f'<li id="{sid}" class="course-scene" data-course-scene data-answer="{scene["correct"]}">'
                      f'<h3 tabindex="-1">{number}. {escape(scene["title"])}</h3><p>{escape(scene["action"])}</p>{seats}'
                      '<div class="course-state"><div><p class="course-state-label">Your private cards</p>' + cards(data['hero']) + '</div><div><p class="course-state-label">Shared board</p>' + board + '</div>' + opponent + '</div>'
                      f'<dl class="course-counters"><div><dt>Pot now</dt><dd>{scene["pot"]}</dd></div><div><dt>Your stack behind</dt><dd>{scene["hero_behind"]}</dd></div><div><dt>Big blind behind</dt><dd>{scene["opponent_behind"]}</dd></div></dl>'
                      f'<fieldset class="course-question"><legend>{escape(scene["question"])}</legend><ol type="A">{options}</ol></fieldset>'
                      '<p class="course-manual-help">Say your answer and the reason, then reveal the explanation.</p>'
                      '<div class="course-check-controls" data-course-enhanced hidden><button type="button" data-course-check>Check answer</button><button type="button" data-course-retry>Try this scene again</button></div>'
                      '<p class="course-answer-status" data-course-status role="status" aria-live="polite"></p>'
                      '<details class="poker-details" data-course-solution><summary>Explanation and a repair link</summary><div>'
                      f'<p>{escape(scene["solution"])}</p>{notes}{extra}<p><a href="{escape(scene["repair"], quote=True)}">Revisit the exact lesson section</a>.</p></div></details></li>')
    return ('<section id="first-hand-practice" class="course-hand" aria-labelledby="course-hand-title" data-course-hand>'
            '<h2 id="course-hand-title">Follow one hand, one decision at a time.</h2>'
            '<p>Use counters or paper. The actions are scripted to explain the rules and accounting; they are not betting recommendations. Read a scene, give your reason, then compare it with the explanation. You can continue after any answer.</p>'
            '<p><a href="#beginner-practice">Return to the six-lesson map</a>. No account or wager is needed.</p>'
            '<p class="course-scene-progress" data-course-progress aria-live="polite">Six scenes, from the first action to the result.</p>'
            '<ol class="course-scenes">' + ''.join(scenes) + '</ol>'
            '<nav class="course-hand-controls" aria-label="Guided hand scenes" data-course-enhanced hidden><button type="button" data-course-back>Previous scene</button><button type="button" data-course-next disabled>Next scene</button></nav>'
            '<p data-course-finish hidden>You reached the final scene. Keep one correction in your own notes, then <a href="/poker/beginner-checkpoint/">try a different situation</a> when you are ready. A familiar answer is a cue to explain the reason again later.</p>'
            '<p class="course-practice-return"><a href="#beginner-practice">Return to the six-lesson map</a> when you have answered the question you came to practice.</p></section>')


def lesson_support(page, body, root):
    routes = load(root)['lessons']
    lesson = next((r for r in routes if page['path'] == '/poker/' + r['slug'] + '/'), None)
    if lesson is None:
        return body
    index = routes.index(lesson)
    links = ''.join(f'<li><a href="#{anchor}">{escape(label)}</a></li>' for anchor, label in lesson['first_pass'])
    card_case = {'first-decisions':'pair', 'first-flop-decisions':'three-kind', 'turn-and-river-decisions':'two-pair'}.get(lesson['slug'])
    card_practice = f'<p><a href="{ROUTE}#hand-lab-{card_case}">Build the best five with actual cards</a>. Choose the five yourself and explain what you leave out.</p>' if card_case else ''
    round_case = {"first-decisions":"preflop", "starting-hand-decisions":"preflop", "first-flop-decisions":"flop"}.get(lesson["slug"])
    round_practice = f'<p><a href="{ROUTE}#round-practice-{round_case}">Rehearse the actions with counters</a>. Choose the moves yourself and track who still needs a turn.</p>' if round_case else ''
    next_route = '/poker/' + routes[index+1]['slug'] + '/' if index+1 < len(routes) else '/poker/beginner-checkpoint/'
    short_route = next_route + ('#course-first-pass-title' if index+1 < len(routes) else '#course-hand')
    next_label = 'Next lesson: ' + routes[index+1]['title'] if index+1 < len(routes) else 'Finish with Hand A'
    study_link = '/poker/study/#progress-title-' + lesson['slug']
    optional = (f'<p>Use a full section when it answers your question:</p><ul>{links}</ul>'
                f'<p>Choose one extra practice task when useful.</p>{card_practice}{round_practice}'
                f'<p><a href="{poker_practice.lesson_link(lesson["slug"])}">See another worked example, then try three changed questions</a>.</p>'
                f'<p><a href="{lesson["practice"]}">Try this stage’s fresh practice situation</a>. Explain it before opening the answer.</p>')
    short = poker_lessons.load(root, [r['slug'] for r in routes])[index]
    visit = index // 2 + 1
    pause = ''
    if index % 2 == 1:
        following = f'lesson {index + 2}' if index + 1 < len(routes) else 'Hand A'
        pause = poker_lessons.visit_check(short['visit_check'], visit, routes[index-1:index+1], cards)
        pause += (f'<p class="course-visit-end"><strong>End of visit {visit}.</strong> '
                 f'You can pause here and start with {following} next time. '
                 f'<a href="{ROUTE}#course-visit-plan">See the four-visit plan</a> '
                 f'<a class="course-plan-next" href="/poker/study/#plan-visit-{visit + 1}">'
                 f'Plan visit {visit + 1} in the Study Desk</a></p>')
    first = ('<section class="course-first-pass" aria-labelledby="course-first-pass-title"><h2 id="course-first-pass-title">Start with the short lesson.</h2>'
             f'<p class="course-pace"><strong>Allow {LESSON_MINUTES} minutes</strong> · '
             f'Visit {visit} of 4</p>'
             f'<p><strong>Stage {index+1} of 6:</strong> {escape(lesson["goal"])}</p>'
             + poker_lessons.render(short, cards, short_route, next_label, optional, page['revision'], page['updated'], study_link=study_link, pause=pause,
                                    rankings=poker_hand_lab.visual_rankings(root) if index == 0 else '') + '</section>'
             '<h2 id="lesson-reference">Full explanation and more examples</h2>'
             '<p class="course-reference-note"><strong>Optional reference.</strong> Look up a point you want to review, or <a href="#course-lesson-try">return to the short lesson’s question</a>.</p>')
    anchor = '<p class="article-lead">'
    if body.count(anchor) != 1 or 'id="course-first-pass-title"' in body:
        raise ValueError('A course lesson needs one introduction and one first-pass guide')
    for topic in short['recall']:
        body = re.sub(rf'(<h2 id="{topic}">.*?</h2>)',
                      r'\1<a class="review-return" href="#lesson-self-check">← Return to self-check</a>',
                      body, count=1, flags=re.S)
    body = body.replace(anchor, first + anchor, 1)
    next_label = 'Next stage: ' + routes[index+1]['title'] if index+1 < len(routes) else 'Next: try the beginner checkpoint'
    prev_route = '/poker/' + routes[index-1]['slug'] + '/' if index else ROUTE
    end = ('<aside class="course-stage-end" aria-labelledby="course-stage-end-title"><h2 id="course-stage-end-title">Pause, explain, then choose the next step</h2>'
           f'<p>Close the explanation and try this from memory: {escape(lesson["recall"])}</p>'
           f'<p>Compare your reason with <a href="{lesson["practice"]}">a fresh practice situation</a>. If a part is unclear, use its repair link and return later.</p>'
           f'<nav aria-label="Continue the six-stage course"><a class="button" href="{next_route}">{escape(next_label)}</a>'
           f'<a href="{study_link}">Pause at this lesson · Open the Study Desk</a><a href="{prev_route}">Previous stage or course overview</a>'
           f'<a href="{ROUTE}#beginner-practice">Six-stage map</a></nav></aside>')
    anchor = '<nav class="article-navigation"'
    if body.count(anchor) != 1:
        raise ValueError('A course lesson needs one original continuation')
    return body.replace(anchor, end + anchor, 1)


def worksheet_prompt(source, prompt_id):
    prompt = re.search(rf'<div id="{re.escape(prompt_id)}">(.*?)</div>', source, re.S)
    paragraphs = re.findall(r'<p\b[^>]*>(.*?)</p>', prompt[1], re.S) if prompt else []
    if not paragraphs:
        raise ValueError(f'The course overview needs study-card prompt {prompt_id}')
    return '\n\n'.join(fill(''.join(PlainText(p).parts), width=76) for p in paragraphs)


def paper_context(lesson):
    """Include the comparison facts that the online prompt assumes are visible."""
    if lesson['slug'] in ('starting-hand-decisions', 'betting-with-a-purpose'):
        return ['Earlier example. ' + ' '.join(lesson['worked']['setup'])]
    if lesson['slug'] == 'turn-and-river-decisions':
        return ['Assume two players, no fees and no side pots. Count chip value only.']
    return []


def sheet_document(root, title, instructions, pages):
    template = (root / '_source/poker/lesson-sheets.html').read_text(encoding='utf-8')
    marker = '<!-- Lesson sheets -->'
    if template.count(marker) != 1:
        raise ValueError('Expected one lesson sheets marker')
    template = template.replace('{{title}}', title).replace('{{instructions}}', instructions)
    return template.replace(marker, '\n'.join(pages))


def hand_a_sheets(root):
    hand = poker_final_hands.load(root)[0]
    instructions = (f'Allow {poker_final_hands.HAND_A_MINUTES} minutes. Write your answer before opening each explanation. '
                    'Follow the scripted play even if you chose differently. For paper practice, set pages 5 and 6 aside until you finish.')
    rules = ('<p>Six players start with 100 practice chips each. Blinds are 1 and 2. There are no antes, fees or side pots. '
             'Follow the same hand through four rounds. T means ten.</p>')
    screen, paper, key = [], [], []
    for number, stop in enumerate(hand['stops'], 1):
        street = escape(stop['street'])
        groups = [('Your cards', hand['hero'])]
        if stop['board_count']:
            groups.append(('Board', hand['board'][:stop['board_count']]))
        groups.extend((item['label'], item['values']) for item in stop.get('candidates', []))
        layout = ''.join(f'<div class="group">{escape(label)}{cards(values)}</div>' for label, values in groups)
        heading = f'<h2>{number}. {street}</h2>'
        question = ((rules if number == 1 else '') +
                    f'<p>{escape(stop["setup"])}</p><div class="groups">{layout}</div>'
                    f'<p>Pot including bets <strong>{sum(stop["paid"])}</strong> · Current wager <strong>{stop["wager"]}</strong> · '
                    f'You paid this round <strong>{stop["street_paid"]}</strong></p>')
        steps = poker_final_hands.questions(stop)
        prompts = ''.join(f'<li>{escape(part["prompt"])}</li>' for part in steps)
        hints = ''.join(f'<p>{n}. {escape(part["hint"])}</p>' for n, part in enumerate(steps, 1))
        question += f'<ol>{prompts}</ol>'
        answer = poker_final_hands.paragraphs(stop['answer'])
        activity = (question + f'<details><summary>Hints by step</summary>{hints}</details>'
                    f'<details><summary>Check my reasoning</summary>{answer}</details>')
        if number > 1:
            activity = f'<details><summary>Reveal the {street.lower()}</summary>{activity}</details>'
        screen.append(f'<section>{heading}{activity}</section>')
        paper.append(f'<section><p class="meta">Visit 4 · Hand A · {number} of 4</p>{heading}{question}'
                     '<h3>My reasoning</h3>' + '<div class="line"></div>' * 8 +
                     '<p>Finish this round before turning the page. Follow the printed action on the next sheet.</p></section>')
        key.append(f'<h3>{street}</h3>{answer}')
    checks = ''.join(f'<li><strong>{street}</strong> · {escape(skill)}</li>'
                     for street, skill in poker_final_hands.HAND_A_CHECKS.items())
    result = (f'<div class="group">Big blind{cards(hand["opponent"])}</div>' +
              poker_final_hands.paragraphs(hand['ending']) +
              '<h3>Check your reasoning</h3><p>On paper, tick each statement you can explain without looking at the key. '
              f'Retry the first round you missed and write one correction.</p><ul>{checks}</ul>'
              f'<p><strong>{poker_final_hands.FINISH}</strong></p><p>{poker_final_hands.TAKEAWAY}</p>')
    screen.append(f'<section><h2>Showdown</h2><details><summary>Reveal the result and self-check</summary>{result}</details></section>')
    screen.append(poker_final_hands.seat_practice())
    paper.append('<section><h2>Hand A · Answer key</h2>' + ''.join(key) + '</section>')
    paper.append('<section><h2>Hand A · Showdown</h2>' + result + '<div class="line"></div>' * 2 +
                 f'<article><h3>{poker_final_hands.SEAT_TITLE}</h3><p>{poker_final_hands.SEAT_SETUP}</p>'
                 f'<p><strong>{poker_final_hands.SEAT_PROMPT}</strong></p>'
                 '<p>Cover the answer below while you write your reasoning.</p><div class="line"></div><div class="line"></div>'
                 '<div class="retry"><strong>Check the cost and action order</strong>' +
                 poker_final_hands.paragraphs(poker_final_hands.SEAT_ANSWER) + '</div></article></section>')
    return sheet_document(root, 'Visit 4 · Hand A', instructions,
                          ['<div class="screen-only">', *screen, '</div><div class="print-only">', *paper, '</div>'])


def lesson_sheets(root, *, answers=False):
    lessons = poker_lessons.load(root, [slug for slug, _ in LESSONS])
    document_title = 'Answer key for lessons 1–6' if answers else 'Practice sheets for lessons 1–6'
    instructions = ('Use this key after trying both questions on the practice sheet. Print the page for your visit. '
                    'Cover the next lesson while you compare your reasoning.' if answers else
                    'Print all three sheets or choose the page for your visit. Use paper for your answers. '
                    'These fictional hands need no wager. Check your work online or with the separate answer key.')
    label = 'Answer key' if answers else 'Practice'
    direction = ('Check your reasoning, then write one correction in your own words.' if answers else
                 'Explain each decision on paper. For the retry, keep all other facts the same.')
    pages = []
    for visit, goal in enumerate(VISIT_GOALS, 1):
        start = (visit - 1) * 2
        rows = []
        for index in (start, start + 1):
            lesson = lessons[index]
            slug, title = LESSONS[index]
            case = lesson['attempt']
            setup = ''.join(f'<p>{escape(line)}</p>' for line in paper_context(lesson) + case['setup'])
            groups = ''.join(f'<div class="group">{escape(group["label"])}{cards(group["values"])}</div>'
                             for group in case['cards'] + case.get('candidates', []))
            if answers:
                explanation = ''.join(f'<p>{escape(line)}</p>' for line in case['answer'])
                rows.append(
                    f'<article><h3>{index + 1}. {escape(title)}</h3><div class="groups">{groups}</div>'
                    f'<p><strong>{escape(case["prompt"])}</strong></p>{explanation}'
                    f'<div class="retry"><p><strong>Try one change.</strong> {escape(case["retry"]["prompt"])}</p>'
                    f'<p>{escape(case["retry"]["answer"])}</p></div></article>'
                )
                continue
            rows.append(
                f'<article><h3>{index + 1}. {escape(title)}</h3>{setup}<div class="groups">{groups}</div>'
                f'<p>{escape(case["prompt"])}</p><div class="line"></div><div class="line"></div>'
                f'<p><strong>Try one change.</strong> {escape(case["retry"]["prompt"])}</p>'
                '<div class="line"></div><div class="line"></div>'
                f'<a href="https://nolankido.com/poker/{slug}/#course-lesson-try">Check lesson {index + 1} online</a></article>'
            )
        pages.append(
            f'<section><div class="meta"><span>Poker Foundations · {label}</span><span>Visit {visit} · Lessons {start+1}–{start+2}</span></div>'
            f'<h2>{escape(goal)}</h2><p>{direction}</p>'
            + ''.join(rows) +
            f'<footer><span>Nolan Kido · nolankido.com/poker/</span><span>Sheet {visit} of {len(VISIT_GOALS)}</span></footer></section>'
        )
    return sheet_document(root, document_title, instructions, pages)


def workbook(root):
    data = load(root)
    short_lessons = poker_lessons.load(root, [r['slug'] for r in data['lessons']])
    lines = ['BEGINNER POKER STUDY CARD', 'Nolan Kido | https://nolankido.com' + ROUTE + '#beginner-practice', '',
             'For private notes with paper, a deck or counters. No wager or account needed.',
             'The website does not receive this file or your answers.',
             'Optional lesson marks can stay in your browser through the Study desk:',
             'https://nolankido.com/poker/study/#course-progress',
             'Use learning materials before or after play, following the room’s rules.',
             'Card codes: T=ten, J=jack, Q=queen, K=king, A=ace; s=spades, h=hearts,',
             'd=diamonds, c=clubs. Qh means queen of hearts. Each code names one card.', '',
             'MY NEXT SMALL STEP', 'The lesson I reached:', 'What I can explain without looking:',
             'One thing to revisit:', 'The exact lesson or section link I want to return to:', '',
             'OPTIONAL BETTING ROUND NOTES', 'https://nolankido.com/poker/free-poker-learning-path/#betting-rehearsal',
             'Starting point and street:', 'Seat acting now:', 'Total wager on this round:',
             'This seat already paid on this round:', 'My action and extra counters:',
             'Who still needs a turn, and why:', 'One rule to explain again later:', '',
             'SIX CONNECTED STAGES', 'Mark a box when you can explain a changed example. This is not a grade.', '']
    for number, lesson in enumerate(data['lessons'], 1):
        short = short_lessons[number - 1]
        lines += [f'[ ] {number}. {lesson["title"].upper()}', 'https://nolankido.com/poker/' + lesson['slug'] + '/', lesson['goal'],
                  'First pass: ' + '; '.join(label for _, label in lesson['first_pass']),
                  'SHORT LESSON: EXPLAIN A CHANGED SITUATION', *paper_context(short), *short['attempt']['setup'],
                  *[g['label'] + ': ' + ', '.join(g['values']) for g in short['attempt'].get('cards', []) + short['attempt'].get('candidates', [])],
                  short['attempt']['prompt'], 'My first explanation before checking:',
                  'Compare: https://nolankido.com/poker/' + lesson['slug'] + '/#course-lesson-try',
                  'My explanation after checking:', 'One difference I can explain with the answer closed:',
                  'TRY ONE CHANGE', short['attempt']['retry']['prompt'],
                  'What changes and why:', '_' * 76, '_' * 76,
                  'Check: https://nolankido.com/poker/' + lesson['slug'] + '/#course-lesson-retry',
                  'Recall: ' + lesson['recall'], 'Fresh practice: https://nolankido.com' + lesson['practice'],
                  'My explanation:', 'Still unclear:', 'One correction after checking:', '']
    lines += ['ONE SCRIPTED HAND', 'Six players start with 100 counters. Blinds 1/2. No ante, fees or side pots.',
              'You are on the button with ace of hearts and jack of hearts.', 'The actions are supplied for learning, not betting recommendations.', '']
    for number, scene in enumerate(data['hand']['scenes'], 1):
        lines += [f'{number}. {scene["title"]}', scene['action'], scene['question'],
                  'My first reason:', 'One thing I corrected:', 'Repair: https://nolankido.com' + scene['repair'], '']
    lines += ['RETURN LATER', 'At the next study session, explain two checkpoint situations with the lesson closed.',
              'On a later day, try their changed situations. Use one repair link for any gap.',
              'This is a suggested routine, not a tested optimal poker-study schedule.',
              'Date I returned:', 'What I could explain without looking:', 'One question for the next visit:', '',
              'Completing this card does not establish profitable play or readiness to risk money.',
              'Fictional practice is enough. Do not upload private hand notes or identifying information.',
              'Prepared with AI assistance. October 15, 2026. Blank educational worksheet.', '']
    overview_source = (root / OVERVIEW_SOURCE).read_text(encoding='utf-8')
    river = ['', 'FIVE RIVER EXERCISES', 'Give your reason before opening each answer.', '']
    for number, (label, href) in enumerate(RIVER_PRACTICE, 1):
        river += [f'{number}. {label}', 'https://nolankido.com' + href, '']
    river += ['One assumption that changed my answer ____________________',
              'The exercise I want to retry ____________________', '',
              'RIVER SELF-CHECK', '', worksheet_prompt(overview_source, 'river-call-prompt'), '',
              'Extra chips to call __________________________________________',
              'Final pot after calling ______________________________________',
              'Break-even share _____________________________________________', '',
              'Model A expected share _______________________________________',
              'Model A chip gain or loss compared with folding ______________', '',
              'Model B expected share _______________________________________',
              'Model B chip gain or loss compared with folding ______________', '',
              'Why the models give different answers',
              '_' * 76, '_' * 76, '',
              'Check your reasoning online',
              'https://nolankido.com' + ROUTE + '#river-call-self-check', '',
              RIVER_RETRY[0].upper(), '', worksheet_prompt(overview_source, 'river-raise-retry-prompt'), '',
              'Model B expected share for both raises _______________________',
              'Raise to 18    Extra to call ______    Final pot ______',
              'Break-even share ______    Gain or loss compared with folding ______', '',
              'Raise to 22    Extra to call ______    Final pot ______',
              'Break-even share ______    Gain or loss compared with folding ______', '',
              worksheet_prompt(overview_source, 'river-break-even-prompt'), '',
              'Raise to ______    Extra to call ______    Final pot ______',
              'How I know the call breaks even',
              '_' * 76, '',
              'Check the retry online',
              'https://nolankido.com' + RIVER_RETRY[1], '']
    return '\n'.join(lines) + poker_final_hands.workbook(root) + '\n'.join(river)


def overview(root, source):
    marker = '<!-- Course workbook preview -->'
    if source.count(marker) != 1:
        raise ValueError('Course overview needs one workbook preview marker')
    preview = ('<details class="poker-details" id="course-workbook-preview" data-reading-optional="true">'
               '<summary>Preview the complete blank study card</summary><div><pre class="worksheet-preview">'
               + escape(workbook(root)) + '</pre></div></details>')
    river_marker = '<!-- River practice links -->'
    if source.count(river_marker) != 1:
        raise ValueError('Course overview needs one river practice link list')
    river_rows = []
    for label, href in RIVER_PRACTICE:
        plan = escape(river_plan_anchor(href), quote=True)
        river_rows.append(
            f'<li><a id="{plan}-exercise" href="{escape(href, quote=True)}">{escape(label)}</a> '
            f'<span class="small-copy">· <a href="/poker/study/#{plan}" '
            f'aria-describedby="{plan}-exercise">Plan for later</a></span></li>'
        )
    river_links = '<ol>' + ''.join(river_rows) + '</ol>'
    return source.replace(marker, preview, 1).replace(river_marker, river_links, 1)


def study_visits():
    """Each visit links to its first task. The five-minute warm-up is separate."""
    visits = [
        (f'Lessons {i + 1}–{i + 2}', goal, 2 * LESSON_MINUTES,
         f'/poker/{LESSONS[i][0]}/#course-first-pass-title')
        for i, goal in zip(range(0, len(LESSONS), 2), VISIT_GOALS, strict=True)
    ]
    visits.append(('Hand A', 'Explain one hand across all four betting rounds.',
                   poker_final_hands.HAND_A_MINUTES, poker_final_hands.ROUTE + '#course-hand'))
    return visits


def visit_plan():
    visits = study_visits()
    total = sum(minutes for _, _, minutes, _ in visits)
    links = ''.join(
        f'<a href="{href}"><strong>Visit {number} · {label}</strong><span>{minutes} min</span>'
        f'<small>{escape(goal)}</small></a>'
        for number, (label, goal, minutes, href) in enumerate(visits, 1)
    )
    return (f'<details class="course-visits"><summary>Plan four visits · About {total} min</summary>'
            '<div id="course-visit-plan" tabindex="-1">'
            '<p>These suggested times include practice. Add 5 minutes if you try the opening activity. '
            'Choose a visit to start or pick up where you left off.</p>'
            + links + '</div></details>')


def chip_comparison(match):
    """Illustrate the attempted action inside its feedback, including short and excess amounts."""
    target, paid, added = map(int, match.groups())
    chips = '<i></i>'
    posted = '<i class="paid"></i>'
    return (
        '<div class="starter-chips" aria-hidden="true">'
        f'<span>To match · {target}</span><div>{chips * target}</div>'
        f'<span>{paid} paid + {added} added = {paid + added}</span>'
        f'<div>{posted * paid}{chips * added}</div></div>'
    )


def entry(page, header, body):
    """Keep the short route and its single start button ahead of the full-page estimate."""
    reading_link = '<a href="/poker/library/#reading-times">'
    def timing(source, label, anchor):
        short = f'<span><a href="#{anchor}"><strong>{label}</strong></a></span>'
        return source.replace('<span>' + reading_link, short + '<span>Including optional reading · Full page · ' + reading_link, 1)

    if page['path'] == poker_final_hands.ROUTE:
        return timing(header, f'Hand A · {poker_final_hands.HAND_A_MINUTES} min', 'course-hand'), body
    if any(
            page['path'] == f'/poker/{slug}/' for slug, _ in LESSONS):
        return timing(header, f'Short lesson · {LESSON_MINUTES} min', 'course-first-pass-title'), body
    if page['path'] != ROUTE:
        return header, body
    start, end = '<!-- Course entrance -->', '<!-- End course entrance -->'
    if body.count(start) != 1 or body.count(end) != 1 or header.count('</h1>') != 1:
        raise ValueError('The course needs one entrance and one title')
    body = re.sub(r'<!-- Compare chips: (\d+) (\d+) (\d+) -->', chip_comparison, body)
    body = re.sub(r'<!-- First hand: ([2-9TJQKAshdc ]+) -->',
                  lambda match: cards(match[1].split()), body)
    before, _, rest = body.partition(start)
    intro, marker, after = rest.partition(end)
    if not marker or intro.count('class="button"') != 1:
        raise ValueError('The course entrance needs one primary action')
    rows = ''.join(
        f'<li><a href="/poker/{slug}/"><span aria-hidden="true">{n:02}</span>{escape(title)}</a></li>'
        for n, (slug, title) in enumerate(LESSONS, 1)
    )
    syllabus = ('<nav class="course-syllabus" aria-label="Course lessons">'
                '<p>Core course</p><div class="course-syllabus-note">'
                f'{len(LESSONS)} short lessons × {LESSON_MINUTES} min + Hand A ({poker_final_hands.HAND_A_MINUTES} min). '
                'The opening activity adds 5 min. Extra reading and practice are optional.</div><ol>' + rows + '</ol>'
                '<a class="course-syllabus-finish" href="/poker/beginner-checkpoint/#course-hand">'
                'Finish with Hand A <span aria-hidden="true">→</span></a></nav>')
    title, _, meta = header.partition('</h1>')
    title = title.replace('<h1 ', '<div class="course-welcome"><div><h1 ', 1)
    meta = meta.replace(reading_link, 'Including optional reading · Full page · ' + reading_link, 1)
    return title + '</h1>' + intro + visit_plan() + '</div>' + syllabus + '</div>' + meta, before + after


def head(page, root):
    routes = {ROUTE, poker_final_hands.ROUTE} | {'/poker/' + slug + '/' for slug, _ in LESSONS}
    if page['path'] not in routes:
        return ''
    version = sha256((root / CSS).read_bytes()).hexdigest()[:12]
    extra = f'\n  <link rel="stylesheet" href="/{CSS}?v={version}">'
    if page['path'] == ROUTE:
        version = sha256((root / SCRIPT).read_bytes()).hexdigest()[:12]
        extra += f'\n  <script defer src="/{SCRIPT}?v={version}"></script>'
    return extra
