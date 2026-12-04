"""Render one validated lesson-page batch and guard the native question contract."""
from collections import Counter
from html import escape
from html.parser import HTMLParser


def require(ok, message):
    if not ok:
        raise ValueError('Poker Foundations: ' + message)


class IDs(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        ident = dict(attrs).get('id')
        if ident is not None:
            self.ids.append(ident)


class LessonMarkup(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.lessons = []
        self.attempts = []
        self.feedback = []
        self.sections = []
        self.details = []
        self.summary = None
        self.feed(markup)
        self.close()
        require(not self.sections and not self.details and self.summary is None,
                'unclosed expanded lesson markup')

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set(a.get('class', '').split())
        ident = a.get('id')
        if ident is not None:
            self.ids.append(ident)
        require(tag not in {'script', 'iframe'}, 'expanded lesson must use native disclosures')
        if tag == 'section':
            lesson = a.get('data-lesson-id')
            if lesson is not None:
                require(not any(l for l, _ in self.sections), 'nested expanded lesson')
                self.lessons.append((lesson, ident))
            attempt = ident if 'pf-attempt' in classes else None
            if 'pf-attempt' in classes:
                owner = next((l for l, _ in reversed(self.sections) if l), None)
                require(owner is not None and attempt is not None, 'question outside expanded lesson')
                require(not any(q for _, q in self.sections), 'nested question')
                self.attempts.append((owner, attempt, 'pf-extra-practice' in self.details))
            self.sections.append((lesson, attempt))
        elif tag == 'details':
            require('open' not in a, 'expanded lesson disclosure starts open')
            self.details.append('pf-extra-practice' if 'pf-extra-practice' in classes else 'details')
        elif tag == 'summary':
            require(self.details and self.summary is None, 'summary outside a disclosure')
            self.summary = []

    def handle_data(self, data):
        if self.summary is not None:
            self.summary.append(data)

    def handle_endtag(self, tag):
        if tag == 'section':
            require(bool(self.sections), 'unmatched expanded section')
            self.sections.pop()
        elif tag == 'details':
            require(bool(self.details) and self.summary is None, 'unmatched expanded disclosure')
            self.details.pop()
        elif tag == 'summary':
            require(self.summary is not None, 'unmatched expanded summary')
            label = ' '.join(''.join(self.summary).split())
            if label == 'Check your explanation':
                owner = next((q for _, q in reversed(self.sections) if q), None)
                require(owner is not None, 'answer feedback outside a question')
                self.feedback.append(owner)
            self.summary = None


def validate_fragment(fragment, original_ids, selected, core_questions):
    parsed = LessonMarkup(fragment)
    require(len(parsed.ids) == len(set(parsed.ids)), 'duplicate generated lesson or question anchor')
    require(not set(parsed.ids).intersection(original_ids), 'expanded anchor collides with original page')
    expected_lessons = [(l['id'], l['anchor']) for l in selected]
    expected_attempts = []
    for lesson in selected:
        core = min(core_questions.get(lesson['id'], 2), len(lesson['practiceIds']))
        expected_attempts.extend((lesson['id'], lesson['anchor']+'-'+q.replace('.', '-'), i>=core)
                                 for i, q in enumerate(lesson['practiceIds']))
    require(parsed.lessons == expected_lessons, 'expanded lesson roster or order mismatch')
    require(parsed.attempts == expected_attempts, 'question roster, order or optional practice mismatch')
    require(Counter(parsed.feedback) == Counter(q for _, q, _ in expected_attempts),
            'each expanded question requires one closed native answer disclosure')


def route_index(catalog, selected):
    """A visible native entry point for the two learning paths on a shared page."""
    require(bool(selected), 'page index needs an expanded lesson')
    modules = {m['id']: m['title'] for m in catalog['modules']}
    require(len({l['anchor'] for l in selected}) == len(selected), 'duplicate page index lesson')
    require(all(l['status'] == 'pilot' and l['moduleId'] in modules for l in selected),
            'invalid page index lesson')
    require(len({l['canonicalPath'] for l in selected}) == 1, 'page index spans multiple routes')
    rows = []
    for lesson in selected:
        target = escape(lesson['anchor'], quote=True)
        label = escape(lesson['id'] + ': ' + lesson['title'])
        module = escape(modules[lesson['moduleId']])
        rows.append(f'<li><a href="#{target}">{label}</a> <span class="small-copy">({module})</span></li>')
    return ('<nav class="viewer-example pf-page-paths" id="pf-page-paths" aria-labelledby="pf-page-paths-title">'
            '<h2 id="pf-page-paths-title" tabindex="-1">Choose your learning path on this page</h2>'
            '<p><strong>Original six-stage course:</strong> <a href="#course-first-pass-title">Jump to the original short lesson</a>. '
            'This is the shorter route through the basics.</p>'
            '<p><strong>Expanded draft course:</strong> Choose a lesson below, or '
            '<a href="/poker/free-poker-learning-path/#pf-dashboard">open the full learning dashboard</a> '
            'to follow the expanded lessons in order. Teaching review remains pending.</p>'
            '<ul>' + ''.join(rows) + '</ul></nav>')


def decorate_page(page, body, root, card_renderer, *, legacy_routes, marker, core_questions,
                  load, render, progress_renderer=None, progress_factory=None):
    """One validated snapshot per page, with optional progress factory built once."""
    if page['path'] not in legacy_routes:
        return body
    catalog, bank = load(root)
    selected = [l for l in catalog['lessons'] if l['status']=='pilot' and l['canonicalPath']==page['path']]
    if not selected:
        return body
    original_ids = IDs(body).ids
    require(body.count(marker)==1 and original_ids.count('course-first-pass-title')==1,
            'missing or ambiguous legacy first-pass insertion point')
    require(not {l['anchor'] for l in selected}.intersection(original_ids), 'duplicate pilot anchor')
    require(progress_renderer is None or progress_factory is None, 'conflicting progress renderers')
    if progress_factory is not None:
        progress_renderer = progress_factory(catalog)
    by_id = {c['id']:c for c in bank['lessons']}
    fragment = route_index(catalog, selected) + '\n' + '\n'.join(
        render(catalog, by_id[l['id']], card_renderer, progress_renderer) for l in selected)
    validate_fragment(fragment, original_ids, selected, core_questions)
    return body.replace(marker, fragment+'\n'+marker, 1)
