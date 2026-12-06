"""Scoped T04 render and actual Node state tests. No network, site build or private records."""
from html.parser import HTMLParser
import json
import re
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_v2 as pf
import poker_foundations_progress as progress

LEGACY = json.loads((ROOT / '_tests/fixtures/pf-progress-v1-config.json').read_text(encoding='utf-8'))


class Elements(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class ExpandedProgressTests(unittest.TestCase):
    def setUp(self):
        self.stub = patch.dict(sys.modules, {'poker_progress': SimpleNamespace(config=lambda root: LEGACY)})
        self.stub.start()
        self.addCleanup(self.stub.stop)
        self.config = progress.configuration(ROOT)
        self.catalog, self.bank = pf.load(ROOT)

    def test_configuration_uses_stable_ids_and_actual_legacy_revision_fixture(self):
        self.assertEqual(len(self.config['lessons']), 30)
        self.assertEqual(self.config['legacy'], LEGACY)
        self.assertEqual([l['href'] for l in self.config['lessons'] if l['href']], ['/poker/first-decisions/#pf-l01','/poker/first-decisions/#pf-l02','/poker/first-flop-decisions/#pf-l03','/poker/first-flop-decisions/#pf-l04','/poker/turn-and-river-decisions/#pf-l05','/poker/starting-hand-decisions/#pf-l06','/poker/starting-hand-decisions/#pf-l07','/poker/first-decisions/#pf-l08','/poker/starting-hand-decisions/#pf-l09','/poker/turn-and-river-decisions/#pf-l10','/poker/starting-hand-decisions/#pf-l11','/poker/starting-hand-decisions/#pf-l12','/poker/ranges-for-beginners/#pf-l13','/poker/starting-hand-decisions/#pf-l14','/poker/betting-with-a-purpose/#pf-l15','/poker/first-flop-decisions/#pf-l16','/poker/first-flop-decisions/#pf-l17','/poker/first-flop-decisions/#pf-l18','/poker/turn-and-river-decisions/#pf-l19','/poker/betting-with-a-purpose/#pf-l20','/poker/first-flop-decisions/#pf-l21','/poker/turn-and-river-decisions/#pf-l22','/poker/betting-with-a-purpose/#pf-l23','/poker/betting-with-a-purpose/#pf-l24','/poker/ranges-for-beginners/#pf-l25','/poker/first-decisions/#pf-l26','/poker/first-decisions/#pf-l27','/poker/betting-with-a-purpose/#pf-l28','/poker/turn-and-river-decisions/#pf-l29','/poker/ranges-for-beginners/#pf-l30'])
        self.assertEqual([l['id'] for l in self.config['lessons']], [f'L{i:02}' for i in range(1,31)])

    def test_dashboard_native_links_no_unavailable_routes_or_automatic_marks(self):
        html = progress.dashboard(self.config)
        elements = Elements(html).elements
        links = [a['href'] for t,a in elements if t=='a' and 'href' in a]
        self.assertIn('/poker/first-decisions/#pf-l01', links)
        self.assertIn(pf.DESK, links)
        self.assertTrue(all(l['href'] in links for l in self.config['lessons'] if l['href']))
        self.assertIn('/poker/ranges-for-beginners/#pf-l30', links)
        self.assertEqual(len([a for t,a in elements if 'data-pf-module' in a]),6)
        self.assertTrue(all('hidden' in a for t,a in elements if 'data-pf-enhanced' in a))
        self.assertTrue(all('checked' not in a for t,a in elements if 'data-pf-remember' in a))
        self.assertFalse(any(t in {'script','form','iframe'} for t,a in elements))
        self.assertEqual(json.loads(next(a['data-pf-config'] for t,a in elements if 'data-pf-config' in a)), self.config)

    def test_pilot_panel_retains_legacy_and_feedback_and_no_old_false_copy(self):
        old = '<section class="course-first-pass"><h2 id="course-first-pass-title">Old lesson</h2></section>'
        candidate = progress.decorate_lesson({'path':'/poker/first-decisions/'}, old, ROOT, lambda values:'<span>'+ ' '.join(values) + '</span>')
        self.assertTrue(candidate.endswith(old))
        self.assertIn('data-pf-lesson="L01"', candidate)
        self.assertNotIn('Expanded-lesson completion is not saved yet.', candidate)
        self.assertIn('data-pf-action="complete"', candidate)
        self.assertIn('data-pf-confirm hidden', candidate)
        self.assertIn(progress.DASH, candidate)
        ids=[a['id'] for t,a in Elements(candidate).elements if 'id' in a]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(progress.decorate_lesson({'path':'/poker/no-limit-holdem-guide/'}, old, ROOT, lambda v:''),old)
        for route,ident in [('/poker/ranges-for-beginners/','L13'),('/poker/betting-with-a-purpose/','L15')]:
            added=progress.decorate_lesson({'path':route},old,ROOT,lambda v:'')
            self.assertTrue(added.endswith(old))
            self.assertIn(f'data-pf-lesson="{ident}"',added)
        candidate2=progress.decorate_lesson({'path':'/poker/starting-hand-decisions/'}, old, ROOT, lambda v:'')
        self.assertTrue(candidate2.endswith(old))
        self.assertTrue(all(f'data-pf-lesson="{ident}"' in candidate2 for ident in ['L06','L07','L09']))

    def test_all_six_page_batches_use_one_validated_snapshot_each(self):
        old = '<section class="course-first-pass"><h2 id="course-first-pass-title">Old lesson</h2></section>'
        lesson_ids, question_count = [], 0
        for route in sorted(pf.LEGACY):
            with self.subTest(route=route):
                selected = [l for l in self.catalog['lessons'] if l['canonicalPath']==route and l['status']=='pilot']
                with patch.object(pf,'load',wraps=pf.load) as load, patch.object(progress,'configuration',wraps=progress.configuration) as config:
                    candidate = progress.decorate_lesson({'path':route},old,ROOT,lambda v:'<span>'+' '.join(v)+'</span>')
                    load.assert_called_once_with(ROOT)
                    config.assert_called_once()
                    self.assertEqual(config.call_args.kwargs['catalog'],self.catalog)
                self.assertTrue(candidate.endswith(old))
                elements = Elements(candidate).elements
                panels = [a for t,a in elements if 'data-pf-lesson' in a]
                expected = [l['id'] for l in selected]
                self.assertEqual([a['data-pf-lesson'] for a in panels],expected)
                self.assertTrue(all(json.loads(a['data-pf-config'])==self.config for a in panels))
                self.assertEqual(candidate.count('Check your explanation'),sum(len(l['practiceIds']) for l in selected))
                ids = [a['id'] for t,a in elements if 'id' in a]
                self.assertEqual(len(ids),len(set(ids)))
                lesson_ids.extend(expected)
                question_count += candidate.count('Check your explanation')
        self.assertEqual(sorted(lesson_ids),[f'L{i:02}' for i in range(1,31)])
        self.assertEqual(question_count,300)

    def test_asset_scope_and_content_hashes(self):
        for route in [pf.HOME,*sorted(pf.LEGACY)]: 
            head=progress.head({'path':route},ROOT)
            self.assertRegex(head,r'poker-foundations-progress\.js\?v=[a-f0-9]{12}')
            self.assertRegex(head,r'poker-foundations-progress\.css\?v=[a-f0-9]{12}')
        for route in ['/poker/study/','/poker/no-limit-holdem-guide/','/']: 
            self.assertEqual(progress.head({'path':route},ROOT),'')

    def test_node_state_machine(self):
        run=subprocess.run(['node',str(ROOT/'_tests/test_poker_foundations_progress.cjs')],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertIn('35/35 progress tests passed',run.stdout)

class CurrentProgressIntegrationTests(unittest.TestCase):
    """The archived fixture and the actual current configuration are distinct inputs."""

    @staticmethod
    def desk_config(html):
        matches = re.findall(r'<script type="application/json" id="poker-progress-data">(.*?)</script>',
                             html, re.S)
        if len(matches) != 1:
            raise AssertionError('Expected one original Study Desk configuration')
        return json.loads(matches[0])

    def test_live_adapters_and_both_revision_contracts(self):
        import poker_progress
        from reviewed_release import read as reviewed_bytes
        # Preserve the actual prior published page rather than refresh the old fixture.
        archived_html = reviewed_bytes('d59e8ea3f978a47101913ce6d03d1be0f794fd40',
                                       'poker/study/index.html',
                                       'af6dd89c10e6c8eb954739a612147bf4407b2d35').decode('utf-8')
        archived = self.desk_config(archived_html)
        def projection(config):
            return {'revision':config['revision'],
                    'lessons':[{'id':l['id'],'title':l['title']} for l in config['lessons']],
                    'destinations':config['destinations']}
        self.assertEqual(projection(archived), LEGACY)
        # No patched legacy module or fixture substitution in this test.
        current = poker_progress.config(ROOT)
        self.assertEqual(self.desk_config(poker_progress.render(ROOT)), current)
        catalog, _ = pf.load(ROOT)
        expanded = progress.configuration(ROOT, catalog=catalog)
        self.assertEqual(expanded['legacy'], projection(current))
        self.assertEqual(len(expanded['lessons']), 30)
        for html in (progress.dashboard(expanded), *(progress.panel(expanded, l) for l in catalog['lessons'])):
            configs = [json.loads(a['data-pf-config']) for _,a in Elements(html).elements if 'data-pf-config' in a]
            self.assertEqual(configs, [expanded])
        self.assertIn('Notes from another course version are not migrated.', progress.dashboard(expanded))
        node = (
            "const fs=require('node:fs');"
            "const x=JSON.parse(fs.readFileSync(0,'utf8'));"
            "const verify=require('./_tests/pf_progress_revision_contract.cjs');"
            "console.log(JSON.stringify(verify(require('./assets/poker-progress.js'),"
            "require('./assets/poker-foundations-progress.js'),x.current,x.expanded,x.archived)));"
        )
        run = subprocess.run(['node','-e',node], cwd=ROOT, capture_output=True, text=True,
                             input=json.dumps({'current':current,'expanded':expanded,'archived':archived}),
                             timeout=30)
        self.assertEqual(run.returncode,0,run.stdout+run.stderr)
        self.assertEqual(json.loads(run.stdout),
                         {'currentCases':56,'archivedCases':56,
                          'staleCases':56 if archived['revision']!=current['revision'] else 0,
                          'invalidCases':8,'legacyWrites':0})


if __name__=='__main__':unittest.main()
