'use strict';

// Both configurations must come from the real Python adapters / archived page.
// This checks state contracts, not browser storage, generated-site parity or mastery.
module.exports = function verify(V1, V2, current, expanded, archived) {
  const check = (ok, label) => { if (!ok) throw Error(label); };
  const eq = (a, b, label) => check(JSON.stringify(a) === JSON.stringify(b), label);
  const rejects = (fn, label) => {
    let rejected = false;
    try { fn(); } catch (_) { rejected = true; }
    check(rejected, label);
  };
  const project = c => ({
    revision:c.revision,
    lessons:c.lessons.map(l=>({id:l.id,title:l.title})),
    destinations:c.destinations
  });
  const prior = {...expanded,legacy:project(archived)};
  eq(expanded.legacy,project(current),'Current expanded and original configuration differ');
  V2.validateConfig(expanded);
  V2.validateConfig(prior);
  check(current.lessons.length===6 && current.destinations.length===14,'Unexpected current legacy roster');
  check(archived.lessons.length===6 && archived.destinations.length===14,'Unexpected archived legacy roster');
  const states = ['not-started','working','practiced','revisit'];
  eq(current.states.map(s=>s.id),states,'Current note states changed');
  eq(archived.states.map(s=>s.id),states,'Archived note states changed');
  const report = {currentCases:0,archivedCases:0,staleCases:0,invalidCases:0,legacyWrites:0};
  function readOnly(raw, config) {
    const writes = [];
    const storage = {
      getItem:k=>k===V2.OLD?raw:null,
      setItem:(k,v)=>writes.push(['set',k,v]),
      removeItem:k=>writes.push(['remove',k])
    };
    const ctl = V2.controller(config,storage);
    const result = ctl.legacy();
    check(ctl.snapshot().summary.complete===0,'Legacy notes counted as expanded completion');
    check(ctl.snapshot().summary.available===30,'Expanded denominator changed');
    check(storage.getItem(V2.OLD)===raw,'Legacy bytes changed');
    report.legacyWrites+=writes.length;
    eq(writes,[],'Read-only review attempted a storage mutation');
    return result;
  }
  function cases(config, expandedConfig, countKey, archivedCase) {
    for (const d of config.destinations) {
      for (let i=0;i<states.length;i++) {
        const record=V1.blankRecord(config);
        record.next=d.id;
        config.lessons.forEach((l,j)=>{record.lessons[l.id]=states[(i+j)%states.length];});
        const raw=V1.serializeRecord(record);
        eq(V1.parseRecord(raw,config),record,'Original parser did not round-trip');
        const expected={notes:config.lessons.map(l=>({title:l.title,state:record.lessons[l.id]})),next:d};
        eq(V2.parseLegacy(raw,expandedConfig),expected,'Expanded parser disagrees with original');
        eq(readOnly(raw,expandedConfig),expected,'Controller disagrees with expanded parser');
        report[countKey]++;
        if (archivedCase && archived.revision!==current.revision) {
          rejects(()=>V1.parseRecord(raw,current),'Archived record accepted as current by original');
          rejects(()=>V2.parseLegacy(raw,expanded),'Archived record accepted as current by expanded');
          const result=readOnly(raw,expanded);
          check(!result.notes && !result.next && /matching course versions/.test(result.message),
                'Stale record must remain unchanged, with no current next task and explicit version guidance');
          report.staleCases++;
        }
      }
    }
  }
  cases(current,expanded,'currentCases',false);
  cases(archived,prior,'archivedCases',true);
  const mutations = [
    r=>{r.revision=current.revision==='0'.repeat(64)?'1'.repeat(64):'0'.repeat(64);},
    r=>{r.next='unknown';},
    r=>{r.lessons[current.lessons[0].id]='mastered';},
    r=>{delete r.lessons[current.lessons[0].id];},
    r=>{r.lessons.unknown='practiced';},
    r=>{r.version=2;},
    r=>{r.extra=true;},
    r=>{r.course='other';}
  ];
  for (const mutate of mutations) {
    const record=V1.blankRecord(current);
    mutate(record);
    const raw=V1.serializeRecord(record);
    rejects(()=>V1.parseRecord(raw,current),'Invalid record accepted by original');
    rejects(()=>V2.parseLegacy(raw,expanded),'Invalid record accepted by expanded');
    const result=readOnly(raw,expanded);
    check(!result.notes && !result.next && !!result.message,'Invalid record appeared compatible');
    report.invalidCases++;
  }
  check(report.currentCases===56 && report.archivedCases===56 && report.invalidCases===8,'Incomplete contract matrix');
  return report;
};
