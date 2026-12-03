/* Fixed P04 questions; precomputed answers, no storage or network. */
(() => {
  'use strict';
  const fields=['sb','bb','first','last'];
  const labels=['Small blind','Big blind','First eligible turn','Last eligible turn'];
  function valid(c) {
    if(!c||typeof c!=='object'||Array.isArray(c)||Object.keys(c).length!==4||
      !['seats','sb','bb','order'].every(k=>Object.hasOwn(c,k))||!Array.isArray(c.seats)||
      ![2,6,9].includes(c.seats.length)||c.seats.join('')!=='ABCDEFGHI'.slice(0,c.seats.length)||
      c.seats.some((s,i)=>s!=='ABCDEFGHI'[i])||!c.seats.includes(c.sb)||!c.seats.includes(c.bb)||c.sb===c.bb||
      !Array.isArray(c.order)||c.order.length===1||new Set(c.order).size!==c.order.length||
      c.order.some(s=>!c.seats.includes(s)))return false;
    return true;
  }
  function result(c, choices) {
    if(!valid(c))throw Error('Invalid position exercise');
    if(!Array.isArray(choices)||choices.length!==4||choices.some((s,i)=>!c.seats.includes(s)&&!(i>=2&&s==='none')))
      return {ready:false,text:'Choose an answer for all four fields.'};
    const expected=[c.sb,c.bb,c.order[0]??'none',c.order.at(-1)??'none'];
    const marks=choices.map((s,i)=>s===expected[i]);
    const name=s=>s==='none'?'no new betting round':'seat '+s;
    const feedback=expected.map((s,i)=>labels[i]+': '+name(s)+' ('+(marks[i]?'correct':'review')+').').join(' ');
    return {ready:true,correct:marks.every(Boolean),marks,text:(marks.every(Boolean)?'All four answers match. ':'Review the marked fields. ')+feedback+
      (c.order.length?' Initial order: '+c.order.join(', ')+'.':' No new betting round.')};
  }
  function mount(el) {
    let c;try{c=JSON.parse(el.dataset.pfposConfig);}catch{return false;}
    const controls=el.querySelector('[data-pfpos-controls]'),status=el.querySelector('[data-pfpos-status]'),
      answer=el.querySelector('[data-pfpos-answer]'),check=el.querySelector('[data-pfpos-check]'),reset=el.querySelector('[data-pfpos-reset]'),
      selects=fields.map(k=>el.querySelector('[data-pfpos-'+k+']'));
    if(!valid(c)||!controls||!status||!answer||!check||!reset||selects.some(s=>!s))return false;
    function clear(){status.textContent='';answer.open=false;}
    selects.forEach(s=>s.addEventListener('change',clear));
    check.addEventListener('click',()=>{const r=result(c,selects.map(s=>s.value));status.textContent=r.text;if(r.ready)answer.open=true;});
    reset.addEventListener('click',()=>{selects.forEach(s=>{s.value='';});clear();status.textContent='Answers cleared.';selects[0].focus();});
    controls.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={valid,result,mount};
  if(typeof document!=='undefined')document.querySelectorAll('[data-pfpos-case]').forEach(mount);
})();
