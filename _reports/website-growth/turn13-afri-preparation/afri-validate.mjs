// AFRI preparation kit v1.0. No dependencies; Node.js 18+.
// Structural validation only; do not place actual research records in a public repository.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
function validate(plan,ledger,actualHash){
 const ok=(x,m)=>{if(!x)throw new Error(m)};
 const str=x=>typeof x==="string"&&x.trim().length>0;
 const hash=x=>typeof x==="string"&&/^[a-f0-9]{64}$/.test(x);
 const date=x=>str(x)&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z$/.test(x)&&Number.isFinite(Date.parse(x));
 const arr=(x,m)=>{ok(Array.isArray(x),m);return x};
 const obj=(x,m)=>{ok(x&&typeof x==="object"&&!Array.isArray(x),m);return x};
 const index=(xs,key,label)=>{const m=new Map();for(const x of arr(xs,label)){obj(x,label);ok(str(x[key])&&!m.has(x[key]),"Invalid or duplicate "+label+" "+key);m.set(x[key],x)}return m};
 const need=(x,keys,label)=>{for(const k of keys)ok(str(x[k]),label+" missing "+k)};
 const strings=(x,label)=>{arr(x,label);ok(x.every(str)&&new Set(x).size===x.length,label+" invalid or duplicate value");return x};
 const dims=["extraction","numerical","citation","uncertainty","interpretation"];
 const statuses=["not_started","completed","partial","refused","failed","timed_out"];
 const states=["pass","fail","missing","unresolved"];
 const covStates=["supplied","not_supplied","unknown"];
 const ratio=(n,d)=>d===0?null:n/d;
 const k=(...xs)=>JSON.stringify(xs);
 obj(plan,"plan");obj(ledger,"ledger");
 ok(plan.schema_version===1&&ledger.schema_version===1,"Unsupported schema version");
 ok(plan.division==="A"&&plan.condition==="supplied_document","Only Division A supplied-document plans supported");
 ok(plan.retry_policy==="original_only","Only original attempts enter primary analysis");
 ok(date(plan.frozen_at),"Freeze timestamp required (UTC ISO)");
 need(plan,["plan_id","version","research_question","target_population","selection_rule","eligibility_rule","calibration_boundary","stopping_rule","unit_of_analysis","primary_outcome","order_rule","rubric_version","key_version"],"plan");
 ok(["descriptive","inferential"].includes(plan.analysis_type),"Declare analysis type");
 if(plan.analysis_type==="inferential")need(plan,["inference_method"],"plan");
 ok(hash(actualHash)&&ledger.plan_sha256===actualHash,"Frozen plan checksum mismatch");
 ok(ledger.plan_id===plan.plan_id,"Plan identity mismatch");
 const sources=index(plan.sources,"source_id","source");ok(sources.size>0,"No sources");
 for(const s of sources.values()){need(s,["issuer","document","period","units","source_url","accessed_at","rights_notes"],"source");ok(hash(s.sha256),"Invalid source hash")}
 const tasks=index(plan.tasks,"task_id","task");ok(tasks.size>0,"No tasks");
 const items=new Map();
 for(const t of tasks.values()){
  need(t,["version","prompt","prompt_sha256"],"task");ok(hash(t.prompt_sha256),"Invalid prompt hash");
  const ss=strings(t.source_ids,"task source IDs");ok(ss.length>0&&ss.every(s=>sources.has(s)),"Unknown or empty task source IDs");
  const ii=index(t.items,"item_id","item");ok(ii.size>0,"No expected items");
  for(const i of ii.values()){
   need(i,["expected_answer","units","tolerance_rule","evidence_location","scoring_rule"],"item");
   const dd=strings(i.dimensions,"dimensions");ok(dd.length>0&&dd.every(d=>dims.includes(d)),"Unknown or empty dimensions");
   ok(typeof i.coverage==="boolean","Declare coverage applicability");
  }items.set(t.task_id,ii)
 }
 const configs=index(plan.configurations,"configuration_id","configuration");ok(configs.size>0,"No configurations");
 for(const c of configs.values()){need(c,["product","intended_model_label","plan_or_api","settings"],"configuration");strings(c.allowed_tools,"allowed tools")}
 const planned=index(plan.planned_runs,"run_id","planned run");ok(planned.size>0,"No planned runs");
 const cells=new Set();
 for(const r of planned.values()){
  ok(tasks.has(r.task_id)&&configs.has(r.configuration_id),"Unknown planned task/configuration");
  ok(Number.isInteger(r.repeat)&&r.repeat>0,"Invalid repeat");
  const cell=k(r.task_id,r.configuration_id,r.repeat);ok(!cells.has(cell),"Duplicate planned task/configuration/repeat");cells.add(cell)
 }
 const runs=index(ledger.runs,"run_id","observed run");
 for(const id of planned.keys())ok(runs.has(id),"Missing planned run "+id);
 const runPlan=new Map();
 for(const [id,r] of runs){
  let base;
  if(planned.has(id)){ok(r.retry_of===null,"Original run cannot be retry");base=planned.get(id)}
  else{ok(str(r.retry_of)&&planned.has(r.retry_of),"Unplanned run without original retry reference");base=planned.get(r.retry_of)}
  ok(r.task_id===base.task_id&&r.configuration_id===base.configuration_id&&r.repeat===base.repeat,"Run differs from frozen task/configuration/repeat");
  ok(statuses.includes(r.status),"Invalid terminal status");
  need(r,["actual_model_label","actual_settings","actual_plan_or_api","deviation_notes"],"run");
  ok(["yes","no","unknown","not_started"].includes(r.fresh_session),"Invalid fresh-session state");
  strings(r.observed_tools,"observed tools");
  if(r.status==="not_started"){ok(r.started_at===null&&r.ended_at===null&&r.fresh_session==="not_started"&&r.observed_tools.length===0,"Not-started metadata conflict")}
  else{ok(date(r.started_at)&&date(r.ended_at)&&Date.parse(r.started_at)>=Date.parse(plan.frozen_at)&&Date.parse(r.ended_at)>=Date.parse(r.started_at),"Invalid run chronology");ok(r.fresh_session!=="not_started","Started run marked not started")}
  const aa=index(r.source_access,"source_id","source access");const wanted=tasks.get(r.task_id).source_ids;
  ok(aa.size===wanted.length&&wanted.every(s=>aa.has(s)),"Incomplete source-access ledger");
  for(const a of aa.values()){ok(["accessible","inaccessible","unknown","not_started"].includes(a.state),"Invalid source access");need(a,["evidence_note"],"source access");ok((r.status==="not_started")===(a.state==="not_started"),"Source access inconsistent with run status")}
  ok((r.raw_reference===null&&r.raw_sha256===null)||(str(r.raw_reference)&&hash(r.raw_sha256)),"Raw reference/hash must be paired");
  if(r.status==="not_started")ok(r.raw_reference===null,"Not-started run cannot have raw response");
  runPlan.set(id,base);
 }
 const expectedScores=new Map(),expectedCoverage=new Map();
 for(const [id,b] of runPlan)for(const i of items.get(b.task_id).values()){
  for(const d of i.dimensions)expectedScores.set(k(id,i.item_id,d),{id,d});
  if(i.coverage)expectedCoverage.set(k(id,i.item_id),id)
 }
 const seenScores=new Map(),seenCoverage=new Map();
 for(const s of arr(ledger.scores,"scores")){
  obj(s,"score");const key=k(s.run_id,s.item_id,s.dimension);
  ok(expectedScores.has(key)&&!seenScores.has(key),"Unexpected or duplicate score");
  ok(states.includes(s.state),"Invalid score state");
  ok(s.rubric_version===plan.rubric_version,"Score rubric version mismatch");
  need(s,["rationale"],"score");
  const reviews=index(s.reviews,"reviewer_id","review");
  for(const v of reviews.values()){ok(states.includes(v.state),"Invalid reviewer state");need(v,["rationale","role","scope","conflict_note","blinding_note"],"review");ok(["human","ai_assist"].includes(v.role),"Invalid reviewer role")}
  if(s.state==="pass"||s.state==="fail"){
   need(s,["response_location","final_reviewer_id"],"adjudicated score");
   ok(runs.get(s.run_id).raw_reference!==null,"Adjudicated score lacks retained raw evidence reference");
   ok(reviews.has(s.final_reviewer_id)&&reviews.get(s.final_reviewer_id).role==="human","Adjudicated score requires recorded human final reviewer");
   ok(reviews.get(s.final_reviewer_id).state===s.state,"Final reviewer decision differs from final state");
  }
  if(runs.get(s.run_id).status==="not_started")ok(s.state==="missing","Not-started score must be missing");
  seenScores.set(key,s)
 }
 ok(seenScores.size===expectedScores.size,"Missing expected score rows");
 for(const c of arr(ledger.coverage,"coverage")){
  obj(c,"coverage");const key=k(c.run_id,c.item_id);
  ok(expectedCoverage.has(key)&&!seenCoverage.has(key),"Unexpected or duplicate coverage row");
  ok(covStates.includes(c.state),"Invalid coverage state");
  need(c,["note"],"coverage");
  if(c.state==="supplied"){ok(runs.get(c.run_id).raw_reference!==null&&str(c.response_location),"Supplied coverage lacks evidence")}
  if(runs.get(c.run_id).status==="not_started")ok(c.state==="not_supplied","Not-started coverage must be not_supplied");
  seenCoverage.set(key,c)
 }
 ok(seenCoverage.size===expectedCoverage.size,"Missing expected coverage rows");
 const groups=new Map();
 for(const id of configs.keys())groups.set(id,{configuration_id:id,planned_runs:0,terminal_status:Object.fromEntries(statuses.map(s=>[s,0])),coverage:{planned:0,supplied:0,not_supplied:0,unknown:0},dimensions:Object.fromEntries(dims.map(d=>[d,{planned_applicable:0,pass:0,fail:0,missing:0,unresolved:0}]))});
 for(const [id,b] of planned){const g=groups.get(b.configuration_id);g.planned_runs++;g.terminal_status[runs.get(id).status]++}
 for(const s of seenScores.values())if(planned.has(s.run_id)){const g=groups.get(planned.get(s.run_id).configuration_id).dimensions[s.dimension];g.planned_applicable++;g[s.state]++}
 for(const c of seenCoverage.values())if(planned.has(c.run_id)){const g=groups.get(planned.get(c.run_id).configuration_id).coverage;g.planned++;g[c.state]++}
 for(const g of groups.values()){
  g.coverage.supplied_fraction=ratio(g.coverage.supplied,g.coverage.planned);
  for(const d of Object.values(g.dimensions)){d.conditional_accuracy=ratio(d.pass,d.pass+d.fail);d.verified_success_fraction=ratio(d.pass,d.planned_applicable)}
 }
 return {plan_id:plan.plan_id,plan_sha256:actualHash,planned_runs:planned.size,retry_runs_excluded:runs.size-planned.size,configurations:[...groups.values()],note:"Structural accounting only. No independent evidence verification, model ranking, or statistical inference."}
}
function selfTest(){
 const h="a".repeat(64),t="2026-12-04T00:00:00Z";
 const plan={schema_version:1,division:"A",condition:"supplied_document",retry_policy:"original_only",plan_id:"SYNTHETIC-NOT-A-STUDY",version:"1",frozen_at:t,research_question:"Constructed example",target_population:"Synthetic",selection_rule:"Fixed",eligibility_rule:"Synthetic only",calibration_boundary:"No actual calibration",stopping_rule:"Three attempts",unit_of_analysis:"Run",primary_outcome:"Numerical",order_rule:"Listed order",rubric_version:"1",key_version:"1",analysis_type:"descriptive",sources:[{source_id:"S",issuer:"Fictional",document:"Constructed",period:"Example",units:"units",source_url:"not an actual URL",accessed_at:t,rights_notes:"Synthetic",sha256:h}],tasks:[{task_id:"T",version:"1",prompt:"Synthetic prompt",prompt_sha256:h,source_ids:["S"],items:["I1","I2"].map(item_id=>({item_id,expected_answer:"Constructed",units:"units",tolerance_rule:"Exact",evidence_location:"Synthetic",scoring_rule:"Synthetic",dimensions:["numerical"],coverage:true}))}],configurations:[{configuration_id:"C",product:"Fictional product",intended_model_label:"unknown",plan_or_api:"synthetic",settings:"synthetic",allowed_tools:[]}],planned_runs:[1,2,3].map(repeat=>({run_id:"R"+repeat,task_id:"T",configuration_id:"C",repeat}))};
 const ledger={schema_version:1,plan_id:plan.plan_id,plan_sha256:h,runs:plan.planned_runs.map((r,i)=>({...r,retry_of:null,status:["completed","partial","timed_out"][i],actual_model_label:"unknown",actual_settings:"synthetic",actual_plan_or_api:"synthetic",deviation_notes:"none",fresh_session:"yes",observed_tools:[],started_at:t,ended_at:t,source_access:[{source_id:"S",state:"unknown",evidence_note:"synthetic"}],raw_reference:i<2?"synthetic":null,raw_sha256:i<2?h:null})),scores:[],coverage:[]};
 const sample=["pass","fail","pass","missing","missing","missing"];
 for(const [j,state] of sample.entries()){const run_id="R"+(Math.floor(j/2)+1),item_id="I"+(j%2+1),supplied=j<3;ledger.scores.push({run_id,item_id,dimension:"numerical",state,rubric_version:"1",rationale:"synthetic",response_location:supplied?"synthetic":null,final_reviewer_id:supplied?"H":null,reviews:supplied?[{reviewer_id:"H",role:"human",state,rationale:"synthetic",scope:"synthetic",conflict_note:"synthetic",blinding_note:"synthetic"}]:[]});ledger.coverage.push({run_id,item_id,state:supplied?"supplied":"not_supplied",note:"synthetic",response_location:supplied?"synthetic":null})}
 const tests=[];const check=(name,x)=>{if(!x)throw Error("Test failed: "+name);tests.push(name)};
 const copy=x=>JSON.parse(JSON.stringify(x));
 const reject=(name,change,pattern)=>{const a=copy(plan),b=copy(ledger);change(a,b);let error="";try{validate(a,b,h)}catch(e){error=e.message}check(name,error.includes(pattern))};
 const result=validate(plan,ledger,h),g=result.configurations[0],d=g.dimensions.numerical;
 check("six planned items",d.planned_applicable===6);
 check("score partition",d.pass===2&&d.fail===1&&d.missing===3&&d.unresolved===0);
 check("coverage",g.coverage.supplied_fraction===0.5);
 check("conditional accuracy",d.conditional_accuracy===2/3);
 check("verified success",d.verified_success_fraction===1/3);
 check("zero denominator unavailable",g.dimensions.citation.conditional_accuracy===null&&g.dimensions.citation.verified_success_fraction===null);
 check("run status partition",g.terminal_status.completed===1&&g.terminal_status.partial===1&&g.terminal_status.timed_out===1);
 reject("changed plan checksum",(a,b)=>{b.plan_sha256="b".repeat(64)},"checksum");
 reject("missing planned run",(a,b)=>b.runs.pop(),"Missing planned run");
 reject("duplicate run",(a,b)=>b.runs.push(copy(b.runs[0])),"duplicate observed run");
 reject("unknown retry",(a,b)=>b.runs.push({...copy(b.runs[0]),run_id:"RX",retry_of:"unknown"}),"Unplanned run");
 reject("duplicate planned cell",(a,b)=>a.planned_runs.push({...a.planned_runs[0],run_id:"R4"}),"Duplicate planned");
 reject("missing score",(a,b)=>b.scores.pop(),"Missing expected score");
 reject("duplicate score",(a,b)=>b.scores.push(copy(b.scores[0])),"duplicate score");
 reject("inapplicable dimension",(a,b)=>{b.scores[0].dimension="citation"},"Unexpected");
 reject("wrong rubric",(a,b)=>{b.scores[0].rubric_version="2"},"rubric");
 reject("missing coverage",(a,b)=>b.coverage.pop(),"Missing expected coverage");
 reject("duplicate coverage",(a,b)=>b.coverage.push(copy(b.coverage[0])),"duplicate coverage");
 reject("invented human grade",(a,b)=>{b.scores[0].reviews[0].role="ai_assist"},"human final reviewer");
 reject("unsupported adjudicated score",(a,b)=>{b.runs[0].raw_reference=null;b.runs[0].raw_sha256=null},"lacks retained");
 reject("source access missing",(a,b)=>{b.runs[0].source_access=[]},"Incomplete source");
 reject("run before freeze",(a,b)=>{b.runs[0].started_at="2026-12-03T00:00:00Z"},"chronology");
 reject("run condition drift",(a,b)=>{b.runs[0].configuration_id="other"},"differs from frozen");
 reject("not applicable cannot erase denominator",(a,b)=>{b.scores[0].state="not_applicable"},"Invalid score state");
 const withRetry=copy(ledger);withRetry.runs.push({...copy(ledger.runs[0]),run_id:"RETRY",retry_of:"R1"});
 withRetry.scores.push(...ledger.scores.filter(s=>s.run_id==="R1").map(s=>({...copy(s),run_id:"RETRY"})));withRetry.coverage.push(...ledger.coverage.filter(s=>s.run_id==="R1").map(s=>({...copy(s),run_id:"RETRY"})));
 const rr=validate(plan,withRetry,h);check("retry separately accounted",rr.retry_runs_excluded===1&&rr.planned_runs===3&&rr.configurations[0].dimensions.numerical.pass===2);
 const a=copy(plan),b=copy(ledger);a.configurations.push({...a.configurations[0],configuration_id:"C2"});a.planned_runs[2].configuration_id="C2";b.runs[2].configuration_id="C2";
 const split=validate(a,b,h);check("configuration separation",split.configurations.length===2&&split.configurations[0].planned_runs===2&&split.configurations[1].dimensions.numerical.missing===2&&split.configurations[1].dimensions.numerical.conditional_accuracy===null);
 const u=copy(ledger);u.scores[2].state="unresolved";u.scores[2].reviews=[];u.coverage[2].state="unknown";
 const ur=validate(plan,u,h).configurations[0];check("unresolved and unknown preserved",ur.dimensions.numerical.unresolved===1&&ur.coverage.unknown===1);
 return {passed:tests.length,tests,constructed_summary:result}
}
const sha256 = bytes => createHash("sha256").update(bytes).digest("hex");
try {
  const args = process.argv.slice(2);
  if (args.length === 1 && args[0] === "--self-test") {
    console.log(JSON.stringify(selfTest(), null, 2));
  } else if (args.length === 2 && args[0] === "--hash") {
    console.log(sha256(readFileSync(args[1])));
  } else if (args.length === 2) {
    const bytes = readFileSync(args[0]);
    const plan = JSON.parse(bytes.toString("utf8"));
    const ledger = JSON.parse(readFileSync(args[1], "utf8"));
    console.log(JSON.stringify(validate(plan, ledger, sha256(bytes)), null, 2));
  } else {
    throw new Error("Usage: node afri-validate.mjs --self-test | --hash FILE | PLAN.json LEDGER.json");
  }
} catch (error) {
  console.error("AFRI validation failed: " + error.message);
  process.exitCode = 1;
}
