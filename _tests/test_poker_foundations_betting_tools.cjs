'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-betting-tools.json');
const P=require('../assets/poker-foundations-betting-tools.js');
const E=require('../assets/poker-hand-lab.js');
let transitions=0,rounds=0,settlements=0,negative=0;
const bad=f=>{assert.throws(f);negative++;};
for(const c of bank.betting){
  let s=P.start(c);
  for(const move of c.line){
    assert.equal('ABCDEF'[s.actor],move[0]);assert(P.legal(s).actions.includes(move[1]));
    const before=JSON.stringify(s),next=P.step(s,move[1],move[2]??null);
    assert.equal(JSON.stringify(s),before);assert.equal(next.total,s.total);transitions++;s=next;
  }
  assert.deepEqual(P.snapshot(s),c.expected);bad(()=>P.step(s,'check'));rounds++;
}
let s=P.start(bank.betting[5]);
for(const m of bank.betting[5].line.slice(0,4))s=P.step(s,m[1],m[2]??null);
assert.equal(s.actor,0);assert.equal(P.legal(s).reopened,false);assert.deepEqual(P.legal(s).actions,['fold','call']);bad(()=>P.step(s,'raise',240));bad(()=>P.step(s,'all-in'));
s=P.start(bank.betting[6]);for(const m of bank.betting[6].line.slice(0,4))s=P.step(s,m[1],m[2]??null);
assert.equal(P.legal(s).reopened,true);assert.equal(P.legal(s).min,300);bad(()=>P.step(s,'raise',299));bad(()=>P.step(s,'raise',501));bad(()=>P.step(s,'raise',300.5));
s=P.start(bank.betting[0]);bad(()=>P.step(s,'check'));bad(()=>P.step(s,'call',20));bad(()=>P.step(s,'raise',21));
s=P.start(bank.betting[1]);bad(()=>P.step(s,'fold'));bad(()=>P.step(s,'bet',19));bad(()=>P.step(s,'bet',151));
bad(()=>P.start({...bank.betting[0],stacks:[10,100,100]}));
bad(()=>P.start({...bank.betting[1],earlier:[0,20,20]}));
let seed=417;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
for(let t=0;t<1000;t++){
  const n=2+rnd(5),minBet=2*(1+rnd(10)),pre=rnd(2)===1,earlier=pre?0:rnd(50);
  const c={...bank.betting[0],street:pre?'preflop':'flop',button:rnd(n),minBet,stacks:Array.from({length:n},()=>minBet+1+rnd(200)),earlier:Array(n).fill(earlier)};
  let x=P.start(c),steps=0;
  while(!x.terminal){
    assert(++steps<3000);const l=P.legal(x),action=l.actions[rnd(l.actions.length)],before=JSON.stringify(x);
    const amount=['bet','raise'].includes(action)?l.min+rnd(l.max-l.min+1):null;
    const next=P.step(x,action,amount);assert.equal(JSON.stringify(x),before);assert.equal(next.total,x.total);
    assert(next.seats.every(p=>p.behind>=0&&p.paid>=0));x=next;transitions++;
  }
  assert.equal(x.pending.length,0);assert.equal(x.actor,null);assert(x.seats.some(p=>!p.folded));rounds++;
}
function oracle(c){
  const n=c.paid.length,refunds=Array(n).fill(0),awards=Array(n).fill(0),groups=[];
  const clock=Array.from({length:n},(_,j)=>(c.button+j+1)%n);
  for(let level=1;level<=Math.max(...c.paid);level++){
    const contributors=clock.filter(i=>c.paid[i]>=level),eligible=contributors.filter(i=>!c.folded[i]).sort((a,b)=>a-b);
    if(!eligible.length)throw Error('no eligible');
    if(contributors.length===1){refunds[contributors[0]]++;continue;}
    const last=groups.at(-1);
    if(last&&last.eligible.join()===eligible.join())last.amount+=contributors.length;
    else groups.push({eligible,amount:contributors.length});
  }
  for(const p of groups){
    const high=p.eligible.reduce((a,b)=>E.compare(c.ranks[a],c.ranks[b])>=0?a:b);
    const winners=clock.filter(i=>p.eligible.includes(i)&&E.compare(c.ranks[i],c.ranks[high])===0);
    for(let chip=0;chip<p.amount;chip++)awards[winners[chip%winners.length]]++;
  }
  return {awards,refunds,amounts:groups.map(p=>p.amount)};
}
for(const c of bank.settlement){
  const p={paid:c.paid,folded:c.folded,button:c.button,ranks:c.holdings.map(h=>E.bestFive([...h,...c.board]).score)};
  assert.equal(new Set([...c.board,...c.holdings.flat()]).size,5+2*c.paid.length);
  const a=P.settle(p),x={awards:a.awards,refunds:a.refunds,amounts:a.pots.map(p=>p.amount)};
  assert.deepEqual(x,c.expected);assert.deepEqual(x,oracle(p));settlements++;
}
for(let t=0;t<2000;t++){
  const n=2+rnd(5),paid=Array.from({length:n},()=>1+rnd(60)),max=Math.max(...paid),folded=paid.map(v=>v<max&&rnd(3)===0);
  const ranks=Array.from({length:n},()=>[4,5+rnd(10)]);
  const c={paid,folded,button:rnd(n),ranks},a=P.settle(c);
  assert.deepEqual({awards:a.awards,refunds:a.refunds,amounts:a.pots.map(p=>p.amount)},oracle(c));
  assert.equal(a.awards.reduce((s,v)=>s+v,0)+a.refunds.reduce((s,v)=>s+v,0),a.total);settlements++;
}
bad(()=>P.settle({paid:[100,200],folded:[false,true],button:0,ranks:[[4,7],[4,8]]}));
bad(()=>P.settle({paid:[100,100],folded:[true,true],button:0,ranks:[[4,7],[4,8]]}));
bad(()=>P.settle({paid:[-1,100],folded:[false,false],button:0,ranks:[[4,7],[4,8]]}));
bad(()=>P.settle({paid:[100,100],folded:[false,false],button:2,ranks:[[4,7],[4,8]]}));
console.log(JSON.stringify({rounds,transitions,settlements,negative}));
