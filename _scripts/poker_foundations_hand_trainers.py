"""Fixed, exactly evaluated P01/P02 exercises. No second runtime evaluator."""
import json
from hashlib import sha256
from html import escape
from itertools import combinations
from pathlib import Path
import poker_foundations_rules as rules

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-hand-trainers.json'
JS='assets/poker-foundations-hand-trainers.js'
CSS='assets/poker-foundations-hand-trainers.css'
NAMES=('High card','One pair','Two pair','Three of a kind','Straight','Flush','Full house','Four of a kind','Straight flush')
FIELDS=(('first rank','second rank','third rank','fourth rank','fifth rank'),
        ('pair rank','first kicker','second kicker','third kicker'),
        ('higher pair','lower pair','kicker'),('trip rank','first kicker','second kicker'),
        ('straight high card',),('first rank','second rank','third rank','fourth rank','fifth rank'),
        ('trip rank','pair rank'),('quad rank','kicker'),('straight flush high card',))
RANKS=('','','2','3','4','5','6','7','8','9','10','Jack','Queen','King','Ace')

def expect(ok, why):
    if not ok:
        raise ValueError('Hand trainers: '+why)

def score_ok(stored, actual):
    return type(stored) is list and all(type(v) is int for v in stored) and tuple(stored)==actual

def validate(d):
    expect(type(d) is dict and set(d)=={'version','comparisons','builders'} and type(d['version']) is int and d['version']==1,'schema')
    expect(type(d['comparisons']) is list and len(d['comparisons'])==14 and type(d['builders']) is list and len(d['builders'])==12,'inventory')
    seen=set()
    for i,c in enumerate(d['comparisons'],1):
        expect(type(c) is dict and set(c)=={'id','board','a','b','aScore','bScore'} and c['id']==f'rank-{i:02}','comparison identity')
        hands,board=rules.deal([c['a'],c['b']],c['board'])
        expect(len(board)==5,'completed board required')
        expect(score_ok(c['aScore'],rules.best_five(hands[0]+board)[0]) and score_ok(c['bScore'],rules.best_five(hands[1]+board)[0]),'comparison rank mismatch')
        key=(tuple(sorted(board)),tuple(sorted(hands[0])),tuple(sorted(hands[1])))
        expect(key not in seen,'duplicate comparison')
        seen.add(key)
    seen.clear()
    for i,c in enumerate(d['builders'],1):
        expect(type(c) is dict and set(c)=={'id','hero','board','score','optimalCount'} and c['id']==f'build-{i:02}','builder identity')
        cards=rules.card_list(rules.card_list(c['hero'],{2})+rules.card_list(c['board'],{5}),{7})
        score,best=rules.best_five(cards)
        expect(score_ok(c['score'],score) and type(c['optimalCount']) is int and len(best)==c['optimalCount'],'builder rank or selection count mismatch')
        key=tuple(sorted(cards))
        expect(key not in seen,'duplicate builder')
        seen.add(key)
    expect({c[k][0] for c in d['comparisons'] for k in ('aScore','bScore')}==set(range(9)),'comparison coverage')
    expect({c['score'][0] for c in d['builders']}==set(range(9)),'builder coverage')
    return d

def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))

def describe(score):
    return NAMES[score[0]]+': '+', '.join(field+' '+RANKS[r] for field,r in zip(FIELDS[score[0]],score[1:]))

def reason(a,b):
    if a==b:
        return 'The five-card values tie. Suits and unused cards do not break ties.'
    hi,lo=(a,b) if a>b else (b,a)
    if hi[0]!=lo[0]:
        return NAMES[hi[0]]+' beats '+NAMES[lo[0]].lower()+'.'
    j=next(i for i in range(1,len(hi)) if hi[i]!=lo[i])
    return 'First difference: '+FIELDS[hi[0]][j-1]+', '+RANKS[hi[j]]+' beats '+RANKS[lo[j]]+'.'

def attr(d):
    return escape(json.dumps(d,separators=(',',':')),quote=True)

def group(label,cards,renderer):
    return '<div><p><strong>'+escape(label)+'</strong></p>'+renderer(cards)+'</div>'

def select(label,key):
    return '<label>'+label+' <select data-pfht-'+key+'><option value="">Choose a category</option>'+''.join(f'<option value="{i}">{n}</option>' for i,n in enumerate(NAMES))+'</select></label>'

def actions():
    return '<div class="pfht-actions"><button type="button" data-pfht-check>Check my answer</button><button type="button" data-pfht-reset>Clear answer</button></div><p data-pfht-status role="status" aria-live="polite" aria-atomic="true"></p>'

def answer(inner,lesson):
    return '<details class="poker-details" data-pfht-answer><summary>Reveal exact five-card explanation</summary><div>'+inner+'<p><a href="/poker/first-flop-decisions/#pf-'+lesson+'">Review the expanded lesson</a>.</p></div></details>'

def wrap(c,payload,summary,inner):
    return '<details class="poker-details pfht-case" id="pfht-'+c['id']+'" data-pfht-case data-pfht-config="'+attr(payload)+'"><summary>'+summary+'</summary><div>'+inner+'</div></details>'

def comparison(c,renderer):
    a,b=tuple(c['aScore']),tuple(c['bScore'])
    _,sa=rules.best_five(c['a']+c['board'])
    _,sb=rules.best_five(c['b']+c['board'])
    w='A' if a>b else 'B' if b>a else 'Tie'
    groups=group('Shared board',c['board'],renderer)+group('Player A private cards',c['a'],renderer)+group('Player B private cards',c['b'],renderer)
    controls='<fieldset data-pfht-controls hidden><legend>Classify both hands and decide who wins.</legend>'+select('Player A category','a')+select('Player B category','b')+'<label>Winner <select data-pfht-winner><option value="">Choose a result</option><option>A</option><option>B</option><option>Tie</option></select></label>'+actions()+'</fieldset>'
    inner='<p><strong>Result: '+w+'</strong></p>'+group('Player A: '+describe(a),sa[0],renderer)+group('Player B: '+describe(b),sb[0],renderer)+'<p>'+escape(reason(a,b))+'</p>'
    return wrap(c,{'kind':'rank','a':c['aScore'],'b':c['bScore']},'Compare hands '+c['id'][-2:],groups+'<p>Say each category and the winner before revealing the answer.</p>'+controls+answer(inner,'l03'))

def builder(c,renderer):
    from poker_hand_lab import card_name
    cards=c['hero']+c['board']
    score,best=rules.best_five(cards)
    table={''.join(map(str,idx)):list(rules.five_rank([cards[i] for i in idx])) for idx in combinations(range(7),5)}
    labels=[]
    for i,code in enumerate(cards):
        ident='pfht-'+c['id']+'-'+str(i)
        labels.append(f'<label class="pfht-card" for="{ident}"><input type="checkbox" id="{ident}" value="{i}" data-pfht-card>'+escape(card_name(code))+(' (private)' if i<2 else ' (shared)')+'</label>')
    controls='<fieldset data-pfht-controls hidden><legend>Choose exactly five cards.</legend><div class="pfht-cards">'+''.join(labels)+'</div>'+actions()+'</fieldset>'
    inner=group('One strongest five: '+describe(score),best[0],renderer)+'<p>'+str(len(best))+' equally strongest physical selection(s). Every selection with the same complete five-card value is correct. Extra cards never break a tie.</p>'
    return wrap(c,{'kind':'build','cards':cards,'score':list(score),'table':table},'Build hand '+c['id'][-2:],group('Your private cards',c['hero'],renderer)+group('Shared board',c['board'],renderer)+'<p>Choose five of the seven shown. Explain why the other two do not improve your hand.</p>'+controls+answer(inner,'l04'))

def render(root,renderer):
    d=load(root)
    return ('<section class="viewer-example pfht" aria-labelledby="pf-hand-rankings-title" id="pf-hand-rankings">'
            '<h2 id="pf-hand-rankings-title">Hand rankings trainer (P01)</h2>'
            '<p>Fourteen fictional showdowns. Identify both categories and the winner, including ties and kickers. A royal flush is the highest straight flush. No wager or account is needed.</p>'
            '<p>Choose one exercise at a time. Without JavaScript, decide on paper and open the exact explanation. Answers are not saved.</p>'
            +''.join(comparison(c,renderer) for c in d['comparisons'])+
            '</section><section class="viewer-example pfht" aria-labelledby="pf-best-five-title" id="pf-best-five">'
            '<h2 id="pf-best-five-title">Best-five card builder (P02)</h2>'
            '<p>Twelve fictional completed boards, including equivalent best-five choices. Select with a keyboard or pointer; check, clear or reveal a worked answer. No timer or score.</p>'
            +''.join(builder(c,renderer) for c in d['builders'])+
            '<p>Continue with <a href="/poker/first-flop-decisions/#pf-l04">best-five lesson L04</a> or <a href="/poker/beginner-practice/">mixed practice</a>. Draft exercises; qualified teaching review pending. Study away from play.</p></section>')

def head(page,root):
    if page['path']!=ROUTE:
        return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
