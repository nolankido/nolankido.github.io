"""Compact navigation for the course entrance, six lessons and final hand."""
from html import escape

from poker_course import LESSONS, ROUTE
from poker_final_hands import ROUTE as CHECKPOINT


def layout(template, path):
    steps = [(ROUTE, '', 'Course overview', 'Overview')]
    for number, (slug, title) in enumerate(LESSONS, 1):
        steps.append((f'/poker/{slug}/', '#course-first-pass-title', title,
                      f'Lesson {number} of {len(LESSONS)}'))
    steps.append((CHECKPOINT, '#course-hand', 'Finish with Hand A', 'Final hand'))
    current = next((step for step in steps if step[0] == path), None)
    if current is None:
        return template

    # Reuse the site's original navigation and its template substitutions.
    start = '<div class="site-bar">'
    end = '${section_nav}'
    if template.count(start) != 1 or template.count(end) != 1:
        raise ValueError('Expected one site bar and one section navigation slot')
    before, _, rest = template.partition(start)
    links, _, after = rest.partition(end)
    links = (start + links + end).replace('<header class="site-header">', '<div class="course-site-links">').replace('</header>', '</div>')

    items = []
    for index, (route, anchor, title, _) in enumerate(steps):
        marker = f'{index:02}' if 0 < index <= len(LESSONS) else ('End' if index else 'Start')
        name = f'<span>{marker}</span>{escape(title)}'
        item = (f'<strong aria-current="page">{name}</strong>' if route == path else
                f'<a href="{route}{anchor}">{name}</a>')
        items.append(f'<li>{item}</li>')

    position = current[3]
    if path not in (ROUTE, CHECKPOINT):
        position += f'<span> · {escape(current[2])}</span>'
    return (before + '<header class="site-header course-mast"><div class="shell course-mast-row">'
            f'<a class="course-home" href="{ROUTE}"><span class="brand-mark" aria-hidden="true">NK</span>'
            'Poker Foundations</a>'
            f'<span class="course-location">{position}</span>'
            '<button type="button" popovertarget="course-menu">Menu</button></div>'
            '<div id="course-menu" popover>'
            '<div class="course-menu-title"><strong>Poker Foundations</strong>'
            '<button type="button" popovertarget="course-menu" popovertargetaction="hide" autofocus>Close</button></div>'
            '<nav aria-label="Course map"><ol>' + ''.join(items) + '</ol></nav>'
            + links + '</div></header>' + after)
