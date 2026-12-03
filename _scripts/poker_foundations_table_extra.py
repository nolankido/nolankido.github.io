"""T17B: bounded additional table-mechanics question contracts.

No live engine, ambiguous verbal/chip-motion ruling, short forced blind,
incomplete opening wager, dead-button dispute, or strategic recommendation.
"""
from html import escape
import re
import poker_foundations_rules as r

KINDS=frozenset({'forced-post','heads-up-transition','street-open','move-kind',
                 'raise-payment','no-responder','raise-history','pot-layer','pot-award'})
MOVES={'check':'Check','bet':'Opening bet','call':'Full call (matches wager)',
       'short-call':'Short all-in call','raise':'Full raise',
       'short-raise':'Short all-in raise','invalid':'Not a legal stated action'}
REOPEN={'yes':'Yes, a full raise is permitted','no':'No, a full raise is not permitted'}
ROUND={'yes':'Yes, start a betting round','no':'No, continue the runout'}
NO_RESPONSE={'fold-call':'Fold or call','fold-call-raise':'Fold, call or raise',
             'check-raise':'Check or raise'}


def exact(s,fields):
    r.require(set(s)==set(('kind choices '+fields).split()),'unexpected extended table fields')


def roster(s,counts):
    ids=s['seats'];button=s['button']
    r.require(type(ids) is list and len(ids) in counts and ids==list('ABCDEFGHI'[:len(ids)]) and type(button) is str and button in ids,'invalid dealt roster/button')
    return ids,button


def blinds(ids,button):
    n=len(ids);i=ids.index(button)
    return ids[(i+(0 if n==2 else 1))%n],ids[(i+(1 if n==2 else 2))%n]


def forced_post(s):
    exact(s,'seats button sb bb ante anteMode seat target')
    ids,b=roster(s,(2,6,9));sb,bb=blinds(ids,b)
    small,big,ante=r.chips(s['sb'],1),r.chips(s['bb'],1),r.chips(s['ante'])
    r.require(small<big and s['anteMode'] in ('individual','big-blind') and s['seat'] in ids and s['target'] in ('pot','credit','payment'),'invalid forced-post scenario')
    credit=small if s['seat']==sb else big if s['seat']==bb else 0
    ante_paid=ante if s['anteMode']=='individual' or s['seat']==bb else 0
    total=r.chips(small+big+ante*(len(ids) if s['anteMode']=='individual' else 1))
    return str({'pot':total,'credit':credit,'payment':r.chips(credit+ante_paid)}[s['target']])


def next_heads_up(s):
    exact(s,'seats button eliminated')
    ids,b=roster(s,(3,))
    r.require(s['eliminated'] in ids,'unknown eliminated seat')
    old_bb=blinds(ids,b)[1]
    survivors=[x for x in ids if x!=s['eliminated']]
    i=ids.index(old_bb)
    next_bb=next(ids[(i+j)%3] for j in (1,2,3) if ids[(i+j)%3] in survivors)
    return next(x for x in survivors if x!=next_bb),set(survivors)


def street_open(s):
    exact(s,'seats button street live canAct')
    ids,_=roster(s,(2,6,9));live,active=s['live'],s['canAct']
    r.require(s['street'] in ('flop','turn','river'),'requires a settled postflop boundary')
    for xs in (live,active):
        r.require(type(xs) is list and all(type(x) is str and x in ids for x in xs) and len(set(xs))==len(xs),'invalid live/acting roster')
    r.require(len(live)>=2 and set(active)<=set(live),'invalid live/acting relationship')
    return 'yes' if len(active)>=2 else 'no'


def amounts(s):
    w,p,stack=r.chips(s['wager']),r.chips(s['paid']),r.chips(s['stack'],1)
    minimum=r.minimum_full_raise_to(w,s['lastFullIncrement'],s['minBet'])
    r.require(p<=w,'payment exceeds current wager')
    r.chips(p+stack)
    return w,p,stack,minimum


def move_kind(s):
    exact(s,'wager paid stack minBet lastFullIncrement add')
    w,p,stack,minimum=amounts(s);add=r.chips(s['add']);target=r.chips(p+add)
    # A short opening all-in is a legal but deliberately unsupported boundary.
    r.require(w>0 or stack>=minimum,'short opening all-in excluded')
    if add>stack:return 'invalid'
    if not add:return 'check' if p==w else 'invalid'
    if target<w:return 'short-call' if add==stack else 'invalid'
    if target==w:return 'call'
    if not w:return 'bet' if target>=minimum else 'invalid'
    if target>=minimum:return 'raise'
    return 'short-raise' if add==stack else 'invalid'


def raise_payment(s):
    exact(s,'wager paid stack minBet lastFullIncrement target ask')
    w,p,stack,minimum=amounts(s);target=r.chips(s['target'],1)
    r.require(w>0 and minimum<=target<=p+stack and s['ask'] in ('add','increase'),'invalid full raise target')
    return str(target-p if s['ask']=='add' else target-w)


def no_responder(s):
    exact(s,'wager paid stack otherLive otherActive')
    w,p,stack=r.chips(s['wager'],1),r.chips(s['paid']),r.chips(s['stack'],1)
    r.require(p<w and type(s['otherLive']) is int and 1<=s['otherLive']<=8 and type(s['otherActive']) is int and s['otherActive']==0,'requires outstanding call against all-in opponents only')
    r.chips(p+stack)
    return 'fold-call'


def raise_history(s):
    exact(s,'opening raises actedAt ask')
    opening=r.chips(s['opening'],1);total=full=opening
    raises=s['raises']
    r.require(type(raises) is list and 1<=len(raises)<=6,'invalid raise history')
    levels=[opening]
    for row in raises:
        r.require(type(row) is dict and set(row)=={'to','allIn'} and type(row['allIn']) is bool,'invalid raise entry')
        target=r.chips(row['to'],1);increase=target-total
        r.require(increase>0 and (increase>=full or row['allIn']),'non-all-in short raise')
        if increase>=full:full=increase
        total=target;levels.append(total)
    acted=s['actedAt']
    r.require(acted is None or type(acted) is int and acted in levels[:-1],'actedAt must precede final wager')
    reopened=acted is None or total-acted>=full
    ask=s['ask'];r.require(ask in ('increment','reopen','minimum'),'invalid raise history output')
    if ask=='reopen':return ('yes' if reopened else 'no'),set(REOPEN)
    if ask=='minimum':
        r.require(reopened,'minimum raise is not available to this player')
        return str(r.chips(total+full)),None
    return str(full),None


def pot_data(s,fields):
    exact(s,'contributions folded '+fields)
    con=s['contributions'];folded=s['folded']
    r.require(type(con) is dict and 2<=len(con)<=5 and list(con)==list('ABCDE'[:len(con)]) and all(type(x) is int and x>0 for x in con.values()),'invalid positive contribution roster')
    r.require(type(folded) is list and all(type(x) is str and x in con for x in folded) and len(set(folded))==len(folded),'invalid folded roster')
    result=r.pot_layers(con,folded)
    r.require(all(x not in folded for x in result['refunds']),'folded player cannot receive uncalled excess')
    return con,result


def pot_layer(s):
    _,layers=pot_data(s,'index');idx=s['index']
    r.require(type(idx) is int and 0<=idx<len(layers['pots']),'unknown pot')
    return str(layers['pots'][idx]['amount'])


def pot_award(s):
    con,layers=pot_data(s,'holdings board button seat')
    ids=list(con);h=s['holdings']
    r.require(type(h) is dict and list(h)==ids and s['button'] in ids and s['seat'] in ids,'missing holdings or seat')
    hands,board=r.deal(list(h.values()),s['board'])
    r.require(len(board)==5,'complete board required')
    ranks={p:r.best_five(cards+board)[0] for p,cards in zip(ids,hands)}
    i=ids.index(s['button']);clock=ids[i+1:]+ids[:i+1]
    awards=dict.fromkeys(ids,0)
    for pot in layers['pots']:
        best=max(ranks[p] for p in pot['eligible'])
        winners=[p for p in clock if p in pot['eligible'] and ranks[p]==best]
        share,odd=divmod(pot['amount'],len(winners))
        for j,p in enumerate(winners):awards[p]+=share+int(j<odd)
    r.require(sum(awards.values())+sum(layers['refunds'].values())==sum(con.values()),'award conservation failure')
    r.require(all(awards[p]==0 for p in s['folded']),'folded award')
    return str(awards[s['seat']])


def contract(s):
    r.require(type(s) is dict and s.get('kind') in KINDS,'unknown extended table scenario')
    k=s['kind'];allowed=None
    if k=='heads-up-transition':ans,allowed=next_heads_up(s)
    elif k=='street-open':ans=street_open(s);allowed=set(ROUND)
    elif k=='move-kind':ans=move_kind(s);allowed=set(MOVES)
    elif k=='no-responder':ans=no_responder(s);allowed=set(NO_RESPONSE)
    elif k=='raise-history':ans,allowed=raise_history(s)
    else:ans={'forced-post':forced_post,'raise-payment':raise_payment,'pot-layer':pot_layer,'pot-award':pot_award}[k](s)
    opts=s['choices']
    r.require(type(opts) is list and 2<=len(opts)<=4 and all(type(x) is str for x in opts) and len(set(opts))==len(opts) and ans in opts,'invalid choices or missing expected answer')
    if allowed is None:
        r.require(all(re.fullmatch(r'(?:0|[1-9][0-9]{0,15})',x) and int(x)<=r.MAX_CHIPS for x in opts),'invalid counter choice')
    else:r.require(set(opts)<=allowed,'invalid choice ID')
    return ans,set(opts)


def option_label(s,ident):
    k=s['kind']
    if k=='heads-up-transition':return 'Seat '+ident
    if k=='street-open':return ROUND[ident]
    if k=='move-kind':return MOVES[ident]
    if k=='no-responder':return NO_RESPONSE[ident]
    if k=='raise-history' and s['ask']=='reopen':return REOPEN[ident]
    return ident+' counters'


def scenario_view(s,card_renderer,group):
    contract(s);k=s['kind']
    if k=='forced-post':
        info='Clockwise seats: '+', '.join(s['seats'])+'. Button: '+s['button']+'. Small blind '+str(s['sb'])+'; big blind '+str(s['bb'])+'; ante '+str(s['ante'])+' ('+('one table ante posted by big blind' if s['anteMode']=='big-blind' else 'each player')+'). Seat of interest: '+s['seat']+'.'
    elif k=='heads-up-transition':
        info='Clockwise previous dealt seats: '+', '.join(s['seats'])+'. Previous button: '+s['button']+'. Eliminated: '+s['eliminated']+'.'
    elif k=='street-open':
        info='Clockwise dealt seats: '+', '.join(s['seats'])+'. Button: '+s['button']+'. Street: '+s['street']+'. Live seats: '+', '.join(s['live'])+'. Able to act: '+(', '.join(s['canAct']) or 'none')+'.'
    elif k in ('move-kind','raise-payment','no-responder'):
        info='; '.join(label+': '+str(s[key]) for key,label in [('wager','Current wager'),('paid','Already paid this street'),('stack','Stack behind'),('minBet','Minimum bet'),('lastFullIncrement','Last full increment'),('add','Proposed additional payment'),('target','Proposed raise-to total'),('otherLive','Other live players'),('otherActive','Other players able to act')] if key in s)+'.'
    elif k=='raise-history':
        info='Full opening bet: '+str(s['opening'])+'. Later raise-to totals: '+', '.join(str(row['to'])+(' (all-in)' if row['allIn'] else ' (not all-in)') for row in s['raises'])+'. Last action at: '+('not yet acted' if s['actedAt'] is None else str(s['actedAt']))+'.'
    else:
        info='Total committed counters: '+', '.join(p+': '+str(v) for p,v in s['contributions'].items())+'. Folded: '+(', '.join(s['folded']) or 'none')+'.'
        if k=='pot-layer':info+=' Pot '+str(s['index']+1)+' (main pot is 1).'
        else:
            info+=' Button: '+s['button']+'. Seat of interest: '+s['seat']+'.'
            return '<p>'+escape(info)+'</p><figure class="pf-table"><figcaption>Fictional completed showdown, including folded cards for study.</figcaption><div class="course-lesson-cards">'+group('Shared board',s['board'],card_renderer)+''.join(group('Player '+p+' private cards',h,card_renderer) for p,h in s['holdings'].items())+'</div></figure>'
    return '<p>'+escape(info)+'</p>'
