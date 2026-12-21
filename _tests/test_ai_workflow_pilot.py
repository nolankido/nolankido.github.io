"""Public contract for the bounded AI-workflow pilot and offline example."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / 'technology/ai-workflow-pilot/index.html'
ROUTE = '/technology/ai-workflow-pilot/'
SCRIPT = ROOT / 'downloads/ai-workflow-pilot-audit.py'
EXAMPLE = ROOT / 'downloads/ai-workflow-pilot-example.csv'
BLANK = ROOT / 'downloads/ai-workflow-pilot-blank.csv'


class AIWorkflowPilotTests(unittest.TestCase):
    def test_private_timer_audit(self):
        import tempfile
        script = ROOT / 'downloads/everyday-task-audit.py'
        page = (ROOT / 'technology/ai-time-savings/index.html').read_text()
        self.assertIn('0 matched human pairs cleared for publication', page)
        self.assertIn('href="/downloads/everyday-task-audit.py"', page)
        header = 'order,task,method,prep_s,draft_s,review_s,repair_s,total_s,quality'
        self.assertIn(header, (ROOT / 'downloads/everyday-task-pilot.html').read_text())
        data = '\n'.join([header, '1,A,Manual,1,6,2,1,10,accepted',
                          '2,B,AI,1,2,1,0,4,accepted',
                          '3,A,AI,1,2,1,1,5,accepted',
                          '4,B,Manual,1,4,2,1,8,accepted'])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'timer.csv'
            def run(text, code, setup='8'):
                path.write_text(text)
                result = subprocess.run([sys.executable, str(script), str(path),
                                         '--setup', setup, '--upkeep', '2'],
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code:
                    self.assertNotIn('manual minus AI', result.stdout)
                return result.stdout
            self.assertIn('manual minus AI -1.000 s', run(data, 0))
            self.assertIn('rejected | recorded stages 10.000 s',
                          run(data.replace('accepted', 'rejected', 1), 1))
            self.assertIn('PENDING', run(data.replace('2,1,10,accepted', '2,,,incomplete'), 1))
            run(data.replace('B,AI', 'B,Manual'), 2)
            run(data.replace('10,accepted', '11,accepted'), 2)
            run(data, 2, '-1')
            run(data, 2, 'NaN')

    def test_public_page_metadata_and_discovery(self):
        pages = json.loads((ROOT / '_source/pages.json').read_text(encoding='utf-8'))
        matches = [p for p in pages if p['path'] == ROUTE or p['id'] == 'ai-workflow-pilot']
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]['date'], '2026-11-13')
        self.assertTrue(matches[0]['worked_guide'])
        self.assertFalse(matches[0].get('noindex'))
        html = PAGE.read_text(encoding='utf-8')
        self.assertIn('href="https://nolankido.com/technology/ai-workflow-pilot/"', html)
        self.assertIn('<h1 class="page-title">How to test an AI workflow before adopting it.</h1>', html)
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        article = json.loads(match.group(1))
        self.assertEqual(article['@type'], 'Article')
        self.assertEqual(article['datePublished'], '2026-11-13')
        self.assertIn('href="/assets/visibility-projects.css?v=', html)
        self.assertNotIn('\u2014', html)
        for anchor in ('pilot-answer', 'pilot-recorded-gap', 'pilot-protocol', 'pilot-example',
                       'pilot-kit', 'pilot-decision'):
            with self.subTest(anchor=anchor):
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
        root = ET.fromstring((ROOT / 'sitemap.xml').read_text(encoding='utf-8'))
        namespace = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
        sitemap_hits = [entry for entry in root.findall(namespace + 'url')
                        if entry.findtext(namespace + 'loc') == 'https://nolankido.com' + ROUTE]
        self.assertEqual(len(sitemap_hits), 1)
        self.assertEqual(sitemap_hits[0].findtext(namespace + 'lastmod'), '2026-12-18')
        self.assertIn(ROUTE, (ROOT / 'find/index.html').read_text(encoding='utf-8'))
        self.assertIn(ROUTE, (ROOT / 'technology/feed.xml').read_text(encoding='utf-8'))

    def test_print_shop_trial_separates_stock_from_authority(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("How to Run a Small Business AI Pilot | Nolan Kido", html)
        self.assertIn('"dateModified": "2026-12-18"', html)
        self.assertEqual(html.count('id="pilot-print-shop"'), 1)
        protocol = html.split('id="pilot-protocol"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="#pilot-example"', protocol)
        trial = protocol.split('id="pilot-print-shop"', 1)[1]
        question, answer = trial.split('<details class="worked-example">', 1)
        for fact in ("Fictional practice run", "120 printed cards", "90 blank cards",
                     "150 blank cards", "No approval has been given", "Do not contact"):
            self.assertIn(fact, question)
        for check in ("A is short by 30", "B has 30 to spare",
                      "Stop if any draft promises Friday pickup", "one row for A and one for B",
                      'href="/downloads/ai-workflow-pilot-blank.csv" download',
                      "six timing examples below are a separate exercise"):
            self.assertIn(check, answer)

    def test_worked_example_and_evidence_limits(self):
        source = (ROOT / '_source/technology/ai-workflow-pilot.html').read_text(encoding='utf-8')
        for token in ('fictional', 'a report that my clients adopted AI', 'quality',
                      '139 minutes', '112 minutes', '172 minutes',
                      'NIST', '/technology/local-ai-test-record/',
                      '/downloads/ai-workflow-pilot-blank.csv',
                      '/downloads/ai-workflow-pilot-example.csv',
                      '/downloads/ai-workflow-pilot-audit.py'):
            with self.subTest(token=token):
                self.assertIn(token.lower(), source.lower())
        self.assertNotIn('\u2014', source)
        for route in ('_source/technology/home.html', '_source/technology/ai-time-savings.html',
                      '_source/projects.html'):
            with self.subTest(route=route):
                self.assertIn(ROUTE, (ROOT / route).read_text(encoding='utf-8'))

    def test_downloaded_inputs_are_anonymous_and_match_article(self):
        self.assertTrue(BLANK.is_file())
        with BLANK.open(encoding='utf-8', newline='') as handle:
            self.assertEqual(len(list(csv.DictReader(handle))), 0)
        with EXAMPLE.open(encoding='utf-8', newline='') as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 6)
        self.assertEqual([row['case_id'] for row in rows], ['P01', 'P02', 'P03', 'P04', 'P05', 'P06'])
        self.assertEqual([row['quality_status'] for row in rows].count('rejected'), 1)
        self.assertEqual(sum(int(row['manual_minutes']) for row in rows), 139)
        self.assertEqual(sum(sum(int(row[field]) for field in
                                 ('ai_preparation_minutes', 'ai_review_minutes', 'ai_repair_minutes'))
                             for row in rows), 112)

    def test_checker_reproduces_totals_and_rejects_bad_input(self):
        checks = [
            ([sys.executable, str(SCRIPT), '--self-test'], 0, 'six invalid-input controls'),
            ([sys.executable, str(SCRIPT), '--input', str(EXAMPLE), '--setup-minutes', '45',
              '--upkeep-minutes', '15'], 0, 'Quality gate: NOT MET'),
            ([sys.executable, str(SCRIPT), '--input', str(EXAMPLE), '--setup-minutes', '45'], 2,
             '--upkeep-minutes'),
        ]
        for command, expected_code, expected_text in checks:
            with self.subTest(command=command):
                result = subprocess.run(command, check=False, capture_output=True, text=True,
                                        cwd=ROOT, timeout=20)
                self.assertEqual(result.returncode, expected_code, result.stderr)
                self.assertIn(expected_text, result.stdout + result.stderr)
                if '--input' in command and '--upkeep-minutes' in command:
                    self.assertIn('Manual task total: 139.00 min', result.stdout)
                    self.assertIn('Assisted total: 172.00 min', result.stdout)
                    self.assertIn('Time difference (manual minus assisted): -33.00 min', result.stdout)


if __name__ == '__main__':
    unittest.main()
