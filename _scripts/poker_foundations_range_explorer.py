"""T16C P11: exact class counts and two-class hypothetical weights."""
from fractions import Fraction
from hashlib import sha256
from html import escape
from pathlib import Path
from math import comb
import json
import re

import poker_foundations_rules as rules
import poker_foundations_math as maths

ROUTE='/poker/free-poker-learning-path/'
DATA='_source/poker/foundations-range-explorer.json'
JS='assets/poker-foundations-range-explorer.js'
CSS='assets/poker-foundations-range-explorer.css'

CLASSES=tuple(label for i in range(12,-1,-1)
              for label in [rules.RANKS[i]*2]+
              [rules.RANKS[i]+rules.RANKS[j]+suffix for j in range(i-1,-1,-1)
               for suffix in ('s','o')])

def need(ok,why):
    if not ok:raise ValueError('Range explorer: '+why)

def weight(raw):
    need(type(raw) is str and re.fullmatch(r'(?:0|[1-9][0-9]{0,2})(?:\.[0-9]{1,2})?',raw) is not None,'weight must be a percentage with at most two decimals')
    v=Fraction(raw)/100
    need(0<=v<=1,'weight out of range')
    return v

def explore(blocked,classes,weights):
    known=rules.card_list(blocked,set(range(8)))
    need(type(classes) is list and len(classes)==2 and all(type(c) is str and c in CLASSES for c in classes) and classes[0]!=classes[1],'two distinct canonical classes required')
    need(type(weights) is list and len(weights)==2,'one weight per class required')
    w=list(map(weight,weights))
    sets=[maths.combo_set(c,list(known)) for c in classes]
    need(not sets[0]&sets[1],'selected classes overlap')
    counts=[len(x) for x in sets]
    masses=[n*v for n,v in zip(counts,w)]
    total=sum(masses)
    return {'available':comb(52-len(known),2),'counts':counts,
            'masses':[str(v) for v in masses],
            'shares':[str(v/total) if total else None for v in masses]}

def validate(d):
    need(type(d) is dict and set(d)=={'version','cases'} and type(d['version']) is int and d['version']==1,'schema')
    need(type(d['cases']) is list and len(d['cases'])==12,'case inventory')
    seen=set()
    for i,c in enumerate(d['cases'],1):
        need(type(c) is dict and set(c)=={'id','title','blocked','classes','weights','expected'} and c['id']==f'range-{i:02}','fixture identity')
        need(type(c['title']) is str and bool(c['title'].strip()),'fixture title')
        result=explore(c['blocked'],c['classes'],c['weights'])
        need(json.dumps(result,sort_keys=True)==json.dumps(c['expected'],sort_keys=True),'fixture mismatch')
        sig=(tuple(sorted(c['blocked'])),tuple(c['classes']),tuple(weight(v) for v in c['weights']))
        need(sig not in seen,'duplicate fixture')
        seen.add(sig)
    return d

def load(root):
    return validate(json.loads((Path(root)/DATA).read_text(encoding='utf-8')))

def attr(v):
    return escape(json.dumps(v,separators=(',',':')),quote=True)

def class_options(default):
    groups=[('Pocket pairs',[c for c in CLASSES if len(c)==2]),
            ('Suited non-pairs',[c for c in CLASSES if c.endswith('s')]),
            ('Offsuit non-pairs',[c for c in CLASSES if c.endswith('o')])]
    return ''.join('<optgroup label="'+label+'">'+''.join('<option value="'+c+'"'+(' selected' if c==default else '')+'>'+c+'</option>' for c in items)+'</optgroup>' for label,items in groups)

def combos_view(c,blocked):
    values=sorted(maths.combo_set(c,blocked))
    return escape('; '.join(a+' + '+b for a,b in values) or 'None')

def case_view(c):
    e=c['expected'];blocked=c['blocked']
    intro='<p>Known removed cards: '+escape(' '.join(blocked) or 'none')+'. All feasible two-card combinations: '+str(e['available'])+'.</p>'
    rows=[]
    for i,label in enumerate(c['classes']):
        share=e['shares'][i]
        rows.append('<li><strong>'+label+'</strong>: '+str(e['counts'][i])+' remaining; weight '+escape(c['weights'][i])+'% per physical combination; weighted mass '+escape(e['masses'][i])+'; normalized share '+(escape(maths.percent(Fraction(share))) if share is not None else 'undefined')+'.<p>Physical combinations: '+combos_view(label,blocked)+'.</p></li>')
    extra='<p>Total positive weight is zero. A normalized range share is undefined; the physically possible combinations still exist.</p>' if e['shares'][0] is None else '<p>Normalize by the sum of the two class masses, not by 169 grid labels or by the number of selected labels.</p>'
    return ('<details class="poker-details pfrange-case" id="pf-'+c['id']+'"><summary>'+escape(c['title'])+'</summary><div>'+intro+'<ul>'+''.join(rows)+'</ul>'+extra+'</div></details>')

def render(root):
    d=load(root)
    presets=[{k:c[k] for k in ('blocked','classes','weights','expected')} for c in d['cases']]
    options=''.join(f'<option value="{i}">{i+1}. '+escape(c['title'])+'</option>' for i,c in enumerate(d['cases']))
    return ('<section class="viewer-example pfrange" id="pf-range-explorer" aria-labelledby="pf-range-title" data-pfrange="'+attr(presets)+'">'
            '<h2 id="pf-range-title">Range explorer (P11)</h2>'
            '<p>Count exact physical two-card combinations, then test two selected hand classes with hypothetical per-combination weights. There are 169 canonical starting-hand classes: 13 pairs, 78 suited non-pairs and 78 offsuit non-pairs. Their physical counts are 78, 312 and 936, totaling 1,326 before card removal. A class is not a physical hand.</p>'
            '<p>Remove only genuinely known physical cards. Use up to seven distinct cards, such as your own two cards and five shared cards. Codes use ranks 2–9, T, J, Q, K, A and lowercase suits c (clubs), d (diamonds), h (hearts), s (spades). Separate codes with spaces: As Td. Blank means no removal. Counts reflect availability only.</p>'
            '<p>Each class weight is a hypothetical frequency per surviving combination, from 0 to 100 percent with at most two decimals. Weighted mass = remaining count × weight / 100. Normalize the two masses by their sum; if both are zero, there is no normalized distribution. A zero weight is not a physical blocker. This deliberately narrow model omits every other class and assumes equal weights within each class. It is not a range inference, strategy chart, equity calculation or betting recommendation.</p>'
            '<fieldset data-pfrange-controls hidden><legend>Explore exact combinations and relative weights</legend>'
            '<label>Load a worked example<select data-pfrange-preset><option value="">Choose example</option>'+options+'</select></label>'
            '<button type="button" data-pfrange-load>Load inputs</button>'
            '<label>Known unavailable cards (optional)<input type="text" maxlength="64" autocomplete="off" spellcheck="false" data-pfrange-blocked></label>'
            '<div class="pfrange-fields"><div><label>First hand class<select data-pfrange-a>'+class_options('AA')+'</select></label>'
            '<label>First weight (%)<input type="text" inputmode="decimal" maxlength="6" value="100" data-pfrange-wa></label></div>'
            '<div><label>Second hand class<select data-pfrange-b>'+class_options('AKs')+'</select></label>'
            '<label>Second weight (%)<input type="text" inputmode="decimal" maxlength="6" value="100" data-pfrange-wb></label></div></div>'
            '<div class="pfrange-actions"><button type="button" data-pfrange-go>Count and compare</button><button type="button" data-pfrange-reset>Reset</button></div>'
            '<p data-pfrange-status role="status" aria-live="polite" aria-atomic="true"></p><p data-pfrange-result aria-live="polite" aria-atomic="true"></p>'
            '<p><strong>Available physical combinations</strong></p><p data-pfrange-list-a></p><p data-pfrange-list-b></p></fieldset>'
            '<p>Use the twelve examples below for paper practice or when JavaScript is unavailable. Compare exact fractions; displayed percentages are rounded.</p>'
            +''.join(case_view(c) for c in d['cases'])+
            '<p>Review <a href="/poker/ranges-for-beginners/#pf-l25">L25: understanding ranges</a> and the original <a href="/poker/range-combinations/">range combinations workshop</a>. No account, wager, score, saved inputs or live-play assistance. Draft teaching review pending.</p></section>')

def head(page,root):
    if page['path']!=ROUTE:return ''
    root=Path(root)
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={sha256((root/CSS).read_bytes()).hexdigest()[:12]}">\n  <script defer src="/{JS}?v={sha256((root/JS).read_bytes()).hexdigest()[:12]}"></script>'
