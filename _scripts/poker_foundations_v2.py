"""Expanded Poker Foundations pilots. Existing six-stage progress remains independent."""
import json
import re
from html import escape
from pathlib import Path

CATALOG = '_source/poker/foundations-curriculum.json'
PILOTS = '_source/poker/foundations-pilots.json'
HOME = '/poker/free-poker-learning-path/'
DESK = '/poker/study/#course-progress'
LEGACY = {'/poker/' + s + '/' for s in ('first-decisions', 'starting-hand-decisions',
          'first-flop-decisions', 'turn-and-river-decisions', 'ranges-for-beginners',
          'betting-with-a-purpose')}
MODULE_TOTALS = [(25, 70), (35, 60), (35, 45), (40, 45), (45, 50), (45, 30)]
MARKER = '<section class="course-first-pass"'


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
    for content in bank['lessons']:
        exact(content, 'id contentVersion teach worked questions misconceptions recall video')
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
            require(q['type'] == 'single-choice' and q['difficulty'] in {'intro', 'standard', 'challenge'} and q['reviewStatus'] == 'draft' and q['claimType'] == 'rules', q['id'] + ' unsupported question contract')
            require(plain(q['prompt']) and plain(q['explanation']) and strings(q['assumptions']) and q['sourceOrDerivation'] in public, q['id'] + ' missing explanation, assumptions or reference')
            scenario = q['scenario']
            require(isinstance(scenario, dict), 'invalid scenario')
            if scenario.get('kind') == 'fold-winner':
                exact(scenario, 'kind pot remaining')
                require(integer(scenario['pot']) and scenario['remaining'] in {'a', 'b'}, 'invalid fold scenario')
                expected, options = scenario['remaining'], {'a', 'b', 'split'}
            elif scenario.get('kind') == 'shared-cards':
                exact(scenario, 'kind hero opponent board')
                require(all(strings(scenario[k]) for k in ('hero', 'opponent', 'board')), 'invalid card list')
                cards = scenario['hero'] + scenario['opponent'] + scenario['board']
                require(len(scenario['hero']) == len(scenario['opponent']) == 2 and len(scenario['board']) in {3, 4, 5} and len(set(cards)) == len(cards) and all(re.fullmatch(r'[2-9TJQKA][cdhs]', c) for c in cards), 'invalid or duplicate physical card')
                expected, options = 'board', {'hero', 'board', 'all'}
            else:
                raise ValueError('Poker Foundations: unsupported scenario kind')
            require(isinstance(q['options'], list) and len(q['options']) == len(options), 'invalid options')
            for option in q['options']:
                exact(option, 'id text feedback')
                require(all(plain(v) for v in option.values()), 'empty option')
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
        return f'<h3 id="{anchor}-{suffix}">{escape(title)}</h3>'
    def paragraphs(items):
        return ''.join('<p>' + escape(x) + '</p>' for x in items)
    def location(x):
        return x['canonicalPath'] + '#' + x['anchor']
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
    parts = [f'<section class="viewer-example pf-lesson" id="{anchor}" aria-labelledby="{anchor}-title" data-lesson-id="{lesson["id"]}">',
             f'<p class="reader-eyebrow">{escape(module["id"] + " / " + module["title"])} · {lesson["id"]} · About {lesson["estimatedMinutes"]} min</p>',
             f'<h2 id="{anchor}-title">{escape(lesson["title"])}</h2>',
             '<p><strong>Expanded-course pilot.</strong> The existing six-stage course remains available below. This is a self-check, not a qualification.</p>',
             '<p><strong>Learning objective:</strong> ' + escape(lesson['objective']) + '</p>',
             '<details class="poker-details"><summary>Module lesson map (pilot and planned lessons)</summary><nav aria-label="Module lessons"><ol>' + ''.join(items) + '</ol></nav></details>',
             heading('idea', '1. Learn the idea'), paragraphs(content['teach']),
             '<section class="pf-worked">', heading('worked', '2. Worked example'), paragraphs([content['worked']['setup'], content['worked']['answer']]), '</section>',
             heading('practice', '3. Practice before opening feedback')]
    for q in content['questions']:
        qid = q['id'].replace('.', '-')
        scenario = q['scenario']
        parts.append(f'<section class="pf-attempt" id="{anchor}-{qid}"><h4>{escape(q["prompt"])}</h4>')
        if scenario['kind'] == 'fold-winner':
            parts.append(f'<p>Pot: {scenario["pot"]} counters. Remaining: Player {scenario["remaining"].upper()}.</p>')
        else:
            parts.append('<div class="course-lesson-cards">' + ''.join('<div><p>' + label + '</p>' + card_renderer(scenario[key]) + '</div>' for key, label in [('hero', 'Player A'), ('opponent', 'Player B'), ('board', 'Shared board')]) + '</div>')
        parts.append(paragraphs(q['assumptions']))
        parts.append('<ol>' + ''.join('<li>' + escape(o['text']) + '</li>' for o in q['options']) + '</ol><p>Choose an answer or say your reason before opening the feedback.</p>')
        parts.append('<details class="poker-details"><summary>Check your explanation</summary><div>' + paragraphs([q['explanation']]) + '<ul>' + ''.join('<li><strong>' + escape(o['text']) + ':</strong> ' + escape(o['feedback']) + '</li>' for o in q['options']) + '</ul><p>' + link(q['sourceOrDerivation'], 'Review the reference') + '</p></div></details></section>')
    parts += [heading('misconceptions', '4. Common misconceptions'), '<ul>' + ''.join('<li>' + escape(x) + '</li>' for x in content['misconceptions']) + '</ul>', heading('recall', '5. Self-check and next step'), paragraphs([content['recall']])]
    if content['video']:
        parts.append('<p>Optional video: ' + link(content['video']['companionPath'], 'Video companion') + ' · ' + link(content['video']['transcriptPath'], 'Transcript') + '</p>')
    parts.append('<details class="poker-details"><summary>Optional references</summary><ul>' + ''.join('<li>' + link(p, p.rstrip('/').rsplit('/', 1)[-1].replace('-', ' ').capitalize()) + '</li>' for p in lesson['referencePaths']) + '</ul></details>')
    index = catalog['lessons'].index(lesson)
    previous = catalog['lessons'][index-1] if index else None
    following = catalog['lessons'][index+1] if index+1 < len(catalog['lessons']) else None
    next_href = location(following) if following and following['status'] == 'pilot' else '#course-first-pass-title'
    next_label = 'Next: ' + following['title'] if following and following['status'] == 'pilot' else 'Continue to the existing short lesson'
    prev_href = location(previous) if previous and previous['status'] == 'pilot' else HOME + '#beginner-practice'
    parts += [progress_renderer(lesson) if progress_renderer else '<p>Expanded-lesson completion is not saved yet. The Study Desk records the existing six-stage marks only. No answers are submitted.</p>',
              '<nav class="link-row pf-lesson-next" aria-label="Continue the expanded course">' + link(next_href, next_label, 'button') + link(prev_href, 'Previous lesson or course map') + link(DESK, 'Open Study Desk') + '</nav>',
              '<p class="editorial-note">Poker Foundations by Nolan Kido. Draft pilot, prepared with AI assistance; teaching review pending. All examples use fictional counters. Study away from play.</p></section>']
    return '\n'.join(parts)


def decorate(page, body, root, card_renderer, progress_renderer=None):
    if page['path'] not in LEGACY:
        return body
    catalog, bank = load(root)
    selected = [x for x in catalog['lessons'] if x['status'] == 'pilot' and x['canonicalPath'] == page['path']]
    if not selected:
        return body
    require(body.count(MARKER) == 1 and 'id="course-first-pass-title"' in body, 'missing legacy first-pass insertion point')
    by_id = {c['id']: c for c in bank['lessons']}
    for x in selected:
        require(f'id="{x["anchor"]}"' not in body, 'duplicate pilot anchor')
    return body.replace(MARKER, '\n'.join(render(catalog, by_id[x['id']], card_renderer, progress_renderer) for x in selected) + '\n' + MARKER, 1)
