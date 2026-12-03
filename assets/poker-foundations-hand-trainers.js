/* Fixed build-validated exercises; no storage, network, or wager. */
(() => {
  'use strict';
  const NAMES=['High card','One pair','Two pair','Three of a kind','Straight','Flush','Full house','Four of a kind','Straight flush'];
  const FIELDS=[['first rank','second rank','third rank','fourth rank','fifth rank'],['pair rank','first kicker','second kicker','third kicker'],['higher pair','lower pair','kicker'],['trip rank','first kicker','second kicker'],['straight high card'],['first rank','second rank','third rank','fourth rank','fifth rank'],['trip rank','pair rank'],['quad rank','kicker'],['straight flush high card']];
  const RANK=['','','2','3','4','5','6','7','8','9','10','Jack','Queen','King','Ace'];
  const exact=(o,k)=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===k.length&&k.every(v=>Object.hasOwn(o,v));
  const validScore=s=>Array.isArray(s)&&Number.isInteger(s[0])&&s[0]>=0&&s[0]<=8&&s.length===FIELDS[s[0]].length+1&&s.slice(1).every(v=>Number.isInteger(v)&&v>=2&&v<=14);
  const compare=(a,b)=>{for(let i=0;i<Math.max(a.length,b.length);i++){const d=(a[i]??0)-(b[i]??0);if(d)return Math.sign(d);}return 0;};
  const describe=s=>NAMES[s[0]]+': '+FIELDS[s[0]].map((f,i)=>f+' '+RANK[s[i+1]]).join(', ');
  function reason(a,b){
    if(compare(a,b)===0)return 'The complete five-card values tie; suits and unused cards do not break ties.';
    const [hi,lo]=compare(a,b)>0?[a,b]:[b,a];
    if(hi[0]!==lo[0])return NAMES[hi[0]]+' beats '+NAMES[lo[0]].toLowerCase()+'.';
    const i=hi.findIndex((v,j)=>v!==lo[j]);
    return 'First difference: '+FIELDS[hi[0]][i-1]+', '+RANK[hi[i]]+' beats '+RANK[lo[i]]+'.';
  }
  const keys=()=>Array.from({length:128},(_,m)=>Array.from({length:7},(_,i)=>i).filter(i=>m&(1<<i)).join('')).filter(k=>k.length===5);
  function valid(c){
    if(c?.kind==='rank')return exact(c,['kind','a','b'])&&validScore(c.a)&&validScore(c.b);
    if(c?.kind!=='build'||!exact(c,['kind','cards','score','table'])||!validScore(c.score)||!Array.isArray(c.cards)||c.cards.length!==7||new Set(c.cards).size!==7||!c.cards.every(x=>typeof x==='string'&&/^[2-9TJQKA][cdhs]$/.test(x))||!exact(c.table,keys()))return false;
    const values=Object.values(c.table);
    return values.every(s=>validScore(s)&&compare(s,c.score)<=0)&&values.some(s=>compare(s,c.score)===0);
  }
  function rankResult(c,a,b,winner){
    if(!valid(c)||c.kind!=='rank')throw Error('Invalid ranking case');
    if(!/^[0-8]$/.test(a)||!/^[0-8]$/.test(b)||!['A','B','Tie'].includes(winner))return {ready:false,text:'Choose both categories and a result first.'};
    const w=compare(c.a,c.b),expected=w>0?'A':w<0?'B':'Tie',correct=Number(a)===c.a[0]&&Number(b)===c.b[0]&&winner===expected;
    return {ready:true,correct,text:(correct?'All three answers match. ':'Review your choices. ')+'A: '+describe(c.a)+'. B: '+describe(c.b)+'. Result: '+expected+'. '+reason(c.a,c.b)};
  }
  function buildResult(c,selected){
    if(!valid(c)||c.kind!=='build')throw Error('Invalid builder case');
    if(!Array.isArray(selected)||selected.some(v=>!Number.isInteger(v)||v<0||v>6)||new Set(selected).size!==selected.length)return {ready:false,text:'Choose distinct available cards.'};
    if(selected.length!==5)return {ready:false,text:'Choose exactly five cards. You selected '+selected.length+'.'};
    const s=c.table[[...selected].sort((a,b)=>a-b).join('')],correct=compare(s,c.score)===0;
    return {ready:true,correct,text:correct?'Correct. These five make '+describe(s)+'. Any equally strong physical selection is accepted.':'Your five: '+describe(s)+'. Strongest five: '+describe(c.score)+'. '+reason(c.score,s)};
  }
  function mount(el){
    let c;try{c=JSON.parse(el.dataset.pfhtConfig);}catch{return false;}
    const controls=el.querySelector('[data-pfht-controls]'),status=el.querySelector('[data-pfht-status]'),check=el.querySelector('[data-pfht-check]'),reset=el.querySelector('[data-pfht-reset]'),answer=el.querySelector('[data-pfht-answer]');
    if(!valid(c)||!controls||!status||!check||!reset||!answer)return false;
    const selections=c.kind==='rank'?['a','b','winner'].map(k=>el.querySelector('[data-pfht-'+k+']')):[...el.querySelectorAll('[data-pfht-card]')];
    if(selections.some(x=>!x)||selections.length!==(c.kind==='rank'?3:7)||c.kind==='build'&&selections.some((x,i)=>x.value!==String(i)))return false;
    function clear(){status.textContent='';answer.open=false;}
    selections.forEach(x=>x.addEventListener('change',clear));
    check.addEventListener('click',()=>{const r=c.kind==='rank'?rankResult(c,...selections.map(x=>x.value)):buildResult(c,selections.filter(x=>x.checked).map(x=>Number(x.value)));status.textContent=r.text;if(r.ready)answer.open=true;});
    reset.addEventListener('click',()=>{selections.forEach(x=>{if(c.kind==='rank')x.value='';else x.checked=false;});clear();status.textContent='Answer cleared.';selections[0].focus();});
    controls.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={valid,compare,describe,reason,rankResult,buildResult,mount};
  if(typeof document!=='undefined')document.querySelectorAll('[data-pfht-case]').forEach(mount);
})();
