'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-context-tools.json');
const U=require('../assets/poker-foundations-context-tools.js');
const E=require('../assets/poker-hand-lab.js');
const ranks='23456789TJQKA',deck=[...ranks].flatMap(r=>[...'cdhs'].map(s=>r+s));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let fields=0,negative=0,subsets=0,nextCards=0,backdoorPairs=0,controls=0;
function fiveMasks(pool){
  let mask=0;
  for(let i=0;i<1<<pool.length;i++){
    const cards=pool.filter((_,j)=>i&(1<<j));
    if(cards.length!==5)continue;
    const cat=E.scoreFive(cards)[0];subsets++;
    if(cat===4||cat===8)mask|=1;
    if(cat===5||cat===8)mask|=2;
    if(mask===3)break;
  }
  return mask;
}
function referenceBoard(c){
  const pool=[...c.hero,...c.board],unseen=deck.filter(x=>!pool.includes(x)),left=5-c.board.length;
  assert.equal(new Set(pool).size,pool.length);assert.equal(new Set(c.candidate).size,2);
  const now=fiveMasks(pool),st=[],fl=[];
  if(left)for(const x of unseen){
    const mask=fiveMasks([...pool,x]);nextCards++;
    if(!(now&1)&&mask&1)st.push(x);
    if(!(now&2)&&mask&2)fl.push(x);
  }
  let back=0;
  if(left===2){
    const need=(!(now&1)&&!st.length?1:0)|(!(now&2)&&!fl.length?2:0);
    for(let i=0;i<unseen.length&&(back&need)!==need;i++)for(let j=i+1;j<unseen.length&&(back&need)!==need;j++){
      back|=fiveMasks([...pool,unseen[i],unseen[j]])&need;backdoorPairs++;
    }
  }
  const frequency=[...ranks].map(r=>c.board.filter(x=>x[0]===r).length).filter(Boolean).sort((a,b)=>b-a).join(',');
  const pairs={'1,1,1':'unpaired','1,1,1,1':'unpaired','1,1,1,1,1':'unpaired','2,1':'pair','2,1,1':'pair','2,1,1,1':'pair','2,2':'two-pair','2,2,1':'two-pair','3':'trips','3,1':'trips','3,1,1':'trips','3,2':'full-house','4':'quads','4,1':'quads'};
  const distinct=[...new Set(c.board.map(x=>ranks.indexOf(x[0])+2))];
  let fits=false;
  for(let low=1;low<=10;low++)if(distinct.every(v=>(v===14&&low===1?1:v)>=low&&(v===14&&low===1?1:v)<=low+4))fits=true;
  return {pairing:pairs[frequency],maxSuit:Math.max(...[...'cdhs'].map(s=>c.board.filter(x=>x[1]===s).length)),connection:distinct.length<3?'few-ranks':fits?'fits':'not-fits',made:E.bestFive(pool).score[0],straight:st,flush:fl,union:deck.filter(x=>st.includes(x)||fl.includes(x)),straightMade:!!(now&1),flushMade:!!(now&2),straightBackdoor:!!(back&1),flushBackdoor:!!(back&2),remaining:left,candidate:c.candidate.every(x=>!pool.includes(x))?'possible':'blocked'};
}
function referenceStart(c){
  const a=c.cards[0],b=c.cards[1];const hi=ranks.indexOf(a[0])>=ranks.indexOf(b[0])?a:b,lo=hi===a?b:a;
  const shape=hi[0]===lo[0]?'pair':hi[1]===lo[1]?'suited':'offsuit';
  const distance=ranks.indexOf(hi[0])-ranks.indexOf(lo[0]);
  const prior=c.actions.includes('reraise')?'reraised':c.actions.includes('raise')?'raised':c.actions.includes('limp')?'limped':'unopened';
  return {shape,gap:['pair','connector','one-gap','two-gap'][distance]||'separated',prior,effective:c.heroBB<=c.oppBB?c.heroBB:c.oppBB,notation:hi[0]+lo[0]+(shape==='pair'?'':shape==='suited'?'s':'o'),wheel:shape!=='pair'&&'A2345'.includes(hi[0])&&'A2345'.includes(lo[0])};
}
function payload(kind,e){
  return {kind,expected:Object.fromEntries(U.order[kind].map(k=>[k,String(['straight','flush','union'].includes(k)?e[k].length:e[k])]))};
}
function checkConfig(c){
  assert(U.valid(c));assert(U.grade(c,c.expected).correct);
  for(const k of U.order[c.kind]){
    fields++;
    let bad={...c.expected,[k]:U.choices[k]?U.choices[k].find(x=>x!==c.expected[k]):String(c.expected[k]==='0'?1:0)};
    const result=U.grade(c,bad);assert(result.ready);assert(!result.correct);assert.equal(result.marks.filter(m=>!m.correct).length,1);
    assert.equal(result.marks.find(m=>!m.correct).key,k);
    for(const v of ['', 'invalid','-1','1.5','01','99999']){
      assert(!U.grade(c,{...c.expected,[k]:v}).ready);negative++;
    }
  }
  assert.throws(()=>U.grade({kind:c.kind,expected:{}},c.expected));negative++;
  assert(!U.grade(c,{...c.expected,extra:'0'}).ready);negative++;
  // Simulated DOM contract, not a browser: wire actual event listeners and exercise check/reset.
  const make=()=>({value:'',hidden:true,open:false,textContent:'',events:{},addEventListener(k,fn){this.events[k]=fn},focus(){this.focused=true}});
  const elements=Object.fromEntries(['controls','status','check','reset','answer'].map(k=>['[data-pfctx-'+k+']',make()]));
  for(const k of U.order[c.kind])elements['[data-pfctx-field="'+k+'"]']=make();
  const el={dataset:{pfctxConfig:JSON.stringify(c)},querySelector:k=>elements[k]??null};
  assert(U.mount(el));assert(!elements['[data-pfctx-controls]'].hidden);
  elements['[data-pfctx-check]'].events.click();assert(elements['[data-pfctx-status]'].textContent.includes('Complete every field'));
  for(const k of U.order[c.kind])elements['[data-pfctx-field="'+k+'"]'].value=c.expected[k];
  elements['[data-pfctx-check]'].events.click();assert(elements['[data-pfctx-answer]'].open);assert(elements['[data-pfctx-status]'].textContent.includes('All answers match'));
  elements['[data-pfctx-reset]'].events.click();assert(!elements['[data-pfctx-answer]'].open);
  assert(elements['[data-pfctx-field="'+U.order[c.kind][0]+'"]'].focused);
  assert(U.order[c.kind].every(k=>elements['[data-pfctx-field="'+k+'"]'].value===''));controls++;
}
for(const c of bank.starting){assert.deepEqual(referenceStart(c),c.expected);checkConfig(payload('starting',c.expected));}
for(const c of bank.boards){assert.deepEqual(referenceBoard(c),c.expected);checkConfig(payload('board',c.expected));}
assert.deepEqual([bank.boards[0].expected.straight.length,bank.boards[0].expected.flush.length,bank.boards[0].expected.union.length],[8,9,15]);
assert(bank.boards[2].expected.straightBackdoor);assert(bank.boards[3].expected.flushBackdoor);
assert(bank.boards.filter(c=>c.board.length===5).every(c=>c.expected.union.length===0));
console.log(JSON.stringify({starting:bank.starting.length,boards:bank.boards.length,fields,negative,subsets,nextCards,backdoorPairs,controls}));
