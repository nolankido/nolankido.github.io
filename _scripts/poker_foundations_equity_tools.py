"""P08/P09 exact pot price and precomputed, exhaustively checked heads-up equity."""
from fractions import Fraction
from itertools import combinations
from hashlib import sha256
from html import escape
from pathlib import Path
import json
import re
import poker_foundations_rules as rules
import poker_foundations_math as maths

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-equity-tools.json'
JS='assets/poker-foundations-equity-tools.js'
CSS='assets/poker-foundations-equity-tools.css'
LIMIT=999999999
OUTCOMES=('win','tie','lose')

def need(ok, why):
    if not ok:raise ValueError('Equity tools: '+why)

def percent_input(raw):
    need(type(raw) is str and re.fullmatch(r'(?:0|[1-9]\d{0,2})(?:\.\d{1,2})?',raw,flags=re.ASCII) is not None,'invalid assumed equity percent')
    value=Fraction(raw)/100
    need(0<=value<=1,'assumed equity outside [0,1]')
    return value

def pot_price(pot,call,equity=''):
    need(type(pot) is int and type(call) is int and 0<pot<=LIMIT and 0<=call<=pot,'positive current pot and matched call required')
    need(type(equity) is str,'equity input type')
    e=percent_input(equity) if equity else None
    threshold=rules.pot_odds(pot,call)
    relation='free' if not call else 'unknown' if e is None else 'above' if e>threshold else 'below' if e<threshold else 'equal'
    ev=rules.call_ev(e,pot,call) if call and e is not None else None
    return {'threshold':str(threshold),'relation':relation,'ev':str(ev) if ev is not None else None}

def equity_counts(hero,opponent,board):
    """Uniform unordered final board runouts, known heads-up hands, no dead cards."""
    hands,shared=rules.deal([hero,opponent],board)
    need(len(shared) in (3,4,5),'only flop, turn or river')
    if len(shared)==4:
        return maths.river_counts(hero,opponent,board)
    seen=set(hands[0]+hands[1]+shared)
    unseen=[x for x in maths.DECK if x not in seen]
    count=dict.fromkeys(OUTCOMES,0)
    for future in combinations(unseen,5-len(shared)):
        complete=list(shared+future)
        result=rules.showdown(hero,opponent,complete)
        count[{'a':'win','split':'tie','b':'lose'}[result]]+=1
    need(sum(count.values())=={3:990,5:1}[len(shared)],'enumeration partition')
    return count

def metrics(c):
    need(type(c) is dict and set(c)==set(OUTCOMES) and all(type(v) is int and 0<=v<=990 for v in c.values()),'invalid counts')
    n=sum(c.values())
    need(n in (1,44,990),'unsupported runout count')
    return n,{k:Fraction(c[k],n) for k in OUTCOMES},Fraction(2*c['win']+c['tie'],2*n)

def validate(d):
    need(type(d) is dict and set(d)=={'version','odds','equity'} and type(d['version']) is int and d['version']==1,'data schema')
    need(type(d['odds']) is list and len(d['odds'])==8 and type(d['equity']) is list and len(d['equity'])==10,'inventory')
    for i,c in enumerate(d['odds'],1):
        need(type(c) is dict and set(c)=={'id','pot','call','equity','expected'} and c['id']==f'odds-{i:02}','odds fixture ID/schema')
        need(c['expected']==pot_price(c['pot'],c['call'],c['equity']),'odds fixture result')
    seen=set()
    for i,c in enumerate(d['equity'],1):
        need(type(c) is dict and set(c)=={'id','hero','opponent','board','title','expected'} and c['id']==f'equity-{i:02}','equity fixture ID/schema')
        need(type(c['title']) is str and bool(c['title'].strip()),'fixture title')
        counts=equity_counts(c['hero'],c['opponent'],c['board'])
        metrics(c['expected'])
        need(counts==c['expected'],'exact equity fixture mismatch')
        sig=(tuple(sorted(c['hero'])),tuple(sorted(c['opponent'])),tuple(sorted(c['board'])))
        need(sig not in seen,'duplicate equity scenario')
        seen.add(sig)
    return d

def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))

def attr(d):
    return escape(json.dumps(d,separators=(',',':')),quote=True)

def odds_view(c):
    e=c['expected'];p=c['pot'];k=c['call'];v=c['equity']
    intro=f'<p>Current pot {p}; additional call {k} counters'+('; assumed pot-share equity '+escape(v)+'%' if v else '')+'.</p>'
    result='<p>Final pot '+str(p+k)+'. Break-even equity: '+escape(maths.percent(Fraction(e['threshold'])))+'. Formula: '+str(k)+' / ('+str(p)+' + '+str(k)+').</p>'
    if e['relation']=='free':
        result+='<p>There is no additional call cost and no positive-cost call/fold comparison. Do not infer a betting action from the zero threshold.</p>'
    elif e['relation']=='unknown':
        result+='<p>No equity assumption entered. Price alone does not establish a profitable call.</p>'
    else:
        result+='<p>The supplied equity is '+e['relation']+' the break-even threshold. Exact modeled chip EV relative to folding: '+escape(e['ev'])+' counters. It assumes no future decisions, fees or prize effects.</p>'
    return '<details class="poker-details pfme-case" id="pf-'+c['id']+'"><summary>Worked example '+c['id'][-2:]+'</summary><div>'+intro+result+'</div></details>'

def odds_section(d):
    presets=[{k:c[k] for k in ('pot','call','equity')} for c in d]
    options=''.join(f'<option value="{i}">Example {i+1}: pot {c["pot"]}, call {c["call"]}</option>' for i,c in enumerate(d))
    return ('<section class="viewer-example pfme" id="pf-pot-odds-trainer" aria-labelledby="pf-pot-odds-title" data-pfme-odds="'+attr(presets)+'"><h2 id="pf-pot-odds-title">Pot odds trainer (P08)</h2>'
            '<p>Use fictional counters. Enter the current eligible matched pot including the opponent’s wager, and the additional cost to call. The final pot equals current pot plus call. The break-even expected pot share equals call / final pot. Exclude uncalled excess and inaccessible side pots; the additional matched call cannot exceed the current pot. Use whole counters up to 999,999,999.</p>'
            '<p>For an optional comparison, enter an assumed pot-share equity percentage with at most two decimal places. It is not estimated from your cards. Modeled call EV relative to folding is equity × final pot minus call. Assumes one eligible pot, no further betting, no rake, and no tournament prize effects. A zero-cost action has no positive-cost call decision. No account, wager, saved input or advice for live play.</p>'
            '<fieldset data-pfme-controls hidden><legend>Calculate the price and optional modeled EV</legend>'
            '<label>Load a worked example<select data-pfme-preset><option value="">Choose example</option>'+options+'</select></label>'
            '<button type="button" data-pfme-load>Load inputs</button>'
            '<label>Current pot (opponent wager included)<input type="text" inputmode="numeric" maxlength="9" data-pfme-pot></label>'
            '<label>Additional call cost<input type="text" inputmode="numeric" maxlength="9" data-pfme-call></label>'
            '<label>Assumed equity percentage (optional)<input type="text" inputmode="decimal" maxlength="6" data-pfme-assumed></label>'
            '<div class="pfme-actions"><button type="button" data-pfme-calculate>Calculate</button><button type="button" data-pfme-reset>Clear inputs</button></div>'
            '<p data-pfme-result aria-live="polite" aria-atomic="true"></p><p data-pfme-status role="status" aria-live="polite"></p></fieldset>'
            '<p>Try a calculation on paper first. The examples below remain readable without scripts. Compare exact fractions before rounding percentages.</p>'
            +''.join(odds_view(c) for c in d)+'<p>Review <a href="/poker/betting-with-a-purpose/#pf-l23">L23: pot odds</a> or the original <a href="/poker/pot-odds-workshop/">pot odds workshop</a>.</p></section>')

def measure(label,count,n,f):
    return ('<div class="pfme-measure"><strong>'+escape(label)+': '+str(count)+' of '+str(n)+'; '+escape(maths.percent(f))+'</strong>'
            '<meter min="0" max="'+str(n)+'" value="'+str(count)+'" aria-label="'+escape(label,quote=True)+'"></meter></div>')

def equity_view(c,renderer):
    e=c['expected'];n,p,share=metrics(e);street={3:'flop',4:'turn',5:'river'}[len(c['board'])]
    group=lambda label,cards:'<p><strong>'+label+'</strong></p>'+renderer(cards)
    body=group('Player A (your cards)',c['hero'])+group('Player B (known opposing cards)',c['opponent'])+group('Shared '+street+' board',c['board'])
    method={3:'45 unseen cards; all 990 unordered two-card board completions.',4:'44 unseen cards; all 44 possible river cards.',5:'No future cards; one completed showdown.'}[len(c['board'])]
    body+='<p>Exact precomputed enumeration: '+method+' Opposing cards are shown and excluded from the unseen deck; no other dead cards are assumed. Every complete board has equal weight.</p>'
    fields=('<fieldset data-pfme-controls hidden><legend>Predict before revealing the counts</legend>'
            '<label>Most frequent outcome for Player A<select data-pfme-leader><option value="">Choose</option><option value="win">Win</option><option value="tie">Tie</option><option value="lose">Loss</option><option value="multiple">More than one shares the highest count</option></select></label>'
            '<label>Player A equity compared with outright win probability<select data-pfme-relation><option value="">Choose</option><option value="greater">Greater</option><option value="equal">Equal</option><option value="less">Less</option></select></label>'
            '<div class="pfme-actions"><button type="button" data-pfme-check>Check prediction</button><button type="button" data-pfme-reset>Clear</button></div><p data-pfme-status role="status" aria-live="polite" aria-atomic="true"></p></fieldset>')
    solution=''.join(measure(label,e[k],n,p[k]) for k,label in [('win','Outright wins'),('tie','Ties'),('lose','Losses')])
    solution+='<div class="pfme-measure"><strong>Expected pot share (equity): '+escape(maths.percent(share))+'</strong><meter min="0" max="'+str(2*n)+'" value="'+str(2*e['win']+e['tie'])+'" aria-label="Expected pot share"></meter></div>'
    solution+='<p>Equity = (wins + half of ties) / all runouts = (2 × '+str(e['win'])+' + '+str(e['tie'])+') / (2 × '+str(n)+') = '+str(share)+'. '+('Ties raise expected pot share above outright win probability.' if e['tie'] else 'With zero ties, equity equals outright win probability.')+' Exact fractions are authoritative; shown percentages are rounded to two decimals.</p>'
    solution+='<p>These probabilities are conditional on the two known hands, the board, uniform runouts and one evenly split heads-up pot. They do not estimate a hidden range, equity realization, future betting or tournament payout value.</p>'
    return ('<details class="poker-details pfme-case" id="pf-'+c['id']+'" data-pfme-equity="'+attr(e)+'"><summary>'+escape(c['title'])+' ('+street+')</summary><div>'+body+fields+
            '<details class="poker-details" data-pfme-answer><summary>Reveal exact outcome counts and equity</summary><div>'+solution+'</div></details></div></details>')

def render(root,renderer):
    d=load(root)
    return (odds_section(d['odds'])+'<section class="viewer-example pfme" id="pf-equity-visualizer" aria-labelledby="pf-equity-title"><h2 id="pf-equity-title">Equity visualizer (P09)</h2>'
            '<p>Ten fixed known-hand heads-up examples. Compare win, tie and loss counts with expected pot share. Flop results enumerate all 990 possible unordered boards, turn results all 44 river cards, and completed river results one outcome. No random sampling, seed, confidence interval or solver is involved. No unknown-range or multiway equity is claimed.</p>'
            '<p>Predict each result, then reveal the exact counts. The four labeled bars have textual equivalents. Native explanations work without JavaScript; no account, wagering, score or saved responses. Draft teaching review pending.</p>'
            +''.join(equity_view(c,renderer) for c in d['equity'])+
            '<p>Review <a href="/poker/turn-and-river-decisions/#pf-l22">L22: probability</a> and <a href="/poker/betting-with-a-purpose/#pf-l24">L24: equity and expected value</a>. Use only for study away from live play.</p></section>')

def head(page,root):
    if page['path']!=ROUTE:return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
