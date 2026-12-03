'use strict';
// Generate deterministic complete-hand frames by composing T14's bounded
// street reducer and exact settlement with T12's independent browser evaluator.
// No arbitrary live table or opponent model. The Python builder validates
// card legality, frame ledger, and final awards with its shared rules.
const P=require('../assets/poker-foundations-betting-tools.js');
const E=require('../assets/poker-hand-lab.js');
const need=(ok,m)=>{if(!ok)throw Error('Guided replay: '+m);};
const clone=x=>JSON.parse(JSON.stringify(x));
const sum=a=>a.reduce((s,v)=>s+v,0);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ints=(a,n,lo,hi)=>Array.isArray(a)&&a.length===n&&a.every(x=>Number.isInteger(x)&&x>=lo&&x<=hi);
const names='ABCDEF';
const STREETS=['preflop','flop','turn','river'];
const BOARD=[0,3,4,5];
const live=s=>s.seats.map((p,i)=>p.folded?null:i).filter(i=>i!==null);
const active=s=>live(s).filter(i=>s.seats[i].behind>0);
function roll(s,button){
  need(s.terminal==='street complete'&&active(s).length>=2,'cannot start new street');
  const n=s.seats.length,pending=active(s);
  const next={seats:s.seats.map(p=>({behind:p.behind,paid:0,earlier:p.earlier+p.paid,folded:p.folded,actedAt:null})),
    wager:0,lastFull:s.minBet,minBet:s.minBet,pending,actor:null,terminal:null,refund:null,total:s.total,log:[]};
  next.actor=Array.from({length:n},(_,k)=>(button+k+1)%n).find(i=>pending.includes(i));
  P.legal(next);return next;
}
function replay(h){
  const n=h.stacks?.length;
  need(n>=2&&n<=6&&ints(h.stacks,n,h.bb+1,1000)&&Number.isInteger(h.bb)&&h.bb>=2&&h.bb<=100&&h.bb%2===0&&Number.isInteger(h.button)&&h.button>=0&&h.button<n,'bad starting stacks or button');
  need(Array.isArray(h.players)&&h.players.length===n&&h.players.every(p=>typeof p==='string'&&/^[A-F]$/.test(p))&&new Set(h.players).size===n,'bad roster');
  need(Array.isArray(h.holdings)&&h.holdings.length===n&&h.holdings.every(x=>Array.isArray(x)&&x.length===2)&&Array.isArray(h.board)&&h.board.length===5,'bad deal');
  const cards=[...h.holdings.flat(),...h.board];need(cards.every(x=>typeof x==='string'&&/^[2-9TJQKA][cdhs]$/.test(x))&&new Set(cards).size===cards.length,'impossible deal');
  need(Array.isArray(h.rounds)&&h.rounds.length>=1&&h.rounds.length<=4&&h.rounds.every(r=>Array.isArray(r)&&r.length>=1&&r.length<=40),'bad rounds');
  const c={id:h.id,title:h.title,street:'preflop',button:h.button,minBet:h.bb,stacks:h.stacks,earlier:Array(n).fill(0),line:[],expected:{}};
  let s=P.start(c),street=0,frames=[];
  function frame(kind,action=null){
    const p=s.seats,legal=s.terminal?null:P.legal(s);
    const f={kind,street:STREETS[street],visible:BOARD[street],action,behind:p.map(x=>x.behind),paid:p.map(x=>x.paid),earlier:p.map(x=>x.earlier),folded:p.map(x=>x.folded),
      pot:P.pot(s),actor:s.actor===null?null:h.players[s.actor],legal:legal?legal.actions:[],wager:s.wager,call:legal?legal.call:null,
      minTo:legal&&legal.actions.some(x=>x==='bet'||x==='raise')?legal.min:null,refund:s.refund?{seat:h.players[names.indexOf(s.refund.seat)],amount:s.refund.amount}:null,terminal:s.terminal};
    need(sum(f.behind)+f.pot===sum(h.stacks),'frame conservation');
    frames.push(f);
  }
  frame('street');
  for(let i=0;i<h.rounds.length;i++){
    need(i===street&&!s.terminal,'script started after terminal');
    for(const move of h.rounds[i]){
      need(Array.isArray(move)&&(move.length===2||move.length===3)&&h.players[s.actor]===move[0],'wrong actor or extra action');
      const seat=s.actor,old=s.seats[seat].paid,prior=s.wager;
      const next=P.step(s,move[1],move.length===3?move[2]:null);
      // Refund is applied by the reducer at the end of the street. Restore it
      // temporarily for the action's gross additional contribution.
      const returned=next.refund&&names.indexOf(next.refund.seat)===seat?next.refund.amount:0;
      const to=next.seats[seat].paid+returned,add=to-old;
      const action={seat:move[0],type:move[1],add,to,increase:Math.max(0,to-prior)};
      need(add>=0,'negative payment');s=next;frame('action',action);
    }
    need(s.terminal,'incomplete street');
    if(i<h.rounds.length-1){
      need(s.terminal==='street complete'&&i<3,'extra round after terminal or river');
      s=roll(s,h.button);street++;frame('street');
    }
  }
  need(s.terminal==='fold-out'||s.terminal==='all-in runout'||street===3&&s.terminal==='street complete','hand ended before terminal');
  const fold=s.terminal==='fold-out';
  if(!fold&&street<3){
    need(s.terminal==='all-in runout','missing betting');
    while(street<3){street++;frame('runout');}
  }
  const paid=s.seats.map(x=>x.paid+x.earlier),folded=s.seats.map(x=>x.folded);
  let awards=Array(n).fill(0),refunds=Array(n).fill(0),pots=[];
  if(fold){const w=live(s)[0];awards[w]=sum(paid);pots=[{amount:sum(paid),eligible:[h.players[w]],winners:[h.players[w]],distribution:[{seat:h.players[w],amount:sum(paid)}]}];}
  else{
    need(paid.every(x=>x>0),'settlement helper requires positive contributions');
    const ranks=h.holdings.map(x=>E.bestFive([...x,...h.board]).score);
    const result=P.settle({paid,folded,button:h.button,ranks});
    awards=result.awards;refunds=result.refunds;
    pots=result.pots.map(p=>({amount:p.amount,eligible:p.eligible.map(x=>h.players[names.indexOf(x)]),winners:p.winners.map(x=>h.players[names.indexOf(x)]),distribution:p.distribution.map(x=>({seat:h.players[names.indexOf(x.seat)],amount:x.amount}))}));
  }
  const final=s.seats.map((p,i)=>p.behind+awards[i]+refunds[i]);
  need(sum(final)===sum(h.stacks),'final conservation');
  need(eq(final,h.expected.final)&&eq(pots.map(p=>p.amount),h.expected.pots)&&eq(awards,h.expected.awards)&&eq(refunds,h.expected.refunds)&&h.expected.end===(fold?'fold-out':'showdown'),'authored terminal ledger mismatch: '+h.id+' '+JSON.stringify({final,pots,awards,refunds}));
  frames.push({kind:'result',street:STREETS[street],visible:BOARD[street],action:null,behind:final,paid:Array(n).fill(0),earlier:Array(n).fill(0),folded,pot:0,actor:null,legal:[],wager:0,call:null,minTo:null,refund:null,terminal:fold?'fold-out':'showdown',awards,refunds,pots});
  return frames;
}
function tournament(hands){
  need(Array.isArray(hands)&&hands.length===3,'three tournament hands required');
  const total=sum(hands[0].stacks);let roster=hands[0].players.slice(),stacks=hands[0].stacks.slice();
  let nextButton=hands[0].players[hands[0].button],lastBB=null;
  const out=[];
  for(const [i,h] of hands.entries()){
    need(eq(h.players,roster)&&eq(h.stacks,stacks)&&sum(stacks)===total&&h.players[h.button]===nextButton,'tournament carry or button mismatch');
    need(i===0||h.bb>lastBB,'blind schedule must rise');
    const frames=replay(h),final=frames.at(-1).behind;
    const removed=h.players.filter((_,j)=>final[j]===0);
    out.push({id:h.id,players:h.players,stacks:h.stacks,bb:h.bb,previousBB:lastBB,button:h.players[h.button],final,eliminated:removed});
    roster=h.players.filter((_,j)=>final[j]>0);stacks=final.filter(x=>x>0);
    if(i<hands.length-1){
      need(roster.length>=2,'premature tournament end');
      // Track the next big blind, not simply a button move, at heads-up transition.
      const n=h.players.length,oldBB=(h.button+(n===2?1:2))%n;
      const nextBB=Array.from({length:n},(_,k)=>h.players[(oldBB+k+1)%n]).find(p=>roster.includes(p));
      const off=roster.length===2?1:2;
      nextButton=roster[(roster.indexOf(nextBB)-off+roster.length)%roster.length];
    }
    lastBB=h.bb;
  }
  need(roster.length===1&&stacks[0]===total,'tournament must end with all counters at one seat');
  return out;
}
module.exports={replay,tournament};
