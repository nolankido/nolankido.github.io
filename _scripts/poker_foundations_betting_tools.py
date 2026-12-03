"""Render P05/P10 fixtures. P05 uses a bounded JS one-street model; P10 uses shared exact hand ranks."""
import json
from pathlib import Path
from hashlib import sha256
from html import escape
import poker_foundations_rules as rules

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-betting-tools.json'
JS='assets/poker-foundations-betting-tools.js'
CSS='assets/poker-foundations-betting-tools.css'

def need(ok, why):
    if not ok:
        raise ValueError('Betting tools: '+why)

def settlement(c):
    """Exact settled contributions, with odd counters clockwise after button."""
    need(type(c) is dict and set(c)=={'id','title','paid','folded','button','board','holdings','expected'},'settlement schema')
    paid,folded=c['paid'],c['folded']
    need(type(paid) is list and 2<=len(paid)<=6 and all(type(x) is int and 1<=x<=1000 for x in paid),'contributions')
    n=len(paid)
    need(type(folded) is list and len(folded)==n and all(type(x) is bool for x in folded) and not all(folded),'folds')
    need(type(c['button']) is int and 0<=c['button']<n,'button')
    hands,board=rules.deal(c['holdings'],c['board'])
    need(len(hands)==n and len(board)==5,'complete deal')
    seats=list('ABCDEF'[:n])
    scores={s:rules.best_five(h+board)[0] for s,h in zip(seats,hands)}
    layers=rules.pot_layers(dict(zip(seats,paid)),[s for s,f in zip(seats,folded) if f])
    awards=dict.fromkeys(seats,0)
    refunds=[layers['refunds'].get(s,0) for s in seats]
    clock=seats[c['button']+1:]+seats[:c['button']+1]
    rows=[]
    for p in layers['pots']:
        best=max(scores[s] for s in p['eligible'])
        winners=[s for s in clock if s in p['eligible'] and scores[s]==best]
        share,odd=divmod(p['amount'],len(winners))
        distribution={s:share+(i<odd) for i,s in enumerate(winners)}
        for s,v in distribution.items():awards[s]+=v
        rows.append({'amount':p['amount'],'eligible':list(p['eligible']),'winners':winners,'distribution':distribution})
    result={'awards':list(awards.values()),'refunds':refunds,'amounts':[p['amount'] for p in rows]}
    need(sum(result['awards'])+sum(refunds)==sum(paid),'conservation')
    need(all(not f or awards[s]==0 and refunds[i]==0 for i,(s,f) in enumerate(zip(seats,folded))),'folded award or refund')
    need(result==c['expected'],'authored expected settlement mismatch')
    return result,rows,[list(scores[s]) for s in seats]

def load(root):
    d=json.loads((Path(root)/DATA).read_text(encoding='utf-8'))
    need(type(d) is dict and set(d)=={'version','betting','settlement'} and type(d['version']) is int and d['version']==1,'schema')
    need(type(d['betting']) is list and len(d['betting'])==10 and type(d['settlement']) is list and len(d['settlement'])==10,'inventory')
    for i,c in enumerate(d['betting'],1):
        need(type(c) is dict and set(c)=={'id','title','street','button','minBet','stacks','earlier','line','expected'} and c['id']==f'bet-{i:02}','bet schema')
        need(type(c['stacks']) is list,'stacks')
        n=len(c['stacks'])
        need(type(c['title']) is str and c['title'] and n in range(2,7) and type(c['button']) is int and 0<=c['button']<n and c['street'] in ('preflop','flop'),'table')
        need(type(c['minBet']) is int and 2<=c['minBet']<=100 and c['minBet']%2==0 and all(type(x) is int and c['minBet']<x<=1000 for x in c['stacks']),'stack bounds')
        need(type(c['earlier']) is list and len(c['earlier'])==n and all(type(x) is int and 0<=x<=1000 and x==c['earlier'][0] for x in c['earlier']),'earlier')
        need(c['street']!='preflop' or not any(c['earlier']),'preflop earlier')
        need(type(c['line']) is list and 1<=len(c['line'])<=40,'worked line')
        for move in c['line']:
            need(type(move) is list and len(move) in (2,3) and move[0] in list('ABCDEF'[:n]) and move[1] in ('fold','check','call','bet','raise','all-in'),'move')
            need((move[1] in ('bet','raise'))==(len(move)==3) and (len(move)==2 or type(move[2]) is int and 1<=move[2]<=1000),'amount')
        e=c['expected']
        need(type(e) is dict and set(e)=={'paid','behind','folded','pot','terminal','refund'},'worked expected schema')
        need(all(type(e[k]) is list and len(e[k])==n and all(type(x) is int and 0<=x<=1000 for x in e[k]) for k in ('paid','behind')),'expected ledger')
        need(type(e['folded']) is list and len(e['folded'])==n and all(type(x) is bool for x in e['folded']),'expected folds')
        need(type(e['pot']) is int and e['pot']==sum(e['paid'])+sum(c['earlier']) and all(p+b==s for p,b,s in zip(e['paid'],e['behind'],c['stacks'])),'expected conservation')
        need(e['terminal'] in ('street complete','all-in runout','fold-out'),'terminal')
        need(e['refund'] is None or type(e['refund']) is dict and set(e['refund'])=={'seat','amount'} and e['refund']['seat'] in list('ABCDEF'[:n]) and type(e['refund']['amount']) is int and 1<=e['refund']['amount']<=1000,'refund')
    for i,c in enumerate(d['settlement'],1):
        need(type(c) is dict and c.get('id')==f'pot-{i:02}' and type(c.get('title')) is str and c['title'],'pot identity')
        settlement(c)
    return d

def attr(v):
    return escape(json.dumps(v,separators=(',',':')),quote=True)

def seats(values):
    return ', '.join(f'{s}: {v}' for s,v in zip('ABCDEF',values))

def bet_case(c):
    e=c['expected'];title=escape(c['title'])
    worked='; '.join('Seat '+m[0]+' '+m[1]+(' to '+str(m[2]) if len(m)==3 else '') for m in c['line'])
    return (f'<details class="poker-details pfb-case" id="pf-{c["id"]}" data-pfb-bet="{attr(c)}"><summary>{title}</summary><div>'
            f'<p>Street: {c["street"]}. Button: {"ABCDEF"[c["button"]]}. Minimum bet: {c["minBet"]}. Starting stacks before any street payments: {seats(c["stacks"])}. Earlier contributions: {seats(c["earlier"])}.</p>'
            '<p>Control each acting seat in order. Choose any legal action; this is not a strategy quiz. The simulator ends the current street only.</p>'
            '<fieldset data-pfb-controls hidden><legend>Rehearse the betting round</legend><p data-pfb-ledger></p><p data-pfb-status role="status" aria-live="polite" aria-atomic="true"></p>'
            '<label>Legal action <select data-pfb-action></select></label><label>New total paid this street (bet-to or raise-to, not raise-by) <input type="number" inputmode="numeric" step="1" data-pfb-amount disabled></label>'
            '<div class="pfb-actions"><button type="button" data-pfb-apply>Apply action</button><button type="button" data-pfb-reset>Reset round</button><button type="button" data-pfb-worked>Replay worked line</button></div><p data-pfb-log></p></fieldset>'
            '<details class="poker-details"><summary>Worked line and end ledger (paper fallback)</summary><div><p>'+escape(worked)+'.</p>'
            f'<p>End: {escape(e["terminal"])}. Street commitments: {seats(e["paid"])}. Remaining stacks: {seats(e["behind"])}. Matched pot: {e["pot"]}.</p>'
            +('<p>Uncalled '+str(e['refund']['amount'])+' returned to seat '+e['refund']['seat']+'.</p>' if e['refund'] else '')
            +'<p>All earlier and current commitments plus remaining stacks conserve the original counter total. No winner is awarded here.</p></div></details></div></details>')

def pot_case(c,renderer):
    result,rows,ranks=settlement(c)
    payload={'paid':c['paid'],'folded':c['folded'],'button':c['button'],'ranks':ranks}
    roster=''.join('<li>Seat '+s+': '+str(v)+' committed'+(' (folded; ineligible)' if f else ' (eligible for matched layers)')+'</li>' for s,v,f in zip('ABCDEF',c['paid'],c['folded']))
    hands=''.join('<div><p>Seat '+s+(' (folded; shown only for study)' if f else '')+'</p>'+renderer(h)+'</div>' for s,f,h in zip('ABCDEF',c['folded'],c['holdings']))
    labels=''.join('<label>'+kind+' to seat '+s+' <input type="number" inputmode="numeric" min="0" max="'+str(sum(c['paid']))+'" step="1" data-pfb-value></label>' for kind in ('Pot award','Uncalled refund') for s in 'ABCDEF'[:len(c['paid'])])
    detail=''.join('<li>'+('Main pot' if i==0 else 'Side pot '+str(i))+': '+str(p['amount'])+'; eligible '+', '.join(p['eligible'])+'; winner(s) '+', '.join(p['winners'])+'; awards '+', '.join(s+': '+str(v) for s,v in p['distribution'].items())+'.</li>' for i,p in enumerate(rows))
    return (f'<details class="poker-details pfb-case" id="pf-{c["id"]}" data-pfb-pot="{attr(payload)}"><summary>{escape(c["title"])}</summary><div>'
            '<p>Settled fictional contributions. Button: seat '+ 'ABCDEF'[c['button']]+'.</p><ul>'+roster+'</ul><p>Shared board</p>'+renderer(c['board'])+hands+
            '<p>Compute each separate pot, then enter each seat’s award and uncalled refund. Folded contributions remain; folded cards cannot win.</p>'
            '<fieldset data-pfb-controls hidden><legend>Enter awards and refunds (including zero)</legend>'+labels+
            '<div class="pfb-actions"><button type="button" data-pfb-apply>Check settlement</button><button type="button" data-pfb-reset>Clear answers</button></div><p data-pfb-status role="status" aria-live="polite" aria-atomic="true"></p></fieldset>'
            '<details class="poker-details" data-pfb-answer><summary>Reveal exact pot layers and awards</summary><div><ol>'+detail+'</ol><p>Pot awards: '+seats(result['awards'])+'. Uncalled refunds: '+seats(result['refunds'])+'. Total returned or awarded: '+str(sum(c['paid']))+'. Each pot is split independently; odd counters follow clockwise winning-seat order after the button.</p></div></details></div></details>')

def render(root,renderer):
    d=load(root)
    return ('<section class="viewer-example pfb" id="pf-betting-simulator" aria-labelledby="pf-betting-title"><h2 id="pf-betting-title">Betting simulator (P05)</h2>'
            '<p>Ten one-street fictional rehearsals. Play each acting seat, compare full raises and short all-ins, and watch the exact commitments and stacks. A raise-to total is different from its increase over the previous wager. Calls add only the amount owed, capped by your remaining stack.</p>'
            '<p>Scope: standard full blinds or a fresh flop, equal previous contributions, whole counters, no antes, rake, incomplete opening bets, short forced blinds, irregular procedures or further streets. Starting stacks exceed the minimum bet. Folding is offered only when facing a wager in this teaching model. This is not a complete tournament simulator or a betting recommendation. No account, prize, storage or wager.</p>'
            '<p>Rule reference: <a href="https://www.pokertda.com/view-poker-tda-rules/">Poker TDA 2026 v1.1</a>, rules 45 and 49; venue procedures vary. For study away from live play. Draft teaching review pending.</p>'
            +''.join(bet_case(c) for c in d['betting'])+'</section><section class="viewer-example pfb" id="pf-side-pot-simulator" aria-labelledby="pf-side-pot-title"><h2 id="pf-side-pot-title">Side-pot simulator (P10)</h2>'
            '<p>Ten completed fictional deals with settled contributions. Practice pot eligibility, uncalled returns, split pots and exact integer awards. For odd counters use the clockwise order of tied winners starting left of the button, separately for each pot (TDA rules 21 and 23). All counters are the smallest denomination. No rake or external prizes.</p>'
            +''.join(pot_case(c,renderer) for c in d['settlement'])+'</section>')

def head(page,root):
    if page['path']!=ROUTE:return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
