"""Independent bounded oracles for postflop questions, not a solver certification."""
from html import escape
from itertools import combinations
from collections import Counter
import json
from pathlib import Path
from random import Random
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_postflop as p

DECK=[r+s for r in '23456789TJQKA' for s in 'cdhs']

def five_oracle(hand):
    nums=sorted(['23456789TJQKA'.index(c[0])+2 for c in hand],reverse=True)
    count=Counter(nums); flush=len({c[1] for c in hand})==1
    straight=5 if nums==[14,5,4,3,2] else max(nums) if len(count)==5 and max(nums)-min(nums)==4 else 0
    four=[r for r,n in count.items() if n==4];three=[r for r,n in count.items() if n==3]
    pairs=sorted([r for r,n in count.items() if n==2],reverse=True); singles=sorted([r for r,n in count.items() if n==1],reverse=True)
    if flush and straight:return (8,straight)
    if four:return (7,four[0],*singles)
    if three and pairs:return (6,three[0],pairs[0])
    if flush:return (5,*nums)
    if straight:return (4,straight)
    if three:return (3,three[0],*singles)
    if len(pairs)==2:return (2,*pairs,*singles)
    if pairs:return (1,pairs[0],*singles)
    return (0,*nums)

def best_oracle(cards):return max(five_oracle(x) for x in combinations(cards,5))
def has_straight(cards):
    # Deliberately inspect physical five-card subsets, rather than use rank windows.
    for h in combinations(cards,5):
        n=sorted('23456789TJQKA'.index(c[0])+2 for c in h)
        if n==[2,3,4,5,14] or (len(set(n))==5 and n[-1]-n[0]==4):return True
    return False

class Module4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f=ROOT/'_source/poker/foundations-pilots.json'
        cls.lessons=json.loads(f.read_text(encoding='utf8'))['lessons'][15:20] if f.exists() else json.loads((ROOT/'module4-new.json').read_text(encoding='utf8'))
        cls.qs=[q for l in cls.lessons for q in l['questions']]

    def test_authored_answers_and_markup(self):
        expected=['1','2','blocked','0','3','possible','2','1','blocked','one','two','8','none','made','4','8','15','4','0','9','12','rainbow','paired','fits','two-tone','monotone','not-fits','trips','paired-two-tone','category','b','0','rank','same','a','tie','b','value','bluff','check','unknown','check','unknown','may-bet','intent']
        self.assertEqual([l['id'] for l in self.lessons],[f'L{i:02}' for i in range(16,21)])
        self.assertEqual([len(l['questions']) for l in self.lessons],[9,12,8,8,8])
        self.assertEqual(len(set(q['id'] for q in self.qs)),45)
        self.assertEqual([q['expected'] for q in self.qs],expected)
        for q,answer in zip(self.qs,expected):
            with self.subTest(id=q['id']):
                a,labels=p.evaluate(q['scenario']);self.assertEqual(a,answer)
                self.assertEqual(p.contract(q['scenario']),(answer,set(labels)))
                self.assertEqual({o['id']:o['text'] for o in q['options']},labels)
                self.assertEqual(q['claimType'],p.claim_type(q['scenario']))
                self.assertEqual(q['reviewStatus'],'draft');self.assertTrue(q['assumptions'])
                self.assertTrue(all(o['feedback'] for o in q['options']))
                view=p.scenario_view(q['scenario'],lambda v:escape(' '.join(v)),lambda label,v,renderer:'<p>'+escape(label)+': '+renderer(v)+'</p>')
                self.assertNotIn('<script',view);self.assertNotIn('<form',view)
                self.assertTrue(view)
                s=q['scenario'];kind=s['kind']
                if kind=='made-category':self.assertEqual(str(best_oracle(s['hero']+s['board'])[0]),answer)
                if kind=='visible-leader':
                    a,b=[best_oracle(s[key]+s['board']) for key in ('hero','opponent')]
                    self.assertEqual('a' if a>b else 'b' if b>a else 'tie',answer)
                if kind=='straight-target-count':
                    pool=s['hero']+s['board']
                    self.assertEqual(str(sum(c not in pool and has_straight(pool+[c]) for c in DECK)),answer)
                if kind in ('flush-target-count','combined-target-count'):
                    pool=s['hero']+s['board'];suit=s['suit']
                    target={c for c in DECK if c not in pool and sum(x[1]==suit for x in pool+[c])>=5}
                    if kind=='combined-target-count':
                        target|={c for c in DECK if c not in pool and has_straight(pool+[c])}
                    self.assertEqual(str(len(target)),answer)
                if kind=='leader-transition':
                    a,b=[best_oracle(s[key]+s['board']) for key in ('hero','opponent')]
                    self.assertGreater(a,b)
                    a,b=[best_oracle(s[key]+s['board']+[s['next']]) for key in ('hero','opponent')]
                    self.assertEqual('a' if a>b else 'b' if b>a else 'tie',answer)
                if kind=='flop-features':
                    r=Counter(c[0] for c in s['board']);suits=len({c[1] for c in s['board']})
                    expected={3:'trips',2:'paired',1:'unpaired'}[max(r.values())]+'-'+{1:'monotone',2:'two-tone',3:'rainbow'}[suits]
                    self.assertEqual(expected,answer)
                if kind=='later-strength':
                    a,b=best_oracle(s['hero']+s['board']),best_oracle(s['hero']+s['board']+[s['next']])
                    self.assertEqual('category' if b[0]>a[0] else 'rank' if b>a else 'same',answer)

    def test_all_physical_flop_textures(self):
        count=0;suits=Counter();pairing=Counter()
        for b in combinations(DECK,3):
            a=p.contract({'kind':'flop-suits','board':list(b)})[0]
            x=[c[1] for c in b];expected='monotone' if x[0]==x[1]==x[2] else 'rainbow' if len(set(x))==3 else 'two-tone'
            self.assertEqual(a,expected);suits[a]+=1
            r=[c[0] for c in b];expected='trips' if r[0]==r[1]==r[2] else 'unpaired' if len(set(r))==3 else 'paired'
            a=p.contract({'kind':'flop-pairing','board':list(b)})[0];self.assertEqual(a,expected);pairing[a]+=1;count+=1
        self.assertEqual(count,22100);self.assertEqual(suits,{'monotone':1144,'two-tone':12168,'rainbow':8788});self.assertEqual(pairing,{'trips':52,'paired':3744,'unpaired':18304})

    def test_independent_straight_and_flush_targets(self):
        rng=Random(20261202);straight_cases=0;flush_cases=0
        for n in (5,6):
            for _ in range(150):
                pool=rng.sample(DECK,n);h,b=pool[:2],pool[2:]
                if not has_straight(pool):
                    expected={c for c in DECK if c not in pool and has_straight(pool+[c])}
                    self.assertEqual(p.straight_targets(h,b),expected);straight_cases+=1
        # Construct 100 four-suit-card pools at each street, using independent enumeration.
        for n in (5,6):
            for _ in range(100):
                suit=rng.choice('cdhs');pool=rng.sample([c for c in DECK if c[1]==suit],4)+rng.sample([c for c in DECK if c[1]!=suit],n-4);rng.shuffle(pool)
                h,b=pool[:2],pool[2:];expected={c for c in DECK if c not in pool and sum(x[1]==suit for x in pool+[c])==5}
                self.assertEqual(p.flush_targets(h,b,suit),expected);flush_cases+=1
                if not has_straight(pool):
                    both=expected|{c for c in DECK if c not in pool and has_straight(pool+[c])}
                    self.assertEqual(p.straight_targets(h,b)|p.flush_targets(h,b,suit),both)
        self.assertGreater(straight_cases,250);self.assertEqual(flush_cases,200)
        print('independent straight target sets:',straight_cases,'flush target sets:',flush_cases)

    def test_overlap_and_wheel_boundaries(self):
        h='8h 7h'.split();b='6h 5c Kh'.split();a=p.straight_targets(h,b);f=p.flush_targets(h,b,'h')
        self.assertEqual(a&f,{'4h','9h'});self.assertEqual(len(a|f),15)
        self.assertEqual(p.straight_targets(['As','2d'],['3h','4c','9s']),{r+s for r in '5' for s in 'cdhs'})
        self.assertFalse(p.straight_targets(['Ks','Ad'],['2h','3c','9s']))
        self.assertEqual(p.contract({'kind':'flop-window','board':['As','2h','3d']})[0],'fits')
        self.assertEqual(p.contract({'kind':'flop-window','board':['Ks','Ad','2h']})[0],'not-fits')

    def test_rank_monotonicity_and_independent_oracle(self):
        rng=Random(924)
        for _ in range(500):
            pool=rng.sample(DECK,7);h=pool[:2]
            for n in (5,6):
                a,b=best_oracle(pool[:n]),best_oracle(pool[:n+1]);self.assertGreaterEqual(b,a)
                expected='category' if b[0]>a[0] else 'rank' if b>a else 'same'
                self.assertEqual(p.contract({'kind':'later-strength','hero':h,'board':pool[2:n],'next':pool[n]})[0],expected)

    def test_extended_contracts_and_negative_controls(self):
        transition={'kind':'leader-transition','hero':['Ah','Qd'],'opponent':['Kh','Jh'],
                    'board':['Ac','7h','2h'],'next':'Qh'}
        self.assertEqual(p.contract(transition)[0],'b')
        self.assertEqual(p.contract(dict(transition,next='Qs'))[0],'a')
        # Swapping private holdings violates the declared initial-leader contract.
        bad=[dict(transition,hero=transition['opponent'],opponent=transition['hero']),
             dict(transition,next='Kh'),dict(transition,board=['Ac','7h','2h','3s','4c']),
             {'kind':'flush-target-count','hero':['Ad','8d'],'board':['2d','Kc','7h'],'suit':'d','choices':[8,9,13]},
             {'kind':'flop-features','board':['Qc','Qd','8d'],'choices':['paired-rainbow','unpaired-rainbow','unpaired-monotone']},
             {'kind':'flop-features','board':['Qc','Qd','8d'],'choices':['paired-two-tone','paired-two-tone','paired-rainbow']},
             {'kind':'action-boundary','case':'unknown'},
             {'kind':'action-boundary','case':'check-other-player','extra':True}]
        for s in bad:
            with self.subTest(s=s),self.assertRaises(ValueError):p.contract(s)
        # Every physically possible combined texture has a bounded valid question.
        samples={'trips-rainbow':['9c','9h','9s'],'paired-rainbow':['9c','9h','2s'],
                 'paired-two-tone':['9c','9h','2h'],'unpaired-rainbow':['9c','8h','2s'],
                 'unpaired-two-tone':['9c','8h','2h'],'unpaired-monotone':['9h','8h','2h']}
        for expected,cards in samples.items():
            choices=[expected]+[k for k in samples if k!=expected][:2]
            self.assertEqual(p.contract({'kind':'flop-features','board':cards,'choices':choices})[0],expected)
        self.assertEqual(p.contract({'kind':'action-boundary','case':'check-other-player'})[0],'may-bet')
        self.assertEqual(p.contract({'kind':'action-boundary','case':'stated-bet-intent'})[0],'intent')

    def test_invalid_and_unsupported_scenarios(self):
        bad=[{'kind':'made-category','hero':['As','As'],'board':['2c','3h','4s'],'choices':[0,1,2]},
             {'kind':'made-category','hero':['As','Kd'],'board':['2c','3h','4s'],'choices':[0,0,2]},
             {'kind':'overcard-count','hero':['As','Ad'],'board':['2c','3h','4s']},
             {'kind':'possible-holding','hero':['As','Kd'],'board':['2c','3h','4s'],'candidate':['As','As']},
             {'kind':'flush-target','hero':['As','Kd'],'board':['2c','3h','4s'],'suit':'x'},
             {'kind':'flush-target','hero':['As','Kd'],'board':['2c','3h','4s'],'suit':'s'},
             {'kind':'straight-target-count','hero':['As','2d'],'board':['3h','4c','5s'],'choices':[0,4,8]},
             {'kind':'straight-target-count','hero':['As','2d'],'board':['3h','4c','9s','Th','Jc'],'choices':[0,4,8]},
             {'kind':'combined-target-count','hero':['8h','7h'],'board':['6h','5c','Kh'],'suit':'h','choices':[8,9,17]},
             {'kind':'flop-suits','board':['2c','3h','3h']},
             {'kind':'flop-window','board':['2c','2h','3s']},
             {'kind':'later-strength','hero':['As','Kd'],'board':['2c','3h','4s'],'next':'As'},
             {'kind':'visible-leader','hero':['As','Kd'],'opponent':['As','Kh'],'board':['2c','3h','4s']},
             {'kind':'future-board-count','board':[]},
             {'kind':'betting-purpose','action':'check','goal':'worse-calls'},
             {'kind':'betting-purpose','action':'bet','goal':'free-check'},
             {'kind':'betting-evidence','action':'raise','amount':20},
             {'kind':'betting-evidence','action':'bet','amount':True},
             {'kind':'betting-evidence','action':'bet','amount':0},
             {'kind':'unsupported'}]
        for s in bad:
            with self.subTest(s=s),self.assertRaises(ValueError):p.contract(s)

if __name__=='__main__':unittest.main()
