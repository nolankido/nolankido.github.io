"""Search readiness must describe the real site without manufacturing authority."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'_scripts'))
import build
import check_search
import entrypoints
import follow
import poker_content
import public_identity
import presentation
import search_visibility as search
from sitemap_contract import IMAGE, IMAGE_LOC, NS
import visibility_discovery_history
import turn12_cross_platform_history
from search_audit_fixture import complete_audit_fixture


class SearchVisibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = build.public_pages()
        cls.site = json.loads((ROOT/'_source/site.json').read_text())
        cls.report = check_search.audit(ROOT, cls.pages, cls.site['url'])
        cls.outputs = build.build_outputs()
        cls.presentation = presentation.load(ROOT, cls.pages)

    def test_entire_committed_site_passes_search_contract(self):
        self.assertEqual(self.report['errors'], [])
        self.assertEqual(self.report['status'], 'pass')
        self.assertEqual(self.report['pages'], len(self.pages))
        self.assertEqual(self.report, json.loads((ROOT/'_reports/search-audit.json').read_text()))
        self.assertEqual(self.report['unique_titles'], len(self.pages))
        self.assertEqual(self.report['unique_descriptions'], len(self.pages))
        self.assertEqual(self.report['breadcrumb_pages'], len(self.pages)-2)
        self.assertEqual(self.report['noindex_pages'], 5)

    def test_policy_is_an_explicit_copy_not_a_catalog_mutation(self):
        raw = [{'id':'home','path':'/'},{'id':'find','path':'/find/'},
               {'id':'404','path':'/404.html','noindex':True}]
        before = deepcopy(raw)
        result = search.apply_policy(raw)
        self.assertEqual(raw, before)
        self.assertTrue(result[1]['noindex'])
        self.assertTrue(result[2]['noindex'])
        self.assertNotIn('noindex', result[0])
        self.assertEqual({p['id'] for p in self.pages if p.get('noindex')}, search.UTILITY_IDS | {'404'})

    def test_noindex_does_not_break_public_reader_routes(self):
        config = entrypoints.load(ROOT, self.pages)
        rendered = entrypoints.interest_cards(config, self.pages)
        self.assertIn('href="/poker/find/"', rendered)
        find = self.outputs[Path('poker/find/index.html')]
        self.assertIn('noindex', find)
        self.assertIn('/assets/poker-finder.js', find)
        self.assertIn('href="/poker/library/"', find)
        self.assertNotIn('Disallow:', (ROOT/'robots.txt').read_text())

    def test_utility_change_keeps_legacy_feeds_byte_stable(self):
        for route in ['feed.xml','poker/feed.xml','living-well/feed.xml','writing.xml']:
            self.assertEqual(self.outputs[Path(route)], (ROOT/route).read_text())
        items = ET.fromstring(self.outputs[Path('poker/feed.xml')]).findall('./channel/item')
        self.assertEqual(sum(item.findtext('link')=='https://nolankido.com/poker/find/' for item in items), 1)
        pages = deepcopy(self.pages)
        next(p for p in pages if p['id']=='keep-the-judgment')['noindex'] = True
        with self.assertRaises(ValueError):
            follow.combined(self.outputs, pages, self.site['url'])
        hidden = {'id':'new-hidden','path':'/poker/new-hidden/','date':'2026-10-11','noindex':True,
                  'title':'Do not publish','description':'Not an RSS record'}
        self.assertNotIn('/poker/new-hidden/', poker_content.feed(self.pages+[hidden], self.site['url']))
        self.assertEqual(search.LEGACY_FEED_IDS, {'poker-find'})

    def test_profile_and_articles_share_identity_without_claim_inflation(self):
        for p in self.pages:
            doc = check_search.Document(self.outputs[build.output_path(p['path'])])
            schema = doc.schemas[0]
            if schema['@type']=='Article':
                self.assertEqual(schema['author']['@id'], 'https://nolankido.com/about/#nolan-kido')
                self.assertNotEqual(schema['@id'],schema['mainEntityOfPage']['@id'])
                self.assertEqual(schema['mainEntityOfPage']['url'],schema['url'])
                self.assertNotIn('breadcrumb',schema)
                if p.get('note'):
                    self.assertNotIn('class="search-author"',self.outputs[build.output_path(p['path'])])
        about = check_search.Document(self.outputs[Path('about/index.html')]).schemas[0]
        self.assertEqual(set(about['mainEntity']), {'@type','@id','name','url','description','sameAs'})
        self.assertEqual(about['mainEntity']['sameAs'], public_identity.same_as())
        self.assertEqual(about['mainEntity']['description'], self.site['bio_short'])
        self.assertEqual(about['@type'],'ProfilePage')

    def test_existing_breadcrumb_is_not_replaced_or_duplicated(self):
        p={'id':'deep','path':'/technology/deep/','title':'A < B & C'}
        pages=[{'id':'home','path':'/','title':'Home'},{'id':'technology','path':'/technology/','title':'Technology'},p]
        old='<nav aria-label="Breadcrumb"><a href="/">Home</a><a href="/technology/">Tech <em>&amp; life</em></a><span>A &lt; B &amp; C</span></nav><section>Header</section>'
        header, trail=search.breadcrumb(p,pages,old)
        self.assertEqual(header,old)
        self.assertEqual(trail,[('/','Home'),('/technology/','Tech & life'),('/technology/deep/','A < B & C')])
        new, trail=search.breadcrumb(p,pages,'<section>Header</section>')
        self.assertEqual(new.count('aria-label="Breadcrumb"'),1)
        self.assertIn('A &lt; B &amp; C',new)
        self.assertNotIn('A < B',new)
        with self.assertRaises(ValueError):
            search.breadcrumb(p,pages,'<nav aria-label="Breadcrumb"><a href="/missing/">Missing</a></nav>')

    def test_decorator_copies_inputs_and_rejects_noncanonical_origins(self):
        page=next(p for p in self.pages if p['id']=='technology')
        schema={'@context':'https://schema.org','@type':'WebPage','url':self.site['url']+page['path']}
        before=deepcopy(schema)
        result,_=search.decorate(page,self.pages,self.site,schema,'<section>Header</section>',self.presentation)
        self.assertEqual(schema,before)
        self.assertEqual(result['@type'],'CollectionPage')
        for origin in ['http://nolankido.com','https://nolankido.com/','https://nolankido.com?q=x','https://nolankido.com/#x']:
            site={**self.site,'url':origin}
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                search.decorate(page,self.pages,site,schema,'',self.presentation)

    def test_generic_brand_art_is_not_misrepresented_as_an_article_illustration(self):
        actual_images = {
            'ai-book-continuity-checker': ('/assets/projects/preflight-holmes-report.png', 1200, 1349),
            'dinner-on-time': ('/assets/projects/dinner-on-time-preview.jpg', 2400, 1396),
            'rightsreceipt-case': ('/assets/projects/rightsreceipt-harbor.svg', 1200, 720),
        }
        sitemap = ET.fromstring(self.outputs[Path('sitemap.xml')])
        sitemap_images = {row.findtext(NS + 'loc'): [entry.findtext(IMAGE_LOC) for entry in row.findall(IMAGE)]
                          for row in sitemap if row.findall(IMAGE)}
        seen = set()
        for p in self.pages:
            document=check_search.Document(self.outputs[build.output_path(p['path'])])
            schema=document.schemas[0]
            if schema['@type']=='Article':
                if p['id'] in actual_images:
                    path, width, height = actual_images[p['id']]
                    image = schema['image']
                    self.assertEqual(image['@type'], 'ImageObject')
                    self.assertEqual(image['url'], self.site['url'] + path)
                    self.assertEqual((image['width'], image['height']), (width, height))
                    visible = [tag for tag in document.tags('img') if tag.get('src') == path]
                    self.assertEqual(len(visible), 1)
                    self.assertEqual((visible[0].get('width'), visible[0].get('height')), (str(width), str(height)))
                    self.assertTrue((ROOT / path.lstrip('/')).is_file())
                    self.assertEqual(sitemap_images.get(schema['url']), [image['url']])
                    seen.add(p['id'])
                else:
                    self.assertNotIn('image', schema)
        self.assertEqual(seen, set(actual_images))
        for key in ['technology','task-brief']:
            self.assertIn(key,self.presentation['pages'])
        app=check_search.Document(self.outputs[Path('technology/task-brief/index.html')]).schemas[0]['mainEntity']
        self.assertEqual(app['@type'],'WebApplication')
        self.assertTrue(app['isAccessibleForFree'])
        self.assertNotIn('offers',app)
        self.assertNotIn('aggregateRating',app)

    def test_browser_tools_credit_the_shared_site_creator(self):
        about = check_search.Document(self.outputs[Path('about/index.html')]).schemas[0]
        person_id = about['mainEntity']['@id']
        applications = {
            '/technology/task-brief/': 'WebApplication',
            '/technology/should-i-use-ai/': 'WebApplication',
            '/technology/ai-time-savings/': 'WebApplication',
            '/poker/study-calculators/': 'WebApplication',
            '/creative/incremental-game-loop/': 'SoftwareApplication',
            '/creative/incremental-upgrade-payback/': 'SoftwareApplication',
        }
        for route, app_type in applications.items():
            with self.subTest(route=route):
                html = self.outputs[build.output_path(route)]
                app = check_search.Document(html).schemas[0]['mainEntity']
                self.assertEqual(app['@type'], app_type)
                self.assertEqual(app['url'], self.site['url'] + route)
                self.assertEqual(app['creator']['@id'], person_id)
                self.assertTrue(app['isAccessibleForFree'])
                self.assertNotIn('aggregateRating', app)
        poker = self.outputs[Path('poker/study-calculators/index.html')]
        self.assertIn('<a href="/about/" rel="author">Nolan Kido</a>', poker)

    def test_new_evidence_routes_reuse_real_work(self):
        tech=self.outputs[Path('technology/index.html')]
        about=self.outputs[Path('about/index.html')]
        tool=self.outputs[Path('technology/task-brief/index.html')]
        for path in ['/technology/task-brief/#how-it-works','/notes/trustworthy-tools/','/living-well/did-the-tool-actually-help/']:
            self.assertIn('href="'+path+'"',tech)
            self.assertIn('href="'+path+'"',about)
        self.assertIn('id="try-the-work"',about)
        for anchor in ['how-it-works','brief-design','brief-checks','brief-data-boundary','brief-outcome']:
            self.assertIn('id="'+anchor+'"',tool)
        self.assertIn('web fonts',tool)
        self.assertIn('analytics',tool)
        self.assertIn('No AI runs here.',tool)
        self.assertIn('No personal results',tool)
        self.assertNotIn('measured productivity gain',tool.lower().replace('not a measured productivity gain',''))

    def test_original_about_prose_is_preserved_beside_the_new_work_links(self):
        source=(ROOT/'_source/about.html').read_text()
        # Reverse this turn first, so archived history checks see their exact
        # previous source bytes and can still validate their older baseline.
        evidence=r'<section class="about-evidence" aria-labelledby="about-evidence-title">.*?</section>\n'
        self.assertEqual(len(re.findall(evidence,source,flags=re.S)), 1)
        source=re.sub(evidence,'',source,count=1,flags=re.S)
        new_intro="<p class=\"intro\">I'm <strong>Nolan Kido</strong>. My work brings together practical AI, business operations, and accounting research. I build and examine tools for real tasks, then show the checks and limits behind them. <strong>AI Works Human Decides</strong> is the principle connecting it all.</p>"
        old_intro='<p class="intro"><strong>AI Works Human Decides</strong> is how I think about putting AI to use in everyday life and small-business work. Let the technology help with a defined task. Keep the purpose, the checks, and the consequential decisions with people.</p>'
        self.assertEqual(source.count(new_intro), 1)
        source=source.replace(new_intro,old_intro,1)
        source=visibility_discovery_history.before('_source/about.html',turn12_cross_platform_history.before('_source/about.html',source))
        public_links='<p class="small-copy" id="public-work-profiles">You can also explore ${public_work_profiles}.</p>\n'
        self.assertEqual(source.count(public_links), 1)
        source=source.replace(public_links, '', 1)
        prior=re.sub(r'<h2 id="try-the-work">.*?(?=<h2>)','',source,flags=re.S)
        revised='<p class="intro"><strong>AI Works Human Decides</strong> is how I think about putting AI to use in everyday life and small-business work. Let the technology help with a defined task. Keep the purpose, the checks, and the consequential decisions with people.</p>'
        previous='<p class="intro">I like making things useful, understanding difficult ideas, and leaving room for a life beyond the work.</p>'
        self.assertEqual(prior.count(revised), 1)
        prior=prior.replace(revised, previous, 1)
        self.assertEqual(hashlib.sha256(prior.encode()).hexdigest(),
                         'c9d3e45615ea3b1ed217256550a4318e715421a37f1d3b89d29fe2a9e9468db4')

    def test_audit_fails_on_real_output_tampering(self):
        page=next(p for p in self.pages if p['id']=='home')
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            complete_audit_fixture(root, ROOT, [self.site['url'] + page['path']])
            raw = self.outputs[Path('index.html')]
            (root/'index.html').write_text(raw, encoding='utf-8')
            baseline = check_search.audit(root, [page], self.site['url'])
            self.assertEqual(baseline['errors'], [])
            self.assertEqual(baseline['status'], 'pass')
            self.assertEqual(baseline['manual_tenbb_pages'], 1)
            changed = raw.replace('rel="canonical" href="https://nolankido.com/"',
                                  'rel="canonical" href="https://example.com/"')
            self.assertNotEqual(changed, raw)
            (root/'index.html').write_text(changed, encoding='utf-8')
            report = check_search.audit(root, [page], self.site['url'])
            self.assertEqual(report['status'], 'fail')
            self.assertEqual(report['errors'], [
                '/: Need one canonical on the approved HTTPS host'])


    def test_search_audit_rejects_hidden_metadata_conflicts(self):
        page = next(p for p in self.pages if p['id'] == 'home')
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            complete_audit_fixture(root, ROOT, [self.site['url'] + page['path']])
            raw = self.outputs[Path('index.html')]
            target = root / 'index.html'
            target.write_text(raw, encoding='utf-8')
            self.assertEqual(check_search.audit(root, [page], self.site['url'])['errors'], [])
            mutations = (
                ('<meta name="robots" content="noindex"><meta name="robots" content="index,follow">',
                 'Duplicate search metadata (robots)'),
                ('<meta name="Googlebot" content="noindex">', 'crawl policy (googlebot)'),
                ('<meta name="robots" content="nosnippet">', 'Google text snippet blocked by robots meta (nosnippet)'),
                ('<meta property="og:title" content="Unreviewed title">', 'Duplicate search metadata (og:title)'),
            )
            for added, expected in mutations:
                with self.subTest(added=added):
                    target.write_text(raw.replace('</head>', added + '</head>', 1), encoding='utf-8')
                    report = check_search.audit(root, [page], self.site['url'])
                    self.assertEqual(report['status'], 'fail')
                    self.assertTrue(any(expected in error for error in report['errors']), report['errors'])
            changed = re.sub(r'(<meta name="twitter:title" content=")[^"]+(">)',
                             r'\g<1>Unreviewed title\g<2>', raw, count=1)
            self.assertNotEqual(changed, raw)
            target.write_text(changed, encoding='utf-8')
            self.assertIn('/: Twitter title must match search title',
                          check_search.audit(root, [page], self.site['url'])['errors'])

    def test_search_audit_rejects_snippet_blocker_on_standalone_page(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            complete_audit_fixture(root, ROOT, [])
            origin = self.site['url']
            self.assertEqual(check_search.audit(root, [], origin)['errors'], [])
            target = root / 'poker/10bb/index.html'
            raw = target.read_text(encoding='utf-8')
            tag = '<meta name="googlebot" content="max-snippet:0">'
            target.write_text(raw.replace('</head>', tag + '</head>', 1), encoding='utf-8')
            report = check_search.audit(root, [], origin)
            self.assertEqual(report['status'], 'fail')
            self.assertEqual(report['errors'], [
                '/poker/10bb/: Google text snippet blocked by googlebot meta (max-snippet:0)'])

    def test_search_audit_requires_accessible_standalone_share_image(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            complete_audit_fixture(root, ROOT, [])
            target = root / 'poker/10bb/index.html'
            raw = target.read_text(encoding='utf-8')
            mutations = (
                (r'<meta property="og:image:alt"[^>]*>', '',
                 'Sharing images need matching, nonempty alternative text'),
                (r'(<meta property="og:image:width" content=")1200', r'\g<1>600',
                 'Sharing image metadata must declare a 1200 by 630 PNG'),
            )
            for pattern, replacement, error in mutations:
                with self.subTest(pattern=pattern):
                    changed, count = re.subn(pattern, replacement, raw)
                    self.assertEqual(count, 1)
                    target.write_text(changed, encoding='utf-8')
                    self.assertEqual(check_search.audit(root, [], self.site['url'])['errors'],
                                     ['/poker/10bb/: ' + error])

if __name__=='__main__':unittest.main()
