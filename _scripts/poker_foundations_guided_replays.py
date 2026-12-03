"""T15 P03/P12: precomputed, validated guided full-hand replay and tournament."""
import json
from pathlib import Path
from hashlib import sha256
from html import escape
from fractions import Fraction
import poker_foundations_rules as rules
from poker_foundations_hand_trainers import describe

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-guided-replays.json'
JS='assets/poker-foundations-guided-replays.js'
CSS='assets/poker-foundations-guided-replays.css'
STREETS=('preflop','flop','turn','river')
VISIBLE=(0,3,4,5)
FIELDS=set('kind street visible action behind paid earlier folded pot actor legal wager call minTo refund terminal'.split())
ACTIONS=('fold','check','call','bet','raise','all-in')


def need(ok, message):
    if not ok:
        raise ValueError('Guided replay: '+message)


def amounts(values,n):
    return type(values) is list and len(values)==n and all(type(v) is int and 0<=v<=6000 for v in values)


def live(f):
    return [i for i,v in enumerate(f['folded']) if not v]


def active(f):
    return [i for i in live(f) if f['behind'][i]>0]


def settlement(hand,f):
    """Independent build-time awards from the T05 shared Python rules."""
    players=hand['players'];n=len(players)
    paid=[x+y for x,y in zip(f['paid'],f['earlier'])]
    awards=[0]*n; refunds=[0]*n; rows=[]
    if f['terminal']=='fold-out':
        need(len(live(f))==1,'fold-out eligibility')
        i=live(f)[0];seat=players[i];awards[i]=sum(paid)
        rows=[{'amount':sum(paid),'eligible':[seat],'winners':[seat],
               'distribution':[{'seat':seat,'amount':sum(paid)}]}]
    else:
        need(f['visible']==5 and len(live(f))>=2,'showdown needs complete board and two hands')
        need(all(v>0 for v in paid),'settlement fixture positive contributions')
        layers=rules.pot_layers(dict(zip(players,paid)),[players[i] for i in range(n) if f['folded'][i]])
        scores={s:rules.best_five(h+hand['board'])[0] for s,h in zip(players,hand['holdings'])}
        clockwise=players[hand['button']+1:]+players[:hand['button']+1]
        for p in layers['pots']:
            best=max(scores[s] for s in p['eligible'])
            winners=[s for s in clockwise if s in p['eligible'] and scores[s]==best]
            q,r=divmod(p['amount'],len(winners))
            distribution=[]
            for j,s in enumerate(winners):
                award=q+int(j<r);awards[players.index(s)]+=award
                distribution.append({'seat':s,'amount':award})
            rows.append({'amount':p['amount'],'eligible':list(p['eligible']),'winners':winners,'distribution':distribution})
        refunds=[layers['refunds'].get(s,0) for s in players]
    final=[a+b+c for a,b,c in zip(f['behind'],awards,refunds)]
    need(sum(awards)+sum(refunds)==f['pot'] and sum(final)==sum(hand['stacks']),'settlement conservation')
    need(all(not f['folded'][i] or awards[i]==refunds[i]==0 for i in range(n)),'folded award or return')
    return {'end':'fold-out' if f['terminal']=='fold-out' else 'showdown',
            'final':final,'pots':[p['amount'] for p in rows],'awards':awards,'refunds':refunds},rows


def validate_hand(h):
    need(type(h) is dict and set(h)==set('id title players stacks button bb holdings board rounds expected frames'.split()),'hand schema')
    players=h['players']; n=len(players)
    need(type(players) is list and 2<=n<=6 and all(type(s) is str and s in list('ABCDEF') for s in players) and len(set(players))==n,'seat roster')
    need(type(h['id']) is str and type(h['title']) is str and h['title'].strip(),'hand identity')
    need(type(h['bb']) is int and 2<=h['bb']<=100 and h['bb']%2==0 and type(h['button']) is int and 0<=h['button']<n,'blinds or button')
    need(amounts(h['stacks'],n) and all(h['bb']<v<=1000 for v in h['stacks']),'stack bounds')
    hands,board=rules.deal(h['holdings'],h['board'])
    need(len(hands)==n and len(board)==5,'complete physical deal')
    need(type(h['rounds']) is list and 1<=len(h['rounds'])<=4 and all(type(r) is list and 1<=len(r)<=40 for r in h['rounds']),'script rounds')
    for row in h['rounds']:
        for move in row:
            need(type(move) is list and len(move) in (2,3) and move[0] in players and move[1] in ACTIONS,'script action')
            need((move[1] in ('bet','raise'))==(len(move)==3) and (len(move)==2 or type(move[2]) is int and 1<=move[2]<=1000),'script amount')
    need(type(h['frames']) is list and 3<=len(h['frames'])<=170,'frame count')
    total=sum(h['stacks']); prev=None; script_index=0; round_index=0; full=h['bb']; acted=[None]*n; pending=[]
    for j,f in enumerate(h['frames']):
        result=j==len(h['frames'])-1
        need(type(f) is dict and set(f)==FIELDS|({'awards','refunds','pots'} if result else set()),'frame schema')
        need(f['kind'] in (('result',) if result else ('street','action','runout')),'frame kind')
        need(f['street'] in STREETS and type(f['visible']) is int and f['visible']==VISIBLE[STREETS.index(f['street'])],'board visibility')
        need(all(amounts(f[k],n) for k in ('behind','paid','earlier')),'counter arrays')
        need(type(f['folded']) is list and len(f['folded'])==n and all(type(v) is bool for v in f['folded']) and live(f),'fold states')
        need(type(f['pot']) is int and f['pot']==sum(f['paid'])+sum(f['earlier']) and sum(f['behind'])+f['pot']==total,'frame conservation')
        need(type(f['wager']) is int and f['wager']==max(f['paid']),'street wager')
        need(f['terminal'] in (None,'street complete','all-in runout','fold-out','showdown'),'terminal')
        need(type(f['legal']) is list and len(set(f['legal']))==len(f['legal']) and all(a in ACTIONS for a in f['legal']),'legal choices')
        if f['terminal'] is None:
            need(f['actor'] in players and players.index(f['actor']) in active(f) and bool(f['legal']),'eligible actor')
            i=players.index(f['actor']);owed=f['wager']-f['paid'][i];cap=f['paid'][i]+f['behind'][i]
            need(owed>=0 and type(f['call']) is int and f['call']==rules.call_cost(f['wager'],f['paid'][i],f['behind'][i]),'call amount')
        else:
            need(f['actor'] is None and not f['legal'] and f['call'] is None and f['minTo'] is None,'terminal cannot act')
        if f['refund'] is not None:
            ref=f['refund'];need(type(ref) is dict and set(ref)=={'seat','amount'} and ref['seat'] in players and type(ref['amount']) is int and 0<ref['amount']<=1000 and not f['folded'][players.index(ref['seat'])] and f['terminal'] is not None,'invalid uncalled return')
        if not result:
            need(all(a+b+c==d for a,b,c,d in zip(f['behind'],f['paid'],f['earlier'],h['stacks'])),'per-seat conservation')
            need(f['terminal']!='showdown','premature showdown')
        if prev is None:
            need(f['kind']=='street' and f['street']=='preflop' and not any(f['earlier']) and not any(f['folded']) and f['action'] is None and f['terminal'] is None and f['refund'] is None,'opening frame')
            b=h['button'];sb=(b+(0 if n==2 else 1))%n;bb=(b+(1 if n==2 else 2))%n
            blinds=[0]*n;blinds[sb]=h['bb']//2;blinds[bb]=h['bb']
            need(f['paid']==blinds and f['actor']==rules.initial_order(players,players[b],'preflop',players)[0],'forced blinds or opening actor')
            pending=list(range(n))
        elif f['kind']=='street':
            need(prev['terminal']=='street complete' and script_index==len(h['rounds'][round_index]) and round_index+1<len(h['rounds']),'unsettled or missing next street')
            round_index+=1;script_index=0;full=h['bb'];acted=[None]*n
            need(f['street']==STREETS[round_index] and f['behind']==prev['behind'] and f['folded']==prev['folded'] and f['earlier']==[x+y for x,y in zip(prev['paid'],prev['earlier'])] and not any(f['paid']) and f['action'] is None and f['terminal'] is None and f['refund'] is None,'roll street ledger')
            order=rules.initial_order(players,players[h['button']],f['street'],[players[i] for i in active(f)])
            need(len(order)>=2 and f['actor']==order[0],'postflop first actor')
            pending=active(f)
        elif f['kind']=='action':
            need(prev['terminal'] is None and f['street']==prev['street'] and round_index<len(h['rounds']) and script_index<len(h['rounds'][round_index]),'unexpected action')
            move=h['rounds'][round_index][script_index];script_index+=1
            a=f['action']
            need(type(a) is dict and set(a)=={'seat','type','add','to','increase'} and a['seat']==prev['actor']==move[0] and a['type']==move[1] and a['type'] in prev['legal'],'script/actor mismatch')
            i=players.index(a['seat']);typ=a['type']
            need(all(type(a[k]) is int and a[k]>=0 for k in ('add','to','increase')) and a['to']==prev['paid'][i]+a['add'] and a['add']<=prev['behind'][i] and a['increase']==max(0,a['to']-prev['wager']),'gross action amount')
            if typ in ('check','fold'):need(a['add']==0,'free action paid chips')
            elif typ=='call':need(a['add']==prev['call'],'call differs from price')
            elif typ=='all-in':need(a['add']==prev['behind'][i] and a['to']>prev['wager'],'all-in not an increase')
            else:need(a['to']==move[2] and prev['minTo'] is not None and a['to']>=prev['minTo'],'under-minimum bet/raise')
            paid=prev['paid'].copy();behind=prev['behind'].copy();folded=prev['folded'].copy()
            paid[i]+=a['add'];behind[i]-=a['add']
            if typ=='fold':folded[i]=True
            else:acted[i]=max(prev['wager'],a['to'])
            if a['increase']>=full:full=a['increase']
            new_wager=max(paid)
            now_live=[k for k in range(n) if not folded[k]]
            now_active=[k for k in now_live if behind[k]>0]
            pending=[k for k in pending if k!=i]
            if new_wager>prev['wager']:
                pending=[k for k in now_active if k!=i and (paid[k]<new_wager or acted[k] is None)]
            pending=[k for k in pending if k in now_active]
            terminal=None
            if len(now_live)==1:terminal='fold-out'
            elif not now_active:terminal='all-in runout'
            elif len(now_active)==1:
                k=now_active[0]
                if paid[k]<new_wager:pending=[k]
                else:terminal='all-in runout'
            elif not pending:terminal='street complete'
            need(f['terminal']==terminal,'terminal transition')
            if terminal:
                pending=[]
                ordered=sorted(paid,reverse=True);extra=ordered[0]-ordered[1]
                expected_return={'seat':players[paid.index(ordered[0])],'amount':extra} if extra else None
                need(f['refund']==expected_return,'missing or wrong uncalled return')
            else:
                expected_actor=next((players[(i+d)%n] for d in range(1,n+1) if (i+d)%n in pending),None)
                need(f['actor']==expected_actor and f['refund'] is None,'pending action order')
            if f['refund']:
                k=players.index(f['refund']['seat']);v=f['refund']['amount'];ordered=sorted(paid,reverse=True)
                need(paid[k]==ordered[0] and v==ordered[0]-ordered[1],'uncalled amount')
                paid[k]-=v;behind[k]+=v
            need(f['paid']==paid and f['behind']==behind and f['earlier']==prev['earlier'] and f['folded']==folded,'action ledger mismatch')
            if f['terminal']=='fold-out':need(len(live(f))==1,'fold-out condition')
            elif f['terminal']=='all-in runout':need(len(live(f))>=2 and len(active(f))<=1 and all(f['paid'][k]==f['wager'] for k in active(f)),'runout condition')
            elif f['terminal']=='street complete':need(len(active(f))>=2 and all(f['paid'][k]==f['wager'] and acted[k] is not None for k in active(f)),'street not matched')
        elif f['kind']=='runout':
            need(prev['terminal']==f['terminal']=='all-in runout' and STREETS.index(f['street'])==STREETS.index(prev['street'])+1 and f['action'] is None,'runout street')
            need(all(f[k]==prev[k] for k in ('behind','paid','earlier','folded','pot','refund')),'runout changed ledger')
        else:
            need(result and prev['terminal'] in ('street complete','all-in runout','fold-out') and f['street']==prev['street'] and f['action'] is None and f['refund'] is None,'invalid result')
            expected,rows=settlement(h,prev)
            need(h['expected']==expected and f['behind']==expected['final'] and f['awards']==expected['awards'] and f['refunds']==expected['refunds'] and f['pots']==rows and f['terminal']==expected['end'] and f['folded']==prev['folded'] and f['pot']==0,'final award mismatch')
        if f['terminal'] is None:
            i=players.index(f['actor']);owed=f['wager']-f['paid'][i];cap=f['paid'][i]+f['behind'][i]
            expected=['fold','call'] if owed else ['check']
            minimum=f['wager']+full if f['wager'] else h['bb']
            reopened=acted[i] is None or f['wager']-acted[i]>=full
            if len(active(f))>=2 and reopened and cap>f['wager']:
                if cap>=minimum:expected.append('raise' if f['wager'] else 'bet')
                if f['wager'] or cap>=minimum:expected.append('all-in')
            need(f['legal']==expected and f['minTo']==(minimum if 'bet' in expected or 'raise' in expected else None),'legal action set or raise minimum')
        prev=f
    need(round_index==len(h['rounds'])-1 and script_index==len(h['rounds'][-1]),'unconsumed script')
    return h


def validate(data):
    need(type(data) is dict and set(data)=={'version','hands','tournament'} and type(data['version']) is int and data['version']==1,'data schema')
    need(type(data['hands']) is list and len(data['hands'])==4,'standalone inventory')
    for i,h in enumerate(data['hands'],1):
        validate_hand(h);need(h['id']==f'hand-{i:02}','standalone identity')
    t=data['tournament']
    need(type(t) is dict and set(t)=={'id','hands','levels'} and t['id']=='mini-tournament' and type(t['hands']) is list and len(t['hands'])==3 and type(t['levels']) is list and len(t['levels'])==3,'tournament schema')
    previous=None;next_button=None;total=sum(t['hands'][0]['stacks'])
    for i,(h,l) in enumerate(zip(t['hands'],t['levels']),1):
        validate_hand(h);need(h['id']==f'tourney-{i:02}','tournament hand identity')
        final=h['expected']['final'];players=h['players'];eliminated=[s for s,v in zip(players,final) if v==0]
        expected={'id':h['id'],'players':players,'stacks':h['stacks'],'bb':h['bb'],'previousBB':previous['bb'] if previous else None,'button':players[h['button']],'final':final,'eliminated':eliminated}
        need(l==expected and sum(h['stacks'])==total,'tournament level ledger')
        if previous:
            need(h['players']==[s for s,v in zip(previous['players'],previous['final']) if v>0] and h['stacks']==[v for v in previous['final'] if v>0] and h['bb']>previous['bb'] and l['button']==next_button,'carry, blind progression or next button')
        survivors=[s for s,v in zip(players,final) if v>0]
        if i<3:
            need(len(survivors)>=2,'premature finish')
            oldbb=(h['button']+(1 if len(players)==2 else 2))%len(players)
            clock=players[oldbb+1:]+players[:oldbb+1]
            nextbb=next(s for s in clock if s in survivors)
            next_button=survivors[(survivors.index(nextbb)-(1 if len(survivors)==2 else 2))%len(survivors)]
        else:need(len(survivors)==1 and sum(final)==total,'tournament finish')
        previous=l
    return data


def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))


def positions(h):
    n=len(h['players']);b=h['button'];sb=(b+(0 if n==2 else 1))%n;bb=(b+(1 if n==2 else 2))%n
    return {s:('Button / small blind' if i==b==sb else 'Button' if i==b else 'Small blind' if i==sb else 'Big blind' if i==bb else 'Other seat') for i,s in enumerate(h['players'])}


def frame_view(h,f,renderer):
    pos=positions(h)
    text=[]
    if f['kind']=='street':
        text.append('Blinds are posted before voluntary action.' if f['street']=='preflop' else 'The previous street is settled. Current-street commitments reset; earlier contributions stay in the pot.')
    elif f['kind']=='action':
        a=f['action'];typ=a['type']
        sentence='Seat '+a['seat']+' '+{'check':'checks','fold':'folds','call':'calls','bet':'bets','raise':'raises','all-in':'moves all-in'}[typ]+'. '
        if typ in ('bet','raise','all-in'):
            sentence+='Adds '+str(a['add'])+' counters, bringing this street’s contribution to '+str(a['to'])+'; wager increases by '+str(a['increase'])+'.'
        elif typ=='call':sentence+='Adds '+str(a['add'])+' counters to reach '+str(a['to'])+' this street.'
        elif typ=='fold':sentence+='Any previous commitments remain in the pot.'
        else:sentence+='No new counters are committed.'
        text.append(sentence)
        if f['refund']:text.append('Uncalled '+str(f['refund']['amount'])+' returned to seat '+f['refund']['seat']+'.')
    elif f['kind']=='runout':text.append('No new betting round is needed. Reveal the next community card(s); stacks and pot do not change.')
    else:
        text.append('The hand ends without a showdown.' if f['terminal']=='fold-out' else 'Compare the strongest eligible five-card hands. Settle each pot separately.')
        for i,p in enumerate(f['pots']):
            text.append(('Main pot' if i==0 else 'Side pot '+str(i))+': '+str(p['amount'])+' counters; eligible '+', '.join(p['eligible'])+'; '+', '.join(x['seat']+' receives '+str(x['amount']) for x in p['distribution'])+'.')
        for s,v in zip(h['players'],f['refunds']):
            if v:text.append('Uncalled return to '+s+': '+str(v)+'.')
    if f['kind']!='result':
        if f['terminal']=='all-in runout':text.append('At most one live player has counters to bet. No further betting is required.')
        elif f['terminal']=='fold-out':text.append('Only one eligible player remains; settle the matched pot.')
        elif f['terminal']=='street complete':text.append('This street is complete.')
        else:
            text.append('Next actor: '+f['actor']+'. Current wager '+str(f['wager'])+'; call adds '+str(f['call'])+'. Available actions: '+', '.join(f['legal'])+'.'+(' Minimum full bet/raise-to: '+str(f['minTo'])+'.' if f['minTo'] is not None else ''))
    out='<p>'+escape(' '.join(text))+'</p>'
    out+='<p><strong>Community cards:</strong></p>'+(renderer(h['board'][:f['visible']]) if f['visible'] else '<p>None revealed.</p>')
    # Reveal the focal seat only before showdown. All other private cards
    # stay out of the displayed frame until eligible showdown.
    for i,s in enumerate(h['players']):
        if i==0 or f['kind']=='result' and f['terminal']=='showdown' and not f['folded'][i]:
            out+='<p><strong>Seat '+s+' private cards:</strong></p>'+renderer(h['holdings'][i])
            if f['kind']=='result' and f['terminal']=='showdown' and not f['folded'][i]:
                rank,best=rules.best_five(h['holdings'][i]+h['board'])
                out+='<p>Strongest five: '+escape(describe(rank))+'.</p>'+renderer(best[0])
    out+='<ul class="pfgr-ledger">'+''.join('<li><strong>Seat '+s+' ('+pos[s]+')</strong>: behind '+str(f['behind'][i])+', street paid '+str(f['paid'][i])+', earlier '+str(f['earlier'][i])+('; folded' if f['folded'][i] else '; all-in' if f['kind']!='result' and f['behind'][i]==0 else '; eliminated' if f['kind']=='result' and f['behind'][i]==0 and h['id'].startswith('tourney-') else '')+'</li>' for i,s in enumerate(h['players']))+'</ul>'
    out+='<p><strong>Pot: '+str(f['pot'])+'</strong>. Total counters: '+str(sum(h['stacks']))+'.</p>'
    return out


def panel(title,body):
    return '<section data-pfgr-frame class="pfgr-frame"><h4>'+escape(title)+'</h4>'+body+'</section>'


def controls():
    return ('<div data-pfgr-controls hidden><p data-pfgr-status role="status" aria-live="polite" aria-atomic="true"></p>'
            '<div class="pfgr-actions"><button type="button" data-pfgr-prev>Previous step</button>'
            '<button type="button" data-pfgr-next>Next step</button><button type="button" data-pfgr-reset>Replay from start</button></div></div>')


def frame_title(f):
    return f['street'].capitalize()+': '+{'street':'start','action':'action','runout':'all-in runout','result':'result'}[f['kind']]


def hand_view(h,renderer):
    return ''.join(panel(str(i)+'. '+frame_title(f),frame_view(h,f,renderer)) for i,f in enumerate(h['frames'],1))


def level_intro(h,l):
    old=l['previousBB']
    info='Blinds '+str(h['bb']//2)+' / '+str(h['bb'])+'. Button: seat '+l['button']+'.'
    if old:info+=' The big blind increased from '+str(old)+' to '+str(h['bb'])+' without adding or removing counters.'
    items=[]
    for s,v in zip(h['players'],h['stacks']):
        now=str(Fraction(v,h['bb']))
        extra='; at the prior big blind the same stack was '+str(Fraction(v,old))+' BB' if old else ''
        items.append('<li>Seat '+s+': '+str(v)+' counters = '+now+' BB'+extra+'.</li>')
    return '<p>'+escape(info)+'</p><ul>'+''.join(items)+'</ul><p>Stack depth is measured relative to the big blind; tournament counters do not have a fixed cash redemption value.</p>'


def render(root,renderer):
    d=load(root)
    hands=''.join('<details class="poker-details pfgr-case" id="pf-'+h['id']+'" data-pfgr><summary>'+escape(h['title'])+'</summary><div>'+controls()+hand_view(h,renderer)+'</div></details>' for h in d['hands'])
    t=d['tournament'];steps=[]
    for h,l in zip(t['hands'],t['levels']):
        steps.append(panel(h['title'],level_intro(h,l)))
        steps.append(hand_view(h,renderer))
        removed=', '.join(l['eliminated']) or 'None'
        steps.append(panel('Level result','<p>Eliminated seats: '+escape(removed)+'.</p><p>'+escape('; '.join(s+': '+str(v)+' counters' for s,v in zip(l['players'],l['final'])))+'. Total counters conserved: '+str(sum(l['final']))+'.</p>'+('<p>Only one player remains. The scripted tournament ends; there is no cash prize or wagering.</p>' if h is t['hands'][-1] else '<p>Only positive stacks carry into the next hand. The next big blind moves clockwise to the next surviving seat.</p>')))
    return ('<section class="viewer-example pfgr" id="pf-guided-table" aria-labelledby="pf-guided-title"><h2 id="pf-guided-title">Guided poker table (P03)</h2>'
            '<p>Four complete scripted fictional hands. Follow the dealer button, blinds, cards, stacks, commitments, pot and next eligible actor. Read the state before revealing the next action; no recommended betting strategy is implied. Study away from play.</p>'
            '<p>With JavaScript, step backward or forward and replay from the start. Without scripts, read the panels in order. Opposing holdings are displayed only at eligible showdown in the stepped view. The fixed model excludes antes, rake and irregular procedures. No accounts, scoring, prizes or saved answers. Qualified teaching review pending.</p>'
            +hands+'</section><section class="viewer-example pfgr" id="pf-tournament-simulator" aria-labelledby="pf-tournament-title"><h2 id="pf-tournament-title">Simulated tournament introduction (P12)</h2>'
            '<p>Three scripted hands form one fictional mini-tournament. Start with three equal stacks and 180 total counters. Big blinds rise from 2 to 4 to 8. Follow effective stack depth, elimination, surviving stacks and the heads-up button exception. This is a mechanics demonstration, not a realistic blind schedule, entry plan, monetary payout model or strategy recommendation.</p>'
            '<details class="poker-details pfgr-case" data-pfgr id="pf-mini-tournament"><summary>Replay the fictional mini-tournament</summary><div>'+controls()+''.join(steps)+'</div></details>'
            '<p>Review <a href="/poker/first-decisions/#pf-l26">cash games versus tournaments (L26)</a> and <a href="/poker/betting-with-a-purpose/#pf-l28">responsible play (L28)</a>. No real wager is needed.</p></section>')


def head(page,root):
    if page['path']!=ROUTE:return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
