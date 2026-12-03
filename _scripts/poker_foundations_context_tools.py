"""T16A P06/P07: build-validated card and context fixtures; native explanations."""
from collections import Counter
from itertools import combinations
from hashlib import sha256
from html import escape
from pathlib import Path
import json
import poker_foundations_rules as rules
import poker_foundations_preflop as pre
import poker_foundations_postflop as post
from poker_foundations_hand_trainers import describe
from poker_hand_lab import card_name

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-context-tools.json'
JS='assets/poker-foundations-context-tools.js'
CSS='assets/poker-foundations-context-tools.css'
POSITIONS=('UTG','HJ','CO','BTN')
SHAPES={'pair':'Pocket pair','suited':'Suited non-pair','offsuit':'Offsuit non-pair'}
GAPS={'pair':'Same rank (pair)','connector':'Adjacent ranks (high-ace order)','one-gap':'One rank between','two-gap':'Two ranks between','separated':'Three or more ranks between'}
PAIRINGS={'unpaired':'No repeated rank','pair':'One pair','two-pair':'Two pair','trips':'Three of a kind','full-house':'Three of a kind and a pair','quads':'Four of a kind'}
CONNECTION={'few-ranks':'Fewer than three distinct ranks; not assessed','fits':'All distinct ranks fit a five-rank straight window','not-fits':'No one five-rank straight window contains all distinct ranks'}
CANDIDATE={'possible':'Physically possible, not known','blocked':'Impossible: at least one card already visible'}

def need(ok, message):
    if not ok:raise ValueError('Context tools: '+message)

def starting(c):
    need(type(c) is dict and set(c)=={'id','cards','pos','actions','heroBB','oppBB','format','expected'},'starting schema')
    a,b=rules.card_list(c['cards'],{2})
    need(c['pos'] in POSITIONS and type(c['actions']) is list and len(c['actions'])==POSITIONS.index(c['pos']),'first-pass action prefix must match position')
    need(c['format'] in ('cash','tournament'),'game format')
    need(all(type(c[k]) is int and 1<=c[k]<=1000 for k in ('heroBB','oppBB')),'whole positive stack depth')
    shape=pre.evaluate({'kind':'hand-shape','cards':c['cards']})[0]
    hi,lo=sorted((rules.RANKS.index(a[0]),rules.RANKS.index(b[0])),reverse=True)
    gap='pair' if hi==lo else {1:'connector',2:'one-gap',3:'two-gap'}.get(hi-lo,'separated')
    prior=pre.history(c['actions'])
    notation=rules.RANKS[hi]+rules.RANKS[lo]+('' if shape=='pair' else 's' if shape=='suited' else 'o')
    return {'shape':shape,'gap':gap,'prior':prior,'effective':min(c['heroBB'],c['oppBB']),
            'notation':notation,'wheel':shape!='pair' and {a[0],b[0]}<=set('A2345')}

def pairing(board):
    counts=sorted(Counter(c[0] for c in board).values(),reverse=True)
    if counts[0]==4:return 'quads'
    if counts[0]==3:return 'full-house' if counts[1:2]==[2] else 'trips'
    if counts[0]==2:return 'two-pair' if counts[1:2]==[2] else 'pair'
    return 'unpaired'

def has_flush(cards):
    return max(Counter(c[1] for c in cards).values())>=5

def board(c):
    need(type(c) is dict and set(c)=={'id','hero','board','candidate','expected'},'board schema')
    pool=post.known(c['hero'],c['board'])
    cand=rules.card_list(c['candidate'],{2})
    ranks={x[0] for x in c['board']}
    remaining=5-len(c['board'])
    st,fl=post.straight_exists(pool),has_flush(pool)
    straight=post.straight_targets(c['hero'],c['board']) if remaining and not st else set()
    flush=set()
    if remaining and not fl:
        for suit,count in Counter(x[1] for x in pool).items():
            if count==4:flush |= post.flush_targets(c['hero'],c['board'],suit)
    unused=[x for x in post.DECK if x not in pool]
    def backdoor(made,targets,predicate):
        if remaining!=2 or made or targets:return False
        return any(predicate(pool+(a,b)) for a,b in combinations(unused,2))
    def ordered(cards):
        return [x for x in post.DECK if x in cards]
    return {'pairing':pairing(c['board']),'maxSuit':max(Counter(x[1] for x in c['board']).values()),
            'connection':'few-ranks' if len(ranks)<3 else 'fits' if any(ranks<=w for w in post.WINDOWS) else 'not-fits',
            'made':rules.best_five(pool)[0][0],'straight':ordered(straight),'flush':ordered(flush),
            'union':ordered(straight|flush),'straightMade':st,'flushMade':fl,
            'straightBackdoor':backdoor(st,straight,post.straight_exists),'flushBackdoor':backdoor(fl,flush,has_flush),
            'remaining':remaining,'candidate':'blocked' if set(cand)&set(pool) else 'possible'}

def validate(d):
    need(type(d) is dict and set(d)=={'version','starting','boards'} and type(d['version']) is int and d['version']==1,'schema')
    for key,fn,prefix,n in [('starting',starting,'start',12),('boards',board,'board',16)]:
        need(type(d[key]) is list and len(d[key])==n,'inventory')
        seen=set()
        for i,c in enumerate(d[key],1):
            need(type(c) is dict and c.get('id')==f'{prefix}-{i:02}','fixture ID')
            result=fn(c)
            # Canonical JSON comparison distinguishes booleans from integer 0/1.
            need(json.dumps(c['expected'],sort_keys=True)==json.dumps(result,sort_keys=True),'fixture expected result mismatch')
            sig=json.dumps({k:v for k,v in c.items() if k not in ('id','expected')},sort_keys=True)
            need(sig not in seen,'duplicate scenario')
            seen.add(sig)
    return d

def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))

def config(kind,e):
    if kind=='starting':
        keys=('shape','gap','prior','effective')
        expected={k:str(e[k]) for k in keys}
    else:
        keys=('pairing','maxSuit','connection','made','straight','flush','union','candidate')
        expected={k:str(len(e[k]) if k in ('straight','flush','union') else e[k]) for k in keys}
    return {'kind':kind,'expected':expected}

def select(key,label,choices):
    opts=''.join('<option value="'+escape(str(k),quote=True)+'">'+escape(v)+'</option>' for k,v in choices.items())
    return '<label>'+escape(label)+'<select data-pfctx-field="'+key+'"><option value="">Choose an answer</option>'+opts+'</select></label>'

def number(key,label,maximum):
    return '<label>'+escape(label)+'<input type="number" inputmode="numeric" min="0" max="'+str(maximum)+'" step="1" data-pfctx-field="'+key+'"></label>'

def controls(fields):
    return ('<fieldset data-pfctx-controls hidden><legend>Answer before revealing the explanation</legend>'+fields+
            '<div class="pfctx-actions"><button type="button" data-pfctx-check>Check answers</button>'
            '<button type="button" data-pfctx-reset>Clear answers</button></div>'
            '<p data-pfctx-status role="status" aria-live="polite" aria-atomic="true"></p></fieldset>')

def wrap(c,kind,title,body,fields,solution):
    payload=escape(json.dumps(config(kind,c['expected']),separators=(',',':')),quote=True)
    return ('<details class="poker-details pfctx-case" id="pf-'+c['id']+'" data-pfctx-case data-pfctx-config="'+payload+'">'
            '<summary>'+escape(title)+'</summary><div>'+body+controls(fields)+
            '<details class="poker-details" data-pfctx-answer><summary>Reveal checked explanation</summary><div>'+solution+'</div></details></div></details>')

def start_view(c,renderer):
    e=c['expected'];pos=c['pos']
    body='<p>Private cards</p>'+renderer(c['cards'])+'<p>Six-handed first-pass position: '+pos+'. Format: '+c['format']+'. Earlier voluntary actions in order: '+escape(', '.join(c['actions']) or 'none')+'.</p>'
    body+='<p>Remaining stacks at the same moment: you '+str(c['heroBB'])+' BB; one specified opposing stack '+str(c['oppBB'])+' BB. Forced blinds excluded from the action history. This pairwise stack comparison is not a multiway stack model or exact price to call.</p>'
    fields=select('shape','Hand shape',SHAPES)+select('gap','High-ace rank gap',GAPS)+select('prior','Previous action',pre.ACTIONS)+number('effective','Pairwise effective stack behind (BB)',1000)
    wheel=(' Both ranks can be part of A-2-3-4-5; ace-low straight connectivity is separate from the high-ace gap.' if e['wheel'] else '')
    later='Acting from an earlier position generally leaves more players to act behind you.' if pos in ('UTG','HJ') else 'This later position has observed more first-pass actions, but players remain to act and can respond later.'
    solution='<p><strong>'+e['notation']+'</strong>: '+SHAPES[e['shape']]+'. '+GAPS[e['gap']]+'.'+wheel+'</p>'
    solution+='<p>Previous action: '+pre.ACTIONS[e['prior']]+'. Effective stack behind against the specified opponent: min('+str(c['heroBB'])+', '+str(c['oppBB'])+') = '+str(e['effective'])+' BB.</p>'
    solution+='<p>'+later+' Prior actions are observations, not confirmed opponent holdings. Remaining stack depth, price, other opponents, ranges and game format can change the decision. '+('Tournament payouts and elimination may also matter.' if c['format']=='tournament' else 'Cash-game fees and table rules may also matter.')+' No action is prescribed by hand class alone.</p>'
    solution+='<p>Review <a href="/poker/starting-hand-decisions/#pf-l11">starting-hand features</a>, <a href="/poker/ranges-for-beginners/#pf-l13">previous action</a> or <a href="/poker/starting-hand-decisions/#pf-l14">effective stacks</a>.</p>'
    return wrap(c,'starting','Starting-hand case '+c['id'][-2:]+': '+pos+', '+c['format'],body,fields,solution)

def target_list(cards):
    return '<span class="pfctx-targets">'+escape(', '.join(card_name(x) for x in cards) or 'None')+'</span>'

def target_status(e,name):
    if not e['remaining']:return 'No future board card; enter zero new targets.'
    if e[name+'Made']:return 'Already contains five cards forming this target; enter zero new targets.'
    if e[name+'Backdoor']:return 'No one-card completion, but a two-card backdoor path exists.'
    if e[name]:return 'One-card completion targets are listed below.'
    return 'No one-card completion and no two-card-only backdoor path available.'

def board_view(c,renderer):
    e=c['expected'];pool=post.known(c['hero'],c['board']);rank,best=rules.best_five(pool)
    street={3:'flop',4:'turn',5:'river'}[len(c['board'])]
    body='<p>Private cards</p>'+renderer(c['hero'])+'<p>Shared board ('+street+')</p>'+renderer(c['board'])+'<p>Proposed opponent holding (may be impossible)</p>'+renderer(c['candidate'])
    body+='<p>Use only your cards and the shared board as known cards. The proposed holding is not confirmed or removed from the unseen deck. Count distinct physical next cards completing a not-yet-made straight or flush. Enter zero for a target already made, no one-card completion, or the river. The count is not winning equity.</p>'
    fields=select('pairing','Repeated ranks on board',PAIRINGS)+select('maxSuit','Largest number of board cards in one suit',{str(i):str(i) for i in range(1,6)})+select('connection','Distinct board ranks: five-rank straight window',CONNECTION)+select('made','Best current hand category',post.CATEGORIES)+number('straight','New next-card straight targets',47)+number('flush','New next-card flush targets',47)+number('union','Distinct straight or flush targets (count overlaps once)',47)+select('candidate','Proposed opponent holding',CANDIDATE)
    solution='<p>Board pairing: '+PAIRINGS[e['pairing']]+'. Largest suit count: '+str(e['maxSuit'])+'. '+CONNECTION[e['connection']]+'.'
    if street=='flop':solution+=' Flop suit pattern: '+{1:'rainbow',2:'two-tone',3:'monotone'}[e['maxSuit']]+'.'
    solution+='</p><p>Current best five: '+escape(describe(rank))+'.</p>'+renderer(best[0])
    for name in ('straight','flush'):
        solution+='<p><strong>'+name.capitalize()+': '+str(len(e[name]))+' new next-card targets.</strong> '+escape(target_status(e,name))+' '+target_list(e[name])+'.</p>'
    overlap=len(set(e['straight'])&set(e['flush']))
    solution+='<p>Distinct union: '+str(len(e['union']))+' = '+str(len(e['straight']))+' + '+str(len(e['flush']))+' minus '+str(overlap)+' overlapping targets. '+target_list(e['union'])+'.</p>'
    solution+='<p>'+CANDIDATE[e['candidate']]+'. '+('The candidate shares a known physical card.' if e['candidate']=='blocked' else 'No visible card rules out these two cards, but the actual holding and its frequency are unknown.')+' Target completion may still lose. A river board has no future card; current hand strength can be described but there are no future draws.</p>'
    solution+='<p>Review <a href="/poker/first-flop-decisions/#pf-l16">made hands</a>, <a href="/poker/first-flop-decisions/#pf-l17">draws</a>, <a href="/poker/first-flop-decisions/#pf-l18">board texture</a> or <a href="/poker/turn-and-river-decisions/#pf-l19">later streets</a>.</p>'
    return wrap(c,'board','Board case '+c['id'][-2:]+': '+street,body,fields,solution)

def render(root,renderer):
    d=load(root)
    return ('<section class="viewer-example pfctx" id="pf-starting-hand-explorer" aria-labelledby="pf-starting-explorer-title"><h2 id="pf-starting-explorer-title">Starting-hand explorer (P06)</h2>'
            '<p>Twelve fictional six-handed first-pass contexts. Describe the cards, prior actions and pairwise effective stack; compare the same holding in different circumstances. The high-ace gap is a linear rank description, not a strength ranking. No chart, universally correct action or opponent range is inferred.</p>'
            '<p>Native answer disclosures work without JavaScript. Use a keyboard or pointer to check each answer. No scores, account, wager, or saved responses. Draft teaching review pending.</p>'
            +''.join(start_view(c,renderer) for c in d['starting'])+'</section><section class="viewer-example pfctx" id="pf-board-texture-trainer" aria-labelledby="pf-board-trainer-title"><h2 id="pf-board-trainer-title">Board texture and draw trainer (P07)</h2>'
            '<p>Sixteen fictional flop, turn and river examples. Describe repeated ranks, maximum suit count, and whether all distinct board ranks (at least three) fit a five-rank straight window, including the wheel. This window is a defined teaching descriptor, not a universal texture rating. The made hand is the strongest available five cards.</p>'
            '<p>Target lists are exact physical-card enumeration, not probabilities of winning or suggested bets. Backdoor means a two-card completion is possible with no one-card completion on the flop; no probabilities are claimed. A candidate holding is only tested for physical compatibility. Use away from live play; no wager needed.</p>'
            +''.join(board_view(c,renderer) for c in d['boards'])+'</section>')

def head(page,root):
    if page['path']!=ROUTE:return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
