"""Reviewed course-home additions; do not hide unknown anchors from old tests."""
from collections import Counter

REVIEW_TARGETS = ('beginner-next-step', 'beginner-next-step-heading',
                  'return-practice', 'return-practice-title')
HOME_ORDER = ('pf-dashboard', 'beginner-practice', 'beginner-next-step',
              'return-practice', 'course-finish', 'course-expansion-preview',
              'practice-tools', 'card-basics', 'first-hand-practice',
              'betting-rehearsal', 'how-to-use')
MENU_HREFS = (
    '#pf-hand-rankings', '#pf-best-five', '#card-basics',
    '#pf-position-trainer', '#pf-betting-simulator', '#pf-side-pot-simulator',
    '#pf-guided-table', '#pf-tournament-simulator', '#pf-starting-hand-explorer',
    '#pf-board-texture-trainer', '#pf-pot-odds-trainer', '#pf-equity-visualizer',
    '#pf-range-explorer', '#first-hand-practice', '#betting-rehearsal',
)
LEGACY_MENU_HREFS = frozenset(('#card-basics', '#first-hand-practice', '#betting-rehearsal'))

# Fixed, reviewed section and heading pairs from the twelve tool renderers.
SECTION_IDS = (
    ('pf-hand-rankings', 'pf-hand-rankings-title'),
    ('pf-best-five', 'pf-best-five-title'),
    ('pf-position-trainer', 'pf-position-title'),
    ('pf-betting-simulator', 'pf-betting-title'),
    ('pf-side-pot-simulator', 'pf-side-pot-title'),
    ('pf-guided-table', 'pf-guided-title'),
    ('pf-tournament-simulator', 'pf-tournament-title'),
    ('pf-starting-hand-explorer', 'pf-starting-explorer-title'),
    ('pf-board-texture-trainer', 'pf-board-trainer-title'),
    ('pf-pot-odds-trainer', 'pf-pot-odds-title'),
    ('pf-equity-visualizer', 'pf-equity-title'),
    ('pf-range-explorer', 'pf-range-title'),
)
CASE_COUNTS = (
    ('pfht-rank', 14), ('pfht-build', 12), ('pf-position', 18),
    ('pf-bet', 10), ('pf-pot', 10), ('pf-hand', 4), ('pf-start', 12),
    ('pf-board', 16), ('pf-odds', 8), ('pf-equity', 10), ('pf-range', 12),
)


def additions():
    ids = ['practice-tools', 'pf-dashboard', 'pf-dashboard-title',
           'course-expansion-preview', 'course-expansion-title', 'pf-mini-tournament']
    ids.extend(ident for pair in SECTION_IDS for ident in pair)
    ids.extend(f'{prefix}-{i:02}' for prefix, count in CASE_COUNTS
               for i in range(1, count+1))
    ids.extend(f'pfht-build-{i:02}-{card}' for i in range(1, 13) for card in range(7))
    return tuple(ids)


def expected_home_ids(legacy_ids):
    """Every predecessor ID plus exactly the authored additions, once each."""
    expected = Counter((*legacy_ids, *additions()))
    if any(count != 1 for count in expected.values()):
        raise ValueError('Duplicate reviewed course-home anchor')
    return expected


def check_menu(choices, ids):
    """Check exact menu order, unique native destinations and usable descriptions."""
    items = list(choices)
    if len(items) != len(MENU_HREFS) or any(item.tag != 'li' for item in items):
        raise ValueError('Unexpected optional course menu inventory')
    links = []
    for item in items:
        anchors, descriptions = list(item.iter('a')), list(item.iter('p'))
        if len(anchors) != 1 or len(descriptions) != 1:
            raise ValueError('Each practice choice needs one link and one description')
        href = anchors[0].get('href')
        if href not in MENU_HREFS or ids[href[1:]] != 1:
            raise ValueError('Missing, duplicate or unexpected optional practice target')
        if not ''.join(anchors[0].itertext()).strip():
            raise ValueError('Missing optional practice label')
        if len(' '.join(descriptions[0].itertext()).split()) < 5:
            raise ValueError('Missing useful optional practice description')
        if href in LEGACY_MENU_HREFS and len(' '.join(item.itertext()).split()) <= 20:
            raise ValueError('Original practice description became too short')
        links.append(href)
    if tuple(links) != MENU_HREFS:
        raise ValueError('Unexpected optional course menu order')
    return tuple(links)
