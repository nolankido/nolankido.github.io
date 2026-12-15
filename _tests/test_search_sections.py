"""Section discovery must find real destinations without indexing hidden answers."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import beginner_history
import build,search_sections,site_find
import search_sections_history as history
import time_examples_history
import poker_titles_history
import first_tournament_plan_history as subsequent_changes
import ranking_practice_history
import brief_check_history
import visibility_sprint_history
import player_find_turn_history
import episode_turn06_history
import turn07_hand_history
import turn08_laptop_history
import turn09_reply_history
from test_site import Page

class SearchSectionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs=build.build_outputs();cls.pages=build.public_pages()
        cls.baseline=json.loads((ROOT/'_tests/search-sections-baseline.json').read_text())
        cls.index=search_sections.index(cls.outputs,cls.pages,ROOT)

    def test_only_search_and_frozen_native_anchor_spacing_change(self):
        earlier = {p: player_find_turn_history.before(p, episode_turn06_history.before(p, turn07_hand_history.before(p, turn08_laptop_history.before(p, turn09_reply_history.before(p, d))))) for p, d in self.outputs.items()}
        historical_outputs = {p:time_examples_history.before(p,d) for p,d in beginner_history.outputs(earlier).items()}
        b=self.baseline
        self.assertEqual(poker_titles_history.pages(beginner_history.pages(self.pages)),b['pages'])
        self.assertEqual(set(map(str,historical_outputs)),set(b['outputs']))
        changed=[]
        for p,digest in b['outputs'].items():
            raw=historical_outputs[Path(p)]
            if sha256(raw.encode()).hexdigest()!=digest:changed.append(p)
            self.assertEqual(sha256(history.before(p,raw).encode()).hexdigest(),digest,p)
        self.assertCountEqual(changed,[p for p in b['outputs'] if p.endswith('.html')]+['assets/site-core.css'])
        paths=beginner_history.files({p.relative_to(ROOT).as_posix() for d in ['_source','assets','downloads'] for p in (ROOT/d).rglob('*') if p.is_file()})
        self.assertEqual(paths,set(b['files']));self.assertEqual(len(paths),343)
        changed=[]
        for p,digest in b['files'].items():
            raw=time_examples_history.before(p,player_find_turn_history.before(p,episode_turn06_history.before(p,turn07_hand_history.before(p,turn08_laptop_history.before(p,turn09_reply_history.before(p,(ROOT/p).read_bytes()))))))
            if sha256(raw).hexdigest()!=digest:changed.append(p)
            self.assertEqual(sha256(history.before(p,raw)).hexdigest(),digest,p)
        self.assertCountEqual(changed,['_source/find.html','assets/site-find.js','assets/site-find.css','assets/site.css','assets/site-core.css'])

    def test_index_reuses_real_public_anchors_with_bounded_payload(self):
        # The old release's exact index is still checked. Current destinations
        # and packed payload are independently checked below without rewinding.
        previous_outputs=visibility_sprint_history.outputs({p:episode_turn06_history.before(p,turn08_laptop_history.before(p,turn09_reply_history.before(p,d))) for p,d in self.outputs.items()})
        previous_pages=visibility_sprint_history.pages(self.pages)
        previous_index=search_sections.index(previous_outputs,previous_pages)
        self.assertEqual(len(previous_index),174)
        # Turn 04 and the approved positioning release each add one visible
        # heading on the Technology overview.
        # Historical 1,140-entry baselines remain pinned separately.
        prior_outputs={p:subsequent_changes.before(p,d) for p,d in self.outputs.items()}
        prior_index=search_sections.index(prior_outputs,subsequent_changes.pages(self.pages))
        self.assertEqual(sum(map(len,prior_index.values())),1142)
        # Keep the approved first-event heading at its exact historical view.
        # The actual current index is checked separately for the practice
        # heading, including all destinations, packed data and payload limits.
        tournament_outputs={p:ranking_practice_history.before(p,d) for p,d in self.outputs.items()}
        tournament_index=search_sections.index(tournament_outputs,ranking_practice_history.pages(self.pages))
        self.assertEqual(set(tournament_index),set(prior_index))
        for path,rows in prior_index.items():
            expected=([['first-event-plan-title','A small plan for your first tournament.']]+rows
                      if path=='/poker/first-live-tournament/' else rows)
            self.assertEqual(tournament_index[path],expected,path)
        ranking_outputs={p:brief_check_history.before(p,d) for p,d in self.outputs.items()}
        ranking_index=search_sections.index(ranking_outputs,brief_check_history.pages(self.pages))
        self.assertEqual(set(ranking_index),set(tournament_index))
        for path,rows in tournament_index.items():
            expected=(rows[:3]+[['practice-next-title','Build one different hand yourself.']]+rows[3:]
                      if path=='/poker/hand-rankings/' else rows)
            self.assertEqual(ranking_index[path],expected,path)
        # The current handoff is a separately checked real destination; the
        # preceding ranking and tournament views keep their original values.
        self.assertEqual(set(previous_index),set(ranking_index))
        for path,rows in ranking_index.items():
            expected=(rows[:4]+[['brief-next-check-title','Choose how you will check the answer.']]+rows[4:]
                      if path=='/technology/task-brief/' else rows)
            self.assertEqual(previous_index[path],expected,path)
        self.assertEqual(self.index['/technology/'].count(
            ['ai-works-human-decides-title', 'AI Works, Human Decides']), 1)
        self.assertIn(['notes-to-plan-title', 'From scattered advice to one usable weekly plan.'], previous_index['/technology/'])
        self.assertIn(['progress-heading','Your next Poker Foundations task.'],self.index['/poker/study/'])
        self.assertIn(['in-depth-title','Read in depth.'],self.index['/poker/'])
        self.assertIn(['in-depth-title','Four guides to read in sections.'],self.index['/poker/library/'])
        excluded={p['path'] for p in self.pages if p.get('noindex') or p.get('living_well_kind')=='experiment'}
        self.assertFalse(excluded.intersection(self.index))
        self.assertNotIn('/contact/',self.index)
        for path,rows in self.index.items():
            output_path = build.output_path(path)
            content = self.outputs.get(output_path)
            if content is None:
                content = (ROOT / output_path).read_text(encoding='utf-8')
            document=Page(content)
            all_ids=[a['id'] for _,a in document.elements if 'id' in a]
            for anchor,label in rows:
                self.assertEqual(all_ids.count(anchor),1,(path,anchor))
                self.assertTrue(label.strip())
        doc=self.outputs[search_sections.PAGE]
        payload=re.search(r'<script type="application/json" id="find-section-data">(.*?)</script>',doc,re.S)[1]
        packed=json.loads(payload)
        self.assertEqual(packed['version'],4)
        unpacked={('/'+g+'/'+s if g else '/'):[[v[i],packed['labels'][v[i+1]] if type(v[i+1]) is int else v[i+1]] for i in range(0,len(v),2)] for g,entries in packed['pages'].items() for s,v in entries.items()}
        self.assertEqual(unpacked,self.index)
        self.assertIn('/poker/10bb/', self.index)
        self.assertEqual(len(self.index['/poker/10bb/']), 8)
        # The historical 60 KB cap predates approved standalone books, video
        # companions, and the expanded Poker catalog. Before Turn 65 the
        # committed index was already 84,485 bytes; enforce a new clear ceiling
        # while checking every source-backed route and heading exactly.
        self.assertLess(len(payload.encode()),100000)
        # Preserve this release's original budget after the later reviewed
        # title metadata and beginner entry are reversed. Current growth has
        # its own independent bound in test_beginner_decisions.
        self.assertLess(len(time_examples_history.before(search_sections.PAGE,player_find_turn_history.before(search_sections.PAGE,episode_turn06_history.before(search_sections.PAGE,turn07_hand_history.before(search_sections.PAGE,turn08_laptop_history.before(search_sections.PAGE,turn09_reply_history.before(search_sections.PAGE,doc)))))).encode()),145000)
        self.assertIn(['part-5','Keep access and recovery simple'],self.index['/living-well/find-the-document-you-need/'])

    def test_only_visible_major_headings_inside_main_are_indexed(self):
        doc='''<h2 id="outside">Outside</h2><main>
        <h2 id="intro">Visible <em>heading</em><span hidden>secret</span></h2>
        <h2 id="bad id">Invalid destination</h2><h3 id="minor">Not a major section</h3>
        <details open><summary>Exercise</summary><h2 id="answer">Hidden answer</h2></details>
        <nav><h2 id="navigation">Navigation</h2></nav><div hidden><h2 id="private">Hidden</h2></div>
        <div aria-hidden="true"><h2 id="decoration">Decoration</h2></div>
        <h2 id="next">Next<br>section</h2></main><h2 id="footer">Footer</h2>'''
        self.assertEqual(search_sections.headings(doc),[['intro','Visible heading'],['next','Next section']])
        for doc in ['<main><h2 id="same">One</h2><h2 id="same">Two</h2></main>','<main></main><main></main>','<h2>No main</h2>']:
            with self.assertRaises(ValueError):search_sections.headings(doc)

    def test_glossary_search_uses_real_definition_labels_and_preserves_outline(self):
        import poker_finder
        route = '/poker/glossary/'
        page = self.outputs[build.output_path(route)]
        definitions = poker_finder.Glossary(page).entries
        expected = [[entry['id'], entry['title']] for entry in definitions]
        self.assertEqual(len(expected), 48)
        ordinary = search_sections.headings(page)
        self.assertEqual([row for row in self.index[route] if row not in ordinary], expected)
        for anchor, _ in expected:
            self.assertEqual(page.count(f'id="{anchor}"'), 1)
            self.assertNotIn(f'href="#{anchor}"', re.search(
                r'<details class="reader-outline">.*?</details>', page, re.S)[0])
        payload = re.search(r'id="find-section-data">(.*?)</script>',
                            self.outputs[search_sections.PAGE], re.S)[1]
        self.assertLess(len(payload.encode()), 100000)
        code = r'''
const assert = require('node:assert/strict');
const {terms, score, matchingSections, decodeSections} = require('./assets/site-find.js');
const {expected, data} = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const path = '/poker/glossary/';
const glossary = {path, sections: decodeSections(data)[path], title:'Poker terms', description:'', subjects:'Poker'};
for (const [anchor, label] of expected) {
  assert(matchingSections(glossary, label).some(([id]) => id === anchor), label);
}
for (const q of ['What does BB mean?', 'what does big blind mean in poker']) {
  assert.equal(matchingSections(glossary, q)[0][0], 'big-blind');
  assert(score(glossary, q) > score({...glossary, path:'/poker/other/', title:'BB big blind poker', sections:[]}, q));
}
assert.equal(matchingSections(glossary, 'what does BBA mean')[0][0], 'ante');
assert.deepEqual(terms('mean stack size'), ['mean', 'stack', 'size']);
assert.equal(score(glossary, 'what does BB football mean'), -1);
'''
        run = subprocess.run(['node', '-e', code], cwd=ROOT,
                             input=json.dumps({'expected': expected, 'data': json.loads(payload)}),
                             text=True, capture_output=True)
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_glossary_terms_exclude_hidden_content_and_definition_prose(self):
        doc = """<main><h2 id="table">Seats</h2>
        <dl class="poker-glossary">
        <div id="button"><dt>BTN / <em>button</em><span hidden>secret</span></dt><dd>Body</dd></div>
        <div hidden id="private"><dt>Hidden</dt></div>
        <div id="private-2"><dt aria-hidden="true">Hidden</dt></div>
        <div id="bad id"><dt>Unsafe</dt></div></dl>
        <details><dl class="poker-glossary"><div id="answer"><dt>Answer</dt></div></dl></details>
        <dl><div id="other"><dt>Other</dt></div></dl></main>"""
        self.assertEqual(search_sections.headings(doc), [['table', 'Seats']])
        self.assertEqual(search_sections.headings(doc, glossary_terms=True),
                         [['table', 'Seats'], ['button', 'BTN / button']])
        with self.assertRaises(ValueError):
            search_sections.headings(doc.replace('id="button"', 'id="table"'), glossary_terms=True)

    def test_safe_data_cannot_break_out_of_the_json_element(self):
        p={'id':'example','path':'/notes/example/','note':True}
        text='</script><script>alert(1)</script>&'
        from html import escape
        outputs={search_sections.PAGE:'<main>Search</main>',Path('notes/example/index.html'):'<main><h2 id="safe">'+escape(text)+'</h2></main>'}
        rendered=search_sections.apply(outputs,[p])[search_sections.PAGE]
        self.assertNotIn(text,rendered)
        self.assertEqual(len(Page(rendered).tags('script')),1)
        payload=re.search(r'id="find-section-data">(.*?)</script>',rendered)[1]
        self.assertEqual(json.loads(payload)['pages']['notes']['example/'],['safe',text])
        with self.assertRaises(ValueError):search_sections.apply(outputs,[p])

    def test_real_missed_queries_ranking_and_section_specificity(self):
        rows=[dict(r,subjects=' '.join(r['interests']),sections=self.index[r['path']]) for r in site_find.entries(ROOT,self.pages)]
        # Compare with the actual pre-section-search script. Reversing patches
        # from today's script can produce invalid historical JavaScript after
        # an intentional later change, such as the public identity search.
        old=subprocess.check_output(['git','show',self.baseline['commit']+':assets/site-find.js'],cwd=ROOT).decode()
        self.assertEqual(sha256(old.encode()).hexdigest(),self.baseline['files']['assets/site-find.js'])
        code=r'''
const assert=require('node:assert/strict'),vm=require('node:vm');
const {rows,old}=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
const current=require('./assets/site-find.js');const context={module:{exports:{}}};vm.runInNewContext(old,context);
const cases=[['recovery','/living-well/find-the-document-you-need/','part-5'],['bounded job','/notes/keep-the-judgment/','delegate-a-bounded-job'],['commitments','/technology/check-ai-answers/','review-writing'],['manageable shape','/creative/','creative-brief-title'],['practical needs','/poker/poker-rules-and-fair-play/','access-and-support']];
for(const [query,path,anchor] of cases){const r=rows.find(r=>r.path===path);assert.equal(context.module.exports.score(r,query),-1,path);assert(current.score(r,query)>=0,path);assert(current.matchingSections(r,query).some(s=>s[0]===anchor),path);}
const r={title:'Guide',description:'',subjects:'',sections:[['a','Alpha'],['b','Beta']]};
assert.equal(current.score(r,'alpha beta'),-1);assert.equal(current.matchingSections(r,'').length,0);
assert(current.score({...r,title:'Alpha'},'alpha')>current.score(r,'alpha'));
assert.equal(current.matchingSections({...r,sections:[1,2,3,4].map(i=>['s'+i,'Alpha '+i])},'alpha').length,3);
assert.equal(current.score(r,'???'),-1);assert.equal(current.score(r,'the and'),-1);
assert.equal(current.score({...r,sections:[['chair','A chair']]},'AI'),-1);
assert(current.score({...r,sections:[['cafe','Café recovery']]},'cafe recov')>=0);
'''
        run=subprocess.run(['node','-e',code],cwd=ROOT,input=json.dumps({'rows':rows,'old':old}),text=True,capture_output=True)
        self.assertEqual(run.returncode,0,run.stderr)

    def test_adapter_cannot_hide_unreviewed_search_code_or_index_changes(self):
        for path,old,new in [('assets/site-find.js','const stops =','const surprise = 1; const stops ='),('assets/site-find.css','.find-intro {','.find-intro { color: red;'),('_source/find.html','Across the site','Unexpected heading'),('find/index.html','Keep access and recovery simple','Unreviewed section label'),('assets/site.css','scroll-padding-top: 180px','scroll-padding-top: 181px'),('assets/site-core.css','scroll-padding-top: 180px','scroll-padding-top: 181px'),('about/index.html','<body','<!-- unreviewed --><body')]:
            data=(ROOT/path).read_text();modified=data.replace(old,new,1)
            self.assertNotEqual(data,modified,path)
            self.assertNotEqual(history.before(path,data),history.before(path,modified),path)
        self.assertEqual(history.before('about/index.html','unchanged'),'unchanged')

if __name__=='__main__':unittest.main()
