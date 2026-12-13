"""Fast HTML5 validation before browser tests; requires requirements-test.txt."""
from pathlib import Path
import json
import sys

import html5lib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import build
import player_sitemap
import poker_episode
import poker_standoff_episode
import poker_reserve_day1_episode
import local_laptop_case
import reply_audit_case
import book_pages
import tenbb_companion
import check_live


def parse_errors(document: str) -> list:
    parser = html5lib.HTMLParser(strict=False)
    parser.parse(document)
    return parser.errors


def publication_paths(root: Path, pages: list[dict]) -> dict[str, Path]:
    """Include every source-validated standalone page, without reading the network."""
    paths = {page['path']: build.output_path(page['path']) for page in pages}
    manual = (
        (player_sitemap, player_sitemap.ROUTE, player_sitemap.RELATIVE),
        (poker_episode, poker_episode.ROUTE, poker_episode.OUTPUT),
        (poker_standoff_episode, poker_standoff_episode.ROUTE, poker_standoff_episode.OUTPUT),
        (poker_reserve_day1_episode, poker_reserve_day1_episode.ROUTE, poker_reserve_day1_episode.OUTPUT),
        (local_laptop_case, local_laptop_case.ROUTE, local_laptop_case.OUTPUT),
        (reply_audit_case, reply_audit_case.ROUTE, reply_audit_case.OUTPUT),
    )
    for registry, route, output in manual:
        if registry.record(root) is None:
            continue
        if route in paths:
            raise ValueError('Standalone HTML duplicates a manifest route: ' + route)
        paths[route] = output
    for book in book_pages.published(root):
        route = book_pages.route(book)
        if route in paths:
            raise ValueError('Standalone book duplicates a manifest or manual route: ' + route)
        paths[route] = Path('books') / book['slug'] / 'index.html'
    hub = book_pages.hub_record(root)
    if hub is not None:
        if hub['route'] in paths:
            raise ValueError('Books catalog duplicates a manifest or manual HTML page')
        paths[hub['route']] = book_pages.HUB_OUTPUT
    ai_hub = book_pages.ai_hub_record(root)
    if ai_hub is not None:
        if ai_hub['route'] in paths:
            raise ValueError('AI books collection duplicates a manifest or manual HTML page')
        paths[ai_hub['route']] = book_pages.AI_HUB_OUTPUT
    # The separately authored 10 BB guide has its own validated registration.
    # Excluding it here leaves a public sitemap page outside HTML5 checking.
    tenbb = tenbb_companion.record(root)
    if tenbb['route'] in paths:
        raise ValueError('Standalone 10 BB Playbook duplicates a manifest or manual HTML page')
    paths[tenbb['route']] = tenbb_companion.OUTPUT
    return paths


def public_html_download_paths(root: Path = ROOT) -> dict[str, Path]:
    """Include full HTML downloads registered for read-only production checks.

    The canonical sitemap pages are validated by publication_paths. Some
    downloadable noindex resources are complete browser-facing HTML documents
    with interactive controls. They must receive the same HTML5 parse, without
    treating them as indexable canonical pages.
    """
    result = {}
    for route, (status, expected) in check_live.targets(root).items():
        if not (route.startswith('/downloads/') and route.endswith('.html')):
            continue
        relative = Path(route.lstrip('/'))
        if '..' in relative.parts or status != 200:
            raise ValueError('Invalid public HTML download target: ' + route)
        path = root / relative
        if not path.is_file() or path.read_bytes() != expected:
            raise ValueError('Public HTML download bytes disagree with release inventory: ' + route)
        if not expected.lstrip().lower().startswith(b'<!doctype html'):
            raise ValueError('Public HTML download is not a complete HTML5 document: ' + route)
        result[route] = relative
    return result


def main() -> int:
    # Verify that the parser catches the exact class of release regression.
    good = '<!doctype html><html lang="en"><head><title>Check</title></head><body><section><div><p>Text</p></div></section></body></html>'
    bad = good.replace('</div></section>', '</div></div></section>')
    if parse_errors(good) or not parse_errors(bad):
        raise RuntimeError('HTML5 checker self-test failed')
    pages = publication_paths(ROOT, build.public_pages())
    downloads = public_html_download_paths(ROOT)
    overlapping = set(pages) & set(downloads)
    if overlapping:
        raise ValueError('HTML download conflicts with canonical route: ' + ', '.join(sorted(overlapping)))
    documents = {**pages, **downloads}
    failures = []
    for route, relative in documents.items():
        errors = parse_errors((ROOT / relative).read_text(encoding='utf-8'))
        if errors:
            failures.append({'path': route, 'errors': errors})
    print(json.dumps({'status': 'fail' if failures else 'pass',
                      'pages': len(pages), 'html_downloads': len(downloads),
                      'html_documents': len(documents), 'self_test': 'pass',
                      'failures': failures}, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
