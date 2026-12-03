"""Module 2: bounded, deterministic standard NLHE table teaching contracts.

TDA 2026 v1.1 rules 23, 36, 45 and 49. No dealing irregularities, dead
buttons, incomplete opening wagers, straddles, chip-motion rulings or ICM.
"""
from html import escape
import poker_foundations_rules as r
import poker_foundations_table_extra as extended

KINDS = frozenset({'blind-role','next-button','forced-total','position','first-action',
                   'last-action','call-price','normal-actions','full-raise','reopen',
                   'raise-after-shorts','pot-amount','pot-eligible','pot-winner'}) | extended.KINDS
POSITION = {2: ('BTN/SB','BB'), 6: ('BTN','SB','BB','UTG','HJ','CO'),
            9: ('BTN','SB','BB','UTG','UTG+1','UTG+2','LJ','HJ','CO')}
ACTIONS = {'check-bet':'Check or bet', 'check-raise':'Check or raise',
           'fold-call-raise':'Fold, call or raise', 'fold-call':'Fold or call'}


def exact(s, fields):
    r.require(set(s)==set(('kind choices '+fields).split()), 'unexpected table scenario fields')


def seats(s):
    ids=s['seats']; button=s['button']
    r.require(isinstance(ids,list) and len(ids) in POSITION and ids==list('ABCDEFGHI'[:len(ids)]) and button in ids,'use ordered dealt seats A onward and a live button')
    return ids,button


def short_history(s):
    opening=r.chips(s['opening'],1); increments=s['shortTotals']
    r.require(isinstance(increments,list) and 1<=len(increments)<=6,'need short all-in totals')
    prior=opening
    for total in increments:
        r.chips(total,1);r.require(0<total-prior<opening,'each increase must be short');prior=total
    last=s['actedAt']
    r.require(last is None or (type(last) is int and last in [opening]+increments[:-1]),'last action must precede current total')
    # Only a full opening followed by short all-in raises. Enough chips and
    # a live opponent able to respond are explicit premises of each question.
    return prior,opening,last is None or prior-last>=opening


def contract(s):
    r.require(isinstance(s,dict) and s.get('kind') in KINDS,'unsupported Module 2 scenario')
    k=s['kind']; allowed=None
    if k in extended.KINDS:return extended.contract(s)
    if k in {'blind-role','next-button','position','first-action','last-action'}:
        extras={'blind-role':'role','next-button':'','position':'seat','first-action':'street canAct','last-action':'street canAct'}[k]
        exact(s,'seats button '+extras);ids,b=seats(s);i=ids.index(b)
        if k=='blind-role':
            r.require(s['role'] in {'SB','BB'},'unknown blind');ans=ids[(i+(0 if len(ids)==2 else 1) if s['role']=='SB' else i+(1 if len(ids)==2 else 2))%len(ids)];allowed=set(ids)
        elif k=='next-button':ans=ids[(i+1)%len(ids)];allowed=set(ids)
        elif k=='position':
            r.require(s['seat'] in ids,'unknown seat');ans=POSITION[len(ids)][(ids.index(s['seat'])-i)%len(ids)];allowed=set(POSITION[len(ids)])
        else:
            ca=s['canAct'];r.require(isinstance(ca,list) and len(ca)>=2 and len(set(ca))==len(ca) and set(ca)<=set(ids),'need at least two distinct acting seats')
            order=r.initial_order(ids,b,s['street'],ca);ans=order[0 if k=='first-action' else -1];allowed=set(ca)
    elif k=='forced-total':
        exact(s,'sb bb ante players');sb,bb,ante=r.chips(s['sb'],1),r.chips(s['bb'],1),r.chips(s['ante']);n=s['players'];r.require(sb<bb and type(n) is int and 2<=n<=10,'invalid blind/ante structure');ans=str(r.chips(sb+bb+ante*n))
    elif k=='call-price':
        exact(s,'wager paid stack earlier');r.chips(s['earlier']);ans=str(r.call_cost(s['wager'],s['paid'],s['stack']))
    elif k=='normal-actions':
        exact(s,'wager paid stack minBet lastFullIncrement');w,p,stack=r.chips(s['wager']),r.chips(s['paid']),r.chips(s['stack'],1);cost=r.call_cost(w,p,stack);target=r.minimum_full_raise_to(w,s['lastFullIncrement'],s['minBet']);r.chips(p+stack);r.require(p+stack>=target or cost==stack,'exercise requires a full raise affordable or only a short call');ans=('check-bet' if not w else 'check-raise') if w==p else ('fold-call' if cost==stack else 'fold-call-raise');allowed=set(ACTIONS)
    elif k=='full-raise':
        exact(s,'wager lastFullIncrement minBet');ans=str(r.minimum_full_raise_to(s['wager'],s['lastFullIncrement'],s['minBet']))
    elif k in {'reopen','raise-after-shorts'}:
        exact(s,'opening shortTotals actedAt');total,increment,reopened=short_history(s)
        if k=='reopen':ans='yes' if reopened else 'no';allowed={'yes','no'}
        else:r.require(reopened,'raise amount not actionable for this player');ans=str(r.chips(total+increment))
    else:
        extra={'pot-amount':'target','pot-eligible':'index','pot-winner':'index holdings board'}[k]
        exact(s,'contributions folded '+extra)
        contrib=s['contributions'];r.require(isinstance(contrib,dict) and list(contrib)==list('ABCDE'[:len(contrib)]) and 2<=len(contrib)<=5,'invalid contributor roster')
        r.require(isinstance(s['folded'],list) and len(set(s['folded']))==len(s['folded']),'invalid folded roster');layers=r.pot_layers(contrib,s['folded']);pots=layers['pots'];refunds=layers['refunds']
        if k=='pot-amount':
            target=s['target'];r.require(target in {'main','side','refund'},'unknown target')
            if target=='refund':ans=str(sum(refunds.values()))
            else:
                idx=0 if target=='main' else 1;r.require(len(pots)>idx,'pot does not exist');ans=str(pots[idx]['amount'])
        else:
            i=s['index'];r.require(type(i) is int and 0<=i<len(pots),'unknown pot');eligible=pots[i]['eligible']
            if k=='pot-eligible':ans='+'.join(eligible)
            else:
                h=s['holdings'];r.require(isinstance(h,dict) and list(h)==list(contrib),'missing holding');hands,board=r.deal(list(h.values()),s['board']);r.require(len(board)==5,'complete board required');ranks={p:r.best_five(cards+board)[0] for p,cards in zip(h,hands) if p in eligible};best=max(ranks.values());ans='+'.join(p for p in eligible if ranks[p]==best)
            # Explicit sets of seat IDs; never infer an award or odd-chip order.
            allowed={'+'.join(x for j,x in enumerate(contrib) if mask&(1<<j)) for mask in range(1,1<<len(contrib))}
    opts=s['choices'];r.require(isinstance(opts,list) and 2<=len(opts)<=4 and all(type(x) is str for x in opts) and len(set(opts))==len(opts) and ans in opts,'invalid choices or missing correct answer')
    if allowed is None:r.require(all(x.isascii() and x.isdecimal() and len(x)<=16 and str(int(x))==x and int(x)<=r.MAX_CHIPS for x in opts),'invalid numeric option')
    else:r.require(set(opts)<=allowed,'invalid choice ID')
    return ans,set(opts)


def option_label(s,ident):
    k=s['kind']
    if k in extended.KINDS:return extended.option_label(s,ident)
    if k=='normal-actions':return ACTIONS[ident]
    if k=='reopen':return {'yes':'Yes, a full raise is permitted','no':'No, a full raise is not permitted'}[ident]
    if k in {'pot-eligible','pot-winner'}:return ' and '.join('Player '+p for p in ident.split('+'))
    if k in {'blind-role','next-button','first-action','last-action'}:return 'Seat '+ident
    if k=='position':return ident
    return ident+' counters'


def scenario_view(s, card_renderer, group):
    contract(s);k=s['kind']
    if k in extended.KINDS:return extended.scenario_view(s,card_renderer,group)
    if k in {'blind-role','next-button','position','first-action','last-action'}:
        info='Clockwise dealt seats: '+', '.join(s['seats'])+'. Button: '+s['button']+'.'
        if 'canAct' in s:info+=' Street: '+s['street']+'. Players able to act: '+', '.join(s['canAct'])+'.'
        if 'seat' in s:info+=' Seat to identify: '+s['seat']+'.'
    elif k=='forced-total':info=f'Small blind {s["sb"]}; big blind {s["bb"]}; individual ante {s["ante"]}; {s["players"]} players.'
    elif k in {'call-price','normal-actions','full-raise'}:
        info='; '.join(label+': '+str(s[key]) for key,label in [('wager','Current total wager'),('paid','Already paid this street'),('stack','Stack behind'),('earlier','Paid on earlier streets'),('minBet','Minimum bet'),('lastFullIncrement','Last full increment')] if key in s)+'.'
    elif k in {'reopen','raise-after-shorts'}:info=f'Full opening bet {s["opening"]}; subsequent short all-in totals '+', '.join(map(str,s['shortTotals']))+'. Your last action total: '+('not yet acted' if s['actedAt'] is None else str(s['actedAt']))+'.'
    else:
        info='Committed counters: '+', '.join(p+': '+str(v) for p,v in s['contributions'].items())+'. Folded: '+(', '.join(s['folded']) or 'none')+'.'
        if 'index' in s:info+=' Pot '+str(s['index']+1)+' (main pot is 1).'
        if k=='pot-winner':return '<p>'+escape(info)+'</p><figure class="pf-table"><figcaption>Complete fictional showdown; all private cards shown for study.</figcaption><div class="course-lesson-cards">'+group('Shared board',s['board'],card_renderer)+''.join(group('Player '+p+' private cards',h,card_renderer) for p,h in s['holdings'].items())+'</div></figure>'
    return '<p>'+escape(info)+'</p>'
