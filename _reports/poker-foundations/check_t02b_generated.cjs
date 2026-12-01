#!/usr/bin/env node
"use strict";
// T02B generated-page gate. Read-only. Run ONLY on actual regenerated files in
// a complete local checkout. The checker never projects or writes public pages.
// Supplement to the repository builder, full release suite, browser and live checks.
const paths={
  "landing": "_source/poker/free-poker-learning-path.html",
  "map": "_source/poker/beginner-learning-path.html",
  "home": "_source/poker/home.html",
  "manifest": "_source/pages.json",
  "sitemap": "sitemap.xml",
  "finder": "poker/find/index.html"
};
const scoped=[
  "/poker/free-poker-learning-path/",
  "/poker/first-decisions/",
  "/poker/starting-hand-decisions/",
  "/poker/first-flop-decisions/",
  "/poker/turn-and-river-decisions/",
  "/poker/ranges-for-beginners/",
  "/poker/betting-with-a-purpose/",
  "/poker/study/",
  "/poker/beginner-checkpoint/",
  "/poker/beginner-practice/",
  "/poker/"
];
const baseline="bd33f67d9ce946495d718bd7b36db0a51b29c8e3";
function audit(d,requireFinder=true){
 const errors=[],counts={};
 const check=(group,ok,label)=>{counts[group]=(counts[group]||0)+1;if(!ok)errors.push({group,label});};
 const pick=(s,rx)=>String(s||"").match(rx)?.[0]||"";
 const raw=s=>String(s||"").replace(/<!--[\s\S]*?-->|<script\b[^>]*>[\s\S]*?<\/script>|<style\b[^>]*>[\s\S]*?<\/style>/gi,"");
 const tags=(s,rx)=>[...raw(s).matchAll(rx)].map(m=>m[1]);
 const ids=s=>tags(s,/<[a-z][^>]*?\s+id="([^"]+)"[^>]*>/gi);
 const hrefs=s=>tags(s,/<a\b[^>]*?\s+href="([^"]+)"[^>]*>/gi);
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const course="/poker/free-poker-learning-path/",root="https://nolankido.com";
 const slugs=["first-decisions","starting-hand-decisions","first-flop-decisions","turn-and-river-decisions","ranges-for-beginners","betting-with-a-purpose"];
 const headings=["first-decisions-start","beginner-practice-heading","beginner-next-step-heading","return-practice-title","course-finish","course-expansion-title","course-outcomes","practice-tools","card-basics-title","hand-lab-title","course-hand-title","round-practice-title","how-to-use","self-check","selected-sources"];
 const modules=["Learning the Game","Understanding the Poker Table","Your First Strategic Decisions","Playing After the Flop","Poker Mathematics and Reasoning","Putting Everything Together"];
 const h=d.pages[course]||"",old=d.basePages[course]||"",home=d.pages["/poker/"]||"",study=d.pages["/poker/study/"]||"";
 const oldIds=ids(old),newIds=ids(h);
 check("integrity",oldIds.length>0&&newIds.length>0,"baseline and candidate loaded");
 check("integrity",new Set(newIds).size===newIds.length,"unique generated landing IDs");
 for(const id of new Set(oldIds))check("legacy_id",newIds.includes(id),id);
 for(const href of new Set(hrefs(old)))check("legacy_link",hrefs(h).includes(href),href);
 const sourceRow=pick(d.src.landing,/<div class="link-row">[\s\S]*?<\/div>/),row=pick(h,/<div class="link-row course-entry-actions">[\s\S]*?<\/div>/);
 check("render",sourceRow.length>0&&row===sourceRow.replace('class="link-row"','class="link-row course-entry-actions"'),"hero row generated from authored source");
 check("render",row.length>0&&h.indexOf(row)===h.indexOf("</h1>")+5,"CTA immediately follows H1");
 check("render",eq(hrefs(row),["/poker/first-decisions/","/poker/study/#course-progress","#card-basics"]),"native start/resume/card paths");
 check("render",(row.match(/class="button"/g)||[]).length===1,"one primary CTA");
 check("render",row.includes("Free. No signup. No wager."),"free access visible");
 const choices=pick(d.src.landing,/<aside class="viewer-example" aria-labelledby="first-decisions-start">[\s\S]*?<\/aside>/);
 check("render",choices.length>0&&h.includes(choices),"authored learner choices present");
 check("render",h.includes("Automatic resume on this page is not yet available.")&&h.includes("optional and off by default"),"resume limitation visible");
 const nav=pick(d.src.landing,/<nav class="course-quick-links"[\s\S]*?<\/nav>/);
 check("render",nav.length>0&&h.includes(nav),"authored section nav present");
 const mapPrefix=pick(d.src.map,/<section id="beginner-practice"[\s\S]*?(?=<ol class="beginner-practice-lessons">)/);
 check("render",mapPrefix.length>0&&h.includes(mapPrefix),"authored six-lesson map intro present");
 const map=pick(h,/<ol class="beginner-practice-lessons">[\s\S]*?<\/ol>/),oldMap=pick(old,/<ol class="beginner-practice-lessons">[\s\S]*?<\/ol>/);
 check("preserved",oldMap.length>0&&map===oldMap,"complete existing six lesson checks and feedback byte-identical");
 check("render",eq([...map.matchAll(/<h3><a href="([^"]+)"/g)].map(x=>x[1]),slugs.map(s=>`/poker/${s}/`)),"six released lesson routes in order");
 const preview=pick(h,/<section class="course-review" id="course-expansion-preview"[\s\S]*?<\/section>/),srcPreview=pick(d.src.map,/<section class="course-review" id="course-expansion-preview"[\s\S]*?<\/section>/);
 check("render",preview.length>0&&preview===srcPreview,"authored expansion rendered");
 check("render",(preview.match(/<li>/g)||[]).length===6&&modules.every(m=>preview.includes(m)),"six planned modules");
 check("render",preview.includes("In development, not yet released.")&&eq(hrefs(preview),["#beginner-practice"]),"unreleased modules non-actionable");
 const pos=id=>h.indexOf(`id="${id}"`);
 const ordered=["first-decisions-start","beginner-practice","course-finish","course-expansion-preview","course-outcomes","practice-tools","card-basics","first-hand-practice","betting-rehearsal","how-to-use"].map(pos);
 check("render",ordered.every((v,i)=>v>=0&&(i===0||v>ordered[i-1])),"current learning, finish, preview, reference and practice order");
 const toolsStart='<section class="course-tool-menu" aria-labelledby="practice-tools">',later='<section class="course-later" aria-labelledby="how-to-use">';
 const block=s=>{const i=s.indexOf(toolsStart),j=s.indexOf(later,i);return i>=0&&j>i?s.slice(i,j).replace(/<p class="poker-book-bridge">[\s\S]*?<\/p>\s*/,"").trim():"";};
 check("preserved",block(old).length>0&&block(old)===block(h),"unchanged complete generated practice tools");
 const workbook=s=>pick(s,/<details class="poker-details" id="course-workbook-preview">[\s\S]*?<\/details>/);
 check("preserved",workbook(old).length>0&&workbook(old)===workbook(h),"unchanged downloadable workbook preview");
 const bridge=pick(d.src.map,/<p class="poker-book-bridge">[\s\S]*?<\/p>/);
 check("render",bridge.length>0&&h.split(bridge).length===2&&h.indexOf(bridge)>pos("course-finish"),"one preserved optional book link after finish");
 const hubRow=pick(home,/<div class="link-row"><a class="button" href="\/poker\/free-poker-learning-path\/#card-basics">[\s\S]*?<\/div>/);
 check("render",hrefs(hubRow).includes("/poker/study/#course-progress"),"hub returning learner link");
 const outline=pick(h,/<details class="reader-outline"[\s\S]*?<\/details>/);
 check("outline",eq(hrefs(outline),headings.map(id=>"#"+id)),"all 15 ordered reader outline targets");
 check("outline",outline.includes(">15 sections</span>"),"outline count");
 // Match each visible outline label to its actual H2, not just its href.
 const normalize=s=>String(s||"").replace(/<[^>]*>/g,"").replace(/&#x27;|&#39;/g,"'").replace(/&quot;/g,'"').replace(/&amp;/g,"&").replace(/\s+/g," ").trim();
 const headingLabels=Object.fromEntries([...raw(h).matchAll(/<h2\b[^>]*\bid="([^"]+)"[^>]*>([\s\S]*?)<\/h2>/gi)].map(m=>[m[1],normalize(m[2])]));
 const outlineLabels=Object.fromEntries([...outline.matchAll(/<li><a href="#([^"]+)">([\s\S]*?)<\/a><\/li>/g)].map(m=>[m[1],normalize(m[2])]));
 for(const id of headings)check("outline_label",!!headingLabels[id]&&headingLabels[id]===outlineLabels[id],id);
 const manifest=JSON.parse(d.src.manifest),items=Array.isArray(manifest)?manifest:manifest.pages,page=items.find(x=>x.path===course)||{};
 check("metadata",page.date==="2026-10-08"&&page.updated==="2026-12-01","reviewed original and modification dates");
 check("metadata",eq(tags(h,/<link\b[^>]*\brel="canonical"[^>]*\bhref="([^"]+)"/gi),[root+course]),"single unchanged course canonical");
 check("metadata",h.includes(`<meta property="article:published_time" content="${page.date}">`),"article publication meta");
 check("metadata",h.includes(`<meta property="article:modified_time" content="${page.updated}">`),"article modification meta");
 check("metadata",h.includes(`<title>${page.seo_title}</title>`),"SEO title preserved");
 const article=[...h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m=>JSON.parse(m[1])).find(x=>x["@type"]==="Article"&&x.url===root+course);
 check("metadata",article?.dateModified===page.updated&&article?.datePublished===page.date,"Article JSON-LD dates");
 check("metadata",pick(h,/<p class="reader-meta">[\s\S]*?<\/p>/).includes(`<time datetime="${page.updated}">`),"reader date");
 check("metadata",pick(h,/<p class="editorial-note">Prepared with AI assistance\. Published[\s\S]*?<\/p>/).includes(`<time datetime="${page.updated}">`),"editorial date");
 const sm=[...d.src.sitemap.matchAll(/<url>([\s\S]*?)<\/url>/g)].map(m=>m[1]).filter(x=>x.includes(`<loc>${root+course}</loc>`));
 check("metadata",sm.length===1&&sm[0].includes(`<lastmod>${page.updated}</lastmod>`),"single course sitemap entry with new lastmod");
 check("metadata",!/<meta[^>]*name="robots"[^>]*content="[^"]*noindex/i.test(h),"no course noindex");
 const config=s=>pick(s,/<script type="application\/json" id="poker-progress-data">[\s\S]*?<\/script>/);
 check("progress",config(study).length>0&&config(study)===config(d.basePages["/poker/study/"]),"exact v1 generated progress configuration preserved");
 check("progress",ids(study).includes("course-progress"),"resume destination");
 check("progress",ids(d.pages["/poker/first-decisions/"]).includes("course-first-pass-title"),"actual start lesson");
 const idMap=Object.fromEntries(Object.entries(d.pages).map(([r,s])=>[r,new Set(ids(s))]));
 for(const route of Object.keys(d.pages))check("route",d.pages[route].length>0&&d.pages[route].includes(`<link rel="canonical" href="${root+route}">`),route);
 const scoped=new Set();
 for(const href of hrefs(h)){
   const v=href.startsWith("#")?course+href:href.startsWith(root+"/")?href.slice(root.length):href;
   const parts=v.split("#");
   if(parts.length===2&&parts[1]&&idMap[parts[0]])scoped.add(v);
 }
 for(const v of scoped){const [route,id]=v.split("#");check("target",idMap[route].has(id),v);}
 if(requireFinder){
   const card=pick(d.finder,/<article\b[^>]*\bdata-id="poker-free-poker-learning-path"[^>]*>[\s\S]*?<\/article>/);
   check("finder",card.length>0,"actual generated course card");
   const anchors=[...card.matchAll(/\bdata-anchor="([^"]+)"/g)].map(m=>m[1]);
   check("finder",anchors.includes("course-expansion-title")&&anchors.includes("beginner-practice-heading"),"new and current curriculum indexed");
   for(const anchor of new Set(anchors.filter(Boolean)))check("finder",newIds.includes(anchor),anchor);
   check("finder",!card.includes("5 more: 7 - 2 = 5."),"closed quick-check answer excluded");
 }
 return {status:errors.length?"fail":"pass",checks:Object.values(counts).reduce((a,b)=>a+b,0),counts,errors};
}
function controls(d,requireFinder=true){
 const course="/poker/free-poker-learning-path/";
 const tests=[
 ["missing resume",x=>x.pages[course]=x.pages[course].replace('href="/poker/study/#course-progress"','href="/poker/study/#not-real"')],
 ["duplicate id",x=>x.pages[course]=x.pages[course].replace('id="course-expansion-preview"','id="beginner-practice"')],
 ["missing legacy anchor",x=>x.pages[course]=x.pages[course].replace('id="path-check-purpose"','id="changed-purpose"')],
 ["alter lesson answer",x=>x.pages[course]=x.pages[course].replace("5 more: 7 - 2 = 5.","4 more.")],
 ["alter generated tool",x=>x.pages[course]=x.pages[course].replace('<h2 id="practice-tools">Optional practice when you need it.</h2>','<h2 id="practice-tools">Changed tool.</h2>')],
 ["alter outline label",x=>x.pages[course]=x.pages[course].replace('<a href="#practice-tools">Optional practice when you need it.</a>','<a href="#practice-tools">Wrong label.</a>')],
 ["false available module",x=>x.pages[course]=x.pages[course].replace("In development, not yet released.","Available now.")],
 ["broken outline",x=>x.pages[course]=x.pages[course].replace('<a href="#course-expansion-title">Planned expansion: six modules</a>','<a href="#not-a-heading">Planned expansion: six modules</a>')],
 ["stale sitemap",x=>x.src.sitemap=x.src.sitemap.replace(/(<loc>https:\/\/nolankido\.com\/poker\/free-poker-learning-path\/<\/loc>\s*<lastmod>)2026-12-01/,(_,p)=>p+"2026-10-16")],
 ["wrong canonical",x=>x.pages[course]=x.pages[course].replace('<link rel="canonical" href="https://nolankido.com/poker/free-poker-learning-path/">','<link rel="canonical" href="https://nolankido.com/poker/learn/">')],
 ["progress drift",x=>x.pages["/poker/study/"]=x.pages["/poker/study/"].replace('"storageKey":"nolan-kido:poker-foundations:progress:v1"','"storageKey":"nolan-kido:poker-foundations:progress:v2"')],
 ["missing first lesson target",x=>x.pages["/poker/first-decisions/"]=x.pages["/poker/first-decisions/"].replace('id="course-first-pass-title"','id="not-first-pass"')],
 ["hub missing resume",x=>x.pages["/poker/"]=x.pages["/poker/"].replace('<a class="text-link" href="/poker/study/#course-progress">Resume in the Study Desk</a>',"")]
 ];
 if(requireFinder)tests.push(["missing finder preview",x=>x.finder=x.finder.replace(/data-anchor="course-expansion-title"/g,'data-anchor="wrong-preview"')]);
 return tests.map(([name,mutate])=>{const x={...d,src:{...d.src},pages:{...d.pages}};mutate(x);const changed=JSON.stringify(x)!==JSON.stringify(d);return {name,changed,rejected:changed&&audit(x,requireFinder).status==="fail"}});
}
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path"),cp=require("node:child_process");
 const root=path.resolve(__dirname,"../..");
 const read=p=>fs.readFileSync(path.join(root,p),"utf8");
 const old=p=>cp.execFileSync("git",["show",baseline+":"+p],{cwd:root,encoding:"utf8",maxBuffer:32*1024*1024});
 const out=r=>r.slice(1)+"index.html";
 try{
  const d={src:Object.fromEntries(["landing","map","home","manifest","sitemap"].map(k=>[k,read(paths[k])])),pages:Object.fromEntries(scoped.map(r=>[r,read(out(r))])),basePages:Object.fromEntries(["/poker/free-poker-learning-path/","/poker/study/"].map(r=>[r,old(out(r))])),finder:read(paths.finder)};
  const report=audit(d,true),negative=process.argv.includes("--self-test")&&report.status==="pass"?controls(d,true):[];
  const pass=report.status==="pass"&&negative.every(x=>x.rejected);
  console.log(JSON.stringify({...report,status:pass?"pass":"fail",negative,scope:"actual local generated outputs; no deployment claim"},null,2));
  process.exitCode=pass?0:1;
 }catch(e){console.error("T02B BLOCKED: "+e.message);process.exitCode=1;}
}
module.exports={audit,controls};
