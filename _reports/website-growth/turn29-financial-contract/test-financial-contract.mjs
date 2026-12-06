// Offline cross-tool regression. Run: node turn29-financial-contract/test-financial-contract.mjs
import { readFileSync } from "node:fs";
function runSuite(htmls){
 const [simple,scenario,risk,hub]=htmls;
 function core(html,end,expr){
   const start=html.indexOf("<script>")+8,stop=html.indexOf(end,start);
   if(start<8||stop<start)throw Error("Missing core boundary");
   return Function(html.slice(start,stop)+"\nreturn "+expr+";")();
 }
 const calc=core(simple,"const fields=","calculate");
 const ev=core(scenario,"const fields=","({evaluate,monthlyVolume,investmentFlows})");
 const sim=core(risk,"const form=","({simulate,npv,summarize,monthlyVolume,investmentFlows})");
 const close=(a,b,t=1e-7)=>{if(!Number.isFinite(a)||Math.abs(a-b)>t)throw Error("Expected "+b+", got "+a)};
 const eq=(a,b)=>{if(a!==b)throw Error("Expected "+b+", got "+a)};
 const reject=f=>{let failed=false;try{f()}catch(e){failed=true}if(!failed)throw Error("Invalid input accepted")};
 const base={manual:30,prep:4,generate:2,verify:8,correct:4,approve:3,rate:4000,manualFee:0,aiFee:0,setup:60000,maintenance:6000,volume:40,quality:"equal"};
 const s={setup:600,setupCash:600,monthly:60,monthlyCash:60,volume:40,minutesSaved:9,rate:40,feeDelta:0,cashShare:100,ramp:0,horizon:12,discount:0,quality:"equal"};
 const p={seed:123,trials:100,horizon:12,discount:0,rate:40,cashShare:100,ramp:0,quality:"equal"};
 const state=(v,weight)=>({weight,...Object.fromEntries(Object.entries(v).map(([k,n])=>[k,[n,n,n]]))});
 const riskFor=(x,weights=[100,0,0])=>({...p,horizon:x.horizon,discount:x.discount,rate:x.rate,cashShare:x.cashShare,ramp:x.ramp,quality:x.quality,states:weights.map(w=>state({volume:x.volume,minutes:x.minutesSaved,setup:x.setup,overhead:x.monthly},w))});
 let count=0;
 function test(name,fn){try{fn();count++}catch(e){throw Error(name+": "+e.message)}}
 const block=x=>x.slice(x.indexOf("// Turn 29 common cash-flow kernel."),x.indexOf("// End Turn 29 common cash-flow kernel."));
 test("identical embedded kernel",()=>{if(!block(scenario).includes("function investmentFlows"))throw Error("missing kernel");eq(block(scenario),block(risk))});
 test("unknown default on all tools",()=>{for(const html of [simple,scenario,risk]){const selects=[...html.matchAll(/<select id="(?:s\d-)?quality">([\s\S]*?)<\/select>/g)];if(!selects.length)throw Error("no select");for(const m of selects)eq(m[1].match(/<option value="([^"]+)"/)[1],"unknown")}eq(hub.includes("All three tools default to a quality hold"),true)});
 test("original three-tool anchor",()=>{const a=calc(base),b=ev.evaluate(s),c=sim.simulate(riskFor(s));close(a.monthly/6000,180);close(a.year/6000,1560);close(b.economic,1560);close(b.cash,1560);close(c.economic.mean,1560);close(c.cash.mean,1560);close(a.payback,10/3);eq(b.payback,4);eq(c.counts.join(","),"100,0,0")});
 test("all integer ramp boundaries",()=>{for(let r=1;r<=60;r++)for(let m=1;m<=r;m++)for(const v of [0,1,55,90,99,170,100000]){const exact=Math.floor(v*m/r);eq(ev.monthlyVolume(v,m,r),exact);eq(sim.monthlyVolume(v,m,r),exact)}});
 test("fractional risk volume floor",()=>{eq(sim.monthlyVolume(90.01,7,10),63);eq(sim.monthlyVolume(0.99,5,5),0);eq(sim.monthlyVolume(1.01,1,2),0);eq(sim.monthlyVolume(9.99,2,0),9)});
 test("ramp month seven regression",()=>{const x={...s,volume:90,ramp:10};eq(ev.evaluate(x).rows[6].volume,63);const b=ev.evaluate(x),c=sim.simulate(riskFor(x));close(c.economic.mean,b.economic)});
 test("equal risk and scenario under discount/ramp",()=>{const x={...s,discount:10,ramp:3,cashShare:50};const b=ev.evaluate(x),c=sim.simulate(riskFor(x));close(b.economic,c.economic.mean);close(b.cash,c.cash.mean);close(c.cash.p05,b.cash);close(c.cash.p95,b.cash);close(c.cash.shortfall,b.cash);eq(c.cash.loss,b.cash<0?1:0)});
 test("independent discounted one-year reference",()=>{const x={...s,discount:10,horizon:12};const b=ev.evaluate(x);close(b.economic,-600+Array.from({length:12},(_,i)=>180/Math.pow(1.1,(i+1)/12)).reduce((a,b)=>a+b,0))});
 test("positive labor cash fraction",()=>{const b=ev.evaluate({...s,cashShare:50});close(b.cash,120);close(b.economic,1560);eq(b.payback,10)});
 test("zero cash realization",()=>{const x={...s,cashShare:0};const b=ev.evaluate(x),c=sim.simulate(riskFor(x));close(b.cash,-1320);close(c.cash.mean,-1320);close(b.economic,1560);eq(b.payback,null)});
 test("negative labor is fully cash charged",()=>{const x={...s,minutesSaved:-9,cashShare:0};const b=ev.evaluate(x),c=sim.simulate(riskFor(x));close(b.cash,-4200);close(b.economic,-4200);close(c.cash.mean,-4200);eq(c.cash.loss,1)});
 test("signed fee savings map to simple",()=>{for(const feeDelta of [-2,2]){const b=ev.evaluate({...s,feeDelta});const a=calc({...base,manualFee:feeDelta>0?200:0,aiFee:feeDelta<0?200:0});close(a.year/6000,b.economic);close(b.economic,1560+40*12*feeDelta)}});
 test("separate economic and cash overhead",()=>{const b=ev.evaluate({...s,setupCash:100,monthlyCash:10,cashShare:0,feeDelta:2});close(b.economic,2520);close(b.cash,740)});
 test("exact decimal recovery",()=>{const x={...s,setup:.3,setupCash:.3,monthly:0,monthlyCash:0,volume:1,minutesSaved:0,rate:0,feeDelta:.1,horizon:3};const b=ev.evaluate(x);eq(b.payback,3);eq(b.cash,0);eq(b.nominalCash,0);eq(b.rows[2].cumulativeCash,0)});
 test("exact hundredth percent recovery",()=>{const x={...s,setup:.01,setupCash:.01,monthly:0,monthlyCash:0,volume:1,minutesSaved:1.5,rate:4,cashShare:10,horizon:1};const b=ev.evaluate(x);eq(b.cash,0);eq(b.payback,1)});
 test("zero discount risk zero not loss",()=>{const x={...s,setup:.3,setupCash:.3,monthly:0,monthlyCash:0,volume:1,minutesSaved:6,rate:1,horizon:3};const b=ev.evaluate(x),c=sim.simulate(riskFor(x));eq(b.cash,0);eq(c.cash.mean,0);eq(c.cash.loss,0)});
 test("zero initial outlay never reports payback",()=>{for(const volume of [0,40]){const a=calc({...base,setup:0,volume}),b=ev.evaluate({...s,setup:0,setupCash:0,volume});eq(a.payback,null);eq(b.payback,null);eq(a.zeroOutlay,true);eq(b.zeroOutlay,true)}});
 test("zero recovery volume at zero fixed cost",()=>{for(const manual of [0,21,30])eq(calc({...base,manual,setup:0,maintenance:0}).yearVolume,0)});
 test("zero volume with setup",()=>{const a=calc({...base,volume:0}),b=ev.evaluate({...s,volume:0});close(a.year/6000,-1320);close(b.economic,-1320);eq(a.payback,null);eq(b.payback,null)});
 test("quality hold gates",()=>{for(const quality of ["unknown","failed"]){const a=calc({...base,quality}),b=ev.evaluate({...s,quality}),c=sim.simulate(riskFor({...s,quality}));eq(a.payback,null);eq(b.payback,null);eq(c.quality,quality);close(b.economic,1560)}});
 test("simple rejects malformed units",()=>{for(const bad of [-1,1.5,NaN,Infinity,1000001,"30"])reject(()=>calc({...base,manual:bad}));reject(()=>calc({...base,quality:"approved"}))});
 test("scenario rejects excessive input precision",()=>{for(const bad of [0.001,1.234,NaN,Infinity,"1",10001])reject(()=>ev.evaluate({...s,rate:bad}));reject(()=>ev.evaluate({...s,volume:1.5}));reject(()=>ev.evaluate({...s,horizon:0}));reject(()=>ev.evaluate({...s,quality:"approved"}));close(ev.evaluate({...s,rate:0.29}).economic,-1299.12)});
 test("risk rejects excessive input precision",()=>{for(const bad of [1.234,NaN,Infinity,-1])reject(()=>sim.simulate({...riskFor(s),rate:bad}));const invalid=riskFor(s);invalid.states[0].volume=[1,1.001,2];reject(()=>sim.simulate(invalid))});
 test("risk rejects weights and range inversion",()=>{const q=riskFor(s);q.states[0].weight=99;reject(()=>sim.simulate(q));const v=riskFor(s);v.states[0].minutes=[9,8,10];reject(()=>sim.simulate(v));reject(()=>sim.simulate({...riskFor(s),seed:1.1}))});
 test("risk deterministic seed",()=>{const q=riskFor(s,[25,50,25]);q.states[0].minutes=[-2,5,9];q.states[1].minutes=[5,9,12];q.states[2].minutes=[8,12,16];const x=sim.simulate(q);eq(JSON.stringify(x),JSON.stringify(sim.simulate(q)));eq(x.counts.reduce((a,b)=>a+b,0),q.trials);if(x.economic.mean===x.modalE)throw Error("modal and mixture mean conflated")});
 test("risk percentile and worst tail",()=>{const x=sim.summarize(Array.from({length:100},(_,i)=>i-50));eq(x.p05,-46);eq(x.p95,44);eq(x.median,-.5);eq(x.shortfall,-48);eq(x.loss,.5)});
 test("risk explicit comparison restriction",()=>{eq(risk.includes("set fee delta to zero"),true);eq(hub.includes("zero nonlabor fee delta"),true)});
 test("no new external requests or scripts",()=>{for(const html of htmls){eq(/<script\s+[^>]*src=/.test(html),false);eq(/<meta name="robots" content="noindex">/.test(html),true)}});
 return count;
}

const paths=["../turn25-workflow-economics/calculator.html","../turn26-investment-analysis/scenarios.html","../turn27-investment-risk/risk.html","../turn28-decision-center/index.html"];
console.log("PASS: "+runSuite(paths.map(p=>readFileSync(new URL(p,import.meta.url),"utf8")))+" cross-tool tests");
