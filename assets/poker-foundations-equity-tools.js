/* P08/P09: exact bounded counter arithmetic and precomputed equity exercises. */
(() => {
  'use strict';
  const LIMIT=999999999;
  const need=(ok,m)=>{if(!ok)throw Error(m);};
  const exact=(o,k)=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===k.length&&k.every(x=>Object.hasOwn(o,x));
  function gcd(a,b){a=Math.abs(a);while(b){const r=a%b;a=b;b=r;}return a;}
  function fraction(n,d){need(Number.isSafeInteger(n)&&Number.isSafeInteger(d)&&d>0,'Invalid fraction.');const g=gcd(n,d);return d/g===1?String(n/g):String(n/g)+'/'+String(d/g);}
  function amount(s){
    need(typeof s==='string'&&/^(0|[1-9]\d{0,8})$/.test(s)&&Number(s)<=LIMIT,'Enter whole nonnegative counters, at most 999,999,999.');
    return Number(s);
  }
  function equityUnits(s){
    need(typeof s==='string'&&/^(0|[1-9]\d{0,2})(\.\d{1,2})?$/.test(s),'Enter a percentage with up to two decimal places.');
    const [whole,decimal='']=s.split('.');
    const units=Number(whole)*100+Number(decimal.padEnd(2,'0'));
    need(units<=10000,'Equity must be between 0 and 100 percent.');
    return units;
  }
  function odds(potRaw,callRaw,equityRaw=''){
    const pot=amount(potRaw),call=amount(callRaw);
    need(pot>0,'A positive current pot is required; zero plus zero has no defined threshold.');
    need(call<=pot,'The matched opponent wager is already included in the current pot, so call cost cannot exceed it in this model.');
    const units=equityRaw===''?null:equityUnits(equityRaw);
    const finalPot=pot+call,threshold=fraction(call,finalPot),percent=(100*call/finalPot).toFixed(2);
    if(call===0)return {finalPot,threshold,percent,relation:'free',ev:null};
    if(units===null)return {finalPot,threshold,percent,relation:'unknown',ev:null};
    // All products are <= 2e13, far below Number.MAX_SAFE_INTEGER.
    const delta=units*finalPot-call*10000;
    return {finalPot,threshold,percent,relation:delta>0?'above':delta<0?'below':'equal',ev:fraction(delta,10000)};
  }
  function metrics(c){
    need(exact(c,['win','tie','lose'])&&Object.values(c).every(v=>Number.isInteger(v)&&v>=0&&v<=990),'Invalid outcome counts.');
    const n=c.win+c.tie+c.lose;
    need([1,44,990].includes(n),'Only complete river, turn or flop enumeration is supported.');
    const high=Math.max(c.win,c.tie,c.lose),leaders=['win','tie','lose'].filter(k=>c[k]===high);
    return {n,win:fraction(c.win,n),tie:fraction(c.tie,n),lose:fraction(c.lose,n),equity:fraction(2*c.win+c.tie,2*n),
      leader:leaders.length===1?leaders[0]:'multiple',relation:c.tie>0?'greater':'equal'};
  }
  function grade(c,leader,relation){
    const m=metrics(c);
    if(!['win','tie','lose','multiple'].includes(leader)||!['greater','equal','less'].includes(relation))
      return {ready:false,text:'Choose an answer for both questions.'};
    const marks=[leader===m.leader,relation===m.relation];
    const correct=marks.every(Boolean);
    return {ready:true,correct,marks,text:(correct?'Both answers match. ':'Review the marked answers. ')+
      'Most frequent outcome: '+(marks[0]?'correct':'review')+'. Equity versus win probability: '+(marks[1]?'correct':'review')+'. Compare the exact counts below.'};
  }
  function mountOdds(el){
    let presets;try{presets=JSON.parse(el.dataset.pfmeOdds);need(Array.isArray(presets)&&presets.length===8&&presets.every(p=>exact(p,['pot','call','equity'])&&odds(String(p.pot),String(p.call),p.equity)), 'Invalid presets.');}catch{return false;}
    const q=k=>el.querySelector('[data-pfme-'+k+']'),box=q('controls'),pot=q('pot'),call=q('call'),eq=q('assumed'),result=q('result'),status=q('status'),calc=q('calculate'),reset=q('reset'),select=q('preset'),load=q('load');
    if([box,pot,call,eq,result,status,calc,reset,select,load].some(x=>!x))return false;
    function clear(){result.textContent='';status.textContent='';}
    function calculate(){
      clear();
      try{
        const r=odds(pot.value,call.value,eq.value);
        result.textContent='Final pot '+r.finalPot+' counters. Required pot-share equity = '+r.threshold+' (about '+r.percent+'%). '+
          (r.relation==='free'?'No additional call cost. There is no positive-cost call/fold decision to compare.':
           r.relation==='unknown'?'No equity assumption entered; price alone does not show whether calling is profitable.':
           'Entered equity is '+r.relation+' the break-even threshold. Modeled chip EV relative to folding: '+r.ev+' counters. This is conditional arithmetic, not a betting recommendation.');
        status.textContent='Calculation complete.';
      }catch(e){status.textContent=e.message;}
    }
    [pot,call,eq].forEach(i=>i.addEventListener('input',clear));
    calc.addEventListener('click',calculate);
    load.addEventListener('click',()=>{const i=Number(select.value);if(!/^[0-7]$/.test(select.value)||!presets[i]){status.textContent='Choose a worked example first.';return;}const p=presets[i];pot.value=String(p.pot);call.value=String(p.call);eq.value=p.equity;clear();pot.focus();});
    reset.addEventListener('click',()=>{pot.value='';call.value='';eq.value='';select.value='';clear();status.textContent='Inputs cleared.';pot.focus();});
    box.hidden=false;return true;
  }
  function mountEquity(el){
    let c;try{c=JSON.parse(el.dataset.pfmeEquity);metrics(c);}catch{return false;}
    const q=k=>el.querySelector('[data-pfme-'+k+']'),box=q('controls'),a=q('leader'),b=q('relation'),check=q('check'),reset=q('reset'),answer=q('answer'),status=q('status');
    if([box,a,b,check,reset,answer,status].some(x=>!x))return false;
    function clear(){status.textContent='';answer.open=false;}
    [a,b].forEach(i=>i.addEventListener('change',clear));
    check.addEventListener('click',()=>{const r=grade(c,a.value,b.value);status.textContent=r.text;if(r.ready)answer.open=true;});
    reset.addEventListener('click',()=>{a.value='';b.value='';clear();status.textContent='Answers cleared.';a.focus();});
    box.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={fraction,amount,equityUnits,odds,metrics,grade,mountOdds,mountEquity};
  if(typeof document!=='undefined'){document.querySelectorAll('[data-pfme-odds]').forEach(mountOdds);document.querySelectorAll('[data-pfme-equity]').forEach(mountEquity);}
})();
