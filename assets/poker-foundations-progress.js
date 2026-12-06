/* Explicit, device-local marks for expanded Poker Foundations pilots. */
(() => {
  'use strict';
  const KEY = 'nolan-kido:poker-foundations:progress:v2';
  const OLD = 'nolan-kido:poker-foundations:progress:v1';
  const FORMAT = 'nolan-kido-poker-progress';
  const COURSE = 'poker-foundations';
  const STATES = ['started', 'complete', 'revisit'];
  const LEGACY_STATES = ['not-started', 'working', 'practiced', 'revisit'];
  const labels = {'not-started':'Not started', started:'In progress', complete:'Marked complete', revisit:'Review again', working:'Working on it', practiced:'Practiced'};
  const exact = (v, keys) => v !== null && typeof v === 'object' && !Array.isArray(v) && Object.keys(v).length === keys.length && keys.every(k => Object.prototype.hasOwnProperty.call(v,k));
  const clone = v => JSON.parse(JSON.stringify(v));
  const blank = () => ({format:FORMAT,version:2,course:COURSE,lessons:{},next:null});
  const safeHref = href => typeof href === 'string' && /^\/poker\/[a-z0-9-]+\/(?:#[a-z0-9-]+)?$/.test(href);
  function decode(raw) {
    if (typeof raw !== 'string' || raw.length > 8192) throw Error('Unsupported progress record size');
    // The accepted schema contains only fixed ASCII strings and integers.
    // Bound UTF-8 too, even for invalid/untrusted input.
    let bytes = 0;
    for (const ch of raw) {const c = ch.codePointAt(0); bytes += c < 128 ? 1 : c < 2048 ? 2 : c < 65536 ? 3 : 4;}
    if (bytes > 8192) throw Error('Unsupported progress record size');
    return JSON.parse(raw);
  }
  function validateConfig(c) {
    if (!exact(c,['lessons','modules','legacy']) || !Array.isArray(c.lessons) || c.lessons.length !== 30 || !Array.isArray(c.modules) || c.modules.length !== 6) throw Error('Invalid course configuration');
    c.modules.forEach((m,i)=>{if(!exact(m,['id','title']) || m.id!==`M${String(i+1).padStart(2,'0')}` || typeof m.title!=='string') throw Error('Invalid module');});
    c.lessons.forEach((l,i)=>{if(!exact(l,['id','moduleId','title','contentVersion','href']) || l.id!==`L${String(i+1).padStart(2,'0')}` || l.moduleId!==c.modules[Math.floor(i/5)].id || typeof l.title!=='string' || !Number.isSafeInteger(l.contentVersion) || l.contentVersion<1 || !(l.href===null || (safeHref(l.href)&&l.href.endsWith('#pf-'+l.id.toLowerCase())))) throw Error('Invalid lesson');});
    const old=c.legacy;
    if(!exact(old,['revision','lessons','destinations']) || !/^[a-f0-9]{64}$/.test(old.revision) || !Array.isArray(old.lessons) || old.lessons.length!==6 || !Array.isArray(old.destinations) || old.destinations.length!==14) throw Error('Invalid legacy configuration');
    const ids=old.lessons.map(l=>l.id);
    if(new Set(ids).size!==6 || !old.lessons.every(l=>exact(l,['id','title']) && /^[a-z0-9-]+$/.test(l.id) && typeof l.title==='string') || !old.destinations.every(d=>exact(d,['id','label','href']) && typeof d.label==='string' && safeHref(d.href)) || new Set(old.destinations.map(d=>d.id)).size!==14 || !['foundations','checkpoint',...ids.flatMap(id=>['read:'+id,'practice:'+id])].every(id=>old.destinations.some(d=>d.id===id))) throw Error('Invalid legacy destinations');
    return c;
  }
  function parse(raw,c) {
    const v=decode(raw), by=new Map(c.lessons.map(l=>[l.id,l]));
    if(!exact(v,['format','version','course','lessons','next']) || v.format!==FORMAT || v.version!==2 || v.course!==COURSE || !v.lessons || typeof v.lessons!=='object' || Array.isArray(v.lessons) || !(v.next===null || by.has(v.next))) throw Error('Unsupported expanded progress');
    const out=blank(); out.next=v.next;
    for(const [id,m] of Object.entries(v.lessons)){
      const lesson=by.get(id);
      if(!lesson || !exact(m,['state','contentVersion']) || !STATES.includes(m.state) || !Number.isSafeInteger(m.contentVersion) || m.contentVersion<1 || m.contentVersion>lesson.contentVersion) throw Error('Unknown or newer lesson mark');
      out.lessons[id]={state:m.state,contentVersion:m.contentVersion};
    }
    return out;
  }
  function status(v,l) {
    const mark=v.lessons[l.id];
    return !mark?'not-started':mark.contentVersion!==l.contentVersion?'revisit':mark.state;
  }
  function summarize(v,c) {
    const available=c.lessons.filter(l=>l.href!==null), incomplete=available.filter(l=>status(v,l)!=='complete');
    const resume=incomplete.find(l=>l.id===v.next)||incomplete.find(l=>status(v,l)==='revisit')||incomplete[0]||available[0]||null;
    return {available:available.length,planned:c.lessons.length-available.length,complete:available.length-incomplete.length,resume,allComplete:available.length>0&&!incomplete.length,modules:c.modules.map(m=>{const ls=available.filter(l=>l.moduleId===m.id);return {id:m.id,available:ls.length,complete:ls.filter(l=>status(v,l)==='complete').length};})};
  }
  function parseLegacy(raw,c) {
    const v=decode(raw), old=c.legacy, ids=old.lessons.map(l=>l.id);
    if(!exact(v,['format','version','course','revision','next','lessons']) || v.format!==FORMAT || v.version!==1 || v.course!==COURSE || v.revision!==old.revision || !exact(v.lessons,ids) || !ids.every(id=>LEGACY_STATES.includes(v.lessons[id]))) throw Error('Legacy record is incompatible; use the Study Desk to review it.');
    const next=old.destinations.find(d=>d.id===v.next);
    if(!next)throw Error('Unknown legacy next task');
    return {notes:old.lessons.map(l=>({title:l.title,state:v.lessons[l.id]})),next};
  }
  // Optimistic compare-before-write protects against observed cross-tab edits.
  // localStorage offers no atomic compare-and-swap; concurrent exact races remain possible.
  function controller(c,storage) {
    validateConfig(c);
    let state=blank(),expected=null,remember=false,blocked=false,cleanSaved=false,message='Marks stay on this page unless you choose to remember them.';
    const read=()=>storage.getItem(KEY);
    function suspend(text){remember=false;blocked=true;message=text;}
    function reload(){
      cleanSaved=false;
      try {const raw=read();expected=raw;state=raw===null?blank():parse(raw,c);remember=raw!==null;cleanSaved=remember;blocked=false;message=remember?'Saved expanded marks restored.':'No saved expanded marks. Remembering is off.';return true;}
      catch(_){suspend('Saved marks cannot be read or belong to a different version. They were not changed. Learn in this page, or explicitly reset expanded progress.');return false;}
    }
    function same(){if(blocked)return false;try {if(read()!==expected){suspend('Saved marks changed elsewhere. Reload the saved marks before writing again.');return false;}return true;}catch(_){suspend('Device storage unavailable. Your current marks remain on this page.');return false;}}
    function write(){if(!same())return false;try {const raw=JSON.stringify(state);storage.setItem(KEY,raw);expected=raw;remember=true;cleanSaved=true;message='Expanded marks saved in this browser.';return true;}catch(_){suspend('Saving failed. Your current marks remain on this page; any earlier saved copy was not intentionally changed.');return false;}}
    reload();
    return {
      snapshot:()=>({state:clone(state),remember,blocked,message,summary:summarize(state,c)}),
      mark(id,mark){const l=c.lessons.find(x=>x.id===id&&x.href!==null);if(!l||!STATES.includes(mark))return false;cleanSaved=false;state.lessons[id]={state:mark,contentVersion:l.contentVersion};state.next=id;if(remember)return write();message=blocked?message:'Mark changed on this page only. Enable remembering to keep it on this device.';return true;},
      enable(){if(blocked)return false;return write();},
      disable(){cleanSaved=false;if(!same())return false;try{storage.removeItem(KEY);expected=null;remember=false;message='Saved expanded marks removed. Current page marks remain temporary.';return true;}catch(_){suspend('Could not confirm removal. Saved marks may still exist.');return false;}},
      reload,
      reset(){// Explicit confirmation to clear only the v2 record, including corrupt data.
        state=blank();remember=false;cleanSaved=false;try{storage.removeItem(KEY);expected=null;blocked=false;message='Expanded marks reset. Original Study Desk marks were not changed.';return true;}catch(_){suspend('Temporary marks reset, but saved expanded marks could not be removed.');return false;}},
      external(){try{if(read()!==expected)suspend('Saved marks changed in another tab. Current page marks are temporary; reload saved marks to resume.');}catch(_){suspend('Device storage unavailable.');}},
      // A cached page may have missed changes made on a later lesson. Only a
      // previously saved, unchanged page may rehydrate automatically. Never
      // replace temporary marks, an explicit opt-out or a failed local save.
      restoreFromCache(){if(cleanSaved)return reload();this.external();return false;},
      legacy(){try{const raw=storage.getItem(OLD);return raw===null?{message:'No saved six-stage marks on this device.'}:parseLegacy(raw,c);}catch(_){return {message:'Original marks could not be read. They were not changed. The Study Desk restores only matching course versions; keep any exported copy.'};}}
    };
  }
  function mount(doc,win) {
    const roots=Array.from(doc.querySelectorAll('[data-pf-root]'));
    if(!roots.length)return;
    let c,ctl;
    try{c=validateConfig(JSON.parse(roots[0].dataset.pfConfig));if(!roots.every(r=>r.dataset.pfConfig===roots[0].dataset.pfConfig))return;ctl=controller(c,{getItem:k=>win.localStorage.getItem(k),setItem:(k,v)=>win.localStorage.setItem(k,v),removeItem:k=>win.localStorage.removeItem(k)});}catch(_){return;}
    const each=(root,sel,fn)=>root.querySelectorAll(sel).forEach(fn);
    function paint(){const snap=ctl.snapshot(),s=snap.summary;
      for(const r of roots){
        each(r,'[data-pf-status]',e=>e.textContent=snap.message);
        each(r,'[data-pf-remember]',e=>e.checked=snap.remember);
        each(r,'[data-pf-remember]',e=>e.disabled=snap.blocked);
        each(r,'[data-pf-summary]',e=>e.textContent=`${s.complete} of ${s.available} available pilot lessons marked complete; ${s.planned} planned. These are self-reported marks, not mastery.`);
        each(r,'[data-pf-module]',e=>{const m=s.modules.find(x=>x.id===e.dataset.pfModule);if(m)e.textContent=m.available?`${m.complete} of ${m.available} available marked complete`:'Planned, no pilot available';});
        each(r,'[data-pf-mark]',e=>{const l=c.lessons.find(x=>x.id===e.dataset.pfMark);if(l)e.textContent=labels[status(snap.state,l)];});
        each(r,'[data-pf-resume]',e=>{if(s.resume){e.setAttribute('href',s.resume.href);e.textContent=(s.allComplete?'Review ':status(snap.state,s.resume)==='not-started'?'Start ':'Resume ')+s.resume.id+': '+s.resume.title;}else{e.setAttribute('href','/poker/free-poker-learning-path/#beginner-practice');e.textContent='Continue the original course';}});
      }
    }
    for(const r of roots){
      each(r,'[data-pf-enhanced]',e=>e.hidden=false);
      each(r,'[data-pf-fallback]',e=>e.hidden=true);
      each(r,'[data-pf-remember]',e=>e.addEventListener('change',()=>{e.checked?ctl.enable():ctl.disable();paint();}));
      each(r,'[data-pf-action]',e=>e.addEventListener('click',()=>{
        const action=e.dataset.pfAction,confirmation=r.querySelector('[data-pf-confirm]');
        if(STATES.includes(action))ctl.mark(r.dataset.pfLesson,action);
        else if(action==='reload')ctl.reload();
        else if(action==='ask-reset'&&confirmation){confirmation.hidden=false;confirmation.querySelector('button')?.focus();}
        else if(action==='cancel-reset'&&confirmation){confirmation.hidden=true;r.querySelector('[data-pf-action="ask-reset"]')?.focus();}
        else if(action==='reset'&&confirmation&&!confirmation.hidden){ctl.reset();confirmation.hidden=true;r.querySelector('[data-pf-action="ask-reset"]')?.focus();}
        else if(action==='legacy'){
          const old=ctl.legacy(),result=r.querySelector('[data-pf-legacy]'),link=r.querySelector('[data-pf-legacy-next]');
          if(result)result.textContent=old.message||old.notes.map(n=>n.title+': '+labels[n.state]).join('; ')+'. These marks do not complete any expanded lessons.';
          if(link){link.hidden=!old.next;if(old.next){link.setAttribute('href',old.next.href);link.textContent=old.next.label;}else link.removeAttribute('href');}
        }
        paint();
      }));
    }
    win.addEventListener('storage',e=>{if(e.key===KEY||e.key===null){ctl.external();paint();}});
    // bfcache restoration can skip ordinary initialization.
    win.addEventListener('pageshow',e=>{if(e.persisted){ctl.restoreFromCache();paint();}});
    paint();
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={KEY,OLD,blank,validateConfig,parse,status,summarize,parseLegacy,controller,mount};
  if(typeof document!=='undefined')mount(document,window);
})();
