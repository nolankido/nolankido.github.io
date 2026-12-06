"""Expanded Poker Foundations pilots. Existing six-stage progress remains independent."""
import json
import re
from html import escape
from pathlib import Path
import poker_foundations_rules as rules
import poker_foundations_components as components
import poker_foundations_basics as basics
import poker_foundations_module1_audit as module1_audit
import poker_foundations_page_batch as page_batch
import poker_foundations_lesson_access as lesson_access
import poker_foundations_recall as recall_support
import poker_foundations_table as table
import poker_foundations_preflop as preflop
import poker_foundations_postflop as postflop
import poker_foundations_math as math_questions
import poker_foundations_capstone as capstone

CATALOG = '_source/poker/foundations-curriculum.json'
PILOTS = '_source/poker/foundations-pilots.json'
HOME = '/poker/free-poker-learning-path/'
DESK = '/poker/study/#course-progress'
LEGACY = {'/poker/' + s + '/' for s in ('first-decisions', 'starting-hand-decisions',
          'first-flop-decisions', 'turn-and-river-decisions', 'ranges-for-beginners',
          'betting-with-a-purpose')}
MODULE_TOTALS = [(25, 70), (35, 60), (35, 45), (40, 45), (45, 50), (45, 30)]
MARKER = '<section class="course-first-pass"'
# Timed core, followed by additional native self-checks. Estimates are not measured durations.
CORE_QUESTIONS = {'L01': 2, 'L02': 2, 'L03': 3, 'L04': 2, 'L05': 5,
                  'L06': 2, 'L07': 2, 'L08': 3, 'L09': 4, 'L10': 4,
                  'L11': 3, 'L12': 3, 'L13': 3, 'L14': 3, 'L15': 3,
                  'L16': 3, 'L17': 3, 'L18': 3, 'L19': 3, 'L20': 3,
                  'L21': 3, 'L22': 3, 'L23': 3, 'L24': 3, 'L25': 3,
                  'L26': 3, 'L27': 3, 'L28': 3, 'L29': 5, 'L30': 8}


def require(condition, message):
    if not condition:
        raise ValueError('Poker Foundations: ' + message)


def exact(value, fields):
    require(isinstance(value, dict) and set(value) == set(fields.split()), 'unexpected record fields')


def plain(value):
    return isinstance(value, str) and bool(value.strip()) and not any(ord(c) < 32 for c in value)


def strings(value, minimum=1):
    return isinstance(value, list) and len(value) >= minimum and all(plain(v) for v in value)


def integer(value, low=1):
    return type(value) is int and value >= low


def routes(root):
    pages = json.loads((root / '_source/pages.json').read_text(encoding='utf-8'))
    return {p['path']: p for p in pages if not p.get('noindex')}


def validate(catalog, bank, public):
    exact(catalog, 'version course modules lessons')
    exact(bank, 'version lessons')
    require(type(catalog['version']) is type(bank['version']) is int and catalog['version'] == bank['version'] == 1 and catalog['course'] == 'poker-foundations', 'unsupported schema')
    require(HOME in public and DESK.split('#')[0] in public, 'missing course map or Study Desk route')
    mods, lessons = catalog['modules'], catalog['lessons']
    require(isinstance(mods, list) and len(mods) == 6 and isinstance(lessons, list) and len(lessons) == 30, 'expected six modules and 30 lessons')
    for i, module in enumerate(mods, 1):
        exact(module, 'id title')
        require(module['id'] == f'M{i:02}' and plain(module['title']), 'invalid module')
    known, skills, locations, practice_ids, authored = set(), set(), set(), set(), set()
    by_id = {}
    for i, lesson in enumerate(lessons, 1):
        exact(lesson, 'id moduleId title objective estimatedMinutes questionQuota prerequisiteIds skillIds referencePaths canonicalPath anchor status contentVersion practiceIds')
        ident = lesson['id']
        require(ident == f'L{i:02}' and lesson['moduleId'] == f'M{(i-1)//5+1:02}', 'lesson identity or order')
        require(plain(lesson['title']) and plain(lesson['objective']) and integer(lesson['contentVersion']), ident + ' invalid metadata')
        require(integer(lesson['estimatedMinutes']) and integer(lesson['questionQuota']), ident + ' invalid allocation')
        prereqs = lesson['prerequisiteIds']
        require(strings(prereqs, 0) and len(set(prereqs)) == len(prereqs) and set(prereqs) <= known, ident + ' missing, duplicate or forward prerequisite')
        require(strings(lesson['skillIds']) and len(set(lesson['skillIds'])) == len(lesson['skillIds']) and all(re.fullmatch(r'[a-z]+\.[a-z]+(?:-[a-z]+)*', s) and s not in skills for s in lesson['skillIds']), ident + ' invalid or duplicate primary skill')
        require(strings(lesson['referencePaths']) and len(set(lesson['referencePaths'])) == len(lesson['referencePaths']) and all(p in public and re.fullmatch(r'/poker/[a-z0-9-]+/', p) for p in lesson['referencePaths']), ident + ' unknown reference route')
        require(strings(lesson['practiceIds'], 0) and len(set(lesson['practiceIds'])) == len(lesson['practiceIds']) <= lesson['questionQuota'] and all(re.fullmatch(r'q\.' + ident.lower() + r'\.\d{3}', q) and q not in practice_ids for q in lesson['practiceIds']), ident + ' invalid practice IDs')
        require(lesson['status'] in {'planned', 'pilot'}, ident + ' unsupported release status')
        if lesson['status'] == 'planned':
            require(lesson['canonicalPath'] is None and lesson['anchor'] is None and not lesson['practiceIds'], ident + ' planned lesson cannot be actionable')
        else:
            location = (lesson['canonicalPath'], lesson['anchor'])
            require(location[0] in LEGACY and location[0] in public and location[1] == 'pf-' + ident.lower() and location not in locations and lesson['practiceIds'], ident + ' invalid pilot location')
            locations.add(location)
            authored.add(ident)
        known.add(ident)
        skills.update(lesson['skillIds'])
        practice_ids.update(lesson['practiceIds'])
        by_id[ident] = lesson
    for i, expected in enumerate(MODULE_TOTALS):
        group = lessons[i*5:i*5+5]
        require((sum(x['estimatedMinutes'] for x in group), sum(x['questionQuota'] for x in group)) == expected, 'module quota drift')
    require(isinstance(bank['lessons'], list), 'pilot content must be a list')
    found = set()
    scenarios = set()
    module1_scenarios = set()
    for content in bank['lessons']:
        exact(content, 'id contentVersion teach worked questions misconceptions recall video recallCheck')
        recall_support.validate(content['recallCheck'])
        ident = content['id']
        require(ident in authored and ident not in found, 'unknown or duplicate pilot content')
        lesson = by_id[ident]
        require(content['contentVersion'] == lesson['contentVersion'] and strings(content['teach']) and strings(content['misconceptions']) and plain(content['recall']), ident + ' incomplete content')
        exact(content['worked'], 'setup answer')
        require(all(plain(v) for v in content['worked'].values()), ident + ' incomplete worked example')
        video = content['video']
        if video is not None:
            exact(video, 'companionPath transcriptPath')
            require(all(isinstance(p, str) and p in public and re.fullmatch(r'/poker/[a-z0-9-]+/', p) for p in video.values()), ident + ' unregistered video/transcript route')
        require(isinstance(content['questions'], list), ident + ' invalid questions')
        questions = []
        for q in content['questions']:
            exact(q, 'id version primaryLessonId skillIds type difficulty reviewStatus claimType scenario prompt options expected explanation assumptions sourceOrDerivation')
            require(plain(q['id']) and integer(q['version']) and q['primaryLessonId'] == ident and strings(q['skillIds']) and set(q['skillIds']) <= set(lesson['skillIds']), ident + ' question identity')
            scenario = q['scenario']
            require(isinstance(scenario, dict), 'invalid scenario')
            # Detect exact reused scenario data even when the answer choices are reordered.
            signature=json.dumps({k:v for k,v in scenario.items() if k!='choices'},sort_keys=True,separators=(',',':'))
            require(signature not in scenarios, q['id'] + ' duplicate scenario')
            scenarios.add(signature)
            kind = scenario.get('kind')
            if kind in capstone.KINDS:
                expected_claim = 'reasoning'
                capstone.validate_question(q)
            elif kind in math_questions.KINDS:
                expected_claim = math_questions.claim_type(scenario)
            elif kind in postflop.KINDS:
                expected_claim = postflop.claim_type(scenario)
            elif kind in preflop.KINDS:
                expected_claim = preflop.claim_type(scenario)
            else:
                expected_claim = 'rules'
            require(q['type'] == 'single-choice' and q['difficulty'] in {'intro', 'standard', 'challenge'} and q['reviewStatus'] == 'draft' and q['claimType'] == expected_claim, q['id'] + ' unsupported question contract')
            require(plain(q['prompt']) and plain(q['explanation']) and strings(q['assumptions']) and q['sourceOrDerivation'] in public, q['id'] + ' missing explanation, assumptions or reference')
            expected, options = rules.question_contract(q['scenario'])
            if lesson['moduleId'] == 'M01':
                module1_key = module1_audit.scenario_key(scenario)
                require(module1_key not in module1_scenarios, q['id'] + ' duplicate Module 1 scenario permutation')
                module1_scenarios.add(module1_key)
            require(isinstance(q['options'], list) and len(q['options']) == len(options), 'invalid options')
            for option in q['options']:
                exact(option, 'id text feedback')
                require(all(plain(v) for v in option.values()), 'empty option')
                if q['scenario']['kind'] in basics.KINDS:
                    require(option['id'] in options and option['text'] == basics.option_label(q['scenario'], option['id']), 'option label does not match the scenario')
                elif q['scenario']['kind'] in table.KINDS:
                    require(option['id'] in options and option['text'] == table.option_label(q['scenario'], option['id']), 'option label does not match the scenario')
                elif q['scenario']['kind'] in preflop.KINDS:
                    require(option['id'] in options and option['text'] == preflop.option_label(q['scenario'], option['id']), 'option label does not match the scenario')
                elif q['scenario']['kind'] in postflop.KINDS:
                    require(option['id'] in options and option['text'] == postflop.option_label(q['scenario'], option['id']), 'option label does not match the scenario')
                elif q['scenario']['kind'] in capstone.KINDS:
                    require(option['id'] in options and option['text'] == capstone.option_label(q['scenario'], option['id']), 'option label does not match the capstone case')
                elif q['scenario']['kind'] in math_questions.KINDS:
                    require(option['id'] in options and option['text'] == math_questions.option_label(q['scenario'], option['id']), 'option label does not match the scenario')
                else:
                    legacy_labels = {'fold-winner': {'a':'Player A','b':'Player B','split':'Both players share the pot'},
                                     'showdown': {'a':'Player A','b':'Player B','split':'Tie: share the pot'}}
                    if kind == 'shared-cards':
                        size = len(scenario['board'])
                        street, words, total = {3:('flop','three','seven'),4:('turn','four','eight'),5:('river','five','nine')}[size]
                        labels = {'hero':"Player A's two private cards",
                                  'board':f'The {words} community cards on the {street}',
                                  'all':f'All {total} displayed cards'}
                    else:
                        labels = legacy_labels.get(kind, {})
                    require(option['id'] in labels and option['text'] == labels[option['id']], 'legacy option label does not match the scenario')
            require({o['id'] for o in q['options']} == options and q['expected'] == expected, 'incorrect expected answer or choice IDs')
            questions.append(q['id'])
        require(questions == lesson['practiceIds'], ident + ' missing, duplicate or reordered question content')
        found.add(ident)
    require(found == authored, 'missing pilot content')
    return catalog, bank


def load(root):
    root = Path(root)
    return validate(*(json.loads((root / p).read_text(encoding='utf-8')) for p in (CATALOG, PILOTS)), routes(root))


def link(href, label, css=''):
    return '<a' + (f' class="{escape(css, quote=True)}"' if css else '') + f' href="{escape(href, quote=True)}">{escape(label)}</a>'


def render(catalog, content, card_renderer, progress_renderer=None):
    lesson = next(x for x in catalog['lessons'] if x['id'] == content['id'])
    module = next(x for x in catalog['modules'] if x['id'] == lesson['moduleId'])
    anchor = lesson['anchor']
    def heading(suffix, title):
        return f'<h3 id="{anchor}-{suffix}" tabindex="-1">{escape(title)}</h3>'
    def paragraphs(items):
        return ''.join('<p>' + escape(x) + '</p>' for x in items)
    def location(x):
        return x['canonicalPath'] + '#' + x['anchor']
    def reference_link(href, label):
        return link(lesson_access.reference_destination(href, shared_routes=LEGACY), label)
    items = []
    for x in catalog['lessons']:
        if x['moduleId'] != module['id']:
            continue
        label = x['id'] + ': ' + x['title']
        if x['id'] == lesson['id']:
            item = '<span aria-current="step">' + escape(label) + ' (this pilot)</span>'
        elif x['status'] == 'pilot':
            item = link(location(x), label)
        else:
            item = escape(label) + ' (planned, not available)'
        items.append('<li>' + item + '</li>')
    core = min(CORE_QUESTIONS.get(lesson['id'], 2), len(content['questions']))
    parts = [f'<section class="viewer-example pf-lesson" id="{anchor}" aria-labelledby="{anchor}-title" data-lesson-id="{lesson["id"]}" tabindex="-1">',
             f'<p class="reader-eyebrow">{escape(module["id"] + " / " + module["title"])} · {lesson["id"]} · About {lesson["estimatedMinutes"]} min</p>',
             f'<h2 id="{anchor}-title">{escape(lesson["title"])}</h2>',
             '<p><strong>Expanded-course draft lesson.</strong> The estimate covers the short explanation and core questions; extra practice is optional. This is a self-check, not a qualification. ' + link('#course-first-pass-title', 'Skip to the original short lesson') + '.</p>',
             '<p><strong>Learning objective:</strong> ' + escape(lesson['objective']) + '</p>',
             lesson_access.jump_navigation(anchor, has_extra=len(content['questions'])>core,
                                           has_progress=progress_renderer is not None),
             '<details class="poker-details"><summary>Module lesson map (pilot and planned lessons)</summary><nav aria-label="Module lessons"><ol>' + ''.join(items) + '</ol></nav></details>',
             heading('idea', '1. Learn the idea'), paragraphs(content['teach']),
             '<section class="pf-worked">', heading('worked', '2. Worked example'), paragraphs([content['worked']['setup'], content['worked']['answer']]), '</section>',
             heading('practice', '3. Practice before opening feedback')]
    for i, q in enumerate(content['questions']):
        if i == core:
            extra = len(content['questions']) - core
            parts.append(f'<details class="poker-details pf-extra-practice"><summary id="{anchor}-extra-practice">Optional extra practice ({extra} questions)</summary><div>')
        qid = q['id'].replace('.', '-')
        scenario = q['scenario']
        attempt = f'{anchor}-{qid}'
        parts.append(lesson_access.question_open(attempt, i+1, q['prompt']))
        parts.append(components.scenario_view(scenario, card_renderer))
        parts.append(paragraphs(q['assumptions']))
        parts.append(components.choices_feedback(q, reference_link, question_heading=attempt+'-prompt') + '</section>')
    if len(content['questions']) > core:
        parts.append('</div></details>')
    if lesson['id'] == 'L03':
        parts.append('<p>Compare both categories, kickers and ties in the ' + link(HOME + '#pf-hand-rankings', 'hand rankings trainer (P01)') + '.</p>')
    if lesson['id'] == 'L04':
        parts.append('<p>Choose any equally strongest selection in the ' + link(HOME + '#pf-best-five', 'best-five card builder (P02)') + '.</p>')
        parts.append('<p>Build actual five-card selections in the existing ' + link(HOME + '#card-basics', 'card and hand-building practice') + '.</p>')
    if lesson['id'] in {'L05','L29'}:
        parts.append('<p>Follow the complete scripted hands in the ' + link(HOME + '#pf-guided-table', 'guided poker table (P03)') + '.</p>')
    if lesson['id'] in {'L26','L29'}:
        parts.append('<p>Compare stack depth and elimination in the ' + link(HOME + '#pf-tournament-simulator', 'fictional tournament simulator (P12)') + '.</p>')
    if lesson['id'] == 'L05':
        parts.append('<p>For a second complete hand, use the ' + link(HOME + '#first-hand-practice', 'original guided hand') + ' or the ' + link('/poker/beginner-checkpoint/#course-hand', 'beginner checkpoint') + '. Explain the result before revealing feedback.</p>')
    parts += [heading('misconceptions', '4. Common misconceptions'), '<ul>' + ''.join('<li>' + escape(x) + '</li>' for x in content['misconceptions']) + '</ul>', heading('recall', '5. Self-check and next step'), paragraphs([content['recall']]), recall_support.render(content['recallCheck'])]
    if content['video']:
        parts.append('<p>Optional video: ' + link(content['video']['companionPath'], 'Video companion') + ' · ' + link(content['video']['transcriptPath'], 'Transcript') + '</p>')
    parts.append('<details class="poker-details"><summary>Optional references</summary><ul>' + ''.join('<li>' + reference_link(p, p.rstrip('/').rsplit('/', 1)[-1].replace('-', ' ').capitalize()) + '</li>' for p in lesson['referencePaths']) + '</ul></details>')
    if lesson['id'] in {'L06', 'L07'}:
        parts.append('<p>Apply this idea in the ' + link(HOME + '#pf-position-trainer', 'position and action-order trainer (P04)') + '.</p>')
    if lesson['moduleId'] == 'M02':
        parts.append('<p class="small-copy">Tournament rule reference: ' + link('https://www.pokertda.com/view-poker-tda-rules/', 'Poker TDA 2026 rules v1.1 (September 21, 2026)') + '. See rules 23, 36, 45, 49 and 60; venue procedures can differ. Examples are bounded teaching models, not live rulings.</p>')
    if lesson['id'] in {'L08','L09'}:
        parts.append('<p>Try legal stack-limited actions in the ' + link(HOME + '#pf-betting-simulator', 'betting simulator (P05)') + '.</p>')
        parts.append('<p>Rehearse ordinary betting actions with counters in the ' + link(HOME + '#betting-rehearsal', 'original betting rehearsal') + '.</p>')
    if lesson['id'] == 'L10':
        parts.append('<p>Practice exact awards and refunds in the ' + link(HOME + '#pf-side-pot-simulator', 'side-pot simulator (P10)') + '.</p>')
        parts.append('<p>Explain the eligibility and winning hand for each separate pot before comparing the answer. Continue practicing in the ' + link('/poker/side-pot-lab/', 'side-pot workshop') + '.</p>')
    if lesson['id'] in {'L11','L12','L13','L14','L15'}:
        parts.append('<p>Compare concrete starting-hand features, prior action and effective stack in the ' + link(HOME + '#pf-starting-hand-explorer', 'starting-hand explorer (P06)') + '.</p>')
    if lesson['moduleId'] == 'M03':
        parts.append('<p class="small-copy">These exercises check hand descriptions, context and explicit arithmetic. They do not determine a universally correct fold, call or raise. No solver strategy or opponent frequency is inferred.</p>')
    if lesson['id'] == 'L15':
        parts.append('<p>For additional preflop study, compare the assumptions in the ' + link('/poker/reading-preflop-charts/', 'preflop chart guide') + ' before choosing a study task. Do not treat a chart as a universal answer.</p>')
    if lesson['id'] in {'L16','L17','L18','L19'}:
        parts.append('<p>Identify current hand strength, board texture and distinct target cards in the ' + link(HOME + '#pf-board-texture-trainer', 'board texture and draw trainer (P07)') + '.</p>')
    if lesson['moduleId'] == 'M04':
        parts.append('<p class="small-copy">Target-completing cards are not necessarily winning outs. Visible texture and a stated betting purpose do not establish an optimal action, a hidden holding or a winning probability.</p>')
    if lesson['id'] == 'L17':
        parts.append('<p>Review ' + link('/poker/flush-and-redraw/', 'flush and redraw examples') + ' for situations in which completing a draw does not settle the result.</p>')
    if lesson['id'] == 'L20':
        parts.append('<p><strong>Module checkpoint:</strong> Explain a river hand that improved but lost, then identify a possible betting purpose and the evidence you would need. Revisit L17 or L19 if your explanation confuses improvement with winning.</p>')
    if lesson['id'] in {'L22','L24'}:
        parts.append('<p>Compare exact known-hand outcome counts and expected pot share in the ' + link(HOME + '#pf-equity-visualizer', 'equity visualizer (P09)') + '.</p>')
    if lesson['id'] in {'L23','L24'}:
        parts.append('<p>Calculate an exact call-price threshold and optional conditional chip EV in the ' + link(HOME + '#pf-pot-odds-trainer', 'pot odds trainer (P08)') + '.</p>')
    if lesson['moduleId'] == 'M05':
        parts.append('<p class="small-copy">Exact fractions determine numeric answer choices; displayed percentages are rounded to two decimal places. A target hit is not equity. The simple call EV model measures expected chips relative to folding, not tournament payouts or a universal betting decision.</p>')
    if lesson['id'] == 'L23':
        parts.append('<p>Practice the current-pot convention in the ' + link('/poker/pot-odds-workshop/', 'pot odds workshop') + ' and check the inputs before using the ' + link('/poker/study-calculators/', 'study calculators') + '.</p>')
    if lesson['id'] == 'L25':
        parts.append('<p>Explore physical combinations, known-card removal and exact hypothetical class weights in the ' + link(HOME + '#pf-range-explorer', 'range explorer (P11)') + '.</p>')
        parts.append('<p><strong>Module checkpoint:</strong> Count unique targets, calculate the next-card probability, derive the call threshold and simplified EV, then explain how a different assumed range could change the result. Keep the target and equity models separate.</p>')
    if lesson['moduleId'] == 'M06':
        parts.append('<p class="small-copy">These are fictional, bounded study exercises. Venue procedures vary; consult the dealer or applicable rules, and do not use study aids during a live hand. No wager is needed.</p>')
    if lesson['id'] == 'L29':
        parts.append('<p>Rehearse another complete hand in the ' + link('/poker/beginner-checkpoint/#course-hand', 'original changed-hand checkpoint') + '. Keep the session examples independent and explain each contribution before looking at results.</p>')
    if lesson['id'] == 'L30':
        review = [('1: best five', 'L04'), ('2: initial action order', 'L07'), ('3: effective stacks', 'L14'),
                  ('4: draw targets', 'L17'), ('5: call price', 'L23'), ('6: range combinations', 'L25'),
                  ('7: modeled chip EV', 'L24'), ('8: responsible review', 'L28')]
        parts.append(heading('review-map', 'Choose a review lesson from your own answers'))
        parts.append('<p>Review every missed, guessed or assisted explanation. If all eight explanations are clear, choose fresh practice. These links do not record scores or infer mastery.</p><ul>')
        for label, ident in review:
            target = next(x for x in catalog['lessons'] if x['id'] == ident)
            parts.append('<li>' + link(location(target), label + ': ' + target['title']) + '</li>')
        parts.append('</ul><p>Continue with ' + link('/poker/beginner-practice/', 'free mixed practice') + ' or ' + link('/poker/beginner-checkpoint/#course-hand', 'the original changed-hand checkpoint') + '.</p>')
    index = catalog['lessons'].index(lesson)
    previous = catalog['lessons'][index-1] if index else None
    following = catalog['lessons'][index+1] if index+1 < len(catalog['lessons']) else None
    next_href = location(following) if following and following['status'] == 'pilot' else '#course-first-pass-title'
    next_label = 'Next: ' + following['title'] if following and following['status'] == 'pilot' else 'Continue to the existing short lesson'
    prev_href, prev_label = lesson_access.previous_destination(previous, home=HOME)
    if following is None:
        next_href, next_label = HOME + '#pf-dashboard', 'Return to the learning dashboard'
        parts.append('<p>All 30 draft lesson topics have been authored. Choose a review task or stop here; there is no certificate or required purchase.</p>')
    if following and following['moduleId'] != lesson['moduleId']:
        next_module = next(m for m in catalog['modules'] if m['id'] == following['moduleId'])
        if following['status'] == 'pilot':
            parts.append('<p><strong>Next module:</strong> ' + escape(next_module['title']) + '. Continue to the next draft lesson when ready.</p>')
        else:
            parts.append('<p><strong>Next module:</strong> ' + escape(next_module['title']) + ' is planned, not available yet. Review the current module or continue the original course.</p>')
            next_href, next_label = HOME + '#pf-dashboard', 'Return to the learning dashboard'
    parts += [progress_renderer(lesson) if progress_renderer else '<p>Expanded-lesson completion is not saved yet. The Study Desk records the existing six-stage marks only. No answers are submitted.</p>',
              '<nav class="link-row pf-lesson-next" aria-label="Continue the expanded course">' + link(next_href, next_label, 'button') + link(prev_href, prev_label) + link(DESK, 'Open original six-stage Study Desk') + '</nav>',
              '<p class="editorial-note">Poker Foundations by Nolan Kido. Draft pilot, prepared with AI assistance; teaching review pending. All examples use fictional counters. Study away from play.</p></section>']
    return '\n'.join(parts)


def decorate(page, body, root, card_renderer, progress_renderer=None, *, progress_factory=None):
    return page_batch.decorate_page(page, body, root, card_renderer, legacy_routes=LEGACY,
                                    marker=MARKER, core_questions=CORE_QUESTIONS, load=load,
                                    render=render, progress_renderer=progress_renderer,
                                    progress_factory=progress_factory)
