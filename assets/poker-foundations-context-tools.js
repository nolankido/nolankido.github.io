/* P06/P07: grade bounded build-validated exercises; no storage or network. */
(() => {
  'use strict';
  const exact=(o,k)=>o!==null&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===k.length&&k.every(x=>Object.hasOwn(o,x));
  const shapes=['pair','suited','offsuit'],gaps=['pair','connector','one-gap','two-gap','separated'],priors=['unopened','limped','raised','reraised'];
  const pairings=['unpaired','pair','two-pair','trips','full-house','quads'],connections=['few-ranks','fits','not-fits'];
  const order={starting:['shape','gap','prior','effective'],board:['pairing','maxSuit','connection','made','straight','flush','union','candidate']};
  const choices={shape:shapes,gap:gaps,prior:priors,pairing:pairings,connection:connections,candidate:['possible','blocked'],made:Array.from({length:9},(_,i)=>String(i)),maxSuit:['1','2','3','4','5']};
  const labels={shape:'Hand shape',gap:'High-ace rank gap',prior:'Previous action',effective:'Effective stack',pairing:'Board pairing',maxSuit:'Largest board suit count',connection:'Straight-window fit',made:'Best made hand',straight:'New straight targets',flush:'New flush targets',union:'Distinct targets',candidate:'Candidate holding'};
  const maximum={effective:1000,straight:47,flush:47,union:47};
  const num=(s,max)=>typeof s==='string'&&/^(0|[1-9]\d{0,3})$/.test(s)&&Number(s)<=max;
  function valid(c){
    if(!exact(c,['kind','expected'])||!Object.hasOwn(order,c.kind)||!exact(c.expected,order[c.kind]))return false;
    if(!order[c.kind].every(k=>Object.hasOwn(choices,k)?choices[k].includes(c.expected[k]):num(c.expected[k],maximum[k])))return false;
    if(c.kind==='starting')return Number(c.expected.effective)>0&&(c.expected.shape==='pair')===(c.expected.gap==='pair');
    const e=c.expected;
    return Number(e.union)>=Math.max(Number(e.straight),Number(e.flush))&&Number(e.union)<=Number(e.straight)+Number(e.flush);
  }
  function grade(c,a){
    if(!valid(c))throw Error('Invalid exercise configuration.');
    const keys=order[c.kind];
    if(!exact(a,keys)||!keys.every(k=>Object.hasOwn(choices,k)?choices[k].includes(a[k]):num(a[k],maximum[k])))
      return {ready:false,text:'Complete every field. Counts must be whole numbers; enter 0 if no targets remain.'};
    const marks=keys.map(k=>({key:k,correct:a[k]===c.expected[k]}));
    const correct=marks.every(m=>m.correct);
    return {ready:true,correct,marks,text:(correct?'All answers match. ':'Review the marked fields. ')+marks.map(m=>labels[m.key]+': '+(m.correct?'correct':'review')).join('; ')+'. Open the explanation for the exact reasoning.'};
  }
  function mount(el){
    let c;try{c=JSON.parse(el.dataset.pfctxConfig);}catch{return false;}
    if(!valid(c))return false;
    const q=k=>el.querySelector('[data-pfctx-'+k+']'),box=q('controls'),status=q('status'),check=q('check'),reset=q('reset'),answer=q('answer');
    const keys=order[c.kind],fields=keys.map(k=>el.querySelector('[data-pfctx-field="'+k+'"]'));
    if([box,status,check,reset,answer,...fields].some(x=>!x))return false;
    function clear(){status.textContent='';answer.open=false;}
    fields.forEach(f=>f.addEventListener('input',clear));
    check.addEventListener('click',()=>{const r=grade(c,Object.fromEntries(keys.map((k,i)=>[k,fields[i].value])));status.textContent=r.text;if(r.ready)answer.open=true;});
    reset.addEventListener('click',()=>{fields.forEach(f=>f.value='');clear();status.textContent='Answers cleared.';fields[0].focus();});
    box.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={valid,grade,mount,order,choices,maximum};
  if(typeof document!=='undefined')document.querySelectorAll('[data-pfctx-case]').forEach(mount);
})();
