'use strict';
const assert=require('node:assert/strict');
const bank=require('../_source/poker/foundations-range-explorer.json');
const U=require('../assets/poker-foundations-range-explorer.js');
const ranks='AKQJT98765432',suits='cdhs';
const deck=[...ranks].flatMap(r=>[...suits].map(s=>r+s));
const labels=[...ranks].flatMap((r,i)=>[r+r,...[...ranks.slice(i+1)].flatMap(l=>[r+l+'s',r+l+'o'])]);
const keys=cards=>cards.map(c=>[...c].sort().join(' ')).sort();
function reference(label,blocked){
  const out=[],[a,b]=label,used=new Set(blocked);
  if(a===b){
    for(let i=0;i<4;i++)for(let j=i+1;j<4;j++){const h=[a+suits[i],a+suits[j]];if(h.every(c=>!used.has(c)))out.push(h);}
  }else{
    for(const x of suits)for(const y of suits){
      if((x===y)!==(label[2]==='s'))continue;
      const h=[a+x,b+y];if(h.every(c=>!used.has(c)))out.push(h);
    }
  }
  return keys(out);
}
let classChecks=0,physicalChecks=0,weighted=0,negative=0;
assert.equal(labels.length,169);assert.equal(new Set(U.CLASSES).size,169);
assert.deepEqual([...U.CLASSES].sort(),labels.slice().sort());
assert.deepEqual(U.partition([]).totals,{pair:78,suited:312,offsuit:936});
const cases=[[],...deck.map(x=>[x])];
let seed=1611;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);}
for(let t=0;t<150;t++){
  const free=deck.slice(),removed=[];
  for(let k=0,kmax=t%8;k<kmax;k++)removed.push(...free.splice(rnd(free.length),1));
  cases.push(removed);
}
for(const blocked of cases){
  const p=U.partition(blocked),all=[];
  for(const label of labels){
    const actual=keys(p.classes[label]),expect=reference(label,blocked);
    assert.deepEqual(actual,expect);all.push(...actual);classChecks++;physicalChecks+=actual.length;
  }
  assert.equal(all.length,(52-blocked.length)*(51-blocked.length)/2);
  assert.equal(new Set(all).size,all.length);assert.equal(p.available,all.length);
  assert.equal(Object.values(p.totals).reduce((n,x)=>n+x,0),all.length);
}
function ratio(n,d){let a=n,b=d;while(b){[a,b]=[b,a%b];}return d/a===1n?String(n/a):String(n/a)+'/'+String(d/a);}
function expected(blocked,classes,weights){
  const counts=classes.map(c=>reference(c,blocked).length),masses=counts.map((n,i)=>BigInt(n)*BigInt(weights[i])),total=masses[0]+masses[1];
  return {available:(52-blocked.length)*(51-blocked.length)/2,counts,masses:masses.map(m=>ratio(m,10000n)),shares:masses.map(m=>total?ratio(m,total):null)};
}
for(const c of bank.cases){
  const actual=U.summary(U.explore(c.blocked,c.classes,c.weights));
  assert.deepEqual(actual,c.expected);
  assert.deepEqual(actual,expected(c.blocked,c.classes,c.weights.map(w=>Math.round(Number(w)*100))));weighted++;
}
for(let i=0;i<2000;i++){
  const blocked=cases[rnd(cases.length)],x=rnd(169),y=(x+1+rnd(168))%169,classes=[labels[x],labels[y]];
  const units=[rnd(10001),rnd(10001)],weights=units.map(x=>(x/100).toFixed(2));
  const actual=U.explore(blocked,classes,weights);
  assert.deepEqual(U.summary(actual),expected(blocked,classes,units));
  assert.equal(actual.selected,actual.counts[0]+actual.counts[1]);
  assert.equal(actual.positiveSupport,actual.counts.reduce((n,c,j)=>n+(units[j]>0?c:0),0));weighted++;
}
for(const args of [[['As','As'],['AA','AKs'],['100','100']],[['Xs'],['AA','AKs'],['100','100']],[deck.slice(0,8),['AA','AKs'],['100','100']],[[],['KAo','AA'],['100','100']],[[],['AK','AA'],['100','100']],[[],['AA','AA'],['100','100']],[[],['AA','AAo'],['100','100']],[[],['AA'],['100','100']],[[],['AA','AKs'],['-1','100']],[[],['AA','AKs'],['100.01','100']],[[],['AA','AKs'],['1.001','100']],[[],['AA','AKs'],['01','100']],[[],['AA','AKs'],['1e2','100']],[[],['AA','AKs'],[100,'100']],[[],['AA','AKs'],['100']]]){
  assert.throws(()=>U.explore(...args));negative++;
}
for(const value of ['As As','AS','As,Ks','10h','As 2c 3d 4h 5s 6c 7d 8h','As 2x']){assert.throws(()=>U.parseBlocked(value));negative++;}
assert.deepEqual(U.parseBlocked('  As Td  '),['As','Td']);assert.deepEqual(U.parseBlocked(''),[]);
assert.throws(()=>U.classOf('As','As'));negative++;
assert.throws(()=>U.classOf('Xs','Kh'));negative++;
// Mock DOM event wiring, not an actual browser.
const make=()=>({value:'',hidden:true,textContent:'',events:{},addEventListener(k,f){this.events[k]=f},focus(){this.focused=true}});
const fields=['controls','blocked','a','b','wa','wb','preset','load','go','reset','status','result','list-a','list-b'];
const elems=Object.fromEntries(fields.map(k=>[k,make()]));
const presets=bank.cases.map(({blocked,classes,weights,expected})=>({blocked,classes,weights,expected}));
const el={dataset:{pfrange:JSON.stringify(presets)},querySelector(s){return elems[s.slice('[data-pfrange-'.length,-1)]??null;}};
assert(U.mount(el));assert(!elems.controls.hidden);
for(let i=0;i<presets.length;i++){
  elems.preset.value=String(i);elems.load.events.click();elems.go.events.click();
  assert.equal(elems.status.textContent,'Calculation complete.');
  assert(elems.result.textContent.includes('All feasible two-card combinations: '+presets[i].expected.available));
  assert(elems['list-a'].textContent.startsWith(presets[i].classes[0]+': '));
}
elems.preset.value='9';elems.load.events.click();elems.go.events.click();assert(elems.result.textContent.includes('no normalized distribution'));
elems.blocked.value='As As';elems.go.events.click();assert(elems.status.textContent.includes('twice'));assert.equal(elems.result.textContent,'');
elems.reset.events.click();assert.equal(elems.blocked.value,'');assert(elems.blocked.focused);
elems.go.events.click();assert(elems.result.textContent.includes('1326'));
const bad=JSON.parse(JSON.stringify(presets));bad[0].expected.available=1;
assert(!U.mount({...el,dataset:{pfrange:JSON.stringify(bad)}}));negative++;
console.log(JSON.stringify({classChecks,physicalChecks,partitions:cases.length,weighted,negative,workedUI:presets.length}));
