"""Typed Module 1 question contracts and native scenario displays.

Only deterministic standard Hold'em mechanics, not advice or a wagering engine.
"""
from html import escape
import re
from poker_foundations_rules import (RANKS, require, chips, card_list, deal,
                                     five_rank, best_five)

CATEGORIES = ('high-card', 'pair', 'two-pair', 'three-kind', 'straight',
              'flush', 'full-house', 'four-kind', 'straight-flush')
NAMES = dict(zip(CATEGORIES, ('High card', 'One pair', 'Two pair', 'Three of a kind',
                             'Straight', 'Flush', 'Full house', 'Four of a kind', 'Straight flush')))
SUITS = {'c':'Clubs', 'd':'Diamonds', 'h':'Hearts', 's':'Spades'}
RANK_NAMES = dict(zip(RANKS, 'Two Three Four Five Six Seven Eight Nine Ten Jack Queen King Ace'.split()))
STREETS = ('preflop', 'flop', 'turn', 'river', 'showdown')
KINDS = frozenset({'net-award', 'deck-count', 'card-suit', 'rank-order', 'deal-validity',
                   'hand-category', 'best-five-choice', 'hole-count', 'street-next', 'board-street',
                   'stack-ledger', 'card-code', 'five-rank-compare'})


def fields(s, keys):
    require(set(s) == set(keys.split()), 'unexpected Module 1 scenario fields')


def choices(values, allowed, answer):
    require(isinstance(values, list) and len(values) == 3 and all(type(v) is str for v in values)
            and len(set(values)) == 3 and set(values) <= set(allowed) and answer in values,
            'invalid or incomplete answer candidates')
    return answer, set(values)


def card_name(card):
    card_list([card], {1})
    return RANK_NAMES[card[0]] + ' of ' + SUITS[card[1]].lower()


def option_label(s, ident):
    """Canonical labels for mechanically derived option IDs; avoid text/ID drift."""
    k = s['kind']
    if k in {'net-award','deck-count','hole-count','stack-ledger','card-code'}:
        return str(ident)
    if k == 'five-rank-compare':
        return {'a':'Hand A','b':'Hand B','split':'Equal five-card rank'}[ident]
    if k == 'card-suit':
        return SUITS[ident]
    if k == 'rank-order':
        return {'a':card_name(s['cards'][0]), 'b':card_name(s['cards'][1]), 'tie':'Equal rank'}[ident]
    if k == 'deal-validity':
        return {'possible':'Possible in one standard deck', 'duplicate':'Impossible: repeated physical card'}[ident]
    if k == 'hand-category':
        return NAMES[ident]
    if k == 'best-five-choice':
        return ', '.join(card_name(c) for c in s['candidates']['abc'.index(ident)])
    return {'preflop':'Preflop', 'flop':'Flop', 'turn':'Turn', 'river':'River',
            'showdown':'Showdown', 'hand-over':'Hand ends without showdown'}[ident]


def contract(s):
    require(isinstance(s, dict), 'invalid Module 1 scenario')
    k = s.get('kind')
    if k == 'stack-ledger':
        fields(s,'kind start paid refund award ask choices')
        start,paid,refund,award=chips(s['start'],1),chips(s['paid']),chips(s['refund']),chips(s['award'])
        require(paid<=start and refund<=paid,'invalid contribution or return')
        end=chips(start-paid+refund+award)
        require(s['ask'] in ('change','end'),'unknown ledger output')
        ans=str(end-start if s['ask']=='change' else end)
        values=s['choices']
        require(type(values) is list and all(type(v) is str and re.fullmatch(r'(?:0|-?[1-9][0-9]{0,15})',v) and abs(int(v))<=((1<<53)-1) for v in values),'invalid signed integer choices')
        return choices(values,values,ans)
    if k == 'card-code':
        fields(s,'kind rank suit choices')
        require(type(s['rank']) is str and len(s['rank'])==1 and s['rank'] in RANKS and type(s['suit']) is str and s['suit'] in SUITS,'invalid rank or suit')
        options=card_list(s['choices'],{3})
        return choices(s['choices'],options,s['rank']+s['suit'])
    if k == 'five-rank-compare':
        fields(s,'kind a b')
        # These are separate illustrative hands, not one physical deal.
        a,b=five_rank(s['a']),five_rank(s['b'])
        return ('a' if a>b else 'b' if b>a else 'split'),{'a','b','split'}
    if k == 'net-award':
        fields(s, 'kind award paid choices')
        award, paid = chips(s['award'],1), chips(s['paid'])
        require(paid <= award, 'this gross award exercise assumes a winner with nonnegative net')
        ans = str(award-paid)
        require(isinstance(s['choices'], list) and all(type(v) is str and v.isascii() and v.isdecimal() and len(v)<=16 and str(int(v))==v and int(v)<=((1<<53)-1) for v in s['choices']), 'invalid numeric options')
        return choices(s['choices'],s['choices'],ans)
    if k == 'deck-count':
        fields(s,'kind unit choices')
        require(s['unit'] in {'cards','ranks','suits','cards-per-suit','cards-per-rank'}, 'unknown deck count')
        return choices(s['choices'],{'4','13','26','52'}, {'cards':'52','ranks':'13','suits':'4','cards-per-suit':'13','cards-per-rank':'4'}[s['unit']])
    if k == 'card-suit':
        fields(s,'kind card')
        card_list([s['card']],{1})
        return s['card'][1],set(SUITS)
    if k == 'rank-order':
        fields(s,'kind cards')
        a,b=card_list(s['cards'],{2})
        x,y=RANKS.index(a[0]),RANKS.index(b[0])
        return ('a' if x>y else 'b' if x<y else 'tie'),{'a','b','tie'}
    if k == 'deal-validity':
        fields(s,'kind hero opponent')
        a,b=card_list(s['hero'],{2}),card_list(s['opponent'],{2})
        return ('possible' if len(set(a+b))==4 else 'duplicate'),{'possible','duplicate'}
    if k == 'hand-category':
        fields(s,'kind cards choices')
        answer=CATEGORIES[five_rank(s['cards'])[0]]
        return choices(s['choices'], CATEGORIES, answer)
    if k in {'best-five-choice','hole-count'}:
        fields(s,'kind hero board candidates' if k=='best-five-choice' else 'kind hero board')
        hero=card_list(s['hero'],{2});board=card_list(s['board'],{5})
        pool=card_list(hero+board,{7});best, subsets=best_five(pool)
        if k=='hole-count':
            counts={len(set(h)&set(hero)) for h in subsets}
            require(len(counts)==1,'optimal sets use different hole-card counts')
            return str(next(iter(counts))),{'0','1','2'}
        candidates=s['candidates']
        require(isinstance(candidates,list) and len(candidates)==3,'expected three five-card candidates')
        candidates=[card_list(h,{5}) for h in candidates]
        require(all(set(h)<=set(pool) for h in candidates) and len({frozenset(h) for h in candidates})==3,'invalid candidate card selection')
        winners=[i for i,h in enumerate(candidates) if five_rank(h)==best]
        require(len(winners)==1,'single-choice requires exactly one displayed optimal candidate')
        return 'abc'[winners[0]],{'a','b','c'}
    if k=='board-street':
        fields(s,'kind board choices')
        n=len(card_list(s['board'],{0,3,4,5}))
        return choices(s['choices'],STREETS[:4],{0:'preflop',3:'flop',4:'turn',5:'river'}[n])
    if k=='street-next':
        fields(s,'kind street remaining choices')
        require(s['street'] in STREETS[:4] and type(s['remaining']) is int and 1<=s['remaining']<=10,'invalid round state')
        answer='hand-over' if s['remaining']==1 else STREETS[STREETS.index(s['street'])+1]
        return choices(s['choices'],STREETS[1:]+('hand-over',),answer)
    raise ValueError('Unsupported Module 1 scenario')


def scenario_view(s, card_renderer, group):
    contract(s)
    k=s['kind']
    if k=='stack-ledger':
        return f'<p>Starting stack: {s["start"]:,}; counters paid: {s["paid"]:,}; uncalled return: {s["refund"]:,}; gross award: {s["award"]:,}.</p>'
    if k=='card-code':
        return '<p>Rank: '+escape(RANK_NAMES[s['rank']])+'. Suit: '+escape(SUITS[s['suit']])+'.</p>'
    if k=='five-rank-compare':
        return '<figure class="pf-table"><figcaption>Two independent five-card illustrations, not a single deal.</figcaption><div class="course-lesson-cards">'+group('Hand A',s['a'],card_renderer)+group('Hand B',s['b'],card_renderer)+'</div></figure>'
    if k=='deck-count':
        return '<p>Standard deck, without jokers.</p>'
    if k=='net-award':
        return f'<p>Gross award: {s["award"]:,} counters. Your contribution: {s["paid"]:,} counters.</p>'
    if k=='street-next':
        return f'<p>Current street: {escape(s["street"].capitalize())}. Remaining players: {s["remaining"]}. Assume all required actions are finished.</p>'
    if k=='board-street':
        return group('Shared board',s['board'],card_renderer) if s['board'] else '<p>No community cards have been dealt.</p>'
    if k=='card-suit':
        return group('Card to identify',[s['card']],card_renderer)
    if k in {'rank-order','hand-category'}:
        return group('Cards to compare' if k=='rank-order' else 'Five-card hand',s['cards'],card_renderer)
    if k=='deal-validity':
        return '<figure class="pf-table"><figcaption>Proposed deal: inspect for a repeated physical card.</figcaption><div class="course-lesson-cards">'+group('Player A private cards',s['hero'],card_renderer)+group('Player B private cards',s['opponent'],card_renderer)+'</div></figure>'
    return '<figure class="pf-table"><figcaption>Your available cards. Choose any five, not necessarily both private cards.</figcaption><div class="course-lesson-cards">'+group('Shared board',s['board'],card_renderer)+group('Your private cards',s['hero'],card_renderer)+'</div></figure>'
