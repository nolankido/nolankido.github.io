/* P03/P12: navigation only; validated replay frames are generated at build time. */
(() => {
  'use strict';
  function advance(index, count, action) {
    if (!Number.isInteger(index)||!Number.isInteger(count)||count<1||index<0||index>=count) throw Error('Invalid replay state.');
    if(action==='next')return Math.min(index+1,count-1);
    if(action==='prev')return Math.max(index-1,0);
    if(action==='reset')return 0;
    throw Error('Unknown replay action.');
  }
  function mount(el){
    const frames=[...el.querySelectorAll('[data-pfgr-frame]')],q=k=>el.querySelector('[data-pfgr-'+k+']'),
      box=q('controls'),status=q('status'),prev=q('prev'),next=q('next'),reset=q('reset');
    if(frames.length<2||[box,status,prev,next,reset].some(x=>!x)||frames.some(f=>!f.querySelector('h4')))return false;
    let i=0;
    function draw(){
      frames.forEach((f,j)=>{f.hidden=j!==i;});
      prev.disabled=i===0;next.disabled=i===frames.length-1;
      status.textContent='Step '+(i+1)+' of '+frames.length+': '+frames[i].querySelector('h4').textContent;
    }
    function move(action,button){
      i=advance(i,frames.length,action);draw();
      if(button.disabled)reset.focus();
    }
    prev.addEventListener('click',()=>move('prev',prev));
    next.addEventListener('click',()=>move('next',next));
    reset.addEventListener('click',()=>move('reset',reset));
    draw();box.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={advance,mount};
  if(typeof document!=='undefined')document.querySelectorAll('[data-pfgr]').forEach(mount);
})();
