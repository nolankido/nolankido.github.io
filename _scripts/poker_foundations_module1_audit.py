"""Canonical scenario keys for validated Module 1 practice cases.

Only presentation permutations are normalized. This is not a semantic
similarity classifier and does not change the stored scenarios or answers.
"""
import json


def scenario_key(scenario):
    """Normalize equivalent card ordering, choice ordering and symmetric roles."""
    s = {k: v for k, v in scenario.items() if k != 'choices'}
    kind = s['kind']
    if kind in {'hand-category', 'rank-order'}:
        s['cards'] = sorted(s['cards'])
    elif kind == 'five-rank-compare':
        s['a'], s['b'] = sorted([sorted(s['a']), sorted(s['b'])])
    elif kind in {'showdown', 'deal-validity', 'shared-cards'}:
        s['hero'], s['opponent'] = sorted([sorted(s['hero']), sorted(s['opponent'])])
        if 'board' in s:
            s['board'] = sorted(s['board'])
    elif kind in {'best-five-choice', 'hole-count'}:
        s['hero'] = sorted(s['hero'])
        s['board'] = sorted(s['board'])
        if kind == 'best-five-choice':
            s['candidates'] = sorted(sorted(hand) for hand in s['candidates'])
    elif kind == 'board-street':
        s['board'] = sorted(s['board'])
    return json.dumps(s, sort_keys=True, separators=(',', ':'))
