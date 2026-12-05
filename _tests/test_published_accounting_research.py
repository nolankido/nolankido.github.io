"""Keep 2012 scholarly evidence distinct from 2026 explanatory writing."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ROUTE = '/about/accounting-research/'
DOI = 'https://doi.org/10.1111/j.1475-679X.2012.00447.x'
MIT = 'https://dspace.mit.edu/entities/publication/9e5c8e82-34b0-4931-a8cc-6ea0ae938829'
SSRN = 'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1753198'
DISCUSSION = 'https://doi.org/10.1111/j.1475-679X.2012.00446.x'
DISCUSSION_SSRN = 'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1980697'


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding='utf-8')


class PublishedAccountingResearchTests(unittest.TestCase):
    def test_single_dated_searchable_article(self):
        pages = json.loads(read('_source/pages.json'))
        matching = [p for p in pages if p['path'] == ROUTE or p['id'] == 'accounting-research']
        self.assertEqual(len(matching), 1)
        item = matching[0]
        self.assertEqual(item['section'], 'about')
        self.assertEqual(item['date'], '2026-11-13')
        self.assertTrue(item['evidence_article'])
        self.assertFalse(item.get('noindex'))
        html = read('about/accounting-research/index.html')
        self.assertIn('rel="canonical" href="https://nolankido.com' + ROUTE + '"', html)
        self.assertIn('article:published_time" content="2026-11-13"', html)
        self.assertNotIn('noindex', html)
        sitemap = ET.fromstring(read('sitemap.xml'))
        matches = [el for el in sitemap.findall('{*}url') if el.findtext('{*}loc') == 'https://nolankido.com' + ROUTE]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].findtext('{*}lastmod'), '2026-11-13')

    def test_scholarship_and_commentary_have_distinct_structured_dates_and_authors(self):
        html = read('about/accounting-research/index.html')
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        schema = json.loads(match.group(1))
        self.assertEqual(schema['@type'], 'Article')
        self.assertEqual(schema['author']['@id'], 'https://nolankido.com/about/#nolan-kido')
        self.assertEqual(schema['datePublished'], '2026-11-13')
        paper = schema['about']
        self.assertEqual(paper['@type'], 'ScholarlyArticle')
        self.assertEqual(paper['@id'], DOI)
        self.assertEqual(paper['datePublished'], '2012-03-23')
        self.assertEqual(paper['isPartOf']['name'], 'Journal of Accounting Research')
        self.assertEqual([a['name'] for a in paper['author']], ['Nolan Kido', 'Reining Petacchi', 'Joseph Weber'])
        self.assertEqual(paper['author'][0]['@id'], schema['author']['@id'])
        self.assertEqual(schema['citation'], [DOI, MIT, SSRN, DISCUSSION, DISCUSSION_SSRN])
        self.assertNotIn(DISCUSSION, json.dumps(paper))
        self.assertNotIn(DISCUSSION_SSRN, json.dumps(paper))

    def test_bounded_public_source_and_result_language(self):
        text = read('_source/about/accounting-research.html')
        for expected in ('compensated absences', 'unfunded pension',
                         'systematically lower', 'associated with proxy',
                         'does not by itself identify', 'not</strong> evidence',
                         'not an AI study', 'not a claim about my employment',
                         '2012 article', 'November 2026', DOI, MIT):
            with self.subTest(expected=expected):
                self.assertIn(expected, text)
        self.assertNotIn('\u2014', text)
        self.assertNotIn('the AI paper', text.lower())
        self.assertIn('id="research-table-hint"', text)
        self.assertIn('aria-describedby="research-table-hint"', text)

    def test_reachable_from_home_about_and_project_portfolio(self):
        for path in ('index.html', 'about/index.html', 'projects/index.html'):
            with self.subTest(path=path):
                self.assertIn('href="' + ROUTE + '"', read(path))
        home = read('index.html')
        self.assertIn('href="https://onlinelibrary.wiley.com/doi/10.1111/j.1475-679X.2012.00447.x"', home)
        self.assertIn('href="' + MIT + '"', home)
        self.assertIn('Published research explanation', read('notes/index.html'))

    def test_modified_dates_follow_content_changes_only(self):
        pages = {p['path']: p for p in json.loads(read('_source/pages.json'))}
        sitemap = ET.fromstring(read('sitemap.xml'))
        # November 13 is the research explanation's publication date, not
        # the permanent revision date of every page that links to it.
        reviewed = (
            ('/', 'index.html', '2026-11-29'),
            ('/about/', 'about/index.html', '2026-11-29'),
            ('/projects/', 'projects/index.html', '2026-11-18'),
        )
        for route, path, modified in reviewed:
            with self.subTest(route=route):
                self.assertEqual(pages[route]['updated'], modified)
                self.assertNotIn('date', pages[route])
                rows = [url for url in sitemap
                        if url.findtext('{*}loc') == 'https://nolankido.com' + route]
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0].findtext('{*}lastmod'), modified)
                schema = json.loads(re.search(
                    r'<script type="application/ld\+json">(.*?)</script>',
                    read(path), re.S).group(1))
                self.assertNotIn('datePublished', schema)
                if route == '/about/':
                    # The ProfilePage has no verified modification timestamp.
                    self.assertEqual(schema['@type'], 'ProfilePage')
                    self.assertNotIn('dateModified', schema)
                else:
                    self.assertEqual(schema['dateModified'], modified)
        self.assertEqual(pages[ROUTE]['date'], '2026-11-13')
        research_rows = [url for url in sitemap if url.findtext('{*}loc') == 'https://nolankido.com' + ROUTE]
        self.assertEqual(len(research_rows), 1)
        self.assertEqual(research_rows[0].findtext('{*}lastmod'), '2026-11-13')


    def test_research_overview_links_to_distinct_evidence_types(self):
        hub = '_source/technology/ai-research.html'
        public = 'technology/ai-research/index.html'
        targets = {
            ROUTE: 'about/accounting-research/index.html',
            '/technology/ai-research/afri-001-costco/#afri-001-answer-key':
                'technology/ai-research/afri-001-costco/index.html',
            '/downloads/afri-001-verify.py': 'downloads/afri-001-verify.py',
        }
        blocks = []
        for path in (hub, public):
            text = read(path)
            start = text.index('id="ai-research-overview"')
            overview = text[start:text.index('</section>', start)]
            matches = re.findall(r'<p><strong>Choose the evidence that fits your question:</strong>.*?</p>',
                                 overview, re.S)
            self.assertEqual(len(matches), 1, path)
            block = matches[0]
            blocks.append(block)
            for target in targets:
                self.assertIn('href="' + target + '"', block, path)
            for boundary in ('not an AI study', 'first-party AI financial research',
                             'not independent scoring of the AI responses'):
                self.assertIn(boundary, block, path)
        self.assertEqual(blocks[0], blocks[1])
        for href, file in targets.items():
            self.assertTrue((ROOT / file).is_file(), href)
            if '#' in href:
                route, fragment = href.split('#', 1)
                content = read(file)
                self.assertEqual(content.count('id="' + fragment + '"'), 1)
                self.assertIn('rel="canonical" href="https://nolankido.com' + route + '"', content)
            elif not href.startswith('/downloads/'):
                self.assertIn('rel="canonical" href="https://nolankido.com' + href + '"', read(file))


    def test_ai_research_metadata_matches_working_report_and_find(self):
        route = '/technology/ai-research/'
        origin = 'https://nolankido.com'
        pages = json.loads(read('_source/pages.json'))
        page = next(p for p in pages if p['path'] == route)
        title = 'AI Research by Nolan Kido | Finance and AI Benchmarks'
        description = ('Nolan Kido’s AI research covers model tests, manuscript benchmarks, '
                       'verification methods and AFRI-001, a provisional study of Costco FY2026 analysis.')
        self.assertEqual(page['seo_title'], title)
        self.assertEqual(page['description'], description)
        html = read('technology/ai-research/index.html')
        self.assertIn('<title>' + title + '</title>', html)
        for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
            self.assertEqual(html.count('<meta ' + attr + ' content="' + description + '">'), 1)
        for attr in ('property="og:title"', 'name="twitter:title"'):
            self.assertEqual(html.count('<meta ' + attr + ' content="' + title + '">'), 1)
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                      html, re.S).group(1))
        self.assertEqual(schema['@type'], 'CollectionPage')
        self.assertEqual(schema['name'], title)
        self.assertEqual(schema['description'], description)
        self.assertEqual(schema['@id'], origin + route + '#webpage')
        self.assertEqual(schema['about'], {'@id': origin + '/about/#nolan-kido'})
        parts = [('/technology/ai-research/afri/', '#series'),
                 ('/technology/ai-research/afri-001-costco/', '#report')]
        self.assertEqual(schema['hasPart'], [{'@id': origin + p + frag} for p, frag in parts])
        for path, fragment in parts:
            target = read(path.strip('/') + '/index.html')
            target_schema = json.loads(re.search(
                r'<script type="application/ld\+json">(.*?)</script>', target, re.S).group(1))
            self.assertEqual(target_schema['mainEntity']['@id'], origin + path + fragment)
        cards = re.findall(r'<li class="find-item"[^>]*>.*?</li>', read('find/index.html'), re.S)
        matching = [c for c in cards if '<h3><a href="' + route + '">' in c]
        self.assertEqual(len(matching), 1)
        self.assertIn('data-search-title="' + title + '"', matching[0])
        self.assertIn('<p class="find-description">' + description + '</p>', matching[0])


    def test_afri_download_metadata_matches_public_assets(self):
        import sys
        sys.path.insert(0, str(ROOT / '_scripts'))
        import afri_assets
        from html.parser import HTMLParser

        class Downloads(HTMLParser):
            def __init__(self, html):
                super().__init__()
                self.hrefs = set()
                self.feed(html)

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == 'a' and 'download' in values:
                    self.hrefs.add(values.get('href'))

        origin = 'https://nolankido.com'
        base = '/technology/ai-research/'
        register = json.loads(read('downloads/afri-study-register.json'))
        study = register['studies'][0]
        self.assertEqual(study['study_id'], 'AFRI-001')
        self.assertFalse(study['raw_response_exports_in_package'])
        self.assertFalse(study['independent_response_adjudication'])
        expected = {
            'afri-series': {
                'afri-study-register.json': 'CreativeWork',
                'ai-financial-analysis-benchmark-protocol.md': 'CreativeWork',
                'afri-citation-reproduction-guide.md': 'CreativeWork',
            },
            'afri-001-costco': {
                'afri-001-intended-prompts.md': 'CreativeWork',
                'afri-001-costco-reference.json': 'Dataset',
                'afri-001-verify.py': 'SoftwareSourceCode',
            },
        }
        for page, slug in (('afri-series', 'afri'), ('afri-001-costco', 'afri-001-costco')):
            with self.subTest(page=page):
                html = read((base + slug).lstrip('/') + '/index.html')
                schema = json.loads(re.search(
                    r'<script type="application/ld\+json">(.*?)</script>', html, re.S).group(1))
                parts = schema['mainEntity']['hasPart']
                if page == 'afri-series':
                    self.assertEqual(parts[0], {'@id': study['entity_id']})
                    parts = parts[1:]
                self.assertEqual(parts, afri_assets.parts(page, origin))
                self.assertEqual(len(parts), len(expected[page]))
                self.assertEqual({n['url'].rsplit('/', 1)[1]: n['@type'] for n in parts},
                                 expected[page])
                for node in parts:
                    self.assertEqual(node['@id'], node['url'])
                    self.assertTrue(node['url'].startswith(origin + '/downloads/'))
                    path = node['url'][len(origin):]
                    self.assertIn(path, Downloads(html).hrefs)
                    self.assertTrue((ROOT / path.lstrip('/')).is_file())
                if page == 'afri-001-costco':
                    self.assertEqual([n['url'] for n in parts], study['assets'])
                    dataset = next(n for n in parts if n['@type'] == 'Dataset')
                    self.assertEqual(dataset['version'], study['version'])
                    self.assertEqual(dataset['distribution'], {
                        '@type': 'DataDownload', 'contentUrl': dataset['url'],
                        'encodingFormat': 'application/json'})
                    self.assertIn('no raw response exports', dataset['description'])
                    self.assertIn('independently rescored results', dataset['description'])
                    code = next(n for n in parts if n['@type'] == 'SoftwareSourceCode')
                    self.assertEqual(code['programmingLanguage'], 'Python')
                    self.assertIn('no network, model calls or response grading', code['description'])
                else:
                    protocol = next(n for n in parts if n['url'].endswith('protocol.md'))
                    self.assertIn('not preregistration', protocol['description'])
                    self.assertIn('comparative model results', protocol['description'])
        first = afri_assets.parts('afri-001-costco', origin)
        first[1]['distribution']['contentUrl'] = 'mutated'
        self.assertEqual(afri_assets.parts('afri-001-costco', origin)[1]['distribution']['contentUrl'],
                         study['assets'][1])


    def test_afri_citation_guide_preserves_study_version_and_evidence(self):
        origin = 'https://nolankido.com'
        route = '/downloads/afri-citation-reproduction-guide.md'
        guide = read(route.lstrip('/'))
        register = json.loads(read('downloads/afri-study-register.json'))
        study = register['studies'][0]
        self.assertIn('Guide version 1.0', guide)
        self.assertIn(study['title'], guide)
        self.assertIn('working summary v' + study['version'], guide)
        self.assertIn(study['url'], guide)
        self.assertIn(register['series']['url'], guide)
        self.assertFalse(study['peer_reviewed'])
        self.assertFalse(study['independent_response_adjudication'])
        self.assertFalse(study['raw_response_exports_in_package'])
        for path in study['assets']:
            self.assertIn(path, guide)
            self.assertTrue((ROOT / path[len(origin):].lstrip('/')).is_file())
        for token in ('py -3 afri-001-verify.py', 'python3 afri-001-verify.py',
                      'coverage is not accuracy', 'Raw response exports are not in the public package',
                      'The date of this guide is not a new study date',
                      'not independent source validation', 'November 29, 2026'):
            self.assertIn(token, guide)
        for page in ('_source/technology/afri-series.html',
                     '_source/technology/afri-001-costco.html',
                     'technology/ai-research/afri/index.html',
                     'technology/ai-research/afri-001-costco/index.html'):
            html = read(page)
            self.assertEqual(html.count('href="' + route + '" download'), 1, page)
        report = read('technology/ai-research/afri-001-costco/index.html')
        for fragment in ('afri-001-answer-key', 'afri-001-evidence'):
            self.assertEqual(report.count('id="' + fragment + '"'), 1)
            self.assertIn(study['url'] + '#' + fragment, guide)


    def test_ai_research_methodology_and_editorial_boundaries(self):
        from html.parser import HTMLParser

        class Links(HTMLParser):
            def __init__(self, markup):
                super().__init__(convert_charrefs=True)
                self.hrefs = []
                self.feed(markup)

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == 'a' and 'href' in values:
                    self.hrefs.append(values['href'])

        def section(path, ident):
            text = read(path)
            start = text.index('aria-labelledby="' + ident + '"')
            return text[start:text.index('</section>', start)]

        hub = '_source/technology/ai-research.html'
        public = 'technology/ai-research/index.html'
        steps = (
            'Define the question and unit of analysis.',
            'Freeze and trace the evidence.',
            'Record the actual execution.',
            'Score distinct outcomes.',
            'Check and review independently where possible.',
            'Publish versioned, bounded claims.',
        )
        links = {
            '/technology/ai-workflow-pilot/': 'technology/ai-workflow-pilot/index.html',
            '/technology/check-ai-answers/#review-stop-rules': 'technology/check-ai-answers/index.html',
            '/technology/ai-research/afri-001-costco/#afri-001-evidence':
                'technology/ai-research/afri-001-costco/index.html',
            '/technology/ai-research/afri/#afri-series-standards':
                'technology/ai-research/afri/index.html',
            '/downloads/afri-citation-reproduction-guide.md':
                'downloads/afri-citation-reproduction-guide.md',
        }
        blocks = []
        for path in (hub, public):
            body = section(path, 'ai-research-standards')
            start = body.index('<p><strong>Research methodology and editorial standards:</strong>')
            end = body.index('<p><strong>Suggested citation for this index:</strong>')
            block = body[start:end]
            blocks.append(block)
            items = re.findall(r'<li><strong>(.*?)</strong>', block)
            self.assertEqual(tuple(items), steps, path)
            for phrase in ('prospective standards', 'not an independent trial',
                           'not verified delivered inputs', 'first-party or independently adjudicated',
                           'passing an automated test is not approval',
                           '144 of 165 expected numerical slots supplied',
                           'not an independently measured accuracy rate',
                           'does not independently rescore those responses',
                           'Reserve peer-reviewed status for actual peer review'):
                # Match the reviewed language, including its specific input-equivalence boundary.
                if phrase == 'not verified delivered inputs':
                    phrase = 'rather than treating intended inputs as verified delivered inputs'
                self.assertIn(phrase, block, path)
            for href in links:
                self.assertEqual(Links(block).hrefs.count(href), 1, path)
        self.assertEqual(blocks[0], blocks[1])
        for href, file in links.items():
            self.assertTrue((ROOT / file).is_file(), href)
            if '#' in href:
                fragment = href.split('#', 1)[1]
                self.assertEqual(read(file).count('id="' + fragment + '"'), 1, href)
        for path in ('_source/technology/afri-series.html',
                     'technology/ai-research/afri/index.html'):
            body = section(path, 'afri-series-standards')
            self.assertEqual(Links(body).hrefs.count('/technology/ai-research/#ai-research-standards'), 1)


    def test_research_evidence_matrix_matches_download_and_targets(self):
        from html.parser import HTMLParser

        class Matrix(HTMLParser):
            def __init__(self, markup):
                super().__init__(convert_charrefs=True)
                self.in_matrix = False
                self.row = None
                self.cell = None
                self.rows = {}
                self.feed(markup)

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == 'table' and values.get('id') == 'ai-research-evidence-matrix':
                    self.in_matrix = True
                if not self.in_matrix:
                    return
                if tag == 'tr' and 'data-evidence-key' in values:
                    self.row = values['data-evidence-key']
                    if self.row in self.rows:
                        raise ValueError('Duplicate matrix key')
                    self.rows[self.row] = {'cells': [], 'links': []}
                elif self.row is not None and tag in ('th', 'td'):
                    self.cell = []
                elif self.row is not None and tag == 'a':
                    self.rows[self.row]['links'].append(values['href'])

            def handle_data(self, data):
                if self.cell is not None:
                    self.cell.append(data)

            def handle_endtag(self, tag):
                if not self.in_matrix:
                    return
                if tag in ('td', 'th') and self.cell is not None:
                    self.rows[self.row]['cells'].append(' '.join(''.join(self.cell).split()))
                    self.cell = None
                elif tag == 'tr':
                    self.row = None
                elif tag == 'table':
                    self.in_matrix = False

        path = 'downloads/ai-research-evidence-matrix.json'
        data = json.loads(read(path))
        self.assertEqual(data['schema_version'], 1)
        self.assertEqual(data['version'], '1.0')
        self.assertEqual(data['origin'], 'https://nolankido.com')
        self.assertIn('not quality rankings', data['scope'])
        records = data['records']
        keys = [r['key'] for r in records]
        self.assertEqual(keys, ['accounting-publication', 'preflight', 'local-gemma',
                                'reply-template', 'website-repair', 'AFRI-001',
                                'workflow-pilot', 'local-hosted', 'financial-protocol', 'answer-review'])
        self.assertEqual(len(keys), len(set(keys)))
        for filename in ('_source/technology/ai-research.html', 'technology/ai-research/index.html'):
            html = read(filename)
            self.assertEqual(html.count('id="ai-research-evidence-matrix"'), 1)
            self.assertEqual(html.count('href="/' + path + '" download'), 1)
            matrix = Matrix(html).rows
            self.assertEqual(list(matrix), keys)
            for row in records:
                actual = matrix[row['key']]
                self.assertEqual(actual['cells'], [
                    row['title'], row['kind'], row['material'] + '. ' + row['asset']['label'], row['limit']])
                self.assertEqual(actual['links'], [row['route'], row['asset']['url']])
        for row in records:
            for url in (row['route'], row['asset']['url']):
                route, _, fragment = url.partition('#')
                self.assertTrue(route.startswith('/') and not route.startswith('//'))
                target = ROOT / route.lstrip('/')
                if route.endswith('/'):
                    target = target / 'index.html'
                self.assertTrue(target.is_file(), url)
                if fragment:
                    self.assertEqual(target.read_text(encoding='utf-8').count('id="' + fragment + '"'), 1, url)
        by_key = {row['key']: row for row in records}
        for key, boundary in [('accounting-publication', 'not an AI study'),
                              ('reply-template', 'Zero model calls'),
                              ('AFRI-001', 'not independently rescored'),
                              ('workflow-pilot', 'Fictional example'),
                              ('local-hosted', 'No matched comparative trials'),
                              ('financial-protocol', 'No comparative model results')]:
            self.assertIn(boundary, by_key[key]['limit'])


    def test_version_of_record_date_is_consistent_with_public_identity(self):
        source = read('_source/about/accounting-research.html')
        public = read('about/accounting-research/index.html')
        history = ('Wiley records the accepted manuscript online February 6, 2012, '
                   'the version of record online March 23, 2012, '
                   'and the issue dated May 2012.')
        self.assertIn(history, source)
        self.assertIn(history, public)
        graph = read('_source/person-schema.jsonld')
        self.assertEqual(graph, read('assets/nolan-kido-identity.jsonld'))
        papers = [node for node in json.loads(graph)['@graph'] if node['@id'] == DOI]
        self.assertEqual(len(papers), 1)
        paper = papers[0]
        schema = json.loads(re.search(
            r'<script type="application/ld\+json">(.*?)</script>', public, re.S).group(1))
        self.assertEqual(paper['datePublished'], '2012-03-23')
        self.assertEqual(schema['about']['datePublished'], paper['datePublished'])
        self.assertEqual(schema['about']['name'], paper['headline'])
        self.assertEqual(schema['about']['author'][0]['@id'], paper['author'][0]['@id'])
        self.assertEqual(schema['about']['pagination'], paper['pageStart'] + '-' + paper['pageEnd'])
        self.assertEqual(schema['datePublished'], '2026-11-13')

    def test_earlier_working_paper_distinguishes_name_version_and_author_order(self):
        ssrn = 'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1753198'
        target = '/about/accounting-research/#research-sources'
        for path in ('_source/about/accounting-research.html',
                     'about/accounting-research/index.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count('id="research-sources"'), 1)
                records = re.findall(r'<li><strong>Earlier working-paper record:</strong>.*?</li>',
                                     html, re.S)
                self.assertEqual(len(records), 1)
                for phrase in (f'href="{ssrn}"', 'Nolan Y. Kido',
                               'different author order from the journal',
                               'not a second peer-reviewed publication',
                               'journal citation and DOI above',
                               'SSRN citation checked November 26, 2026'):
                    self.assertIn(phrase, records[0])
                self.assertIn(f'href="{DOI}"', html)
                self.assertIn(f'href="{MIT}"', html)
        for path in ('_source/about.html', 'about/index.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count(f'href="{target}"'), 1)
                self.assertIn('The earlier working-paper citation uses my name Nolan Y. Kido', html)

    def test_independent_discussion_is_linked_without_changing_research_authorship(self):
        for path in ('_source/about/accounting-research.html',
                     'about/accounting-research/index.html'):
            with self.subTest(path=path):
                document = read(path)
                items = re.findall(r'<li><strong>Independent scholarly discussion:</strong>.*?</li>',
                                   document, re.S)
                self.assertEqual(len(items), 1)
                for phrase in ('Laurence van Lent (2012)', '477–494',
                               'changes in state employment',
                               'separately authored discussion',
                               'not another publication of mine',
                               'not another publication of mine or a replication performed here'):
                    self.assertIn(phrase, items[0])
                self.assertEqual(re.findall(r'href="([^"]+)"', items[0]),
                                 [DISCUSSION, DISCUSSION_SSRN])
                self.assertEqual(document.count(f'href="{DISCUSSION}"'), 1)
                self.assertEqual(document.count(f'href="{DISCUSSION_SSRN}"'), 1)
        schema = json.loads(re.search(
            r'<script type="application/ld\+json">(.*?)</script>',
            read('about/accounting-research/index.html'), re.S).group(1))
        self.assertEqual(schema['about']['@id'], DOI)
        self.assertEqual([a['name'] for a in schema['about']['author']],
                         ['Nolan Kido', 'Reining Petacchi', 'Joseph Weber'])
        self.assertEqual(schema['citation'], [DOI, MIT, SSRN, DISCUSSION, DISCUSSION_SSRN])
        self.assertEqual(schema['datePublished'], '2026-11-13')
        self.assertNotIn('dateModified', schema)

    def test_research_evidence_map_and_ai_verification_guide_cross_link(self):
        research = '/about/accounting-research/#research-claims'
        method = '/technology/check-ai-answers/#review-research'
        for path in ('_source/technology/check-ai-answers.html',
                     'technology/check-ai-answers/index.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count(f'href="{research}"'), 1)
                self.assertIn('Check the passage supporting each claim;', html)
                self.assertEqual(html.count('id="review-research"'), 1)
        for path in ('_source/about/accounting-research.html',
                     'about/accounting-research/index.html'):
            with self.subTest(path=path):
                html = read(path)
                self.assertEqual(html.count(f'href="{method}"'), 1)
                self.assertEqual(html.count('id="research-claims"'), 1)
                self.assertIn('not an additional empirical result from the 2012 study', html)



if __name__ == '__main__':
    unittest.main()
