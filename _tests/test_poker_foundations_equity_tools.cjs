'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-equity-tools.json');
const U=require('../assets/poker-foundations-equity-tools.js');
const E=require('../assets/poker-hand-lab.js');
let oddsCases=0,runouts=0,evaluations=0,predictions=0,negative=0,dom=0;
function ratio(n,d){
  let a=n<0n?-n:n,b=d;
  while(b){[a,b]=[b,a%b];}
  return d/a===1n?String(n/a):String(n/a)+'/'+String(d/a);
}
function expected(p,c,u){
  const P=BigInt(p),C=BigInt(c),D=BigInt(p+c);
  const e=u===null?null:BigInt(u)*D-C*10000n;
  return {threshold:ratio(C,D),relation:c===0?'free':e===null?'unknown':e>0n?'above':e<0n?'below':'equal',ev:c===0||e===null?null:ratio(e,10000n)};
}
function check(p,c,eq,u){
  const r=U.odds(String(p),String(c),eq);
  assert.deepEqual({threshold:r.threshold,relation:r.relation,ev:r.ev},expected(p,c,u));
  assert.equal(r.finalPot,p+c);assert.equal(r.percent,(100*c/(p+c)).toFixed(2));oddsCases++;
}
for(const f of bank.odds){
  const r=U.odds(String(f.pot),String(f.call),f.equity);
  assert.deepEqual({threshold:r.threshold,relation:r.relation,ev:r.ev},f.expected);
  check(f.pot,f.call,f.equity,f.equity===''?null:Math.round(Number(f.equity)*100));
}
let seed=1609;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
for(let i=0;i<2000;i++){
  const p=1+rnd(999999999),c=rnd(p+1),u=rnd(10001);
  check(p,c,(u/100).toFixed(2),u);
}
for(const [p,c] of [[1,0],[1,1],[999999999,0],[999999999,999999999],[2,1],[100,1]])for(const u of [0,1,2500,3333,5000,9999,10000,null])check(p,c,u===null?'':(u/100).toFixed(2),u);
for(const args of [['0','0',''],['0','1',''],['5','6',''],['-1','0',''],['1.5','0',''],['01','0',''],['1e3','0',''],['1000000000','0',''],['1','-1',''],['1','0.1',''],['1','1','-1'],['1','1','100.01'],['1','1','1.001'],['1','1','NaN'],['1','1',' 25'],[1,'1',''],['1','1',null],['1','1','']]){
  if(args[0]==='1'&&args[1]==='1'&&args[2]==='')continue;
  assert.throws(()=>U.odds(...args));negative++;
}
// Exhaustive independent rank-count evaluation using five-card category vectors
// rather than the bestFive enumerator used to author the fixture expectations.
const ranks='23456789TJQKA',deck=[...ranks].flatMap(r=>[...'cdhs'].map(s=>r+s));
function five(cards){
  const r=cards.map(x=>ranks.indexOf(x[0])+2).sort((a,b)=>b-a);
  const groups=[...new Set(r)].map(v=>[r.filter(x=>x===v).length,v]).sort((a,b)=>b[0]-a[0]||b[1]-a[1]);
  const flush=cards.every(c=>c[1]===cards[0][1]);
  const straight=groups.length===5?(r.join(',')==='14,5,4,3,2'?5:r[0]-r[4]===4?r[0]:0):0;
  if(flush&&straight)return [8,straight];
  if(groups[0][0]===4)return [7,groups[0][1],groups[1][1]];
  if(groups[0][0]===3&&groups[1][0]===2)return [6,groups[0][1],groups[1][1]];
  if(flush)return [5,...r];
  if(straight)return [4,straight];
  if(groups[0][0]===3)return [3,...groups.map(x=>x[1])];
  if(groups[0][0]===2&&groups[1][0]===2)return [2,...groups.map(x=>x[1])];
  if(groups[0][0]===2)return [1,...groups.map(x=>x[1])];
  return [0,...r];
}
function best(pool){
  let score=null;
  for(let mask=0;mask<1<<pool.length;mask++){
    const subset=pool.filter((_,i)=>mask&(1<<i));
    if(subset.length!==5)continue;
    const v=five(subset);evaluations++;
    if(!score||E.compare(v,score)>0)score=v;
  }
  return score;
}
for(const c of bank.equity){
  const known=[...c.hero,...c.opponent,...c.board],unused=deck.filter(x=>!known.includes(x));
  assert.equal(new Set(known).size,known.length);
  const n=5-c.board.length,count={win:0,tie:0,lose:0};
  function observe(future){
    const board=[...c.board,...future],a=best([...c.hero,...board]),b=best([...c.opponent,...board]);
    const d=E.compare(a,b);count[d>0?'win':d<0?'lose':'tie']++;runouts++;
  }
  if(n===2)for(let i=0;i<unused.length;i++)for(let j=i+1;j<unused.length;j++)observe([unused[i],unused[j]]);
  else if(n===1)for(const x of unused)observe([x]);else observe([]);
  assert.deepEqual(count,c.expected);
  const m=U.metrics(count),N=BigInt(m.n);
  assert.equal(m.equity,ratio(BigInt(2*count.win+count.tie),2n*N));
  for(const k of ['win','tie','lose'])assert.equal(m[k],ratio(BigInt(count[k]),N));
  for(const a of ['win','tie','lose','multiple'])for(const b of ['greater','equal','less']){
    const got=U.grade(count,a,b);assert.equal(got.correct,a===m.leader&&b===m.relation);assert(got.ready);predictions++;
  }
  assert(!U.grade(count,'','equal').ready);negative++;
}
for(const bad of [{win:-1,tie:1,lose:1},{win:1,tie:0,lose:0,other:1},{win:1,tie:0,lose:1},{win:0.5,tie:0.5,lose:0},{win:0,tie:0,lose:0}]){assert.throws(()=>U.metrics(bad));negative++;}
assert.equal(U.metrics({win:5,tie:36,lose:3}).equity,'23/44');
assert.equal(U.metrics({win:0,tie:44,lose:0}).equity,'1/2');
const make=()=>({value:'',hidden:true,open:false,textContent:'',events:{},addEventListener(k,fn){this.events[k]=fn;},focus(){this.focused=true;}});
function widget(keys,data){const elements=Object.fromEntries(keys.map(k=>['[data-pfme-'+k+']',make()]));return {elements,dataset:data,querySelector:k=>elements[k]??null};}
const presets=bank.odds.map(({pot,call,equity})=>({pot,call,equity}));
const w=widget(['controls','pot','call','assumed','result','status','calculate','reset','preset','load'],{pfmeOdds:JSON.stringify(presets)}),get=k=>w.querySelector('[data-pfme-'+k+']');
assert(U.mountOdds(w));assert(!get('controls').hidden);get('calculate').events.click();assert(get('status').textContent.includes('Enter whole'));
get('preset').value='0';get('load').events.click();assert.equal(get('pot').value,'120');get('calculate').events.click();assert(get('result').textContent.includes('1/4'));get('reset').events.click();assert.equal(get('pot').value,'');assert(get('pot').focused);dom++;
for(const c of bank.equity){
  const w=widget(['controls','leader','relation','check','reset','answer','status'],{pfmeEquity:JSON.stringify(c.expected)}),get=k=>w.querySelector('[data-pfme-'+k+']');
  assert(U.mountEquity(w));assert(!get('controls').hidden);get('check').events.click();assert(get('status').textContent.includes('Choose an answer'));
  const m=U.metrics(c.expected);get('leader').value=m.leader;get('relation').value=m.relation;get('check').events.click();assert(get('answer').open);assert(get('status').textContent.includes('Both answers match'));
  get('reset').events.click();assert(!get('answer').open);assert(get('leader').focused);dom++;
}
console.log(JSON.stringify({oddsCases,runouts,evaluations,predictions,negative,dom}));
