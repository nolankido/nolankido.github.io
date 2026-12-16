"""Mobile-first entry to the existing, bounded homepage evidence path."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import build
import check_live
from reviewed_release import read as reviewed_bytes
import turn39_home_shortcut_history as history

PARENT = history.PARENT
RELEASE = "7090b4fb62954772a470f6305663eca1ea225cbd"
NAV = re.compile(r'<nav class="link-row identity-actions"[^>]*>.*?</nav>', re.S)
SHORTCUT = '<a class="text-link" href="#home-proof-title">Check the evidence <span aria-hidden="true">→</span></a>'
NAV_LINKS = ['/poker/', '/technology/', '/ai-in-real-life/']
STORY_NAV = re.compile(r'<nav class="link-row story-sources"[^>]*>.*?</nav>', re.S)


def errors(page: str) -> list[str]:
    issues = []
    navs = NAV.findall(page)
    if len(navs) != 1:
        return ['missing or duplicate homepage hero navigation']
    nav = navs[0]
    links = re.findall(r'<a\b[^>]*href="([^"]+)"', nav)
    if links != NAV_LINKS:
        issues.append('unexpected hero navigation order or target')
    sources = STORY_NAV.findall(page)
    if len(sources) != 1 or sources[0].count(SHORTCUT) != 1 or page.count(SHORTCUT) != 1:
        issues.append('missing or duplicated story navigation')
    elif not page.index(nav) < page.index(sources[0]) < page.index('aria-labelledby="home-proof-title"'):
        issues.append('missing, duplicate or mislabeled evidence shortcut')
    if page.count('id="home-proof-title"') != 1:
        issues.append('unresolved or duplicate evidence fragment')
    if 'class="section folio-row identity-selection home-proof"' not in page:
        issues.append('shortcut does not lead to its existing evidence section')
    if nav.count('<script') or nav.count('onclick='):
        issues.append('non-native hero navigation')
    if page.find('id="home-proof-title"') >= 0 and page.index(navs[0]) > page.index('id="home-proof-title"'):
        issues.append('evidence shortcut appears after its destination')
    return issues


class HomepageEvidenceShortcutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / '_source/home.html').read_text(encoding='utf-8')
        cls.page = (ROOT / 'index.html').read_text(encoding='utf-8')

    def test_story_links_follow_the_hero_and_reach_real_evidence(self):
        for text in (self.source, self.page):
            with self.subTest(output=text[:30]):
                self.assertEqual(errors(text), [])
                nav = NAV.search(text).group()
                self.assertIn('aria-label="Explore Nolan Kido', nav)
                self.assertIn('class="button"', nav)
        self.assertEqual(NAV.search(self.source).group(), NAV.search(self.page).group())

    def test_one_exact_insertion_preserves_all_existing_homepage_content(self):
        for name in ('_source/home.html', 'index.html'):
            with self.subTest(file=name):
                old_hash, new_hash = history.records()['files'][name]
                current = reviewed_bytes(RELEASE, name, new_hash).decode('utf-8')
                previous = reviewed_bytes(PARENT, name, old_hash)
                self.assertEqual(current.count(SHORTCUT), 1)
                self.assertEqual(current.replace(SHORTCUT, '', 1).encode('utf-8'), previous)

    def test_build_and_published_byte_inventory_agree(self):
        self.assertEqual(build.build_outputs()[Path('index.html')], self.page)
        self.assertEqual(check_live.targets()['/'], (200, self.page.encode('utf-8')))
        self.assertEqual(self.page.count('rel="canonical" href="https://nolankido.com/"'), 1)
        self.assertEqual(self.page.count('"@type": "WebPage"'), 1)

    def test_native_44_pixel_tap_target_and_no_scripting(self):
        css = (ROOT / 'assets/site-core.css').read_text(encoding='utf-8')
        self.assertIn('.text-link, .button { display: inline-flex;', css)
        self.assertIn('min-height: 44px', css)
        self.assertNotIn('<script', NAV.search(self.page).group())
        self.assertNotIn('tabindex=', NAV.search(self.page).group())

    def test_bad_targets_placement_and_labels_fail_closed(self):
        for mutated in (
            self.page.replace(SHORTCUT, '', 1),
            self.page.replace('#home-proof-title">Check', '#unverified-evidence">Check', 1),
            self.page.replace('Check the evidence', 'Click here', 1),
            self.page.replace(SHORTCUT, SHORTCUT + SHORTCUT, 1),
            self.page.replace('id="home-proof-title"', 'id="missing-proof-title"', 1),
            self.page.replace(SHORTCUT, '', 1).replace('</nav>', SHORTCUT + '</nav>', 1),
        ):
            with self.subTest(sample=mutated[:50]):
                self.assertTrue(errors(mutated))


class HomepageEvidenceShortcutHistoryTests(unittest.TestCase):
    def test_only_exact_reviewed_revisions_rewind(self):
        for name, (old_hash, new_hash) in history.records()['files'].items():
            with self.subTest(path=name):
                release = reviewed_bytes(RELEASE, name, new_hash)
                previous = reviewed_bytes(PARENT, name, old_hash)
                self.assertEqual(history.before(name, release), previous)
                self.assertEqual(history.before(ROOT / name, release.decode()), previous.decode())

    def test_unrecognized_modifications_are_never_hidden(self):
        for name in history.records()['files']:
            now = (ROOT / name).read_bytes()
            self.assertEqual(history.before(name, now + b'ALTERED'), now + b'ALTERED')
            self.assertEqual(history.before('other/' + name, now), now)


if __name__ == '__main__':
    unittest.main()
