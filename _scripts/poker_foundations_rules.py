"""Small, deterministic Hold'em teaching rules. No UI, solver, IO or strategy advice."""
from fractions import Fraction
from itertools import combinations
from math import comb
import re

MAX_CHIPS = (1 << 53) - 1  # Safe integer boundary for future browser consumers.
CARD = re.compile(r'[2-9TJQKA][cdhs]\Z')
RANKS = '23456789TJQKA'


def require(ok, message):
    if not ok:
        raise ValueError('Poker Foundations rules: ' + message)


def chips(value, minimum=0):
    require(type(value) is int and minimum <= value <= MAX_CHIPS, 'invalid chip count')
    return value


def card_list(values, lengths):
    require(isinstance(values, (list, tuple)) and len(values) in lengths, 'invalid card count')
    require(all(isinstance(c, str) and CARD.fullmatch(c) for c in values), 'invalid card')
    require(len(set(values)) == len(values), 'duplicate physical card')
    return tuple(values)


def deal(holdings, board):
    """Validate a fictional complete-information deal. No hidden-card inference."""
    require(isinstance(holdings, (list, tuple)) and 2 <= len(holdings) <= 10, 'invalid seat count')
    hands = tuple(card_list(h, {2}) for h in holdings)
    shared = card_list(board, {0, 3, 4, 5})
    cards = tuple(c for h in hands for c in h) + shared
    require(len(set(cards)) == len(cards), 'card used in multiple locations')
    return hands, shared


def five_rank(cards):
    """Lexicographic category/kickers: high card 0 through straight flush 8."""
    hand = card_list(cards, {5})
    ranks = sorted((RANKS.index(c[0]) + 2 for c in hand), reverse=True)
    groups = sorted(((ranks.count(r), r) for r in set(ranks)), reverse=True)
    values = tuple(r for _, r in groups)
    flush = len({c[1] for c in hand}) == 1
    straight = 0
    if len(groups) == 5:
        if ranks[0] - ranks[-1] == 4:
            straight = ranks[0]
        elif ranks == [14, 5, 4, 3, 2]:
            straight = 5
    if flush and straight:
        return (8, straight)
    if groups[0][0] == 4:
        return (7, *values)
    if groups[0][0] == 3 and groups[1][0] == 2:
        return (6, *values)
    if flush:
        return (5, *ranks)
    if straight:
        return (4, straight)
    if groups[0][0] == 3:
        return (3, *values)
    if groups[0][0] == groups[1][0] == 2:
        return (2, *values)
    if groups[0][0] == 2:
        return (1, *values)
    return (0, *ranks)


def best_five(cards):
    """Return rank and all equally optimal physical five-card subsets."""
    cards = tuple(sorted(card_list(cards, {5, 6, 7})))
    scored = [(five_rank(h), h) for h in combinations(cards, 5)]
    best = max(r for r, _ in scored)
    return best, tuple(h for r, h in scored if r == best)


def showdown(hero, opponent, board):
    hands, board = deal([hero, opponent], board)
    require(len(board) == 5, 'showdown requires complete board')
    a, b = (best_five(h + board)[0] for h in hands)
    return 'a' if a > b else 'b' if b > a else 'split'


def call_cost(wager, paid, stack):
    """Current street only, capped by remaining stack. Does not decide legality."""
    wager, paid, stack = chips(wager), chips(paid), chips(stack)
    require(paid <= wager, 'payment exceeds current wager')
    return min(wager - paid, stack)


def minimum_full_raise_to(wager, last_full_increment, min_bet):
    """Amount, not permission to raise. Ordinary full raise; no reopen engine."""
    wager, increment, minimum = chips(wager), chips(last_full_increment, 1), chips(min_bet, 1)
    require(increment >= minimum and (wager == 0 or wager >= minimum), 'unsupported incomplete opening wager')
    require((wager == 0 and increment == minimum) or (wager > 0 and increment <= wager), 'inconsistent raise increment')
    return chips(wager + increment if wager else minimum, 1)


def pot_odds(pot_before_call, call):
    """Pot already includes opponent wager; no future betting or fees."""
    pot, cost = chips(pot_before_call), chips(call)
    final = chips(pot + cost, 1)
    return Fraction(cost, final)


def call_ev(equity, pot_before_call, call):
    """Expected chip change relative to folding, under stated simple model."""
    require(type(equity) in {int, Fraction} and 0 <= equity <= 1, 'equity must be exact and in [0,1]')
    pot, cost = chips(pot_before_call), chips(call)
    return equity * chips(pot + cost, 1) - cost


def fixed_outs(unseen, outs, draws):
    """At least one fixed target hit, uniform sampling without replacement; not equity."""
    require(type(unseen) is type(outs) is type(draws) is int and 1 <= unseen <= 52 and 0 <= outs <= unseen and draws in {1, 2} and draws <= unseen, 'invalid fixed-outs inputs')
    return 1 - Fraction(comb(unseen - outs, draws), comb(unseen, draws))


def starting_combos(kind):
    require(kind in {'pair', 'suited', 'offsuit', 'all'}, 'unknown unblocked combination type')
    return {'pair': 6, 'suited': 4, 'offsuit': 12, 'all': comb(52, 2)}[kind]


def initial_order(seats, button, street, can_act):
    """Clockwise initial order for dealt seats with standard two blinds; no straddles."""
    require(isinstance(seats, (list, tuple)) and 2 <= len(seats) <= 10 and all(isinstance(x, str) and x for x in seats) and len(set(seats)) == len(seats), 'invalid seat order')
    require(button in seats and street in {'preflop', 'flop', 'turn', 'river'}, 'invalid button/street')
    require(isinstance(can_act, (set, list, tuple)) and set(can_act) <= set(seats), 'invalid acting seats')
    start = (seats.index(button) + (0 if len(seats) == 2 else 3)) % len(seats) if street == 'preflop' else (seats.index(button) + 1) % len(seats)
    return tuple(seats[(start + i) % len(seats)] for i in range(len(seats)) if seats[(start + i) % len(seats)] in can_act)


def pot_layers(contributions, folded=()):
    """Matched integer contributions; return pot eligibility and uncalled excess.

    At showdown accounting only: no award, odd-chip, ante or reopening policy.
    Folded contributions remain in pots; no layer may lack an eligible player.
    """
    require(isinstance(contributions, dict) and 2 <= len(contributions) <= 10 and all(isinstance(s, str) and s for s in contributions), 'invalid contributors')
    require(isinstance(folded, (set, list, tuple)) and set(folded) <= set(contributions), 'unknown folded seat')
    for value in contributions.values():
        chips(value)
    chips(sum(contributions.values()), 1)
    pots, refunds, previous = [], {}, 0
    for level in sorted(set(contributions.values()) - {0}):
        participants = tuple(s for s, v in contributions.items() if v >= level)
        amount = (level - previous) * len(participants)
        eligible = tuple(s for s in participants if s not in folded)
        require(bool(eligible), 'no eligible player for contribution layer')
        if len(participants) == 1:
            refunds[participants[0]] = amount
        elif pots and pots[-1]['eligible'] == eligible:
            # A folded-only boundary does not create a separately eligible pot.
            pots[-1]['amount'] += amount
        else:
            pots.append({'amount': amount, 'eligible': eligible})
        previous = level
    require(sum(p['amount'] for p in pots) + sum(refunds.values()) == sum(contributions.values()), 'chip conservation failure')
    return {'pots': pots, 'refunds': refunds}


def question_contract(scenario):
    """Typed rules questions supported by the expanded lesson renderer."""
    require(isinstance(scenario, dict), 'invalid scenario')
    kind = scenario.get('kind')
    if kind == 'fold-winner':
        require(set(scenario) == {'kind', 'pot', 'remaining'}, 'invalid fold fields')
        chips(scenario['pot'], 1)
        require(scenario['remaining'] in {'a', 'b'}, 'invalid remaining player')
        return scenario['remaining'], {'a', 'b', 'split'}
    if kind in {'shared-cards', 'showdown'}:
        require(set(scenario) == {'kind', 'hero', 'opponent', 'board'}, 'invalid deal fields')
        _, board = deal([scenario['hero'], scenario['opponent']], scenario['board'])
        require(len(board) in {3, 4, 5}, 'question requires visible board')
        if kind == 'showdown':
            return showdown(scenario['hero'], scenario['opponent'], scenario['board']), {'a', 'b', 'split'}
        return 'board', {'hero', 'board', 'all'}
    from poker_foundations_table import KINDS, contract as table_contract
    if kind in KINDS:
        return table_contract(scenario)
    from poker_foundations_preflop import KINDS as preflop_kinds, contract as preflop_contract
    if kind in preflop_kinds:
        return preflop_contract(scenario)
    from poker_foundations_postflop import KINDS as postflop_kinds, contract as postflop_contract
    if kind in postflop_kinds:
        return postflop_contract(scenario)
    from poker_foundations_math import KINDS as math_kinds, contract as math_contract
    if kind in math_kinds:
        return math_contract(scenario)
    from poker_foundations_capstone import KINDS as capstone_kinds, contract as capstone_contract
    if kind in capstone_kinds:
        return capstone_contract(scenario)
    from poker_foundations_basics import contract
    return contract(scenario)
