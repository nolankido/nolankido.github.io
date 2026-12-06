'use strict';
const assert=require('node:assert/strict');

// Called by the registered progress suite. Uses its real curriculum and storage fixture.
module.exports=(P,c,Storage,oldRecord,test)=>{
  const old=JSON.stringify(oldRecord());
  const seed=()=>{const s=new Storage({[P.OLD]:old,unrelated:'keep'}),a=P.controller(c,s);assert(a.enable());assert(a.mark('L01','complete'));return {s,a};};
  const preserved=s=>{assert.equal(s.getItem(P.OLD),old);assert.equal(s.getItem('unrelated'),'keep');assert(s.writes.every(([,k])=>k===P.KEY));};
  test('cached clean page restores newer saved marks without writing',()=>{
    const {s,a}=seed(),b=P.controller(c,s);assert(b.mark('L02','complete'));
    // The storage event may have arrived before pageshow.
    a.external();assert.equal(a.snapshot().blocked,true);
    const raw=s.getItem(P.KEY),writes=s.writes.length;
    assert(a.restoreFromCache());assert.equal(a.snapshot().blocked,false);assert.equal(a.snapshot().remember,true);
    assert.equal(a.snapshot().summary.complete,2);assert.equal(a.snapshot().summary.resume.href,c.lessons[2].href);
    assert.equal(s.writes.length,writes);assert.equal(s.getItem(P.KEY),raw);assert(a.mark('L03','complete'));
    assert.equal(P.controller(c,s).snapshot().summary.complete,3);preserved(s);
  });
  test('clean cached page respects an external reset without resurrecting it',()=>{
    const {s,a}=seed(),b=P.controller(c,s);assert(b.reset());const writes=s.writes.length;
    assert(a.restoreFromCache());assert.equal(a.snapshot().summary.complete,0);assert.equal(a.snapshot().remember,false);
    assert.equal(a.snapshot().blocked,false);assert.equal(s.getItem(P.KEY),null);assert.equal(s.writes.length,writes);preserved(s);
  });
  test('temporary marks survive a cache return with a conflicting saved record',()=>{
    const s=new Storage({[P.OLD]:old,unrelated:'keep'}),a=P.controller(c,s);assert(a.mark('L03','revisit'));
    const b=P.controller(c,s);assert(b.enable());assert(b.mark('L01','complete'));const raw=s.getItem(P.KEY),writes=s.writes.length;
    assert.equal(a.restoreFromCache(),false);assert.equal(a.snapshot().state.lessons.L03.state,'revisit');
    assert.equal(a.snapshot().blocked,true);assert.equal(a.snapshot().remember,false);assert.equal(s.getItem(P.KEY),raw);
    assert.equal(s.writes.length,writes);preserved(s);
  });
  test('cache return never discards a local edit after a failed save',()=>{
    const {s,a}=seed();s.quota=true;assert.equal(a.mark('L02','started'),false);s.quota=false;
    const b=P.controller(c,s);assert(b.mark('L03','complete'));const raw=s.getItem(P.KEY),writes=s.writes.length;
    assert.equal(a.restoreFromCache(),false);assert.equal(a.snapshot().state.lessons.L02.state,'started');
    assert.equal(a.snapshot().remember,false);assert.equal(a.snapshot().blocked,true);assert.equal(s.getItem(P.KEY),raw);
    assert.equal(s.writes.length,writes);preserved(s);
  });
  test('an explicit opt-out is not undone by cache restoration',()=>{
    const {s,a}=seed();assert(a.disable());const b=P.controller(c,s);assert(b.enable());assert(b.mark('L02','complete'));
    const raw=s.getItem(P.KEY),writes=s.writes.length;
    assert.equal(a.restoreFromCache(),false);assert.equal(a.snapshot().remember,false);assert.equal(a.snapshot().summary.complete,1);
    assert.equal(a.snapshot().state.lessons.L01.state,'complete');assert.equal(s.getItem(P.KEY),raw);assert.equal(s.writes.length,writes);preserved(s);
  });
  test('malformed or newer saved records survive cache restoration untouched',()=>{
    const newer={...P.blank(),lessons:{L01:{state:'complete',contentVersion:c.lessons[0].contentVersion+1}}};
    for(const raw of ['{broken',JSON.stringify(newer)]){
      const {s,a}=seed();s.data.set(P.KEY,raw);const writes=s.writes.length;
      assert.equal(a.restoreFromCache(),false);assert.equal(a.snapshot().summary.complete,1);assert.equal(a.snapshot().blocked,true);
      assert.equal(s.getItem(P.KEY),raw);assert.equal(s.writes.length,writes);preserved(s);
    }
  });
  test('unavailable storage preserves the last readable page marks',()=>{
    const {s,a}=seed();s.denied=true;assert.equal(a.restoreFromCache(),false);
    assert.equal(a.snapshot().summary.complete,1);assert.equal(a.snapshot().blocked,true);
    s.denied=false;assert.equal(a.restoreFromCache(),false);assert(a.reload());assert.equal(a.snapshot().remember,true);preserved(s);
  });
  test('all thirty resume destinations survive separate page controllers',()=>{
    const s=new Storage({[P.OLD]:old,unrelated:'keep'});assert(P.controller(c,s).enable());
    for(let i=0;i<c.lessons.length;i++){
      const l=c.lessons[i],page=P.controller(c,s),snap=page.snapshot();
      assert.equal(snap.summary.complete,i);assert.equal(snap.summary.resume.href,l.href);assert(page.mark(l.id,'complete'));
    }
    const end=P.controller(c,s).snapshot();assert.equal(end.summary.complete,30);assert.equal(end.summary.allComplete,true);
    assert.equal(end.summary.resume.href,c.lessons[0].href);preserved(s);
  });
  test('T20B L08 correction makes only its previous completion require review',()=>{
    const l=c.lessons.find(x=>x.id==='L08');
    assert.equal(l.contentVersion,2);
    const prior=JSON.parse(JSON.stringify(c));
    prior.lessons.find(x=>x.id==='L08').contentVersion=1;
    const s=new Storage({[P.OLD]:old,unrelated:'keep'}),a=P.controller(prior,s);
    assert(a.enable());
    for(const lesson of prior.lessons)assert(a.mark(lesson.id,'complete'));
    const raw=s.getItem(P.KEY),writes=s.writes.length,b=P.controller(c,s);
    assert.equal(b.snapshot().summary.complete,29);
    assert.equal(b.snapshot().summary.resume.id,'L08');
    assert.equal(P.status(b.snapshot().state,l),'revisit');
    assert.equal(b.snapshot().state.lessons.L08.contentVersion,1);
    assert.equal(s.getItem(P.KEY),raw);assert.equal(s.writes.length,writes);
    assert(b.mark('L08','complete'));
    assert.equal(P.parse(s.getItem(P.KEY),c).lessons.L08.contentVersion,2);
    assert.equal(b.snapshot().summary.complete,30);
    preserved(s);
  });
  test('T20C L23 correction makes only its previous completion require review',()=>{
    const l=c.lessons.find(x=>x.id==='L23');
    assert.equal(l.contentVersion,2);
    const prior=JSON.parse(JSON.stringify(c));
    prior.lessons.find(x=>x.id==='L23').contentVersion=1;
    const s=new Storage({[P.OLD]:old,unrelated:'keep'}),a=P.controller(prior,s);
    assert(a.enable());
    for(const lesson of prior.lessons)assert(a.mark(lesson.id,'complete'));
    const raw=s.getItem(P.KEY),writes=s.writes.length,b=P.controller(c,s);
    assert.equal(b.snapshot().summary.complete,29);
    assert.equal(b.snapshot().summary.resume.id,'L23');
    assert.equal(P.status(b.snapshot().state,l),'revisit');
    assert.equal(b.snapshot().state.lessons.L23.contentVersion,1);
    assert.equal(s.getItem(P.KEY),raw);assert.equal(s.writes.length,writes);
    assert(b.mark('L23','complete'));
    assert.equal(P.parse(s.getItem(P.KEY),c).lessons.L23.contentVersion,2);
    assert.equal(b.snapshot().summary.complete,30);
    preserved(s);
  });
  test('T20D L20 clarification requires review of version 2 marks only',()=>{
    const l=c.lessons.find(x=>x.id==='L20');
    assert.equal(l.contentVersion,3);
    const prior=JSON.parse(JSON.stringify(c));
    prior.lessons.find(x=>x.id==='L20').contentVersion=2;
    const s=new Storage({[P.OLD]:old,unrelated:'keep'}),a=P.controller(prior,s);
    assert(a.enable());
    for(const lesson of prior.lessons)assert(a.mark(lesson.id,'complete'));
    const raw=s.getItem(P.KEY),writes=s.writes.length,b=P.controller(c,s);
    assert.equal(b.snapshot().summary.complete,29);
    assert.equal(b.snapshot().summary.resume.id,'L20');
    assert.equal(P.status(b.snapshot().state,l),'revisit');
    assert.equal(b.snapshot().state.lessons.L20.contentVersion,2);
    assert.equal(s.getItem(P.KEY),raw);assert.equal(s.writes.length,writes);
    assert(b.mark('L20','complete'));
    assert.equal(P.parse(s.getItem(P.KEY),c).lessons.L20.contentVersion,3);
    assert.equal(b.snapshot().summary.complete,30);
    preserved(s);
  });
};
