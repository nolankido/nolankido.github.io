"""Optional native recall feedback for the expanded draft lessons."""
from html import escape


def validate(points):
    """Require a short, distinct set of authored model-response points."""
    if (not isinstance(points, list) or not 2 <= len(points) <= 4
            or not all(isinstance(p, str) and p.strip() and not any(ord(c) < 32 for c in p)
                       for p in points)):
        raise ValueError('Poker Foundations: invalid recall feedback')
    if len({' '.join(p.split()).casefold() for p in points}) != len(points):
        raise ValueError('Poker Foundations: duplicate recall feedback')
    return points


def render(points):
    validate(points)
    return ('<details class="poker-details pf-recall-check"><summary>Compare your recall</summary>'
            '<div><p>Explain your answer first, then compare it with these points. '
            'If a point is unclear, revisit the relevant example before continuing. '
            'No score or completion mark is recorded here.</p><ul>'
            + ''.join('<li>' + escape(p) + '</li>' for p in points)
            + '</ul></div></details>')
