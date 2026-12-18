"""Independent checks for the first-session examples and lossless site integration."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json,re,subprocess,sys,unittest
import html5lib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import build,check_live,search_sections,site_find
import getting_started_history as history
from release_snapshot import git_archive_files, published_snapshot
from test_viewer_guides import best
ROUTE='/poker/getting-started/'
GETTING_STARTED_RELEASE = 'df1b98f7dcbff53066b88349a93db08e92a69c85'
# The recorded reversal also includes the two subsequent comic releases.
GETTING_STARTED_LEDGER = '0879bc632d57ac8591206dbe7ff6c99bac96b62f'

class GettingStartedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs=build.build_outputs();cls.pages=build.public_pages()
        cls.html=cls.outputs[build.output_path(ROUTE)]
        cls.doc=html5lib.parse(cls.html,namespaceHTMLElements=False)
        cls.main=next(cls.doc.iter('main'));cls.text=' '.join(cls.main.itertext())
        cls.baseline=json.loads((ROOT/'_tests/getting-started-baseline.json').read_text())

    def test_exact_predecessor_and_unreviewed_mutation_guards(self):
        b=self.baseline
        self.assertEqual((b['commit'],len(b['pages']),len(b['outputs']),len(b['files'])),('5993b164a2f7972744cd733332041f1b07edd029',185,212,432))
        pages, outputs = published_snapshot(GETTING_STARTED_LEDGER)
        self.assertEqual(history.pages(pages),b['pages'])
        original=history.release_outputs(outputs);self.assertEqual(set(map(str,original)),set(b['outputs']))
        for p,v in original.items():self.assertEqual(sha256(v.encode()).hexdigest(),b['outputs'][str(p)],str(p))
        expected = {**b['files'], **b['extras']}
        archived = git_archive_files(GETTING_STARTED_LEDGER, expected)
        for path, digest in expected.items():
            self.assertEqual(sha256(history.before_release(path, archived[path])).hexdigest(), digest, path)
        records=deepcopy(pages);next(p for p in records if p['path']==ROUTE)['description']='Unreviewed promise'
        self.assertNotEqual(history.pages(records),b['pages'])
        guide = build.output_path(ROUTE)
        changed = outputs[guide].replace('63 BB', '99 BB')
        self.assertNotEqual(changed, outputs[guide])
        self.assertEqual(history.release_outputs({guide: changed})[guide], changed)
        for path in ['assets/site-find.js','_scripts/search_sections.py','poker/no-limit-holdem-guide/index.html','find/index.html','_reports/search-audit.json']:
            raw = archived[path] if path in archived else outputs[Path(path)].encode()
            bad = raw + b'Unreviewed'
            self.assertEqual(history.before_release(path,bad),bad)
            self.assertNotEqual(history.before_release(path,raw),history.before_release(path,bad))

    def test_hand_comparisons_use_the_best_five_and_first_different_kicker(self):
        cases=[('Ad 9d','Ah 7h','As Jd 8c 4h 2s',(1,14,11,9,8),(1,14,11,8,7)),
               ('8s 7s','6c 5c','Ks Kd Qc Qh Ac',(2,13,12,14),(2,13,12,14)),
               ('As Ks','Kc Qc','Kd 8c 3h 6s 2d',(1,13,14,8,6),(1,13,12,8,6)),
               ('Ks Jc','Ad 8h','Qd Qh 9s 5c 2d',(1,12,13,11,9),(1,12,14,9,8))]
        for h,o,b,a,c in cases:
            self.assertEqual(len(set((h+' '+o+' '+b).split())),9)
            self.assertEqual(best((h+' '+b).split()),a);self.assertEqual(best((o+' '+b).split()),c)
        self.assertIn('The next comparison is nine against eight',self.text)
        self.assertIn('You stop at the first difference',self.text)
        self.assertNotIn('beats Morgan’s seven',self.text)

    def test_counted_hand_side_pots_raise_increments_and_costs_conserve_money(self):
        pot=F(3)+F(1,2)+F(5,2)+1;self.assertEqual(pot,7)
        pot+=2*4;self.assertEqual(pot,15);pot+=2*10;self.assertEqual(pot,35)
        investment=3+4+10;self.assertEqual(investment,17);self.assertEqual(100-investment+pot,118)
        contributions=[40,100,150];main=3*min(contributions);side=2*(100-40);uncalled=150-100
        self.assertEqual((main,side,uncalled),(120,120,50));self.assertEqual(main+side+uncalled,sum(contributions))
        self.assertEqual(main+side,240)
        increment=55-20;self.assertEqual((increment,55+increment,90+increment),(35,90,125))
        self.assertLess(35-20,20)
        self.assertEqual((2*110,2*110+15+10,2*200),(220,245,400))
        self.assertEqual((2*55,2*55+12+8),(110,130));self.assertEqual(F(126,2),63)
        for value in ['$118','net gain of $18','$240, not $290','$245','63 BB','110','130']:
            self.assertIn(value,self.text)

    def test_call_prices_and_draw_probability_are_independently_correct(self):
        self.assertEqual(F(20,60+20+20),F(1,5));self.assertEqual(F(1,4)*100-20,5)
        self.assertEqual(F(12,48+12+12),F(1,6));self.assertEqual(F(1,5)*72-12,F(12,5))
        probability=1-F(38,47)*F(37,46)
        hit=sum(any(c<9 for c in pair) for pair in combinations(range(47),2))
        self.assertEqual(probability,F(hit,1081));self.assertAlmostEqual(float(probability),.3496762,places=6)
        self.assertAlmostEqual(float(F(9,47)),.1914894,places=6)
        self.assertAlmostEqual(float(F(9,46)),.1956522,places=6)
        self.assertIn('after a non-club turn',self.text)
        self.assertIn('an opponent’s known cards or information in their actions could change',self.text)
        self.assertIn('16.67%',self.text);self.assertIn('+$2.40',self.text)

    def test_spending_limit_exercise_separates_total_cost_from_the_entry_limit(self):
        start_table = next(self.main.iter('table'))
        start_links = {link.get('href') for link in start_table.iter('a')}
        self.assertIn('#cost-check', start_links)
        self.assertIn('/poker/first-live-tournament/#first-event-plan', start_links)
        exercise = next(section for section in self.main.iter('section')
                        if section.get('aria-labelledby') == 'cost-check')
        setup, retry = [p.text for p in exercise.findall('p')]
        entry, travel, food, cap = map(int, re.findall(r'\$(\d+)', setup))
        changed_travel = int(re.search(r'travel at \$(\d+)', retry)[1])
        details = exercise.find('details')
        self.assertNotIn('open', details.attrib)
        rows = details.findall('div/ul/li')
        self.assertEqual(len(rows), 2)
        for row, travel_cost in zip(rows, (travel, changed_travel)):
            totals = [entry * count + travel_cost + food for count in (1, 2)]
            self.assertEqual([tag.text for tag in row.findall('strong')][1:],
                             [f'${total}' for total in totals])
        over_cap = 2 * entry + travel + food - cap
        self.assertGreater(over_cap, 0)
        self.assertIn(f'${over_cap} over the cap', ''.join(rows[0].itertext()))
        self.assertEqual(2 * entry + changed_travel + food, cap)
        self.assertIn('exactly at the cap', ''.join(rows[1].itertext()))
        self.assertIn('Your one-entry limit still applies', ''.join(details.itertext()))
        self.assertIn('#checklist', [link.get('href') for link in details.iter('a')])
        worksheet = (ROOT / 'downloads/poker-first-session.md').read_text()
        self.assertIn('My whole-outing spending cap', worksheet)
        self.assertIn('Amount left under the cap after subtracting the planned total', worksheet)

    def test_all_old_heading_destinations_and_labels_survive_within_original_budget(self):
        pages, outputs = published_snapshot(GETTING_STARTED_RELEASE)
        published = search_sections.index(outputs, pages)
        previous = search_sections.index(history.release_outputs(outputs), self.baseline['pages'])
        previous['/poker/library/']=[[a,label.replace('56 free guides','57 free guides')] for a,label in previous['/poker/library/']]
        self.assertEqual({path: headings for path, headings in published.items() if path != ROUTE}, previous)
        archived_raw = re.search(r'id="find-section-data">(.*?)</script>', outputs[search_sections.PAGE], re.S)[1]
        self.assertLess(len(archived_raw.encode()), 60000)

    def test_current_find_index_decodes_section_links_and_ranks_the_first_session_guide(self):
        canonical = search_sections.index(self.outputs, self.pages, ROOT)
        raw=re.search(r'id="find-section-data">(.*?)</script>',self.outputs[search_sections.PAGE],re.S)[1]
        code=r'''const assert=require('node:assert/strict'),s=require('./assets/site-find.js');
const d=JSON.parse(require('node:fs').readFileSync(0,'utf8'));
assert(s.score(d.entry,'beginner poker')>=1000);
assert.deepEqual(JSON.parse(JSON.stringify(s.decodeSections(d.packed))),d.canonical);
assert.deepEqual(JSON.parse(JSON.stringify(s.decodeSections({version:2,pages:{'/poker/':['safe','Old label']}}))),{'/poker/':[['safe','Old label']]});
for(const bad of [null,{}, {version:99,pages:{}},{version:3,pages:[]},{version:3,pages:{'https://evil':{'':['safe','x']}}},{version:3,pages:{poker:{'../':['safe','x']}}},{version:3,pages:{poker:{'x?y/':['safe','x']}}}])assert.equal(Object.keys(s.decodeSections(bad)).length,0);
assert.deepEqual(JSON.parse(JSON.stringify(s.decodeSections({version:3,pages:{poker:{'':['bad id','x','safe','</script><img src=x>']}}}))),{'/poker/':[['safe','</script><img src=x>']]});
assert.equal(Object.keys(s.decodeSections({version:3,pages:{poker:{'':['odd']}}})).length,0);
assert.equal(Object.getPrototypeOf(s.decodeSections(d.packed)),null);
'''
        entry=next(e for e in site_find.entries(ROOT,self.pages) if e['path']==ROUTE)
        entry.update(subjects=' '.join(entry['interests']),searchTitle=entry['search_title'],sections=canonical[ROUTE])
        run=subprocess.run(['node','-e',code],cwd=ROOT,input=json.dumps({'packed':json.loads(raw),'canonical':canonical,'entry':entry}),text=True,capture_output=True)
        self.assertEqual(run.returncode,0,run.stderr)

    def test_learning_routes_native_explanations_source_scope_and_private_sheet(self):
        arrivals=['/poker/','/poker/topics/learn/','/poker/topics/cash-games/','/poker/topics/tournaments/','/poker/topics/study/','/poker/library/','/poker/free-poker-learning-path/','/poker/start-here/','/poker/no-limit-holdem-guide/','/poker/first-live-cash-game/','/poker/first-live-tournament/','/poker/comics/','/notes/','/find/','/poker/find/']
        for route in arrivals:self.assertIn(ROUTE,self.outputs[build.output_path(route)],route)
        for p in ['writing.xml','poker/feed.xml','sitemap.xml']:self.assertIn('https://nolankido.com'+ROUTE,self.outputs[Path(p)])
        self.assertEqual(len(search_sections.headings(self.html)),16)
        questions=[e for e in self.main.iter('section') if e.get('class')=='session-check'];self.assertEqual(len(questions),5)
        for question in questions:
            details=next(question.iter('details'));self.assertNotIn('open',details.attrib)
            self.assertGreater(len(list(details.iter('a'))),0)
        self.assertEqual(len(list(self.main.iter('table'))),2)
        stages=next(e for e in self.main.iter('ol') if e.get('class')=='session-stages')
        self.assertEqual(len(list(stages)),4)
        for stage in stages:
            self.assertIn('Explain a fresh situation:', ''.join(stage.itertext()))
            self.assertEqual(len(list(stage.iter('a'))),1)
        sources=[e for e in self.main.iter('li') if e.get('id','').startswith('source-')];self.assertEqual(len(sources),13)
        self.assertIn('Saying only “raise” is not permission to add chips',self.text)
        self.assertIn('not validated standards of readiness or profitability',self.text)
        self.assertIn('They have not been validated as a teaching curriculum with actual beginners',self.text)
        self.assertNotIn('Correctly rank 20',self.text)
        self.assertNotRegex(self.html,r'|```|'+chr(8212)+r'|<form|<input|<textarea|<iframe')
        targets = check_live.targets()
        self.assertEqual(targets[ROUTE], (200, self.html.encode()))
        for asset in ('assets/poker-session.css', 'downloads/poker-first-session.md'):
            self.assertEqual(targets['/' + asset], (200, (ROOT / asset).read_bytes()))
        worksheet=(ROOT/'downloads/poker-first-session.md').read_text()
        for value in ['zero is valid','No answers are submitted','Facts I cannot remember','not a validated readiness test']:
            self.assertIn(value,worksheet)

if __name__=='__main__':unittest.main()
