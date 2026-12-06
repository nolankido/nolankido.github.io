#!/usr/bin/env python3
"""Read-only early release check for the reconciled website's generated artifacts.

This is intentionally a narrow preflight, not a replacement for build.py,
search audit, HTML5 parsing, browser tests, or the release acceptance receipt.
"""
import argparse
from html import unescape
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

BOOK_PAIRS = (
    ('_source/books/index.html', 'books/index.html'),
    ('_source/books/one-workflow-at-a-time.html', 'books/one-workflow-at-a-time/index.html'),
    ('_source/books/how-to-play-no-limit-texas-holdem.html', 'books/how-to-play-no-limit-texas-holdem/index.html'),
    ('_source/books/ai-works-human-decides.html', 'books/ai-works-human-decides/index.html'),
    ('_source/books/the-definitive-guide-to-icm.html', 'books/the-definitive-guide-to-icm/index.html'),
    ('_source/books/ai.html', 'books/ai/index.html'),
)

INVESTMENT_ROUTE = '/technology/ai-investment-decision-center/'
INVESTMENT_SOURCE = '_source/technology/ai-investment-decision-center.html'
INVESTMENT_OUTPUT = 'technology/ai-investment-decision-center/index.html'
INVESTMENT_PAIRS = tuple(
    ('_source/technology/ai-investment-tools/' + name,
     'downloads/ai-investment-decision-center/' + name)
    for name in ('economics.html', 'scenarios.html', 'risk.html', 'decision-worksheet.html'))
INVESTMENT_ROUTES = tuple('/' + target for _, target in INVESTMENT_PAIRS)
INVESTMENT_LINKS = (*INVESTMENT_ROUTES[:3], INVESTMENT_ROUTES[3] + '#decide')
INVESTMENT_ANCHORS = ('investment-purpose', 'investment-measure', 'investment-cost',
                      'investment-compare', 'investment-risk', 'investment-decide')
ORIGIN = 'https://nolankido.com'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'

# Links independently reviewed in the two earlier source branches and
# reconciled on the integration branch. Only the actual link is checked here.
# The complete link graph remains the responsibility of the release suite.
LINKS = (
    ('_source/home.html', 'index.html', '/books/#icm-book-publication'),
    ('_source/about.html', 'about/index.html', '/books/#icm-book-publication'),
    ('_source/bio.html', 'bio/index.html', '/books/#icm-book-publication'),
    ('_source/creative/home.html', 'creative/index.html', '/books/#icm-book-publication'),
    ('_source/about/accounting-research.html', 'about/accounting-research/index.html',
     'https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1753198'),
    ('_source/ai-in-real-life.html', 'ai-in-real-life/index.html', '/projects/#projects-try'),
    ('_source/notes/keep-the-judgment.html', 'notes/keep-the-judgment/index.html',
     '/books/ai-works-human-decides/#human-decides-exercise'),
    ('_source/poker/home.html', 'poker/index.html', '/books/#icm-book-publication'),
    ('_source/poker/poker-books-and-courses.html', 'poker/poker-books-and-courses/index.html',
     '/books/#icm-book-publication'),
    ('_source/poker/study.html', 'poker/study/index.html', '/books/#icm-book-publication'),
    ('_source/poker/tournament-equity.html', 'poker/tournament-equity/index.html',
     '/books/#icm-book-publication'),
    ('_source/projects.html', 'projects/index.html', '/ai-in-real-life/#real-life-case-index'),
    ('_source/technology/check-ai-answers.html', 'technology/check-ai-answers/index.html',
     '/about/accounting-research/#research-claims'),
    ('_source/technology/home.html', 'technology/index.html',
     '/books/one-workflow-at-a-time/#ai-book-free'),
    ('_source/technology/ai-workflow-pilot.html', 'technology/ai-workflow-pilot/index.html',
     INVESTMENT_ROUTE + '#investment-cost'),
    ('_source/technology/home.html', 'technology/index.html', INVESTMENT_ROUTE),
    ('_source/resources.html', 'resources/index.html', INVESTMENT_ROUTE),
    ('_source/books/one-workflow-at-a-time.html', 'books/one-workflow-at-a-time/index.html', INVESTMENT_ROUTE),
)

META = (('home', 'index.html'), ('bio', 'bio/index.html'))


class Elements(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.meta = []
        self.scripts = []
        self.sections = []
        self.ids = []
        self.canonicals = []
        self._script = None
        self._parts = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'a' and a.get('href') is not None:
            self.links.append(a['href'])
        elif tag == 'link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonicals.append(a.get('href'))
        elif tag == 'meta':
            self.meta.append(a)
        elif tag == 'script':
            kind = (a.get('type') or '').strip().lower()
            if kind == 'application/ld+json':
                self._script = self.scripts
                self._parts = []
            elif kind == 'application/json' and a.get('id') == 'find-section-data':
                self._script = self.sections
                self._parts = []

    def handle_data(self, data):
        if self._script is not None:
            self._parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self._script is not None:
            self._script.append(''.join(self._parts))
            self._script = None


def strict_json(raw):
    def object_unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate JSON member: ' + key)
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError('nonfinite JSON constant: ' + value)

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError('nonfinite JSON number: ' + value)
        return number

    return json.loads(raw, object_pairs_hook=object_unique,
                      parse_constant=reject_constant, parse_float=finite_float)


def investment_problems(document):
    return {
        'missing_or_duplicate_anchors': [a for a in INVESTMENT_ANCHORS if document.ids.count(a) != 1],
        'missing_or_duplicate_links': [r for r in INVESTMENT_LINKS if document.links.count(r) != 1],
    }


def inspect_investment(read, record):
    # Keep these checks independent: an absent hub must not hide sitemap or
    # Find drift. The full generator and integration tests remain mandatory.
    manifest = '_source/pages.json'
    try:
        pages = strict_json(read(manifest))
        if not isinstance(pages, list) or any(not isinstance(p, dict) for p in pages):
            raise ValueError('invalid manifest')
        rows = [p for p in pages if p.get('id') == 'ai-investment-decision-center'
                or p.get('path') == INVESTMENT_ROUTE or p.get('source') == INVESTMENT_SOURCE.removeprefix('_source/')]
        required = {'id': 'ai-investment-decision-center', 'section': 'technology',
                    'path': INVESTMENT_ROUTE, 'source': INVESTMENT_SOURCE.removeprefix('_source/')}
        valid = (len(rows) == 1 and all(rows[0].get(k) == v for k, v in required.items())
                 and not rows[0].get('noindex') and all(isinstance(rows[0].get(k), str) and rows[0][k].strip()
                                                       for k in ('title', 'seo_title', 'description')))
        problems = investment_problems(Elements(read(INVESTMENT_SOURCE)))
        record('investment_manifest_source', (manifest, INVESTMENT_SOURCE),
               'one indexable manifest owner and complete source',
               {'matching_rows': len(rows), **problems}, valid and not any(problems.values()))
    except (OSError, UnicodeError, ValueError, TypeError, KeyError) as exc:
        record('investment_manifest_source', (manifest, INVESTMENT_SOURCE), 'valid source', type(exc).__name__, False)

    try:
        document = Elements(read(INVESTMENT_OUTPUT))
        problems = investment_problems(document)
        record('investment_hub_projection', (INVESTMENT_SOURCE, INVESTMENT_OUTPUT),
               'exact canonical, six anchors and four tool links',
               {'canonicals': document.canonicals, **problems},
               document.canonicals == [ORIGIN + INVESTMENT_ROUTE] and not any(problems.values()))
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        record('investment_hub_projection', (INVESTMENT_SOURCE, INVESTMENT_OUTPUT), 'generated hub present', type(exc).__name__, False)

    try:
        xml = ET.fromstring(read('sitemap.xml'))
        locations = [node.text for node in xml.findall(NS + 'url/' + NS + 'loc')]
        hub_count = locations.count(ORIGIN + INVESTMENT_ROUTE)
        leaked = [route for route in INVESTMENT_ROUTES if ORIGIN + route in locations]
        record('investment_sitemap_projection', ('sitemap.xml',), 'one hub and no companion URLs',
               {'hub_count': hub_count, 'companion_urls': leaked},
               xml.tag == NS + 'urlset' and hub_count == 1 and not leaked)
    except (OSError, UnicodeError, ValueError, ET.ParseError) as exc:
        record('investment_sitemap_projection', ('sitemap.xml',), 'valid sitemap', type(exc).__name__, False)

    try:
        document = Elements(read('find/index.html'))
        hub_count = document.links.count(INVESTMENT_ROUTE)
        leaked = [r for r in INVESTMENT_ROUTES if any(h.split('#')[0] == r for h in document.links)]
        if len(document.sections) != 1:
            raise ValueError('missing or duplicate Find section data')
        data = strict_json(document.sections[0])
        packed = data['pages'].get('technology', {}).get('ai-investment-decision-center/', [])
        if not isinstance(packed, list) or len(packed) % 2:
            raise ValueError('invalid Find section rows')
        anchors = packed[::2]
        missing = [a for a in INVESTMENT_ANCHORS if anchors.count(a) != 1]
        # No private-use tool should receive a packed Find section entry either.
        downloads = data['pages'].get('downloads', {})
        leaked_sections = [r for r in INVESTMENT_ROUTES if r.removeprefix('/downloads/') in downloads]
        record('investment_find_projection', ('find/index.html',), 'one hub, six sections, no companions',
               {'hub_count': hub_count, 'missing_or_duplicate_anchors': missing,
                'companion_links': leaked, 'companion_sections': leaked_sections},
               data.get('version') == 4 and hub_count == 1 and not (missing or leaked or leaked_sections))
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError) as exc:
        record('investment_find_projection', ('find/index.html',), 'valid Find projection', type(exc).__name__, False)


def inspect(root: Path):
    findings = []
    cache = {}

    def raw(path):
        if path not in cache:
            cache[path] = (root / path).read_bytes()
        return cache[path]

    def read(path):
        return raw(path).decode('utf-8')

    def record(check, paths, expected, actual, good):
        findings.append({'check': check, 'paths': list(paths), 'status': 'ok' if good else 'blocked',
                         'expected': expected, 'actual': actual})

    for source, output in (*BOOK_PAIRS, *INVESTMENT_PAIRS):
        try:
            # A text-mode read normalizes CRLF and can falsely certify bytes.
            s, p = raw(source), raw(output)
            s.decode('utf-8')
            p.decode('utf-8')
            record('standalone_byte_parity', (source, output), 'same UTF-8 bytes',
                   'equal' if s == p else 'different', s == p)
        except (OSError, UnicodeError) as exc:
            record('standalone_byte_parity', (source, output), 'both valid UTF-8 files present', type(exc).__name__, False)

    source, output = '_source/person-schema.jsonld', 'assets/nolan-kido-identity.jsonld'
    try:
        authored = strict_json(read(source))
        expected = (json.dumps(authored, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
        published = raw(output)
        good = expected == published
        record('identity_projection', (source, output), 'exact deterministic JSON serialization',
               'equal' if good else 'different', good)
    except (OSError, UnicodeError, ValueError, TypeError) as exc:
        record('identity_projection', (source, output), 'valid and equal JSON', type(exc).__name__, False)

    for source, output, link in LINKS:
        try:
            s = Elements(read(source)).links.count(link)
            p = Elements(read(output)).links.count(link)
            record('reviewed_link_projection', (source, output), {'href': link, 'minimum': 1},
                   {'authored': s, 'published': p}, s > 0 and p >= s)
        except (OSError, UnicodeError, ValueError) as exc:
            record('reviewed_link_projection', (source, output), link, type(exc).__name__, False)

    try:
        pages = strict_json(read('_source/pages.json'))
        if not isinstance(pages, list):
            raise ValueError('pages manifest must be a list')
        by_id = {item['id']: item for item in pages}
        for key, path in META:
            description = by_id[key]['description']
            document = Elements(read(path))
            values = {}
            for field in ('description', 'og:description', 'twitter:description'):
                # HTMLParser already decodes attribute references exactly once.
                exact = [meta.get('content', '') for meta in document.meta
                         if meta.get('name') == field or meta.get('property') == field]
                values[field] = exact
            schemas = [strict_json(text) for text in document.scripts]
            match = all(values[field] == [description] for field in values)
            match = match and len(schemas) == 1 and schemas[0].get('description') == description
            record('manifest_search_description', ('_source/pages.json', path), description,
                   {'meta': values, 'schema_descriptions': [s.get('description') for s in schemas]}, match)
        description = by_id['bio']['description']
        find = unescape(read('find/index.html'))
        good = 'href="/bio/"' in find and description in find
        record('find_bio_description', ('_source/pages.json', 'find/index.html'),
               'updated biography text present', 'present' if good else 'missing', good)
    except (OSError, UnicodeError, ValueError, KeyError, IndexError, TypeError) as exc:
        record('manifest_search_description', ('_source/pages.json',), 'valid searchable manifest',
               type(exc).__name__, False)

    inspect_investment(read, record)
    blocked = sum(f['status'] == 'blocked' for f in findings)
    return {'status': 'blocked' if blocked else 'focused_parity_only',
            'checked': len(findings), 'blocked': blocked,
            'release_qualified': False, 'findings': findings,
            'note': 'This check never replaces the full deterministic build and release acceptance.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path('.'))
    args = parser.parse_args()
    result = inspect(args.root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result['blocked'] != 0)


if __name__ == '__main__':
    sys.exit(main())
