"""Bounded postflop observations and target-card exercises, not a strategy solver."""
from html import escape
import poker_foundations_rules as rules

KINDS = {'made-category', 'overcard-count', 'possible-holding', 'flush-target',
         'straight-target-count', 'combined-target-count', 'flop-suits', 'flop-pairing',
         'flop-window', 'later-strength', 'visible-leader', 'future-board-count',
         'betting-purpose', 'betting-evidence', 'flush-target-count', 'flop-features',
         'leader-transition', 'action-boundary'}
REASONING = {'betting-purpose', 'betting-evidence', 'action-boundary'}
DECK = tuple(r+s for r in rules.RANKS for s in 'cdhs')
WINDOWS = tuple(frozenset(rules.RANKS[i:i+5]) for i in range(9)) + (frozenset('A2345'),)
CATEGORIES = dict(zip(map(str,range(9)), ('High card','One pair','Two pair','Three of a kind',
    'Straight','Flush','Full house','Four of a kind','Straight flush')))
SUITS = {'c':'clubs','d':'diamonds','h':'hearts','s':'spades'}
PURPOSES = {'value':'Seek calls from worse hands', 'bluff':'Seek folds from better hands',
            'check':'Take the offered check without adding chips', 'unknown':'Purpose cannot be determined'}
GOALS = {'worse-calls':'The stated goal is for worse hands to call.',
         'better-folds':'The stated goal is for better hands to fold.',
         'free-check':'The player states that they want to see the next card without adding chips now.',
         'pot-control':'The player on the river states that they do not want to add chips now; the opponent may still act.',
         'unspecified':'No intended response or opponent range is supplied.'}


FEATURES = {
    "trips-rainbow": "Three cards of one rank; rainbow",
    "paired-rainbow": "Paired; rainbow",
    "paired-two-tone": "Paired; two-tone",
    "unpaired-rainbow": "Unpaired; rainbow",
    "unpaired-two-tone": "Unpaired; two-tone",
    "unpaired-monotone": "Unpaired; monotone",
}
LEAD_TRANSITION = {"a":"A remains ahead","b":"B moves ahead","tie":"Their current five-card ranks tie"}
ACTION_BOUNDARIES = {
    "check-other-player": ("Player A checks when checking is available. Player B still has an opportunity to act on this street.", "may-bet", {"may-bet":"Player B may still bet if betting is legal","street-complete":"The street must already be complete","must-check":"Player B must also check"}),
    "stated-bet-intent": ("Player A states an intention to receive calls from worse hands. No opponent response, range, or result is supplied.", "intent", {"intent":"The stated purpose is to obtain calls from worse hands","result":"A worse hand actually called","profit":"The bet has been shown to have positive expected value"}),
}

def exact(s, fields):
    rules.require(isinstance(s,dict) and set(s)==set(fields.split()),'invalid postflop fields')


def known(hero, board, lengths=(3,4,5)):
    h=rules.card_list(hero,{2}); b=rules.card_list(board,set(lengths))
    return rules.card_list(h+b,{2+n for n in lengths})


def straight_exists(cards):
    ranks={c[0] for c in cards}
    return any(w<=ranks for w in WINDOWS)


def straight_targets(hero, board):
    """One-card target: creates any five distinct consecutive ranks, not winning equity."""
    pool=known(hero,board,(3,4))
    rules.require(not straight_exists(pool),'straight target already achieved')
    return {c for c in DECK if c not in pool and straight_exists(pool+(c,))}


def flush_targets(hero, board, suit):
    pool=known(hero,board,(3,4));rules.require(suit in SUITS,'invalid target suit')
    rules.require(sum(c[1]==suit for c in pool)==4,'requires exactly four cards of target suit')
    return {c for c in DECK if c[1]==suit and c not in pool}


def numeric(s, answer):
    choices=s['choices'];rules.require(isinstance(choices,list) and len(choices)==3,'requires three options')
    for n in choices:rules.chips(n)
    rules.require(len(set(choices))==3 and answer in choices,'ambiguous numeric options')
    return str(answer),{str(n):str(n) for n in choices}


def evaluate(s):
    rules.require(isinstance(s,dict),'invalid scenario'); k=s.get('kind')
    if k=='made-category':
        exact(s,'kind hero board choices');pool=known(s['hero'],s['board']);ans=str(rules.best_five(pool)[0][0]);choices=s['choices']
        rules.require(isinstance(choices,list) and len(choices)==3 and all(type(x)is int and 0<=x<=8 for x in choices) and len(set(choices))==3 and int(ans) in choices,'invalid categories')
        return ans,{str(x):CATEGORIES[str(x)] for x in choices}
    if k=='overcard-count':
        exact(s,'kind hero board');known(s['hero'],s['board'],(3,4));h=s['hero'];rules.require(h[0][0]!=h[1][0],'unpaired holding required')
        high=max(rules.RANKS.index(c[0]) for c in s['board'])
        return str(sum(rules.RANKS.index(c[0])>high for c in h)),{'0':'Neither private card','1':'One private card','2':'Both private cards'}
    if k=='possible-holding':
        exact(s,'kind hero board candidate');pool=known(s['hero'],s['board']);candidate=rules.card_list(s['candidate'],{2})
        return ('possible' if not set(candidate)&set(pool) else 'blocked'),{'possible':'Physically possible','blocked':'Impossible because a card is already visible'}
    if k=='flush-target':
        exact(s,'kind hero board suit');pool=known(s['hero'],s['board'],(3,4));suit=s['suit'];rules.require(suit in SUITS,'invalid suit')
        n=sum(c[1]==suit for c in pool);rules.require(n in (3,4,5),'unsupported flush target exercise')
        return ('made' if n==5 else 'one' if n==4 else 'two' if len(s['board'])==3 else 'none'),{'made':'Five cards of the named suit already visible','one':'One more card of that suit needed','two':'Two more cards of that suit needed','none':'Cannot reach five by the river'}
    if k=='flush-target-count':
        exact(s,'kind hero board suit choices');return numeric(s,len(flush_targets(s['hero'],s['board'],s['suit'])))
    if k=='straight-target-count':
        exact(s,'kind hero board choices');return numeric(s,len(straight_targets(s['hero'],s['board'])))
    if k=='combined-target-count':
        exact(s,'kind hero board suit choices');a=straight_targets(s['hero'],s['board']);b=flush_targets(s['hero'],s['board'],s['suit']);return numeric(s,len(a|b))
    if k=='flop-suits':
        exact(s,'kind board');b=rules.card_list(s['board'],{3});n=len({c[1] for c in b})
        return {1:'monotone',2:'two-tone',3:'rainbow'}[n],{'monotone':'Monotone','two-tone':'Two-tone','rainbow':'Rainbow'}
    if k=='flop-pairing':
        exact(s,'kind board');b=rules.card_list(s['board'],{3});n=len({c[0] for c in b})
        return {1:'trips',2:'paired',3:'unpaired'}[n],{'trips':'Three cards of one rank','paired':'Exactly one pair','unpaired':'Three distinct ranks'}
    if k=='flop-features':
        exact(s,'kind board choices');b=rules.card_list(s['board'],{3})
        ranks={c[0] for c in b};suits={c[1] for c in b}
        answer={1:'trips',2:'paired',3:'unpaired'}[len(ranks)]+'-'+{1:'monotone',2:'two-tone',3:'rainbow'}[len(suits)]
        choices=s['choices']
        rules.require(isinstance(choices,list) and len(choices)==3 and all(isinstance(x,str) and x in FEATURES for x in choices)
                      and len(set(choices))==3 and answer in choices,'invalid texture choices')
        return answer,{x:FEATURES[x] for x in choices}
    if k=='flop-window':
        exact(s,'kind board');b=rules.card_list(s['board'],{3});ranks={c[0] for c in b};rules.require(len(ranks)==3,'three distinct ranks required')
        return ('fits' if any(ranks<=w for w in WINDOWS) else 'not-fits'),{'fits':'All three ranks fit in one five-rank straight window','not-fits':'No five-rank straight window contains all three'}
    if k=='later-strength':
        exact(s,'kind hero board next');pool=known(s['hero'],s['board'],(3,4));n=rules.card_list([s['next']],{1})[0];rules.require(n not in pool,'duplicate next card')
        a,b=rules.best_five(pool)[0],rules.best_five(pool+(n,))[0]
        return ('category' if b[0]>a[0] else 'rank' if b>a else 'same'),{'category':'Higher hand category','rank':'Same category, stronger five-card rank','same':'Same best five-card rank'}
    if k=='visible-leader':
        exact(s,'kind hero opponent board');h,b=rules.deal([s['hero'],s['opponent']],s['board']);rules.require(len(b)>=3,'visible board required')
        a,c=(rules.best_five(x+b)[0] for x in h)
        return ('a' if a>c else 'b' if c>a else 'tie'),{'a':'Player A','b':'Player B','tie':'Equal current five-card rank'}
    if k=='leader-transition':
        exact(s,'kind hero opponent board next')
        h,b=rules.deal([s['hero'],s['opponent']],s['board'])
        rules.require(len(b) in (3,4),'requires flop or turn')
        nxt=rules.card_list([s['next']],{1})[0]
        rules.require(nxt not in h[0]+h[1]+b,'duplicate next card')
        a,c=(rules.best_five(x+b)[0] for x in h)
        rules.require(a>c,'Player A must initially lead')
        a,c=(rules.best_five(x+b+(nxt,))[0] for x in h)
        return ('a' if a>c else 'b' if c>a else 'tie'),LEAD_TRANSITION
    if k=='future-board-count':
        exact(s,'kind board');b=rules.card_list(s['board'],{3,4,5});return str(5-len(b)),{'0':'No cards','1':'One card','2':'Two cards'}
    if k=='betting-purpose':
        exact(s,'kind action goal');a,g=s['action'],s['goal'];rules.require(a in {'bet','check'} and g in GOALS,'invalid purpose')
        rules.require(g=='unspecified' or (a=='bet' and g in {'worse-calls','better-folds'}) or (a=='check' and g in {'free-check','pot-control'}),'incompatible action and goal')
        return {'worse-calls':'value','better-folds':'bluff','free-check':'check','pot-control':'check','unspecified':'unknown'}[g],PURPOSES.copy()
    if k=='action-boundary':
        exact(s,'kind case');case=s['case']
        rules.require(isinstance(case,str) and case in ACTION_BOUNDARIES,'invalid action boundary case')
        _,answer,labels=ACTION_BOUNDARIES[case]
        return answer,labels
    if k=='betting-evidence':
        exact(s,'kind action amount');rules.require(s['action']=='bet','bet evidence only');rules.chips(s['amount'],1)
        return 'unknown',{'value':'The bet proves the player has a strong hand','bluff':'The bet proves the player has a weak hand','unknown':'The bet amount alone does not prove the hand or purpose'}
    raise ValueError('Unsupported postflop question kind')


def claim_type(s):
    return 'reasoning' if s.get('kind') in REASONING else 'mechanics'


def contract(s):
    answer,labels=evaluate(s);return answer,set(labels)


def option_label(s, ident):
    return evaluate(s)[1][ident]


def scenario_view(s,card_renderer,card_group):
    evaluate(s);k=s['kind'];parts=[]
    for key,label in (('hero','Player A private cards'),('opponent','Player B private cards'),('board','Shared board'),('candidate','Proposed opponent holding')):
        if key in s:parts.append(card_group(label,s[key],card_renderer))
    if 'next' in s:parts.append(card_group('Next community card',[s['next']],card_renderer))
    if 'suit' in s:parts.append('<p>Named suit: '+SUITS[s['suit']]+'.</p>')
    if k=='betting-purpose':parts.append('<p>Action: '+escape(s['action'])+'. '+escape(GOALS[s['goal']])+'</p>')
    if k=='action-boundary':parts.append('<p>'+escape(ACTION_BOUNDARIES[s['case']][0])+'</p>')
    if k=='betting-evidence':parts.append(f'<p>Observed bet: {s["amount"]:,} counters. No other evidence is supplied.</p>')
    return '<figure class="pf-table"><figcaption>Fictional study situation.</figcaption><div class="course-lesson-cards">'+''.join(parts)+'</div></figure>'
