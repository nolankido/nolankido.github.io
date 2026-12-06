"""Deterministic registry for the four self-contained noindex AI tools.
"""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

SOURCE = Path('_source/technology/ai-investment-tools')
DESTINATION = Path('downloads/ai-investment-decision-center')
NAMES = ('economics.html', 'scenarios.html', 'risk.html', 'decision-worksheet.html')
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "connect-src 'none'; form-action 'none'; base-uri 'none'; object-src 'none'")
EXTERNAL = frozenset({
    'https://nolankido.com/technology/ai-workflow-pilot/',
    'https://nolankido.com/books/one-workflow-at-a-time/',
    'https://nolankido.com/technology/check-ai-answers/',
})


class Document(HTMLParser):
    """Bounded ownership/link/metadata check, not an HTML5 or security audit."""
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.robots = set(), [], []
        self.policies, self.in_head = [], False
        self.counts = dict.fromkeys(('html', 'head', 'body', 'main', 'h1', 'title'), 0)
        self.feed(text)
        self.close()
        if not text.lstrip().lower().startswith('<!doctype html>'):
            raise ValueError('Expected a complete HTML document')
        if any(n != 1 for n in self.counts.values()) or self.robots != ['noindex']:
            raise ValueError('Expected one document shell and exactly one noindex directive')
        if self.policies != [CSP]:
            raise ValueError('Expected exactly one approved offline Content Security Policy')

    def handle_starttag(self, tag, attrs):
        if len(dict(attrs)) != len(attrs):
            raise ValueError('Duplicate attributes')
        a = dict(attrs)
        if tag == 'head':
            self.in_head = True
        if tag in {'style', 'script', 'body', 'form'} and self.policies != [CSP]:
            raise ValueError('Offline Content Security Policy must precede active content')
        if tag in self.counts:
            self.counts[tag] += 1
        if 'id' in a:
            if not a['id'] or a['id'] in self.ids:
                raise ValueError('Duplicate or empty ID')
            self.ids.add(a['id'])
        if tag == 'meta':
            name = (a.get('name') or '').lower()
            if name == 'robots':
                self.robots.append((a.get('content') or '').lower())
            if name in {'googlebot', 'bingbot'}:
                raise ValueError('Unexpected crawler metadata')
            if 'http-equiv' in a:
                if ((a.get('http-equiv') or '').lower() != 'content-security-policy'
                        or not self.in_head or a.get('content') != CSP or self.policies):
                    raise ValueError('Unexpected or misplaced HTTP metadata')
                self.policies.append(a['content'])
        if tag in {'base', 'link', 'iframe', 'object', 'embed'} or any(k in a for k in ('src', 'srcset', 'ping', 'formaction', 'action')):
            raise ValueError('Unexpected external resource or submission attribute')
        if tag == 'a':
            self.links.append(a.get('href') or '')

    def handle_endtag(self, tag):
        if tag == 'head':
            self.in_head = False


def reviewed(root):
    """Read all four sources and reject missing/extra tools and broken sibling links."""
    source = Path(root) / SOURCE
    if (source.is_symlink() or not source.is_dir()
            or {p.name for p in source.iterdir()} != set(NAMES)
            or any(p.is_symlink() or not p.is_file() for p in source.iterdir())):
        raise ValueError('Expected exactly four investment tool source files')
    files = {name: (source / name).read_bytes() for name in NAMES}
    docs = {name: Document(data.decode('utf-8')) for name, data in files.items()}
    for name, doc in docs.items():
        for href in doc.links:
            if href in EXTERNAL:
                continue
            u = urlsplit(href)
            if not href or u.scheme or u.netloc or u.query or (u.path and u.path not in docs):
                raise ValueError('Unreviewed link in ' + name + ': ' + href)
            target = docs[u.path or name]
            if u.fragment and u.fragment not in target.ids:
                raise ValueError('Missing fragment in ' + name + ': ' + href)
    return files


def check_destination(root):
    """Allow a first build or known outputs, but never adopt unrelated paths."""
    destination = Path(root) / DESTINATION
    if destination.is_symlink():
        raise ValueError('Unexpected investment tool output directory')
    if destination.exists() and (not destination.is_dir() or any(
            p.name not in NAMES or p.is_symlink() or not p.is_file()
            for p in destination.iterdir())):
        raise ValueError('Unexpected investment tool output path')


def merge_outputs(outputs, root):
    """Call AFTER shared shell/font/Find processing. Validate all before merging."""
    files = reviewed(root)
    check_destination(root)
    generated = {DESTINATION / name: data.decode('utf-8') for name, data in files.items()}
    if set(outputs) & set(generated):
        raise ValueError('Investment tool output already has another owner')
    return {**outputs, **generated}


def public_assets(root):
    """Register exact GET targets, rejecting stale or missing generated bytes."""
    root = Path(root)
    check_destination(root)
    files = reviewed(root)
    paths = []
    for name, data in files.items():
        relative = DESTINATION / name
        if (root / relative).read_bytes() != data:
            raise ValueError('Investment tool source/output mismatch: ' + str(relative))
        paths.append(relative.as_posix())
    return paths
