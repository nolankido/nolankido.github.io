/* P11: exact physical card combinations and bounded hypothetical weights.
   Local study only; no player data, solver, network, storage or live assistance. */
(() => {
  'use strict';
  const RANKS='23456789TJQKA',SUITS='cdhs';
  const DECK=[...RANKS].flatMap(r=>[...SUITS].map(s=>r+s));
  const need=(ok,msg)=>{if(!ok)throw Error(msg);};
  const validCard=c=>typeof c==='string'&&/^[2-9TJQKA][cdhs]$/.test(c);
  function classOf(a,b){
    need(validCard(a)&&validCard(b)&&a!==b,'Choose two distinct standard cards.');
    const x=RANKS.indexOf(a[0]),y=RANKS.indexOf(b[0]);
    const hi=RANKS[Math.max(x,y)],lo=RANKS[Math.min(x,y)];
    return hi+lo+(x===y?'':a[1]===b[1]?'s':'o');
  }
  const CLASSES=[];
  for(let i=12;i>=0;i--){
    CLASSES.push(RANKS[i]+RANKS[i]);
    for(let j=i-1;j>=0;j--)for(const suffix of ['s','o'])CLASSES.push(RANKS[i]+RANKS[j]+suffix);
  }
  const classSet=new Set(CLASSES);
  function validateBlocked(cards){
    need(Array.isArray(cards)&&cards.length<=7&&cards.every(validCard),'Use at most seven known cards, with codes like As or Td.');
    need(new Set(cards).size===cards.length,'A physical card cannot be removed twice.');
    return cards.slice();
  }
  function parseBlocked(raw){
    need(typeof raw==='string'&&raw.length<=64,'Enter space-separated card codes.');
    return validateBlocked(raw.trim()===''?[]:raw.trim().split(/\s+/));
  }
  function weightUnits(raw){
    need(typeof raw==='string'&&/^(0|[1-9]\d{0,2})(\.\d{1,2})?$/.test(raw),'Use a weight from 0 to 100, with at most two decimal places.');
    const [whole,decimal='']=raw.split('.');
    const units=Number(whole)*100+Number(decimal.padEnd(2,'0'));
    need(units<=10000,'Weight must be between 0 and 100 percent.');
    return units;
  }
  function fraction(n,d){
    need(Number.isSafeInteger(n)&&Number.isSafeInteger(d)&&n>=0&&d>0,'Invalid fraction.');
    let a=n,b=d;while(b){[a,b]=[b,a%b];}
    return d/a===1?String(n/a):String(n/a)+'/'+String(d/a);
  }
  function partition(blocked){
    const removed=new Set(validateBlocked(blocked));
    const free=DECK.filter(c=>!removed.has(c));
    const classes=Object.fromEntries(CLASSES.map(c=>[c,[]]));
    const totals={pair:0,suited:0,offsuit:0};
    for(let i=0;i<free.length;i++)for(let j=i+1;j<free.length;j++){
      const a=free[i],b=free[j],label=classOf(a,b);
      classes[label].push([a,b]);
      totals[label.length===2?'pair':label.endsWith('s')?'suited':'offsuit']++;
    }
    const available=free.length*(free.length-1)/2;
    need(totals.pair+totals.suited+totals.offsuit===available,'Combination partition failure.');
    return {available,totals,classes};
  }
  function explore(blocked,classes,weights){
    need(Array.isArray(classes)&&classes.length===2&&classes.every(c=>classSet.has(c))&&classes[0]!==classes[1],'Choose two distinct canonical hand classes.');
    need(Array.isArray(weights)&&weights.length===2,'Enter one weight per class.');
    const units=weights.map(weightUnits),pool=partition(blocked);
    const combos=classes.map(c=>pool.classes[c]);
    const counts=combos.map(c=>c.length);
    const mass=counts.map((c,i)=>c*units[i]),total=mass[0]+mass[1];
    return {available:pool.available,totals:pool.totals,counts,combos,masses:mass.map(m=>fraction(m,10000)),
      shares:mass.map(m=>total?fraction(m,total):null),percentages:mass.map(m=>total?(100*m/total).toFixed(2):null),
      selected:counts[0]+counts[1],positiveSupport:counts.reduce((n,c,i)=>n+(units[i]>0?c:0),0)};
  }
  const summary=r=>({available:r.available,counts:r.counts,masses:r.masses,shares:r.shares});
  function mount(el){
    let presets;
    try{presets=JSON.parse(el.dataset.pfrange);need(Array.isArray(presets)&&presets.length===12,'Invalid examples.');for(const c of presets)need(JSON.stringify(summary(explore(c.blocked,c.classes,c.weights)))===JSON.stringify(c.expected),'Example mismatch.');}catch{return false;}
    const q=k=>el.querySelector('[data-pfrange-'+k+']');
    const controls=q('controls'),blocked=q('blocked'),a=q('a'),b=q('b'),wa=q('wa'),wb=q('wb'),preset=q('preset'),load=q('load'),go=q('go'),reset=q('reset'),status=q('status'),result=q('result'),listA=q('list-a'),listB=q('list-b');
    if([controls,blocked,a,b,wa,wb,preset,load,go,reset,status,result,listA,listB].some(x=>!x))return false;
    function clear(){status.textContent='';result.textContent='';listA.textContent='';listB.textContent='';}
    const input=[blocked,a,b,wa,wb];
    input.forEach(x=>{x.addEventListener('input',clear);x.addEventListener('change',clear);});
    function calculate(){
      clear();
      try{
        const cards=parseBlocked(blocked.value),labels=[a.value,b.value],r=explore(cards,labels,[wa.value,wb.value]);
        const text=['Known cards removed: '+cards.length+'. All feasible two-card combinations: '+r.available+' (pairs '+r.totals.pair+', suited '+r.totals.suited+', offsuit '+r.totals.offsuit+').',
          'Selected classes: '+r.selected+' physical combinations; '+r.positiveSupport+' have positive hypothetical weight.'];
        for(let i=0;i<2;i++)text.push(labels[i]+': '+r.counts[i]+' remaining; weighted mass '+r.masses[i]+'; '+(r.shares[i]===null?'normalized share undefined.':'share '+r.shares[i]+' (about '+r.percentages[i]+'%).'));
        if(r.shares[0]===null)text.push('Total weight is zero; there is no normalized distribution.');
        text.push('Shares describe only the two selected classes under your assumptions, not observed opponent frequencies or a recommended action.');
        result.textContent=text.join(' ');
        [listA,listB].forEach((node,i)=>{node.textContent=labels[i]+': '+(r.combos[i].map(c=>c.join(' + ')).join('; ')||'No physically available combinations.')});
        status.textContent='Calculation complete.';
      }catch(e){status.textContent=e.message;}
    }
    go.addEventListener('click',calculate);
    load.addEventListener('click',()=>{
      if(!/^(?:[0-9]|1[01])$/.test(preset.value)||!presets[Number(preset.value)]){status.textContent='Choose a worked example first.';return;}
      const p=presets[Number(preset.value)];blocked.value=p.blocked.join(' ');a.value=p.classes[0];b.value=p.classes[1];wa.value=p.weights[0];wb.value=p.weights[1];clear();blocked.focus();
    });
    reset.addEventListener('click',()=>{blocked.value='';a.value='AA';b.value='AKs';wa.value=wb.value='100';preset.value='';clear();status.textContent='Inputs reset.';blocked.focus();});
    controls.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={classOf,CLASSES,DECK,parseBlocked,weightUnits,fraction,partition,explore,summary,mount};
  if(typeof document!=='undefined')document.querySelectorAll('[data-pfrange]').forEach(mount);
})();
