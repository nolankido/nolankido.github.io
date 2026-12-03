'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-position-trainer.json');
const P=require('../assets/poker-foundations-position-trainer.js');
let count=0;
for(const c of bank.cases){
  const x={seats:c.seats,...c.expected},expected=[x.sb,x.bb,x.order[0]??'none',x.order.at(-1)??'none'];
  assert(P.valid(x));assert(P.result(x,expected).correct);
  for(const sb of x.seats)for(const bb of x.seats)for(const first of [...x.seats,'none'])for(const last of [...x.seats,'none']){
    const choices=[sb,bb,first,last],r=P.result(x,choices);
    assert.equal(r.ready,true);assert.deepEqual(r.marks,choices.map((s,i)=>s===expected[i]));
    assert.equal(r.correct,choices.every((s,i)=>s===expected[i]));count++;
  }
  assert.equal(P.result(x,['',...expected.slice(1)]).ready,false);
  assert.equal(P.result(x,[...expected.slice(0,3),'Z']).ready,false);
  assert.equal(P.valid({...x,bb:x.sb}),false);
  assert.equal(P.valid({...x,order:['A','A']}),false);
  assert.equal(P.valid({...x,order:['A']}),false);
  assert.equal(P.valid({...x,order:['A','Z']}),false);
  assert.equal(P.valid({...x,seats:[...x.seats].reverse()}),false);
}
console.log(count+' complete answer combinations passed across '+bank.cases.length+' cases.');
