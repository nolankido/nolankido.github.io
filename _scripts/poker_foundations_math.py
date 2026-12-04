"""Bounded Module 5 arithmetic. Exact fractions, no solver or universal advice."""
from fractions import Fraction
from itertools import combinations
from html import escape
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
import re
import poker_foundations_rules as r

KINDS = {'math-target-union', 'math-river-count', 'math-target-result', 'math-hit',
         'math-approximation', 'math-pot-odds', 'math-call-threshold', 'math-equity',
         'math-call-ev', 'math-combo-count', 'math-range-weight', 'math-range-evidence',
         'math-approx-comparison', 'math-pot-odds-from-bet', 'math-eligible-pot-odds'}
DECK = tuple(x+y for x in r.RANKS for y in 'cdhs')
RELATION = {'below':'Below break-even equity', 'equal':'Exactly break-even', 'above':'Above break-even equity'}
APPROX_RELATION = {"under":"Shortcut underestimates the exact chance","equal":"Shortcut equals the exact chance","over":"Shortcut overestimates the exact chance"}
OUTCOMES = {'win':'Wins outright', 'tie':'Splits the pot', 'lose':'Loses'}
EVIDENCE = {'possible':'A possible holding, not a known holding', 'certain':'A confirmed holding', 'impossible':'An impossible holding'}


def exact(s, fields):
    r.require(isinstance(s,dict) and set(s)==set(('kind '+fields).split()), 'unexpected math scenario fields')


def fraction(value):
    r.require(type(value) is str and re.fullmatch(r'-?(?:0|[1-9]\d{0,15})(?:/[1-9]\d{0,15})?',value) is not None, 'use canonical rational string')
    f=Fraction(value)
    r.require(str(f)==value and abs(f.numerator)<=r.MAX_CHIPS and f.denominator<=r.MAX_CHIPS,'noncanonical or oversized fraction')
    return f


def prob(value):
    f=fraction(value);r.require(0<=f<=1,'probability outside [0,1]');return f


def percent(f):
    with localcontext() as ctx:
        ctx.prec=40
        ctx.rounding=ROUND_HALF_EVEN
        value=Decimal(f.numerator)*100/Decimal(f.denominator)
        return str(f)+' (about '+format(value,'.2f')+'%)'


def numeric(s, answer, style):
    options=s['choices']
    r.require(type(options) is list and len(options)==3 and all(type(v) is str for v in options),'three rational choices required')
    values=[fraction(v) for v in options]
    r.require(len(set(values))==3 and answer in values,'missing or ambiguous answer')
    if style=='probability':
        r.require(all(0<=v<=1 for v in values),'probability choice out of range')
        labels={str(v):percent(v) for v in values}
    elif style=='count':
        r.require(all(v.denominator==1 and v>=0 for v in values),'noninteger count choice')
        labels={str(v):str(v) for v in values}
    else:
        labels={str(v):str(v)+' counters' for v in values}
    return str(answer),labels


def river_counts(hero, opponent, board):
    hands,shared=r.deal([hero,opponent],board)
    r.require(len(shared)==4,'known opponent river exercise requires turn')
    seen=set(hands[0]+hands[1]+shared); counts={'win':0,'tie':0,'lose':0}
    for card in DECK:
        if card not in seen:
            result=r.showdown(hero,opponent,list(shared)+[card])
            counts[{'a':'win','split':'tie','b':'lose'}[result]]+=1
    r.require(sum(counts.values())==44,'river partition failure')
    return counts


def combo_set(hand_class, blocked):
    r.require(type(hand_class) is str and re.fullmatch(r'[2-9TJQKA]{2}[so]?',hand_class) is not None,'invalid hand class')
    a,b=hand_class[:2];pair=a==b
    r.require((pair and len(hand_class)==2) or (not pair and len(hand_class)==3 and r.RANKS.index(a)>r.RANKS.index(b)),'noncanonical class')
    known=set(r.card_list(blocked,set(range(8))))
    out=set()
    for x,y in combinations((c for c in DECK if c not in known),2):
        if sorted((x[0],y[0]))!=sorted((a,b)):continue
        if pair or (x[1]==y[1])==(hand_class[2]=='s'):out.add((x,y))
    return out


def evaluate(s):
    r.require(isinstance(s,dict),'invalid math scenario');k=s.get('kind')
    if k=='math-target-union':
        exact(s,'known groupA groupB choices')
        known=set(r.card_list(s['known'],{5,6}));a=set(r.card_list(s['groupA'],set(range(1,48))));b=set(r.card_list(s['groupB'],set(range(1,48))))
        r.require(not known&(a|b),'target card already visible')
        return numeric(s,Fraction(len(a|b)),'count')
    if k=='math-river-count':
        exact(s,'hero opponent board outcome choices');r.require(s['outcome'] in OUTCOMES,'unknown river outcome')
        return numeric(s,Fraction(river_counts(s['hero'],s['opponent'],s['board'])[s['outcome']]),'count')
    if k=='math-target-result':
        exact(s,'hero opponent board river');hands,shared=r.deal([s['hero'],s['opponent']],s['board']);r.require(len(shared)==4,'need turn')
        r.card_list([s['river']],{1});r.require(s['river'] not in hands[0]+hands[1]+shared,'known river')
        result=r.showdown(s['hero'],s['opponent'],list(shared)+[s['river']]);return {'a':'win','split':'tie','b':'lose'}[result],OUTCOMES
    if k=='math-approx-comparison':
        exact(s,'unseen outs draws')
        actual=r.fixed_outs(s['unseen'],s['outs'],s['draws'])
        r.require((s['unseen'],s['draws']) in {(47,2),(47,1),(46,1)} and s['outs']<=20,'unsupported approximation')
        approx=Fraction(s['outs']*s['draws']*2,100)
        return ('over' if approx>actual else 'under' if approx<actual else 'equal'),APPROX_RELATION
    if k in {'math-hit','math-approximation'}:
        exact(s,'unseen outs draws choices')
        actual=r.fixed_outs(s['unseen'],s['outs'],s['draws'])
        # The shortcut is intentionally constrained to 47 unseen on a flop or
        # 46 unseen on a turn and no more than 20 targets. It is not exact.
        if k=='math-approximation':
            r.require((s['unseen'],s['draws']) in {(47,2),(47,1),(46,1)} and s['outs']<=20,'unsupported approximation')
            actual=Fraction(s['outs']*s['draws']*2,100)
        return numeric(s,actual,'probability')
    if k=='math-pot-odds-from-bet':
        exact(s,'potBefore bet stack choices')
        before,bet,stack=(r.chips(s[x],1) for x in ('potBefore','bet','stack'))
        matched=min(bet,stack)
        return numeric(s,r.pot_odds(r.chips(before+matched,1),matched),'probability')
    if k=='math-eligible-pot-odds':
        exact(s,'eligible excluded call choices')
        eligible,excluded,call=(r.chips(s[x],1) for x in ('eligible','excluded','call'))
        r.chips(eligible+excluded+call,1)
        r.require(call<=eligible,'matched call cannot exceed eligible pot')
        return numeric(s,r.pot_odds(eligible,call),'probability')
    if k in {'math-pot-odds','math-call-threshold','math-call-ev'}:
        exact(s,'pot call choices' if k=='math-pot-odds' else 'pot call equity' if k=='math-call-threshold' else 'pot call equity choices')
        pot=r.chips(s['pot'],1);call=r.chips(s['call'],1);r.require(call<=pot,'matched call cannot exceed included pot')
        threshold=r.pot_odds(pot,call)
        if k=='math-pot-odds':return numeric(s,threshold,'probability')
        equity=prob(s['equity'])
        if k=='math-call-ev':return numeric(s,r.call_ev(equity,pot,call),'chips')
        return ('above' if equity>threshold else 'below' if equity<threshold else 'equal'),RELATION
    if k=='math-equity':
        exact(s,'wins ties losses choices')
        w,t,l=[r.chips(s[x]) for x in ('wins','ties','losses')];n=r.chips(w+t+l,1)
        return numeric(s,Fraction(2*w+t,2*n),'probability')
    if k=='math-combo-count':
        exact(s,'handClass blocked choices');return numeric(s,Fraction(len(combo_set(s['handClass'],s['blocked']))),'count')
    if k=='math-range-weight':
        exact(s,'classes blocked weights selected choices')
        r.require(type(s['classes']) is list and len(s['classes'])==2 and len(set(s['classes']))==2,'two distinct classes')
        r.require(type(s['weights']) is list and len(s['weights'])==2 and s['selected'] in s['classes'],'invalid weight mapping')
        groups=[combo_set(c,s['blocked']) for c in s['classes']];r.require(not groups[0]&groups[1],'overlapping classes')
        weights=[prob(x) for x in s['weights']];masses=[len(g)*w for g,w in zip(groups,weights)]
        total=sum(masses);r.require(total>0,'empty weighted range')
        return numeric(s,masses[s['classes'].index(s['selected'])]/total,'probability')
    if k=='math-range-evidence':
        exact(s,'holding blocked');h=set(r.card_list(s['holding'],{2}));blocked=set(r.card_list(s['blocked'],set(range(8))))
        return ('impossible' if h&blocked else 'possible'),EVIDENCE
    raise ValueError('unsupported math scenario kind')


def claim_type(s):
    return 'reasoning' if s['kind']=='math-range-evidence' else 'mechanics'


def contract(s):
    answer,labels=evaluate(s);return answer,set(labels)


def option_label(s, ident):
    return evaluate(s)[1][ident]


def scenario_view(s, card_renderer, card_group):
    evaluate(s);k=s['kind'];parts=[]
    def line(label,value):return '<p><strong>'+escape(label)+':</strong> '+escape(str(value))+'.</p>'
    if k in {'math-river-count','math-target-result'}:
        parts.append('<div class="course-lesson-cards">'+card_group('Your private cards',s['hero'],card_renderer)+card_group('Known opposing cards',s['opponent'],card_renderer)+card_group('Turn board',s['board'],card_renderer)+'</div>')
        if k=='math-river-count':parts.append(line('Count the river cards that',OUTCOMES[s['outcome']].lower()))
        else:parts.append(card_group('Specified river', [s['river']],card_renderer))
    elif k=='math-target-union':
        for key,label in [('known','Visible cards'),('groupA','First target set'),('groupB','Second target set')]:
            # The shared renderer supports groups of at most five cards.
            parts.append('<div role="group" aria-label="'+label+'">'+line(label,' '.join(s[key]))+''.join(card_renderer(s[key][i:i+5]) for i in range(0,len(s[key]),5))+'</div>')
    elif k in {'math-hit','math-approximation','math-approx-comparison'}:
        for label,key in [('Unseen cards','unseen'),('Fixed target cards','outs'),('Cards to come','draws')]:parts.append(line(label,s[key]))
    elif k=='math-pot-odds-from-bet':
        parts.extend([line('Pot before opponent bet',s['potBefore']),line('Opponent bet',s['bet']),line('Your remaining stack',s['stack'])])
        parts.append('<p>Heads-up, no other outstanding action or additional payments; any uncalled excess is returned.</p>')
    elif k=='math-eligible-pot-odds':
        parts.extend([line('Eligible pot now (includes matched opponent wager)',s['eligible']),line('Separate ineligible pot',s['excluded']),line('Additional matched call',s['call'])])
    elif k in {'math-pot-odds','math-call-threshold','math-call-ev'}:
        parts.extend([line('Pot now (includes opponent wager)',s['pot']),line('Additional call cost',s['call'])])
        if 'equity' in s:parts.append(line('Assumed equity',percent(prob(s['equity']))))
    elif k=='math-equity':
        for key in ('wins','ties','losses'):parts.append(line(key.capitalize(),s[key]))
    else:
        if s['blocked']:parts.append('<div role="group" aria-label="Unavailable cards">'+line('Unavailable cards',' '.join(s['blocked']))+''.join(card_renderer(s['blocked'][i:i+5]) for i in range(0,len(s['blocked']),5))+'</div>')
        else:parts.append(line('Unavailable cards','None'))
        if k=='math-combo-count':parts.append(line('Hand class',s['handClass']))
        elif k=='math-range-weight':
            for c,w in zip(s['classes'],s['weights']):parts.append(line(c+' weight per physical combination',w))
            parts.append(line('Selected class',s['selected']))
        else:parts.append(card_group('Candidate holding',s['holding'],card_renderer))
    return '<figure class="pf-table"><figcaption>Fictional math exercise, with the assumptions below.</figcaption>'+''.join(parts)+'</figure>'
