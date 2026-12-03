/* P05/P10: fictional one-street play and settled-pot accounting. */
(() => {
  'use strict';
  const require=(ok,msg)=>{if(!ok)throw Error(msg);};
  const int=(v,min=0,max=100000)=>Number.isInteger(v)&&v>=min&&v<=max;
  const exact=(o,ks)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===ks.length&&ks.every(k=>Object.hasOwn(o,k));
  const clone=o=>JSON.parse(JSON.stringify(o)), sum=a=>a.reduce((s,v)=>s+v,0);
  const label=i=>'ABCDEF'[i];
  const clockwise=(n,i)=>Array.from({length:n},(_,k)=>(i+k+1)%n);
  const live=s=>s.seats.map((p,i)=>p.folded?null:i).filter(i=>i!==null);
  const active=s=>live(s).filter(i=>s.seats[i].behind>0);
  const pot=s=>sum(s.seats.map(p=>p.paid+p.earlier));
  function check(s){
    require(s.seats.every(p=>int(p.behind)&&int(p.paid)&&int(p.earlier)), 'Invalid chip ledger.');
    require(sum(s.seats.map(p=>p.behind+p.paid+p.earlier))===s.total,'Conservation failure.');
    require(s.wager===Math.max(...s.seats.map(p=>p.paid)), 'Wager mismatch.');
    require(s.pending.every(i=>active(s).includes(i))&&new Set(s.pending).size===s.pending.length,'Pending actors invalid.');
    require(s.terminal?s.actor===null&&s.pending.length===0:s.pending.includes(s.actor),'Actor mismatch.');
    return s;
  }
  function finish(s,after){
    const act=active(s);
    s.pending=s.pending.filter(i=>act.includes(i));
    let terminal=null;
    if(live(s).length===1)terminal='fold-out';
    else if(act.length===0)terminal='all-in runout';
    else if(act.length===1){
      const i=act[0];
      if(s.seats[i].paid<s.wager)s.pending=[i];
      else terminal='all-in runout';
    }else if(s.pending.length===0)terminal='street complete';
    if(terminal){
      const vals=s.seats.map(p=>p.paid),ordered=[...vals].sort((a,b)=>b-a);
      const extra=ordered[0]-ordered[1];
      if(extra){
        const i=vals.indexOf(ordered[0]);require(!s.seats[i].folded,'Invalid uncalled excess owner.');
        s.seats[i].paid-=extra;s.seats[i].behind+=extra;s.refund={seat:label(i),amount:extra};
      }
      s.wager=Math.max(...s.seats.map(p=>p.paid));
      s.terminal=terminal;s.actor=null;s.pending=[];
    }else s.actor=clockwise(s.seats.length,after).find(i=>s.pending.includes(i));
    return check(s);
  }
  function start(c){
    require(exact(c,['id','title','street','button','minBet','stacks','earlier','line','expected']),'Bad scenario shape.');
    const n=c.stacks?.length;
    require(Array.isArray(c.stacks)&&int(n,2,6)&&int(c.minBet,2,100)&&c.minBet%2===0&&int(c.button,0,n-1)&&
      ['preflop','flop'].includes(c.street)&&c.stacks.every(v=>int(v,c.minBet+1,1000))&&Array.isArray(c.earlier)&&c.earlier.length===n&&
      c.earlier.every(v=>int(v,0,1000)&&v===c.earlier[0]),'Unsupported starting table.');
    require(c.street!=='preflop'||c.earlier.every(v=>v===0),'Preflop has no earlier commitments.');
    require(typeof c.id==='string'&&typeof c.title==='string'&&Array.isArray(c.line)&&c.line.length<=40&&c.expected&&typeof c.expected==='object','Missing worked line.');
    const s={seats:c.stacks.map((v,i)=>({behind:v,paid:0,earlier:c.earlier[i],folded:false,actedAt:null})),wager:0,lastFull:c.minBet,minBet:c.minBet,
      pending:Array.from({length:n},(_,i)=>i),actor:null,terminal:null,refund:null,total:sum(c.stacks)+sum(c.earlier),log:[]};
    let before=c.button;
    if(c.street==='preflop'){
      const sb=(c.button+(n===2?0:1))%n,bb=(c.button+(n===2?1:2))%n;
      for(const [i,v] of [[sb,c.minBet/2],[bb,c.minBet]]){s.seats[i].paid=v;s.seats[i].behind-=v;}
      s.wager=c.minBet;before=bb;
    }
    return finish(s,before);
  }
  function legal(s){
    check(s);if(s.terminal)return null;
    const i=s.actor,p=s.seats[i],owed=s.wager-p.paid,cap=p.paid+p.behind;
    require(owed>=0,'Negative call.');
    const call=Math.min(owed,p.behind),other=active(s).some(j=>j!==i);
    const reopened=p.actedAt===null||s.wager-p.actedAt>=s.lastFull;
    const min=s.wager===0?s.minBet:s.wager+s.lastFull;
    const actions=owed?['fold','call']:['check'];
    if(other&&reopened&&cap>s.wager){
      if(cap>=min)actions.push(s.wager===0?'bet':'raise');
      if(s.wager>0||cap>=min)actions.push('all-in');
    }
    return {actions,owed,call,min,max:cap,reopened,other};
  }
  function step(state,action,to=null){
    const l=legal(state);require(l&&l.actions.includes(action),'That action is not permitted here.');
    const s=clone(state),i=s.actor,p=s.seats[i],before=s.wager;
    let add=0,target=p.paid,description=action;
    if(action==='fold'){require(to===null,'Fold takes no amount.');p.folded=true;}
    else if(action==='check'){require(to===null,'Check takes no amount.');}
    else if(action==='call'){require(to===null,'The call amount is automatic.');add=l.call;target=p.paid+add;}
    else{
      if(action==='all-in'){require(to===null,'All-in uses the entire remaining stack.');target=l.max;}
      else{require(int(to,l.min,l.max),'Enter a whole bet-to or raise-to total within the bounds.');target=to;}
      add=target-p.paid;
      require(add>0&&add<=p.behind&&target>before,'Invalid increase.');
      require(target>=l.min||action==='all-in'&&target===l.max&&before>0,'Short non-all-in increase is illegal.');
      const increase=target-before;
      if(increase>=s.lastFull)s.lastFull=increase;
      s.wager=target;
      description+=(increase>=state.lastFull?' (full increase)':' (short all-in increase)')+' to '+target+'; increased wager by '+increase;
    }
    p.paid=target;p.behind-=add;
    if(!p.folded)p.actedAt=s.wager;
    s.pending=s.pending.filter(j=>j!==i);
    if(s.wager>before)s.pending=active(s).filter(j=>j!==i&&(s.seats[j].paid<s.wager||s.seats[j].actedAt===null));
    s.log.push(label(i)+' '+description+'; added '+add+' counters.');
    return finish(s,i);
  }
  function replay(c){
    let s=start(c);
    for(const move of c.line){
      require(Array.isArray(move)&&(move.length===2||move.length===3)&&move[0]===label(s.actor),'Wrong scripted actor.');
      s=step(s,move[1],move.length===3?move[2]:null);
    }
    return s;
  }
  const snapshot=s=>({paid:s.seats.map(p=>p.paid),behind:s.seats.map(p=>p.behind),folded:s.seats.map(p=>p.folded),pot:pot(s),terminal:s.terminal,refund:s.refund});
  const compare=(a,b)=>{for(let i=0;i<Math.max(a.length,b.length);i++){const d=(a[i]??0)-(b[i]??0);if(d)return Math.sign(d);}return 0;};
  const validRank=a=>Array.isArray(a)&&int(a[0],0,8)&&a.length===[6,5,4,4,2,6,3,3,2][a[0]]&&a.slice(1).every(x=>int(x,2,14));
  function settle(c){
    require(exact(c,['paid','folded','button','ranks']),'Bad settlement shape.');
    const n=c.paid?.length;
    require(Array.isArray(c.paid)&&int(n,2,6)&&c.paid.every(x=>int(x,1,1000))&&
      Array.isArray(c.folded)&&c.folded.length===n&&c.folded.every(x=>typeof x==='boolean')&&c.folded.some(x=>!x)&&
      int(c.button,0,n-1)&&Array.isArray(c.ranks)&&c.ranks.length===n&&c.ranks.every(validRank),'Invalid settled contributions or ranks.');
    const pots=[],refunds=Array(n).fill(0),awards=Array(n).fill(0),clock=clockwise(n,c.button);
    let prev=0;
    for(const level of [...new Set(c.paid)].sort((a,b)=>a-b)){
      const contributors=c.paid.map((x,i)=>x>=level?i:null).filter(i=>i!==null),eligible=contributors.filter(i=>!c.folded[i]),amount=(level-prev)*contributors.length;
      require(eligible.length>0,'No eligible hand in contribution layer.');
      if(contributors.length===1)refunds[contributors[0]]+=amount;
      else if(pots.length&&pots.at(-1).eligible.join(',')===eligible.join(','))pots.at(-1).amount+=amount;
      else pots.push({amount,eligible});
      prev=level;
    }
    for(const p of pots){
      const best=p.eligible.reduce((b,i)=>compare(c.ranks[i],b)>0?c.ranks[i]:b,c.ranks[p.eligible[0]]);
      p.winners=clock.filter(i=>p.eligible.includes(i)&&compare(c.ranks[i],best)===0);
      const share=Math.floor(p.amount/p.winners.length),odd=p.amount%p.winners.length;
      p.distribution=p.winners.map((i,j)=>({seat:label(i),amount:share+(j<odd?1:0)}));
      p.winners.forEach((i,j)=>awards[i]+=share+(j<odd?1:0));
      p.eligible=p.eligible.map(label);p.winners=p.winners.map(label);
    }
    require(sum(awards)+sum(refunds)===sum(c.paid),'Settlement conservation failure.');
    require(c.folded.every((f,i)=>!f||awards[i]===0&&refunds[i]===0),'Folded seat received chips.');
    return {pots,refunds,awards,total:sum(c.paid)};
  }
  function mountBet(el){
    let c,s;try{c=JSON.parse(el.dataset.pfbBet);s=start(c);require(JSON.stringify(snapshot(replay(c)))===JSON.stringify(c.expected),'Worked line mismatch.');}catch{return false;}
    const q=k=>el.querySelector('[data-pfb-'+k+']'),box=q('controls'),ledger=q('ledger'),status=q('status'),choice=q('action'),amount=q('amount'),apply=q('apply'),reset=q('reset'),log=q('log'),worked=q('worked');
    if([box,ledger,status,choice,amount,apply,reset,log,worked].some(x=>!x))return false;
    function amountState(){const l=legal(s),needs=['bet','raise'].includes(choice.value);amount.disabled=!needs;amount.value='';if(l&&needs){amount.min=l.min;amount.max=l.max;}}
    function draw(){
      const l=legal(s);
      ledger.textContent=s.seats.map((p,i)=>'Seat '+label(i)+': behind '+p.behind+', street paid '+p.paid+', earlier '+p.earlier+(p.folded?', folded':p.behind===0?', all-in':'')).join(' | ')+' | Pot '+pot(s)+'; total '+s.total+'.';
      log.textContent=s.log.join(' ');
      choice.replaceChildren();const add=(value,text)=>{const o=document.createElement('option');o.value=value;o.textContent=text;choice.append(o);};
      add('','Choose legal action');if(l)for(const v of l.actions)add(v,v==='call'?'Call (add '+l.call+')':v==='all-in'?'All-in (to '+l.max+')':v);
      choice.disabled=apply.disabled=!l;
      status.textContent=l?'Seat '+label(s.actor)+' to act. Current wager '+s.wager+'; owes '+l.owed+'; call adds '+l.call+'; last full increase '+s.lastFull+'. '+(l.actions.includes('bet')||l.actions.includes('raise')?'Full bet/raise-to range '+l.min+' to '+l.max+'. ':!l.reopened?'Betting has not reopened for this seat. ':'')+(l.other?'':'No other player can respond to a new raise.'):
        'Round ended: '+s.terminal+'. '+(s.refund?'Uncalled '+s.refund.amount+' returned to '+s.refund.seat+'. ':'')+'Matched pot '+pot(s)+'; counters conserved. No award is made here.';
      amountState();
    }
    choice.addEventListener('change',amountState);
    apply.addEventListener('click',()=>{try{const v=choice.value;let to=null;if(['bet','raise'].includes(v)){require(/^(0|[1-9]\d*)$/.test(amount.value),'Enter a whole total, not a raise-by amount.');to=Number(amount.value);}s=step(s,v,to);draw();}catch(e){status.textContent=e.message;}});
    reset.addEventListener('click',()=>{s=start(c);draw();choice.focus();});
    worked.addEventListener('click',()=>{s=replay(c);draw();reset.focus();});
    draw();box.hidden=false;return true;
  }
  function mountPot(el){
    let c,ans;try{c=JSON.parse(el.dataset.pfbPot);ans=settle(c);}catch{return false;}
    const q=k=>el.querySelector('[data-pfb-'+k+']'),controls=q('controls'),status=q('status'),answer=q('answer'),apply=q('apply'),reset=q('reset'),inputs=[...el.querySelectorAll('[data-pfb-value]')];
    if([controls,status,answer,apply,reset].some(x=>!x)||inputs.length!==c.paid.length*2)return false;
    const expected=[...ans.awards,...ans.refunds];
    apply.addEventListener('click',()=>{if(inputs.some(x=>!/^(0|[1-9]\d*)$/.test(x.value)||!int(Number(x.value),0,ans.total))){status.textContent='Enter whole nonnegative amounts in every field, including zero.';return;}
      const marks=inputs.map((x,i)=>Number(x.value)===expected[i]);status.textContent=(marks.every(Boolean)?'All amounts match. ':'Review: ')+marks.map((v,i)=>(i<c.paid.length?'Award ':'Refund ')+label(i%c.paid.length)+' '+(v?'correct':'expected '+expected[i])).join('; ')+'. Total accounted for: '+ans.total+'.';answer.open=true;});
    reset.addEventListener('click',()=>{inputs.forEach(x=>x.value='');status.textContent='Answers cleared.';answer.open=false;inputs[0].focus();});
    controls.hidden=false;return true;
  }
  if(typeof module==='object'&&module.exports)module.exports={start,legal,step,replay,snapshot,settle,compare,pot};
  if(typeof document!=='undefined'){document.querySelectorAll('[data-pfb-bet]').forEach(mountBet);document.querySelectorAll('[data-pfb-pot]').forEach(mountPot);}
})();
