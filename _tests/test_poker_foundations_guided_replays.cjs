'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-guided-replays.json');
const G=require('../_scripts/poker_foundations_guided_replays.cjs');
const U=require('../assets/poker-foundations-guided-replays.js');
const clone=x=>JSON.parse(JSON.stringify(x)),sum=x=>x.reduce((a,b)=>a+b,0);
const all=[...bank.hands,...bank.tournament.hands];
let frames=0,actions=0,negative=0,navigation=0;
for(const h of all){
  const raw=JSON.stringify(h),a=G.replay(h),b=G.replay(h);
  assert.deepEqual(a,h.frames);assert.deepEqual(a,b);assert.equal(JSON.stringify(h),raw);
  assert.deepEqual(a.at(-1).behind,h.expected.final);assert.deepEqual(a.at(-1).awards,h.expected.awards);
  assert.equal(a.at(-1).terminal,h.expected.end);
  for(let i=0;i<a.length;i++){
    const f=a[i];assert.equal(sum(f.behind)+f.pot,sum(h.stacks));
    assert.equal(sum(f.paid)+sum(f.earlier),f.pot);
    if(f.kind==='action'){assert.equal(f.action.seat,a[i-1].actor);assert(a[i-1].legal.includes(f.action.type));actions++;}
    if(f.kind==='runout'){assert.equal(f.pot,a[i-1].pot);assert.deepEqual(f.behind,a[i-1].behind);}
    assert.equal(U.advance(i,a.length,'next'),Math.min(i+1,a.length-1));
    assert.equal(U.advance(i,a.length,'prev'),Math.max(i-1,0));assert.equal(U.advance(i,a.length,'reset'),0);navigation+=3;
    frames++;
  }
}
assert.deepEqual(G.tournament(bank.tournament.hands),bank.tournament.levels);
assert.deepEqual(bank.tournament.levels.map(x=>x.bb),[2,4,8]);
assert.deepEqual(bank.tournament.levels.map(x=>x.eliminated),[[],['C'],['B']]);
assert.deepEqual(bank.tournament.levels.at(-1).final,[180,0]);
const bad=(f)=>{assert.throws(f);negative++;};
const h=bank.hands[1];
for(const change of [
 x=>x.holdings[0][0]=x.board[0],
 x=>x.rounds[0][0][0]='B',
 x=>x.rounds[0][0][1]='check',
 x=>x.rounds[1][1][2]=1,
 x=>x.rounds.pop(),
 x=>x.rounds[3].pop(),
 x=>x.rounds[3].push(['B','check']),
 x=>x.expected.final[0]++,
 x=>x.expected.awards[0]--,
 x=>x.stacks[0]=1,
 x=>x.board.pop(),
 x=>x.button=6
]){const x=clone(h);change(x);bad(()=>G.replay(x));}
for(const change of [
 x=>x[1].stacks[0]++,
 x=>x[2].button=1,
 x=>x[1].bb=2,
 x=>x[2].players=['B','A'],
 x=>x.pop()
]){const x=clone(bank.tournament.hands);change(x);bad(()=>G.tournament(x));}
bad(()=>U.advance(-1,5,'next'));bad(()=>U.advance(0,0,'next'));bad(()=>U.advance(0,5,'skip'));
// Exercise every step in the continuous tournament including intro/result panels.
const count=bank.tournament.hands.reduce((n,h)=>n+h.frames.length+2,0);
for(let i=0;i<count;i++){
  assert.equal(U.advance(i,count,'next'),Math.min(i+1,count-1));
  assert.equal(U.advance(i,count,'prev'),Math.max(i-1,0));assert.equal(U.advance(i,count,'reset'),0);navigation+=3;
}
console.log(JSON.stringify({hands:all.length,frames,actions,negative,navigation,tournamentSteps:count}));
