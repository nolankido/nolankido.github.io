"""P04: bounded standard Hold'em position and initial action-order exercises."""
import json
from pathlib import Path
from hashlib import sha256
from html import escape
import poker_foundations_rules as rules
from poker_foundations_table import POSITION

ROUTE = '/poker/free-poker-learning-path/'
DATA = '_source/poker/foundations-position-trainer.json'
JS = 'assets/poker-foundations-position-trainer.js'
CSS = 'assets/poker-foundations-position-trainer.css'
STATES = ('active', 'folded', 'all-in')
STREETS = ('preflop', 'flop', 'turn', 'river')


def require(ok, message):
    if not ok:
        raise ValueError('Position trainer: ' + message)


def table_state(seats, button, street, states):
    """Opening order only; not a live betting engine.

    Postflop states describe a settled previous street. Preflop states permit
    only forced all-in blinds, with at least two players able to act.
    """
    require(type(seats) is list and len(seats) in POSITION and
            seats == list('ABCDEFGHI'[:len(seats)]), 'clockwise dealt seat roster')
    require(type(button) is str and button in seats, 'button must be a dealt seat')
    require(type(street) is str and street in STREETS, 'unknown street')
    require(type(states) is list and len(states) == len(seats) and
            all(type(x) is str and x in STATES for x in states), 'invalid seat states')
    require(sum(s != 'folded' for s in states) >= 2, 'hand already ended by folds')
    n = len(seats)
    b = seats.index(button)
    positions = {seat: POSITION[n][(i-b) % n] for i, seat in enumerate(seats)}
    sb = seats[(b+(0 if n == 2 else 1)) % n]
    bb = seats[(b+(1 if n == 2 else 2)) % n]
    active = [seat for seat, state in zip(seats, states) if state == 'active']
    if street == 'preflop':
        require('folded' not in states and all(state != 'all-in' or seat in (sb, bb)
                for seat, state in zip(seats, states)), 'preflop state must precede voluntary action')
        require(len(active) >= 2, 'preflop with fewer than two active seats needs wager accounting')
    order = list(rules.initial_order(seats, button, street, active)) if len(active) >= 2 else []
    return {'sb': sb, 'bb': bb, 'positions': positions, 'order': order}


def validate(data):
    require(type(data) is dict and set(data) == {'version', 'cases'} and
            type(data['version']) is int and data['version'] == 1, 'data schema')
    require(type(data['cases']) is list and len(data['cases']) == 18, 'case count')
    keys = set()
    counts = {2: 0, 6: 0, 9: 0}
    for i, c in enumerate(data['cases'], 1):
        require(type(c) is dict and set(c) == {'id','seats','button','street','states','expected'} and
                c['id'] == f'position-{i:02}', 'case identity')
        m = table_state(c['seats'], c['button'], c['street'], c['states'])
        require(type(c['expected']) is dict and c['expected'] ==
                {k: m[k] for k in ('sb','bb','order')}, 'expected roles or order mismatch')
        key = (len(c['seats']), c['button'], c['street'], tuple(c['states']))
        require(key not in keys, 'duplicate case')
        keys.add(key)
        counts[len(c['seats'])] += 1
    require(counts == {2:6,6:6,9:6}, 'six cases per table size required')
    return data


def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))


# Clockwise physical placements; labels A onward are not poker position names.
LAYOUT = {2: [(2,1),(2,3)],
          6: [(1,1),(2,1),(3,1),(3,3),(2,3),(1,3)],
          9: [(1,1),(2,1),(3,1),(4,1),(4,2),(4,3),(3,3),(2,3),(1,3)]}
ABBR = {'active':'Ready','folded':'Folded','all-in':'All-in'}


def diagram(c):
    n = len(c['seats'])
    cells = []
    for seat, state, (col,row) in zip(c['seats'], c['states'], LAYOUT[n]):
        cells.append(f'<span class="pfpos-seat pfpos-col-{col} pfpos-row-{row}"><strong>{seat}</strong>'
                     + ('<span>BTN</span>' if seat == c['button'] else '')
                     + '<span>'+ABBR[state]+'</span></span>')
    return (f'<div class="pfpos-table pfpos-size-{n}" aria-hidden="true">'
            + ''.join(cells) + '</div>')


def seat_list(c):
    return '<p><strong>Clockwise dealt seats (A onward)</strong></p><ol class="pfpos-roster">' + ''.join(
        '<li>Seat '+s+(' (button)' if s == c['button'] else '')+': '+state+'</li>'
        for s,state in zip(c['seats'],c['states']))+'</ol>'


def selector(label, key, seats, order=False):
    options = ''.join(f'<option value="{s}">Seat {s}</option>' for s in seats)
    if order:
        options += '<option value="none">No new betting round</option>'
    return f'<label>{label}<select data-pfpos-{key}><option value="">Choose an answer</option>{options}</select></label>'


def explanation(c, m):
    names = ', '.join(f'{s}: {p}' for s,p in m['positions'].items())
    if c['street'] == 'preflop':
        text = ('Heads-up, the button posts the small blind and has the first preflop turn.'
                if len(c['seats']) == 2 else
                'Preflop starts clockwise after the original big blind, even if that blind is all-in.')
    else:
        text = 'On the flop, turn and river, the opening order starts clockwise after the original button.'
    if m['order']:
        text += ' Skip folded or all-in seats. The initial eligible order is: '+', '.join(m['order'])+'.'
    else:
        text += ' Fewer than two players can bet after the previous street is settled; there is no new betting round. Complete the remaining board if needed, then resolve showdown.'
    return ('<p><strong>Original small blind:</strong> '+m['sb']+
            '. <strong>Original big blind:</strong> '+m['bb']+'.</p><p>'+escape(text)+
            '</p><p><strong>Original positions:</strong> '+escape(names)+'.</p>')


def render_case(c):
    m = table_state(c['seats'],c['button'],c['street'],c['states'])
    payload = {'seats': c['seats'], 'sb':m['sb'], 'bb':m['bb'], 'order':m['order']}
    config = escape(json.dumps(payload,separators=(',',':')),quote=True)
    controls = ('<fieldset data-pfpos-controls hidden><legend>Identify the blinds and initial eligible order</legend>'
                +selector('Original small blind','sb',c['seats'])
                +selector('Original big blind','bb',c['seats'])
                +selector('First eligible turn','first',c['seats'],True)
                +selector('Last eligible turn in initial order','last',c['seats'],True)
                +'<div class="pfpos-actions"><button type="button" data-pfpos-check>Check answers</button>'
                '<button type="button" data-pfpos-reset>Clear answers</button></div>'
                '<p data-pfpos-status role="status" aria-live="polite" aria-atomic="true"></p></fieldset>')
    n = len(c['seats'])
    label = 'Heads-up' if n == 2 else str(n)+'-handed'
    return (f'<details class="poker-details pfpos-case" id="pf-{c["id"]}" data-pfpos-case data-pfpos-config="{config}">'
            f'<summary>{c["id"][-2:]}. {label}, {c["street"]}</summary><div>'
            '<p>Find the original blinds and the first and last eligible turns in the initial order, before any new action.</p>'
            +diagram(c)+seat_list(c)+controls+
            '<details class="poker-details" data-pfpos-answer><summary>Reveal the order and explanation</summary><div>'
            +explanation(c,m)+'<p>Review <a href="/poker/starting-hand-decisions/#pf-l06">L06: button and blinds</a> or '
            '<a href="/poker/starting-hand-decisions/#pf-l07">L07: positions and order</a>.</p></div></details></div></details>')


def render(root):
    return ('<section class="viewer-example pfpos" id="pf-position-trainer" aria-labelledby="pf-position-title">'
            '<h2 id="pf-position-title">Position and action-order trainer (P04)</h2>'
            '<p>Eighteen fixed, fictional tables: six heads-up, six six-handed and six nine-handed. Seats A onward run clockwise. '
            'BTN marks the original dealer button; the heads-up button is also the small blind. The diagram and text list both identify every seat and status.</p>'
            '<p>Use standard live-button, two-blind Hold’em without straddles or irregularities. Preflop examples precede voluntary action; '
            'an all-in blind may be skipped when at least two players can act. Later-street examples start after previous action settles. '
            'Folded and all-in seats keep their original position names but are skipped in the initial order. With fewer than two active players, '
            'there is no new postflop betting round. This does not determine a current call obligation, raise reopening or subsequent action.</p>'
            '<p>Positions follow this course’s six-max and nine-handed naming convention; other naming conventions exist. '
            'Use the native disclosures and answer on paper without JavaScript. No timer, score, account or wager. Draft teaching review pending.</p>'
            +''.join(render_case(c) for c in load(root)['cases'])+'</section>')


def head(page, root):
    if page['path'] != ROUTE:
        return ''
    root = Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
