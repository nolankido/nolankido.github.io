"""Course assets must be active, reviewed head declarations, not just URLs."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_release_audit as audit

CSS = '/assets/poker-foundations-progress.css?v=111111111111'
JS = '/assets/poker-foundations-progress.js?v=222222222222'
STYLE = '<link rel="stylesheet" href="'+CSS+'">'
SCRIPT = '<script defer src="'+JS+'"></script>'
ASSETS = [('style', CSS, False), ('script', JS, True)]
FRAGMENT = '<section id="pf-l01" data-lesson-id="L01"><h2 id="pf-l01-title">Lesson</h2></section>'
HTML = '<html><head>'+STYLE+SCRIPT+'</head><body>'+FRAGMENT+'</body></html>'

# All these mutations previously passed with exactly the same asset tuple inventory.
SCRIPT_ATTRIBUTES = ('type="application/json"', 'type="text/plain"', 'nomodule',
                     'async', 'integrity="sha256-invalid"', 'src="/wrong.js"',
                     'defer')
STYLE_ATTRIBUTES = ('media="print"', 'disabled', 'type="text/plain"',
                    'integrity="sha256-invalid"', 'href="/wrong.css"',
                    'rel="alternate"')


def mutations():
    for attr in SCRIPT_ATTRIBUTES:
        yield 'script '+attr, HTML.replace('<script defer', '<script '+attr+' defer')
    for attr in STYLE_ATTRIBUTES:
        yield 'style '+attr, HTML.replace('<link rel=', '<link '+attr+' rel=')
    for name, declaration in (('script', SCRIPT), ('style', STYLE)):
        yield name+' moved to body', HTML.replace(declaration, '').replace('</body>', declaration+'</body>')
    yield 'extra preload', HTML.replace('</head>', '<link rel="preload" href="'+CSS+'" as="style"></head>')
    yield 'extra masked script', HTML.replace('</head>', '<script src="'+JS+'" src="/wrong.js"></script></head>')
    yield 'extra masked link', HTML.replace('</head>', '<link href="'+CSS+'" href="/wrong.css" rel="preload"></head>')


class AssetContractTests(unittest.TestCase):
    def check(self, html=HTML, assets=ASSETS):
        return audit.inspect_page(html, {'L01':FRAGMENT}, assets)

    def test_reviewed_head_declarations_pass(self):
        self.assertEqual(self.check()['status'], 'pass')
        self.assertEqual(self.check()['courseAssets'], 2)
        # Attribute order and quoting are immaterial to the reviewed semantics.
        html = HTML.replace(SCRIPT, '<script src=\''+JS+'\' defer></script>')
        html = html.replace(STYLE, '<link href=\''+CSS+'\' rel="stylesheet">')
        self.assertEqual(self.check(html)['status'], 'pass')

    def test_all_previously_accepted_mutations_fail(self):
        cases = list(mutations())
        self.assertEqual(len(cases), 18)
        for label, html in cases:
            with self.subTest(label=label):
                result = self.check(html)
                self.assertEqual(result['status'], 'fail', result)
                self.assertTrue(any(x.startswith('expanded asset declaration must use reviewed head attributes:')
                                    for x in result['issues']), result)

    def test_unrelated_site_assets_are_outside_this_contract(self):
        html = HTML.replace('</head>', '<link rel="stylesheet" href="/styles.css" media="print">'
                            '<script type="application/json" src="/other.js"></script></head>')
        self.assertEqual(self.check(html)['status'], 'pass')

    def test_comment_and_inline_text_are_not_asset_declarations(self):
        html = HTML.replace('</head>', '<!--'+STYLE+SCRIPT+'-->'
                            '<script type="application/json">"'+CSS+'"</script></head>')
        self.assertEqual(self.check(html)['status'], 'pass')

    def test_unexpected_non_stylesheet_reference_on_legacy_route_fails(self):
        html = '<html><head><link rel="preload" href="'+CSS+'" as="style"></head><body></body></html>'
        result = audit.inspect_page(html, {}, [])
        self.assertEqual(result['status'], 'fail')
        self.assertTrue(any('reviewed head attributes' in x for x in result['issues']))

    def test_inactive_wrapper_still_fails(self):
        html = HTML.replace(SCRIPT, '<template>'+SCRIPT+'</template>')
        result = self.check(html)
        self.assertEqual(result['status'], 'fail')
        self.assertIn('expanded asset declared in unavailable context', result['issues'])


if __name__ == '__main__':
    unittest.main()
