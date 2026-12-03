"""Bounded preflop context questions. No solver outputs or universal action advice."""
from fractions import Fraction
from html import escape
import re
import poker_foundations_rules as rules

KINDS = {'hand-shape', 'rank-gaps', 'shared-high-card', 'relative-order',
         'prior-action', 'action-evidence', 'effective-stack', 'stack-to-pot',
         'preflop-call-price', 'missing-context', 'ace-straight-fit', 'stack-in-bb', 'fractional-spr'}
REASONING = {'action-evidence', 'missing-context'}
CONTEXT = {'position': 'Position and who remains to act',
           'action': 'Earlier betting action', 'stack': 'Effective stacks',
           'price': 'Additional call price', 'opponent': 'Opponent assumptions',
           'format': 'Game format and tournament context'}
ACE_FIT = {'wheel': 'Ace-low straight (A-2-3-4-5) only',
           'broadway': 'Ace-high straight (T-J-Q-K-A) only',
           'neither': 'Neither ace-containing straight'}
ACTIONS = {'unopened': 'Unopened', 'limped': 'Limped, no raise',
           'raised': 'One raise', 'reraised': 'At least two raises'}


def exact(s, fields):
    rules.require(isinstance(s, dict) and set(s) == set(fields.split()), 'invalid preflop fields')


def safe_label(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 160 and not any(ord(c) < 32 for c in value)


def history(actions):
    """Classify an explicitly supplied first-pass voluntary action prefix, not legality."""
    rules.require(isinstance(actions, list) and len(actions) <= 9, 'invalid preflop prefix')
    raises = limps = 0
    for action in actions:
        if action == 'fold':
            continue
        if action == 'limp':
            rules.require(raises == 0, 'limp after raise')
            limps += 1
        elif action == 'raise':
            rules.require(raises == 0, 'first raise already recorded')
            raises += 1
        elif action == 'reraise':
            rules.require(raises > 0, 'reraise before raise')
            raises += 1
        elif action == 'call':
            rules.require(raises > 0, 'call before raise must be labelled limp')
        else:
            raise ValueError('Unknown voluntary action')
    return 'reraised' if raises > 1 else 'raised' if raises else 'limped' if limps else 'unopened'


def number_options(s, answer):
    choices = s['choices']
    rules.require(isinstance(choices, list) and len(choices) == 3, 'three numeric options required')
    for v in choices:
        rules.chips(v)
    rules.require(len(set(choices)) == 3 and answer in choices, 'ambiguous or missing numeric answer')
    return str(answer), {str(v): str(v) for v in choices}


def evaluate(s):
    rules.require(isinstance(s, dict), 'invalid preflop scenario')
    kind = s.get('kind')
    if kind in {'hand-shape', 'rank-gaps'}:
        exact(s, 'kind cards')
        a, b = rules.card_list(s['cards'], {2})
        if kind == 'hand-shape':
            return ('pair' if a[0] == b[0] else 'suited' if a[1] == b[1] else 'offsuit',
                    {'pair': 'Pocket pair', 'suited': 'Suited non-pair', 'offsuit': 'Offsuit non-pair'})
        # Linear high-ace comparison only. Wheel possibility is taught separately.
        gap = abs(rules.RANKS.index(a[0])-rules.RANKS.index(b[0]))-1
        rules.require(0 <= gap <= 2 and 'A' not in (a[0], b[0]), 'unsupported gap exercise')
        return str(gap), {'0': 'No rank between them', '1': 'One rank between them', '2': 'Two ranks between them'}
    if kind == 'ace-straight-fit':
        exact(s, 'kind cards')
        a, b = rules.card_list(s['cards'], {2})
        ranks = {a[0], b[0]}
        rules.require(len(ranks) == 2 and 'A' in ranks, 'requires one ace and a different rank')
        other = next(iter(ranks - {'A'}))
        return ('wheel' if other in '2345' else 'broadway' if other in 'TJQK' else 'neither'), ACE_FIT
    if kind == 'shared-high-card':
        exact(s, 'kind hero opponent')
        hands, _ = rules.deal([s['hero'], s['opponent']], [])
        a, b = [sorted((rules.RANKS.index(c[0]) for c in h), reverse=True) for h in hands]
        rules.require(a[0] == b[0] and a[0] > a[1] and b[0] > b[1] and a[1] != b[1], 'requires same high rank and unequal kickers')
        return ('a' if a[1] > b[1] else 'b'), {'a': 'Player A', 'b': 'Player B'}
    if kind == 'relative-order':
        exact(s, 'kind seats button street active a b')
        rules.require(isinstance(s['seats'], list) and all(isinstance(x,str) and x in 'ABCDEFGHIJ' and len(x)==1 for x in s['seats']), 'invalid seat label')
        rules.require(isinstance(s['active'], list) and len(set(s['active'])) == len(s['active']) and s['a'] != s['b'] and {s['a'],s['b']} <= set(s['active']), 'invalid comparison seats')
        order = rules.initial_order(s['seats'], s['button'], s['street'], s['active'])
        return ('a' if order.index(s['a']) > order.index(s['b']) else 'b'), {'a': 'Player '+s['a'], 'b': 'Player '+s['b']}
    if kind in {'prior-action', 'action-evidence'}:
        exact(s, 'kind actions')
        state = history(s['actions'])
        if kind == 'prior-action':
            return state, ACTIONS
        rules.require(state in {'limped','raised','reraised'}, 'requires observed voluntary wager')
        return 'action', {'action': 'The recorded betting action occurred', 'cards': 'The exact private cards are known', 'frequency': 'The opponent range and its frequencies are known'}
    if kind == 'effective-stack':
        exact(s, 'kind hero opponents target choices')
        hero = rules.chips(s['hero'], 1)
        opp = s['opponents']
        rules.require(isinstance(opp,dict) and 1 <= len(opp) <= 8 and all(isinstance(x,str) and x in 'BCDEFGHIJ' and len(x)==1 for x in opp) and s['target'] in opp, 'invalid opponent comparison')
        for n in opp.values(): rules.chips(n,1)
        return number_options(s,min(hero,opp[s['target']]))
    if kind == 'stack-in-bb':
        exact(s, 'kind hero opponent blind choices')
        effective = min(rules.chips(s['hero'],1), rules.chips(s['opponent'],1))
        blind = rules.chips(s['blind'],1)
        rules.require(effective % blind == 0, 'integer big-blind exercise only')
        return number_options(s, effective // blind)
    if kind == 'fractional-spr':
        exact(s, 'kind hero opponent pot choices')
        ratio = Fraction(min(rules.chips(s['hero'],1), rules.chips(s['opponent'],1)), rules.chips(s['pot'],1))
        rules.require(ratio.denominator > 1, 'noninteger SPR exercise only')
        options = s['choices']
        rules.require(isinstance(options,list) and len(options) == 3 and all(
            isinstance(v,str) and re.fullmatch(r'[1-9][0-9]{0,15}(?:/[1-9][0-9]{0,15})?',v)
            for v in options), 'invalid fraction choices')
        for v in options:
            value = Fraction(v)
            rules.chips(value.numerator,1)
            rules.chips(value.denominator,1)
            rules.require(v == str(value), 'fraction choices must be canonical')
        expected = str(ratio)
        rules.require(len(set(options)) == 3 and expected in options, 'ambiguous or missing fraction answer')
        return expected, {v:v for v in options}
    if kind == 'stack-to-pot':
        exact(s, 'kind hero opponent pot choices')
        ratio = Fraction(min(rules.chips(s['hero'],1),rules.chips(s['opponent'],1)),rules.chips(s['pot'],1))
        rules.require(ratio.denominator==1, 'integer SPR exercise only')
        return number_options(s,ratio.numerator)
    if kind == 'preflop-call-price':
        exact(s, 'kind wager paid stack choices')
        rules.require(s['wager']>s['paid'], 'requires outstanding wager')
        return number_options(s,rules.call_cost(s['wager'],s['paid'],s['stack']))
    if kind == 'missing-context':
        exact(s, 'kind known')
        known = s['known']
        rules.require(isinstance(known,dict) and len(known)==len(CONTEXT)-1 and set(known)<=set(CONTEXT) and all(safe_label(v) for v in known.values()), 'requires exactly one missing checklist item')
        return next(iter(set(CONTEXT)-set(known))), CONTEXT
    raise ValueError('Unsupported preflop context question')


def contract(s):
    expected, labels = evaluate(s)
    return expected, set(labels)


def option_label(s, ident):
    return evaluate(s)[1][ident]


def claim_type(s):
    return 'reasoning' if s['kind'] in REASONING else 'mechanics'


def scenario_view(s, card_renderer, card_group):
    evaluate(s)
    k = s['kind']
    def para(t): return '<p>'+escape(t)+'</p>'
    if k in {'hand-shape','rank-gaps','ace-straight-fit'}:
        return '<div class="course-lesson-cards">'+card_group('Private cards',s['cards'],card_renderer)+'</div>'
    if k=='shared-high-card':
        return para('Both private hands are shown for this comparison, not a prediction of the winner.')+'<div class="course-lesson-cards">'+card_group('Player A',s['hero'],card_renderer)+card_group('Player B',s['opponent'],card_renderer)+'</div>'
    if k=='relative-order':
        return para('Clockwise seats: '+', '.join(s['seats'])+'. Button: '+s['button']+'. Street: '+s['street']+'. Able to act: '+', '.join(s['active'])+'. Compare '+s['a']+' and '+s['b']+' in the initial order.')
    if k in {'prior-action','action-evidence'}:
        return para('Earlier voluntary actions in order: '+(', '.join(s['actions']) if s['actions'] else 'none')+'. Forced blinds are excluded.')
    if k=='effective-stack':
        return para('Remaining stacks at the same instant: Player A '+str(s['hero'])+'; '+ '; '.join('Player '+x+' '+str(n) for x,n in s['opponents'].items())+' counters. Compare A with '+s['target']+'.')
    if k=='stack-in-bb':
        return para('Heads-up starting stacks: A '+str(s['hero'])+' counters; B '+str(s['opponent'])+' counters. Big blind: '+str(s['blind'])+' counters.')
    if k in {'stack-to-pot','fractional-spr'}:
        return para('Heads-up flop start: A has '+str(s['hero'])+' counters behind, B '+str(s['opponent'])+'; pot '+str(s['pot'])+'.')
    if k=='preflop-call-price':
        return para('Current total wager '+str(s['wager'])+'; you have paid '+str(s['paid'])+' on this round and have '+str(s['stack'])+' behind. All amounts in counters.')
    return '<dl>'+''.join('<dt>'+escape(CONTEXT[x])+'</dt><dd>'+escape(v)+'</dd>' for x,v in s['known'].items())+'</dl>'
