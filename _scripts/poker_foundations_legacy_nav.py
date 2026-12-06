"""Keep original six-stage navigation on its own native fragment targets."""
from html.parser import HTMLParser
import re

FIRST = '#course-first-pass-title'
MAP = '/poker/free-poker-learning-path/#beginner-practice'
HOME = MAP.split('#')[0]
CHECKPOINT = '/poker/beginner-checkpoint/'
ROUTES = tuple('/poker/' + slug + '/' for slug in (
    'first-decisions', 'starting-hand-decisions', 'first-flop-decisions',
    'turn-and-river-decisions', 'ranges-for-beginners', 'betting-with-a-purpose'))
REGIONS = {
    'entry': ('<div class="link-row course-entry-actions">', '</div>'),
    'map': ('<section id="beginner-practice" aria-labelledby="beginner-practice-heading">', '</section>'),
    'short': ('<nav class="course-lesson-next" aria-label="Continue from the short lesson">', '</nav>'),
    'stage': ('<nav aria-label="Continue the six-stage course">', '</nav>'),
    'menu': ('<nav aria-label="Beginner practice path">', '</nav>'),
}
HREF = re.compile(r'''(?<!\S)href\s*=\s*(["'])(.*?)\1''', re.I | re.S)


class Anchors(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.links, self.tags = [], []
        self.offsets = [0]
        for line in source.split('\n')[:-1]:
            self.offsets.append(self.offsets[-1] + len(line) + 1)
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        values = [v for k, v in attrs if k == 'href']
        if len(values) != 1 or values[0] is None:
            if values:
                raise ValueError('Ambiguous original navigation href')
            return
        value = values[0]
        self.links.append(value)
        line, col = self.getpos()
        self.tags.append((self.offsets[line-1] + col, self.get_starttag_text(), value))


def destination(href, routes):
    if href in routes:
        return href + FIRST
    if href == HOME:
        return MAP
    return href


def pin_links(source, routes):
    """Rewrite only actual bare local anchor hrefs; preserve other HTML bytes."""
    edits = []
    for pos, raw, value in Anchors(source).tags:
        target = destination(value, routes)
        if target == value:
            continue
        matches = list(HREF.finditer(raw))
        if len(matches) != 1 or matches[0].group(2) != value:
            raise ValueError('Review unexpected original navigation attribute')
        m = matches[0]
        edits.append((pos+m.start(2), pos+m.end(2), target))
    for start, end, target in reversed(edits):
        source = source[:start] + target + source[end:]
    return source


def pin_card_basics(source, routes):
    """Pin the three original lesson-start controls without altering exercises."""
    first = routes[0]
    label = 'Begin lesson 1</a>'
    starts = [(pos, raw, value) for pos, raw, value in Anchors(source).tags
              if value in routes or value == HOME]
    if (len(starts) != 3 or source.count('>'+label) != 3
            or any(value != first or not source.startswith(label, pos+len(raw))
                   for pos, raw, value in starts)):
        raise ValueError('Unexpected original card-basics start links')
    for pos, raw, _ in reversed(starts):
        end = pos + len(raw) + len(label)
        source = (source[:pos] + pin_links(raw, routes) + 'Begin original lesson 1</a>'
                  + source[end:])
    return source


def pin_practice_references(source, routes):
    """Change only the six worked-example links to the original full articles."""
    label = 'Read the full stage explanation</a>'
    links = [(pos, raw, value) for pos, raw, value in Anchors(source).tags
             if value in routes or source.startswith(label, pos+len(raw))]
    if (tuple(value for _, _, value in links) != tuple(routes)
            or source.count('>'+label) != len(routes)
            or any(not source.startswith(label, pos+len(raw)) for pos, raw, _ in links)):
        raise ValueError('Unexpected original practice reference links')
    edits = []
    for pos, raw, value in links:
        matches = list(HREF.finditer(raw))
        if len(matches) != 1 or matches[0].group(2) != value:
            raise ValueError('Ambiguous original practice reference href')
        match = matches[0]
        edits.append((pos+match.end(2), '#lesson-reference'))
    for pos, suffix in reversed(edits):
        source = source[:pos] + suffix + source[pos:]
    return source


def practice_fragment(root):
    """Share the exact adapted original practice renderer with build and audit."""
    import poker_practice
    return pin_practice_references(poker_practice.render(root), ROUTES)


def pin_syllabus(source, routes):
    """Keep the homepage's original six-stage syllabus on the short lessons."""
    if (not source.startswith('<ol class="poker-foundations-syllabus">')
            or not source.endswith('</ol>')
            or Anchors(source).links != list(routes)):
        raise ValueError('Unexpected original homepage syllabus')
    return pin_links(source, routes)


def syllabus_fragment(root):
    """Adapt the unchanged original syllabus renderer for the shared pages."""
    import poker_course
    return pin_syllabus(poker_course.syllabus(root), ROUTES)


def region(source, name):
    opener, closer = REGIONS[name]
    if source.count(opener) != 1:
        raise ValueError('Missing or ambiguous original navigation: ' + name)
    start = source.index(opener)
    end = source.find(closer, start+len(opener))
    if end < 0:
        raise ValueError('Unclosed original navigation: ' + name)
    return start, end+len(closer)


def pin_region(source, name, routes):
    start, end = region(source, name)
    return source[:start] + pin_links(source[start:end], routes) + source[end:]


def pin_lesson(source, routes):
    for name in ('short', 'stage'):
        source = pin_region(source, name, routes)
    return source


def issues(source, route, ordered_routes):
    """Require the exact original navigation destinations on shared pages.

    Other reference and expanded-course links remain outside this contract.
    This source check complements real browser navigation tests.
    """
    expected = {}
    if route == HOME:
        expected['entry'] = [ordered_routes[0]+'#pf-l01', ordered_routes[0]+FIRST,
                             '#pf-dashboard', '/poker/study/#course-progress', '#card-basics']
    elif route in ordered_routes:
        i = ordered_routes.index(route)
        next_href = ordered_routes[i+1]+FIRST if i+1 < len(ordered_routes) else CHECKPOINT
        prev_href = ordered_routes[i-1]+FIRST if i else MAP
        expected['short'] = [next_href, '#lesson-reference']
        expected['stage'] = [next_href, prev_href, MAP]
        expected['menu'] = [r+FIRST for r in ordered_routes if r != route] + [
            MAP, '/downloads/poker-beginner-study-card.txt', '/poker/study/#course-progress']
    problems = []
    if route == HOME:
        try:
            start, end = region(source, 'map')
            links = Anchors(source[start:end]).links
            actual = [h for h in links if h in ordered_routes or h in [r+FIRST for r in ordered_routes]]
            if actual != [ordered_routes[0]+FIRST] + [r+FIRST for r in ordered_routes]:
                problems.append('original navigation destination mismatch: map')
        except ValueError as exc:
            problems.append(str(exc))
    for name, links in expected.items():
        try:
            start, end = region(source, name)
            actual = Anchors(source[start:end]).links
            if actual != links:
                problems.append('original navigation destination mismatch: ' + name)
        except ValueError as exc:
            problems.append(str(exc))
    return problems
