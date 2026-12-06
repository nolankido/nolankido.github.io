"""Independent reviewed canonical inventory for the combined release candidate.

The immutable November 21 sitemap is evidence of historical membership, not
current indexing. New canonical routes require an explicit reviewed addition;
removals require a separately reviewed migration. Never generate a sitemap here.
"""
from collections import Counter
from hashlib import sha1
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ORIGIN = 'https://nolankido.com'
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
BASELINE = Path('_tests/fixtures/turn70-sitemap-2026-11-21.xml')
BASELINE_BLOB = '4c2d5148f089a4bb52738ac6771a2e1b73139d93'
BASELINE_COUNT = 230
ADDITIONS = frozenset(ORIGIN + route for route in (
    '/books/ai-works-human-decides/',
    '/technology/ai-research/',
    '/technology/ai-research/afri/',
    '/technology/ai-research/afri-001-costco/',
    '/books/the-definitive-guide-to-icm/',
    '/books/ai/',
    '/technology/ai-investment-decision-center/',
))


def locations(raw: bytes) -> list[str]:
    """Read direct loc elements from the real XML, not a raw string count."""
    xml = ET.fromstring(raw)
    if xml.tag != NS + 'urlset':
        raise ValueError('Expected sitemap urlset')
    result = []
    for node in xml:
        locs = node.findall(NS + 'loc')
        if (node.tag != NS + 'url' or len(locs) != 1 or len(locs[0])
                or not locs[0].text or not re.fullmatch(
                    re.escape(ORIGIN) + r'/(?:[a-z0-9-]+/)*', locs[0].text)
                or any(child.tag not in {NS + 'loc', NS + 'lastmod'} for child in node)):
            raise ValueError('Expected one direct canonical loc per sitemap record')
        result.append(locs[0].text)
    return result


def reviewed_urls(root: Path) -> frozenset[str]:
    raw = (root / BASELINE).read_bytes()
    blob = sha1(f'blob {len(raw)}\0'.encode('ascii') + raw).hexdigest()
    if blob != BASELINE_BLOB:
        raise ValueError('Historical sitemap bytes differ from the pinned evidence')
    old = locations(raw)
    if len(old) != BASELINE_COUNT or len(set(old)) != BASELINE_COUNT:
        raise ValueError('Historical sitemap membership is not the reviewed baseline')
    if ADDITIONS & set(old):
        raise ValueError('Reviewed additions must not duplicate historical routes')
    return frozenset(old) | ADDITIONS


def inventory_errors(expected, current):
    """Reject count-preserving substitutions as well as missing/duplicate URLs."""
    counts = Counter(current)
    return [f'{kind}: {url}' for kind, urls in (
        ('missing reviewed canonical', sorted(expected - counts.keys())),
        ('unexpected canonical', sorted(counts.keys() - expected)),
        ('duplicate canonical', sorted(url for url, n in counts.items() if n != 1)),
    ) for url in urls]


def assert_current_sitemap(testcase, root: Path) -> list[str]:
    current = locations((root / 'sitemap.xml').read_bytes())
    testcase.assertEqual(inventory_errors(reviewed_urls(root), current), [])
    return current
