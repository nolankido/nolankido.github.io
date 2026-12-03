'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const bank=JSON.parse(fs.readFileSync(path.join(__dirname,'../_source/poker/foundations-hand-trainers.json'),'utf8'));
const E=require('../assets/poker-hand-lab.js');
const P=require('../assets/poker-foundations-hand-trainers.js');
const keys=Array.from({length:128},(_,m)=>Array.from({length:7},(_,i)=>i).filter(i=>m&(1<<i)).join('')).filter(k=>k.length===5);
for(const c of bank.comparisons){
  assert.equal(new Set([...c.a,...c.b,...c.board]).size,9);
  assert.deepEqual(E.bestFive([...c.a,...c.board]).score,c.aScore);
  assert.deepEqual(E.bestFive([...c.b,...c.board]).score,c.bScore);
  const x={kind:'rank',a:c.aScore,b:c.bScore},w=E.compare(x.a,x.b),winner=w>0?'A':w<0?'B':'Tie';
  assert(P.valid(x));
  for(let a=0;a<9;a++)for(let b=0;b<9;b++)for(const r of ['A','B','Tie'])
    assert.equal(P.rankResult(x,String(a),String(b),r).correct,a===x.a[0]&&b===x.b[0]&&r===winner);
  assert.equal(P.rankResult(x,'',String(x.b[0]),winner).ready,false);
}
for(const c of bank.builders){
  const cards=[...c.hero,...c.board],best=E.bestFive(cards);
  assert.deepEqual(best.score,c.score);assert.equal(best.selections.length,c.optimalCount);
  const x={kind:'build',cards,score:c.score,table:Object.fromEntries(keys.map(k=>[k,E.scoreFive([...k].map(i=>cards[Number(i)]))]))};
  assert(P.valid(x));
  for(const k of keys)assert.equal(P.buildResult(x,[...k].map(Number)).correct,E.compare(x.table[k],c.score)===0);
  for(const bad of [[0,0,1,2,3],[0,1,2,3],[0,1,2,3,4,5],[0,1,2,3,7]])assert.equal(P.buildResult(x,bad).ready,false);
  const duplicate=structuredClone(x);duplicate.cards[1]=duplicate.cards[0];assert(!P.valid(duplicate));
  const missing=structuredClone(x);delete missing.table[keys[0]];assert(!P.valid(missing));
}
console.log('14 comparisons and 12 builders passed against the unchanged legacy evaluator.');
