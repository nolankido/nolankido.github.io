#!/usr/bin/env node
"use strict";
// Read-only, dependency-free scoped T01 baseline. Run from a complete checkout of the T01 branch.
// Independent enumeration of 5-card subsets; no production evaluator imports.
// Fixed original six-stage data, not a substitute for existing tests, prose review,
// full legal action simulation, learner testing or live deployment proof.
// Retain this historical baseline against its pinned input revision; do not silently update it.
const paths = {
  "course": "_source/poker/beginner-course.json",
  "lessons": "_source/poker/course-lessons.json",
  "practice": "_source/poker/beginner-practice.json",
  "hand": "_source/poker/hand-lab.json",
  "round": "_source/poker/round-practice.json",
  "final": "_source/poker/final-hands.json",
  "transfer": "_reports/poker-transfer/cases.json",
  "observation": "_reports/poker-beginner-baseline/tasks.json"
};
function audit(d){
  const errors=[],counts={};
  const test=(group,ok,label)=>{counts[group]=(counts[group]||0)+1;if(!ok)errors.push(`${group}: ${label}`);};
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const valid=c=>Array.isArray(c)&&c.every(x=>typeof x==="string"&&/^[2-9TJQKA][cdhs]$/.test(x))&&new Set(c).size===c.length;
  const cmp=(a,b)=>{for(let i=0;i<Math.max(a.length,b.length);i++){const n=(a[i]||0)-(b[i]||0);if(n)return Math.sign(n);}return 0;};
  const rank=c=>"23456789TJQKA".indexOf(c[0])+2;
  function five(cards){
    if(cards.length!==5||!valid(cards))throw Error("invalid five-card hand");
    const ranks=cards.map(rank).sort((a,b)=>b-a),freq={};
    ranks.forEach(r=>freq[r]=(freq[r]||0)+1);
    const g=Object.entries(freq).map(([r,n])=>[n,Number(r)]).sort((a,b)=>b[0]-a[0]||b[1]-a[1]);
    const flush=cards.every(c=>c[1]===cards[0][1]);
    const straight=g.length===5?(ranks[0]-ranks[4]===4?ranks[0]:eq(ranks,[14,5,4,3,2])?5:0):0;
    if(flush&&straight)return [8,straight];
    if(g[0][0]===4)return [7,g[0][1],g[1][1]];
    if(g[0][0]===3&&g[1][0]===2)return [6,g[0][1],g[1][1]];
    if(flush)return [5,...ranks];
    if(straight)return [4,straight];
    if(g[0][0]===3)return [3,...g.map(x=>x[1])];
    if(g[0][0]===2&&g[1][0]===2)return [2,...g.map(x=>x[1])];
    if(g[0][0]===2)return [1,...g.map(x=>x[1])];
    return [0,...ranks];
  }
  function best(cards){
    if(!valid(cards)||cards.length<5||cards.length>7)throw Error("invalid five-to-seven card pool");
    let high=null;
    function visit(from,chosen){
      if(chosen.length===5){const s=five(chosen);if(!high||cmp(s,high)>0)high=s;return;}
      for(let i=from;i<=cards.length-(5-chosen.length);i++)visit(i+1,[...chosen,cards[i]]);
    }
    visit(0,[]);return high;
  }
  const sum=x=>x.reduce((a,b)=>a+b,0), known=x=>[...(x.hero||[]),...(x.board||[])];
  const rel=(base,opponent,board)=>{if(!valid([...base,...opponent]))return "impossible";if(base.length<5)return null;const c=cmp(best([...opponent,...board]),best(base));return c>0?"stronger":c<0?"weaker":"tie";};
  const safe=(label,f)=>{try{f()}catch(e){errors.push(`${label}: ${e.message}`)}};
  const ids=a=>a.map(x=>x.id);
  const slugs=["first-decisions","starting-hand-decisions","first-flop-decisions","turn-and-river-decisions","ranges-for-beginners","betting-with-a-purpose"];
  safe("inventory",()=>{
    test("inventory",eq(d.course.lessons.map(x=>x.slug),slugs),"course lesson roster");
    test("inventory",eq(d.lessons.lessons.map(x=>x.slug),slugs),"short lesson roster");
    test("inventory",eq(d.practice.units.map(x=>x.lesson),slugs),"practice lesson roster");
    test("inventory",d.practice.units.every(u=>u.cases.length===3&&u.example),"three cases and example per unit");
    test("inventory",new Set(d.practice.units.flatMap(u=>ids(u.cases))).size===18,"18 unique practice IDs");
    test("inventory",d.hand.cases.length===10&&new Set(ids(d.hand.cases)).size===10,"ten distinct hand cases");
    test("inventory",eq(ids(d.round.cases),["preflop","flop","raise"]),"round rehearsal roster");
    test("inventory",d.course.hand.scenes.length===6,"six guided scenes");
    test("inventory",d.final.hands.length===2&&new Set(ids(d.final.hands)).size===2,"two checkpoint hands");
    test("inventory",d.transfer.status==="draft-qualified-human-review-pending"&&d.transfer.cases.length===72&&new Set(ids(d.transfer.cases)).size===72,"72 unique draft cases and review boundary");
    for(let i=1;i<=6;i++)test("inventory",d.transfer.cases.filter(c=>c.skill===`S${i}`).length===12,`12 draft cases S${i}`);
    test("inventory",d.observation.status==="draft-human-review-pending"&&d.observation.tasks.length===6&&new Set(ids(d.observation.tasks)).size===6,"six observation tasks remain draft");
  });
  for(const x of [{...d.hand.example,id:"worked-example"},...d.hand.cases])safe(x.id,()=>{
    const pool=known(x);
    test("hand_cards",valid(pool)&&pool.length===7,x.id);
    test("hand_solution",x.solution.length===5&&valid(x.solution)&&x.solution.every(c=>pool.includes(c))&&eq(five(x.solution),best(pool)),x.id);
    if(x.category!==undefined)test("hand_category",best(pool)[0]===x.category,x.id);
  });
  for(const u of d.practice.units)for(const x of [{...u.example,id:u.id+"-example"},...u.cases])safe(x.id,()=>{
    const pool=known(x),p=x.proof;
    if(pool.length)test("practice_cards",valid([...pool,...(x.opponent||[])]),x.id);
    if(x.choices)test("practice_choice",Number.isInteger(x.correct)&&x.correct>=0&&x.correct<x.choices.length&&x.choices.every(c=>Array.isArray(c)&&c.length===2&&c.every(v=>typeof v==="string"&&v.length>0)),x.id);
    switch(p.type){
      case "call":test("practice_call",p.to>=p.paid&&p.to-p.paid===p.answer,x.id);break;
      case "preflop-order":test("practice_order",eq(p.remaining,[0,1,2,3,4,5].slice(p.seat+1)),x.id);break;
      case "postflop-order":test("practice_order",p.first===[4,5,0,1,2,3].find(s=>p.active.includes(s)),x.id);break;
      case "response-order":test("practice_order",p.next===[1,2,3,4,5].map(i=>(p.raiser+i)%6).find(s=>p.active.includes(s)),x.id);break;
      case "made":test("practice_made",best(pool)[0]===p.category&&((p.draw_suit===null&&!["c","d","h","s"].some(s=>pool.filter(c=>c[1]===s).length===4))||(p.draw_suit!==null&&pool.filter(c=>c[1]===p.draw_suit).length===4)),x.id);break;
      case "best":test("practice_rank",eq(best(pool),p.score),x.id);break;
      case "tie":test("practice_rank",eq(best(pool),p.score)&&eq(best([...x.opponent,...x.board]),p.score),x.id);break;
      case "blocked":test("practice_blocker",!valid([...pool,...p.candidate]),x.id);break;
      case "possible":test("practice_blocker",eq(p.candidates.map(c=>valid([...pool,...c])),[false,false,true]),x.id);break;
      case "reasoning":break; // qualitative explanations need human review
      default:errors.push(`${x.id}: unsupported proof type ${p.type}`);
    }
  });
  safe("guided hand",()=>{
    const h=d.course.hand;
    test("guided_cards",valid([...known(h),...h.opponent])&&known(h).length===7,"guided hand");
    test("guided_showdown",cmp(best(known(h)),best([...h.opponent,...h.board]))>0,"hero wins");
    test("guided_contribution",sum(h.contributions)===57&&h.contributions[h.hero_seat]===28,"final pot and hero payment");
    for(const s of h.scenes){
      test("guided_ledger",s.pot===200-s.hero_behind-s.opponent_behind+1&&s.hero_behind>=0&&s.opponent_behind>=0,s.id);
      test("guided_choice",Number.isInteger(s.correct)&&s.correct>=0&&s.correct<s.choices.length,s.id);
      test("guided_board",[0,3,4,5].includes(s.board_count),s.id);
    }
  });
  for(const h of d.final.hands)safe(h.id,()=>{
    test("checkpoint_cards",valid([...known(h),...h.opponent])&&known(h).length===7,h.id);
    const result=cmp(best(known(h)),best([...h.opponent,...h.board]));
    test("checkpoint_winner",result!==0&&h.winner_seat===(result>0?h.hero_seat:h.opponent_seat),h.id);
    test("checkpoint_payments",h.finish_paid.length===6&&h.finish_paid.every(n=>Number.isInteger(n)&&n>=0&&n<=100),h.id);
    let prev=Array(6).fill(0);
    for(const s of h.stops){
      test("checkpoint_ledger",s.paid.length===6&&s.paid.every((n,i)=>Number.isInteger(n)&&n>=prev[i]&&n<=h.finish_paid[i])&&s.street_paid<=s.paid[h.hero_seat]&&s.wager>=s.street_paid,s.street+" "+h.id);
      test("checkpoint_board",[0,3,4,5].includes(s.board_count),s.street+" "+h.id);
      prev=s.paid;
    }
    const final=h.finish_paid.map((n,i)=>100-n+(i===h.winner_seat?sum(h.finish_paid):0));
    test("checkpoint_conservation",sum(final)===600&&final.every(n=>n>=0),h.id);
  });
  for(const x of d.round.cases)safe(x.id,()=>{
    const s=JSON.parse(JSON.stringify(x.state)),byId=Object.fromEntries(s.players.map(p=>[p.id,p]));
    for(const move of x.worked){
      const player=byId[move.actor];
      test("round_order",s.pending[0]===move.actor&&!player.folded,x.id+" "+move.actor);
      const owed=s.current-player.paid;
      if(move.action==="call")test("round_payment",owed>0&&move.add===owed,x.id+" call");
      else if(move.action==="check")test("round_payment",owed===0&&move.add===0,x.id+" check");
      else if(move.action==="bet")test("round_payment",s.current===0&&move.add>=s.bigBlind,x.id+" bet");
      else throw Error("unsupported worked action");
      player.paid+=move.add;
      if(move.action==="bet"){
        s.current=player.paid;
        const i=s.players.indexOf(player);
        s.pending=s.players.slice(i+1).concat(s.players.slice(0,i)).filter(p=>!p.folded).map(p=>p.id);
      }else s.pending.shift();
    }
    test("round_finish",s.pending.length===0&&s.players.filter(p=>!p.folded).every(p=>p.paid===s.current)&&s.priorPot+sum(s.players.map(p=>p.paid))===({preflop:6,flop:18,raise:26})[x.id],x.id);
  });
  for(const [group,rows] of [["transfer",d.transfer.cases],["observation",d.observation.tasks]])for(const x of rows)safe(`${group} ${x.id}`,()=>{
    const pool=known(x);
    test(group+"_cards",valid(pool)&&x.hero.length===2&&[0,3,4,5].includes(x.board.length),x.id);
    if(x.expected_rank)test(group+"_rank",eq(best(pool),x.expected_rank),x.id);
    if(x.candidates&&x.expected_comparisons)test(group+"_comparisons",eq(x.candidates.map(c=>rel(pool,c,x.board)),x.expected_comparisons),x.id);
    for(const c of [x.call,x.alternate_call].filter(Boolean)){
      const to=c.to??c.wager,paid=c.paid??c.paid_this_round,answer=c.answer??c.additional;
      test(group+"_call",to>=paid&&to-paid===answer,x.id);
    }
    if(x.river&&group==="transfer"){
      const r=x.river;
      test(group+"_river",r.bet-r.paid===r.call&&r.pot_before+r.bet+r.paid+r.call===r.after&&r.call*r.den===r.after*r.num&&r.den>0,x.id);
    }
    if(x.full_raise){const r=x.full_raise;test(group+"_raise",r.current_total-r.previous_total===r.last_full_increment&&r.current_total+r.last_full_increment===r.minimum_total,x.id);}
    if(x.action){
      const a=x.action,to=x.call?.to,paid=x.call?.paid;
      // Existing draft action items assume sufficient chips and no short all-in/reopening complication.
      // With no wager, the aggressive action is bet; after a matched existing wager, it is raise.
      const legal=a.owed===0?(to===0?["check","bet"]:["check","raise"]):["fold","call","raise"];
      test(group+"_action",Number.isInteger(to)&&Number.isInteger(paid)&&to-paid===a.owed&&a.owed>=0&&a.check_allowed===(a.owed===0)&&eq([...a.legal_actions].sort(),legal.sort()),x.id);
    }
    if(x.draw&&x.draw.suit)test(group+"_suit",pool.filter(c=>c[1]===x.draw.suit).length===x.draw.suit_count,x.id);
  });
  return {status:errors.length?"fail":"pass",checks:sum(Object.values(counts)),counts,errors};
}
function selfTest(d){
  const tests=[
    ["duplicate-card",x=>x.hand.cases[0].hero[0]=x.hand.cases[0].board[0]],
    ["invalid-solution",x=>x.hand.cases[0].solution[0]="Zz"],
    ["wrong-call",x=>x.practice.units[0].cases[0].proof.answer++],
    ["wrong-draft-rank",x=>x.transfer.cases.find(c=>c.expected_rank).expected_rank[0]=9],
    ["wrong-river-fraction",x=>x.transfer.cases.find(c=>c.river).river.num++],
    ["wrong-winner",x=>x.final.hands[0].winner_seat=0],
    ["wrong-round-actor",x=>x.round.cases[0].worked[0].actor="small"],
    ["wrong-guided-pot",x=>x.course.hand.scenes[0].pot++],
    ["premature-review-status",x=>x.transfer.status="approved"],
    ["missing-observation",x=>x.observation.tasks.pop()],
    ["raise-with-no-wager",x=>x.transfer.cases.find(c=>c.action&&c.call?.to===0).action.legal_actions=["check","raise"]],
    ["bet-instead-of-raise",x=>x.transfer.cases.find(c=>c.action?.owed===0&&c.call?.to>0).action.legal_actions=["check","bet"]]
  ];
  return tests.map(([name,mutate])=>{const copy=JSON.parse(JSON.stringify(d));mutate(copy);return {name,rejected:audit(copy).status==="fail"}});
}
if (require.main === module) {
  const fs = require("node:fs");
  const path = require("node:path");
  const root = path.resolve(__dirname, "../..");
  try {
    const data = Object.fromEntries(Object.entries(paths).map(([k,p])=>[k,JSON.parse(fs.readFileSync(path.join(root,p),"utf8"))]));
    const report = audit(data), negative = process.argv.includes("--self-test") ? selfTest(data) : [];
    console.log(JSON.stringify({...report,negative},null,2));
    process.exitCode = report.status==="pass" && negative.every(x=>x.rejected) ? 0 : 1;
  } catch (e) {console.error(e.message);process.exitCode=1;}
}
module.exports={audit,selfTest,paths};
