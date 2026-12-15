"""Shared topic hierarchy and small, honest subject destinations."""
from html.parser import HTMLParser
from pathlib import Path
import json
import sys
import re
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import build
import check_live
import subprocess

def before_project_cases(path):
    # The project-case release rewrote both introductions. Keep checking the
    # actual previous wording at its source instead of undoing later edits.
    return subprocess.check_output(
        ['git', 'show', '2aae4923318c0028d98266d78f6e4aabea295387:' + path],
        cwd=ROOT, text=True)


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.destinations = []
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'a' and 'destination-action' in values.get('class', '').split():
            self.destinations.append(values['href'])

class GatewayTests(unittest.TestCase):
    def test_four_real_destinations_in_reading_order(self):
        outputs = build.build_outputs()
        home = outputs[Path('index.html')]
        self.assertEqual(Links(home).destinations, ['/technology/', '/living-well/', '/poker/', '/creative/'])
        self.assertIn('AI Works, Human Decides', home)
        self.assertNotIn('destination-notes', home)
        for route in Links(home).destinations:
            self.assertIn(build.output_path(route), outputs)
            self.assertIn(route, check_live.targets())
        self.assertIn('/notes/', home)

    def test_shared_navigation_keeps_the_same_hierarchy(self):
        outputs = build.build_outputs()
        for path, html in outputs.items():
            if path.suffix != '.html':
                continue
            nav = html.split('<ul class="nav-links">')[1].split('</ul>')[0]
            with self.subTest(path=str(path)):
                self.assertEqual(re.findall(r'href="([^"]+)"', nav), [
                    '/poker/', '/technology/', '/ai-in-real-life/', '/projects/', '/books/', '/about/'
                ])
                self.assertIn('Creative Work</a>', html.split('aria-label="Footer navigation"')[1])
                self.assertNotIn('/notes/', nav)
        for section in ['poker', 'technology', 'ai-in-real-life', 'projects', 'about']:
            self.assertIn('href="/' + section + '/" aria-current="page"', outputs[Path(section + '/index.html')])

    def test_new_overviews_describe_actual_scope(self):
        outputs = build.build_outputs()
        technology = outputs[Path('technology/index.html')]
        creative = outputs[Path('creative/index.html')]
        # Check historical wording separately from the current overview links.
        self.assertIn('Build a brief for one task', before_project_cases('technology/index.html'))
        self.assertIn('Build a clearer AI task brief.', technology)
        self.assertIn('href="/technology/task-brief/"', technology)
        self.assertIn('/notes/trustworthy-tools/', technology)
        self.assertIn('/resources/#tool-trust-check', technology)
        self.assertIn('Start with one person and one thing worth sharing.', before_project_cases('creative/index.html'))
        self.assertIn('Make an idea connect.', creative)
        self.assertIn('href="#creative-work">Explore selected work', creative)
        self.assertIn('href="#creative-brief">Plan a small creative piece', creative)
        self.assertIn('href="/downloads/creative-brief.txt" download', creative)
        self.assertIn('/notes/generous-explanations/', creative)
        self.assertIn('/notes/finishing-is-a-decision/', creative)
        for page in [technology, creative]:
            for unsupported in ['<iframe', 'coming soon', 'Join the waitlist', '<form']:
                self.assertNotIn(unsupported, page)
        notes = [p for p in json.loads((ROOT / '_source/pages.json').read_text()) if p.get('note')]
        self.assertEqual(len(notes), 6)
        self.assertIn('keep-the-judgment', {p['id'] for p in notes})

if __name__ == '__main__':
    unittest.main(verbosity=2)
