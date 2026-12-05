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

BOOK_PAIRS = (
    ('_source/books/index.html', 'books/index.html'),
    ('_source/books/one-workflow-at-a-time.html', 'books/one-workflow-at-a-time/index.html'),
    ('_source/books/how-to-play-no-limit-texas-holdem.html', 'books/how-to-play-no-limit-texas-holdem/index.html'),
    ('_source/books/ai-works-human-decides.html', 'books/ai-works-human-decides/index.html'),
    ('_source/books/the-definitive-guide-to-icm.html', 'books/the-definitive-guide-to-icm/index.html'),
    ('_source/books/ai.html', 'books/ai/index.html'),
)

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
)

META = (('home', 'index.html'), ('bio', 'bio/index.html'))


class Elements(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.meta = []
        self.scripts = []
        self._script = None
        self._parts = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a' and a.get('href') is not None:
            self.links.append(a['href'])
        elif tag == 'meta':
            self.meta.append(a)
        elif tag == 'script' and (a.get('type') or '').strip().lower() == 'application/ld+json':
            self._script = True
            self._parts = []

    def handle_data(self, data):
        if self._script:
            self._parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self._script:
            self.scripts.append(''.join(self._parts))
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


def inspect(root: Path):
    findings = []
    cache = {}

    def read(path):
        if path not in cache:
            cache[path] = (root / path).read_text(encoding='utf-8')
        return cache[path]

    def record(check, paths, expected, actual, good):
        findings.append({'check': check, 'paths': list(paths), 'status': 'ok' if good else 'blocked',
                         'expected': expected, 'actual': actual})

    for source, output in BOOK_PAIRS:
        try:
            s, p = read(source), read(output)
            record('standalone_byte_parity', (source, output), 'same UTF-8 bytes',
                   'equal' if s == p else 'different', s == p)
        except (OSError, UnicodeError) as exc:
            record('standalone_byte_parity', (source, output), 'both files present', type(exc).__name__, False)

    source, output = '_source/person-schema.jsonld', 'assets/nolan-kido-identity.jsonld'
    try:
        authored = strict_json(read(source))
        expected = json.dumps(authored, ensure_ascii=False, indent=2) + '\n'
        published = read(output)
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
                exact = [unescape(meta.get('content', '')) for meta in document.meta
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
