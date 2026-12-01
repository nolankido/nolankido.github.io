#!/usr/bin/env node
"use strict";
// T02 authored-source audit, pinned to the pre-T02 course branch.
// Run node _reports/poker-foundations/check_t02_onboarding.cjs --self-test from a full checkout.
// Source checks do not certify generated HTML, real browser interaction, SEO, or production.
const paths={
  "landing": "_source/poker/free-poker-learning-path.html",
  "map": "_source/poker/beginner-learning-path.html",
  "home": "_source/poker/home.html",
  "manifest": "_source/pages.json",
  "landingHTML": "poker/free-poker-learning-path/index.html",
  "studyHTML": "poker/study/index.html",
  "firstHTML": "poker/first-decisions/index.html",
  "guide": "_source/poker/no-limit-holdem-guide.html"
};
function audit(before,after) {
  const errors=[],counts={};
  const check=(group,condition,label)=>{counts[group]=(counts[group]||0)+1;if(!condition)errors.push(group+": "+label)};
  const getAll=(s,rx)=>[...s.matchAll(rx)].map(m=>m[1]);
  const ids=s=>getAll(s,/\bid="([^"]+)"/g),links=s=>getAll(s,/<a\b[^>]*\bhref="([^"]+)"/g);
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const one=(s,rx)=>s.match(rx)?.[0]||"";
  const both=after.landing+"\n"+after.map,oldBoth=before.landing+"\n"+before.map;
  check("structure",new Set(ids(both)).size===ids(both).length,"combined authored IDs unique");
  for(const id of new Set(ids(oldBoth)))check("legacy_ids",ids(both).includes(id),id);
  for(const link of new Set(links(oldBoth)))check("legacy_links",links(both).includes(link),link);
  for(const link of new Set(links(before.home)))check("hub_links",links(after.home).includes(link),link);
  const oldList=one(before.map,/<ol class="beginner-practice-lessons">[\s\S]*?<\/ol>/),newList=one(after.map,/<ol class="beginner-practice-lessons">[\s\S]*?<\/ol>/);
  check("structure",oldList.length>0&&oldList===newList,"all six checks, links and feedback byte-identical");
  check("structure",after.map.split("<!-- Course workbook preview -->").length===2,"one workbook marker");
  check("structure",after.landing.split('<section class="course-later" aria-labelledby="how-to-use">').length===2,"generator insertion marker");
  check("structure",!ids(after.landing).includes("beginner-practice"),"generator guard");
  const oldLater=one(before.landing,/<section class="course-later"[\s\S]*?<\/section>/),newLater=one(after.landing,/<section class="course-later"[\s\S]*?<\/section>/);
  check("structure",oldLater===newLater&&oldLater.length>0,"all five optional study tasks preserved");
  for(const rx of [/<section class="course-outcomes"[\s\S]*?<\/section>/,/<details class="poker-details"><summary>Prefer a full overview or a first-session plan\?[\s\S]*?<\/details>/,/<p class="poker-book-bridge">[\s\S]*?<\/p>/]){
    const old=one(before.landing,rx);check("reference_relocation",old.length>0&&!after.landing.includes(old)&&after.map.indexOf(old)>after.map.indexOf('id="course-finish"'),"reference moved intact: "+old.slice(0,70));
  }
  const startRows=[...after.landing.matchAll(/<div class="link-row">[\s\S]*?<\/div>/g)].map(m=>m[0]).filter(r=>r.includes('href="/poker/first-decisions/"')&&r.includes('href="#card-basics"'));
  const row=startRows[0]||"";
  check("entry",startRows.length===1,"existing generator selects exactly one row");
  check("entry",(row.match(/class="button"/g)||[]).length===1&&links(row)[0]==="/poker/first-decisions/","one primary first lesson");
  check("entry",eq(links(row),["/poker/first-decisions/","/poker/study/#course-progress","#card-basics"]),"native start, resume, card basics order");
  check("entry",row.includes("Free. No signup. No wager."),"access reassurance in header actions");
  check("entry",ids(after.firstHTML).includes("course-first-pass-title"),"released lesson contains first pass");
  check("entry",ids(after.studyHTML).includes("course-progress"),"existing Study Desk anchor");
  check("entry",after.landing.includes("Automatic resume on this page is not yet available.")&&after.landing.includes("optional and off by default"),"honest resume limitations");
  check("entry",links(after.home).includes("/poker/study/#course-progress"),"hub resume");
  check("entry",links(after.guide).includes("/poker/free-poker-learning-path/#beginner-practice"),"existing reference path retained");
  const preview=one(after.map,/<section class="course-review" id="course-expansion-preview"[\s\S]*?<\/section>/);
  check("preview",preview.length>0&&after.map.indexOf(preview)>after.map.indexOf('id="course-finish"'),"after current finish");
  check("preview",(preview.match(/<li>/g)||[]).length===6,"six meaningful module items");
  const names=["Learning the Game","Understanding the Poker Table","Your First Strategic Decisions","Playing After the Flop","Poker Mathematics and Reasoning","Putting Everything Together"];
  for(const name of names)check("preview",preview.includes(name),name);
  check("preview",preview.includes("In development, not yet released.")&&preview.includes("No new module is available to start yet"),"explicit unreleased status");
  check("preview",eq(links(preview),["#beginner-practice"]),"no unreleased links");
  check("preview",links(after.landing).includes("#course-expansion-preview"),"discoverable preview");
  const intro=after.landing.slice(0,after.landing.indexOf('<section class="course-later"'));
  check("entry",!intro.includes('class="course-outcomes"')&&!intro.includes("Prefer a full overview"),"reference material below onboarding");
  check("privacy",!/<(?:script|form|input|iframe)\b/i.test(both)&&!/\b(?:onclick|onload|onsubmit)=/i.test(both),"native-only source");
  check("privacy",after.landing.includes("Your notes and exercise answers are not submitted to the course."),"no answer submission");
  for(const href of new Set(links(both).filter(x=>x.startsWith("#"))))check("fragment",ids(both).includes(href.slice(1))||ids(after.landingHTML).includes(href.slice(1)),href);
  const a=JSON.parse(before.manifest),b=JSON.parse(after.manifest),key="poker-free-poker-learning-path";
  const list=x=>Array.isArray(x)?x:x.pages;
  const pa=list(a),pb=list(b),old=pa.find(x=>x.id===key),cur=pb.find(x=>x.id===key);
  check("metadata",eq(pa.filter(x=>x.id!==key),pb.filter(x=>x.id!==key)),"only course manifest row changed");
  check("metadata",!!cur&&!!old&&eq({...old,updated:cur.updated,revision:cur.revision},cur),"only revision/date changed");
  check("metadata",cur?.path==="/poker/free-poker-learning-path/"&&cur?.date==="2026-10-08"&&cur?.updated==="2026-12-01","canonical and publication date retained");
  check("metadata",after.landing.includes('Updated <time datetime="2026-12-01">December 1, 2026</time>: '+cur?.revision),"visible revision agrees");
  check("metadata",after.landingHTML.includes('<link rel="canonical" href="https://nolankido.com/poker/free-poker-learning-path/">'),"committed baseline canonical");
  return {status:errors.length?"fail":"pass",checks:Object.values(counts).reduce((a,b)=>a+b,0),counts,errors};
}
function controls(before,after){
 const mutations=[
 ["remove primary",x=>x.landing=x.landing.replace('href="/poker/first-decisions/"','href="/not-released/"')],
 ["remove resume",x=>x.landing=x.landing.replace('href="/poker/study/#course-progress"','href="/poker/study/"')],
 ["alter old feedback",x=>x.map=x.map.replace("5 more: 7 - 2 = 5.","4 more.")],
 ["delete anchor",x=>x.map=x.map.replace('id="path-check-purpose"','id="missing-purpose"')],
 ["premature preview release",x=>x.map=x.map.replace("In development, not yet released.","Available now.")],
 ["fake module link",x=>x.map=x.map.replace("<strong>1. Learning the Game</strong>",'<a href="/poker/future-module/">Learning the Game</a>')],
 ["duplicate ID",x=>x.map=x.map.replace('id="course-expansion-preview"','id="beginner-practice"')],
 ["manifest canonical changed",x=>x.manifest=x.manifest.replace('"path": "/poker/free-poker-learning-path/"','"path": "/poker/learn/"')],
 ["remove workbook marker",x=>x.map=x.map.replace("<!-- Course workbook preview -->","")]
 ];
 return mutations.map(([name,mutate])=>{const v={...after};mutate(v);return {name,rejected:audit(before,v).status==="fail"}});
}
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path"),cp=require("node:child_process");
 const root=path.resolve(__dirname,"../.."),baseline="bd33f67d9ce946495d718bd7b36db0a51b29c8e3";
 try{
  const before=Object.fromEntries(Object.entries(paths).map(([k,p])=>[k,cp.execFileSync("git",["show",baseline+":"+p],{cwd:root,encoding:"utf8",maxBuffer:10*1024*1024})]));
  const after=Object.fromEntries(Object.entries(paths).map(([k,p])=>[k,fs.readFileSync(path.join(root,p),"utf8")]));
  const r=audit(before,after),negative=process.argv.includes("--self-test")?controls(before,after):[];
  console.log(JSON.stringify({...r,negative},null,2));process.exitCode=r.status==="pass"&&negative.every(x=>x.rejected)?0:1;
 }catch(e){console.error(e.message);process.exitCode=1;}
}
module.exports={audit,controls,paths};
