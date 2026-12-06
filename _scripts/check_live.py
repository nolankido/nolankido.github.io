#!/usr/bin/env python3
"""Read-only public release verification. GET requests only; no form submissions or credentials."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import build
import player_sitemap
import poker_episode
import poker_standoff_episode
import poker_reserve_day1_episode
import local_laptop_case
import reply_audit_case
import book_pages
import tenbb_companion
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://nolankido.com'
LIMIT = 2 * 1024 * 1024


def targets(root: Path = ROOT) -> dict[str, tuple[int, bytes]]:
    pages = build.public_pages(root)
    result = {}
    for page in pages:
        route = page['path']
        relative = route.lstrip('/') + ('index.html' if route.endswith('/') else '')
        result[route] = (200, (root / relative).read_bytes())
    manual_profile = player_sitemap.record(root)
    if manual_profile is not None:
        route = player_sitemap.ROUTE
        if route in result:
            raise ValueError('Manual player page duplicates an existing generated route')
        result[route] = (200, (root / player_sitemap.RELATIVE).read_bytes())
    manual_episode = poker_episode.record(root)
    if manual_episode is not None:
        route = manual_episode['route']
        if route in result:
            raise ValueError('Manual episode conflicts with a manifest route')
        result[route] = (200, (root / poker_episode.OUTPUT).read_bytes())
    standoff_episode = poker_standoff_episode.record(root)
    if standoff_episode is not None:
        route = standoff_episode['route']
        if route in result:
            raise ValueError('Stand Off episode conflicts with a manifest or manual route')
        result[route] = (200, (root / poker_standoff_episode.OUTPUT).read_bytes())
    reserve_episode = poker_reserve_day1_episode.record(root)
    if reserve_episode is not None:
        route = reserve_episode['route']
        if route in result:
            raise ValueError('Reserve companion conflicts with a manifest or manual route')
        result[route] = (200, (root / poker_reserve_day1_episode.OUTPUT).read_bytes())
    laptop = local_laptop_case.record(root)
    if laptop is not None:
        if laptop['path'] in result:
            raise ValueError('Local AI guide route conflicts with manifest page')
        result[laptop['path']] = (200, (root / local_laptop_case.OUTPUT).read_bytes())
        result['/' + local_laptop_case.TOOL.as_posix()] = (200, (root / local_laptop_case.TOOL).read_bytes())
    reply_case = reply_audit_case.record(root)
    if reply_case is not None:
        if reply_case['path'] in result:
            raise ValueError('Independent reply case duplicates a manifest route')
        result[reply_case['path']] = (200, (root / reply_audit_case.OUTPUT).read_bytes())
        result['/' + reply_audit_case.TOOL.as_posix()] = (200, (root / reply_audit_case.TOOL).read_bytes())
    for book in book_pages.published(root):
        route = book_pages.route(book)
        if route in result:
            raise ValueError('Standalone book duplicates a manifest or manual route: ' + route)
        relative = Path('books') / book['slug'] / 'index.html'
        result[route] = (200, (root / relative).read_bytes())
    hub = book_pages.hub_record(root)
    if hub is not None:
        if hub['route'] in result:
            raise ValueError('Books catalog duplicates a manifest or manual route')
        result[hub['route']] = (200, (root / book_pages.HUB_OUTPUT).read_bytes())
    ai_hub = book_pages.ai_hub_record(root)
    if ai_hub is not None:
        if ai_hub['route'] in result:
            raise ValueError('AI books collection duplicates a manifest or manual route')
        result[ai_hub['route']] = (200, (root / book_pages.AI_HUB_OUTPUT).read_bytes())
    approved_tenbb = tenbb_companion.record(root)
    if approved_tenbb['route'] in result:
        raise ValueError('Standalone 10 BB Playbook duplicates a manifest or manual route')
    result[approved_tenbb['route']] = (200, (root / tenbb_companion.OUTPUT).read_bytes())
    assets = ['downloads/poker-cash-study.md', 'assets/poker-topics.css', 'assets/poker-journeys.css', 'assets/poker-study-tools.css', 'assets/poker-study-tools.js', 'assets/poker-finder.css', 'assets/poker-finder.js', 'downloads/poker-math-reference.md', 'downloads/poker-resource-directory.md', 'downloads/poker-resource-directory.json', 'assets/poker-fieldguide.css', 'assets/poker-resources.css', 'assets/poker-resources.js', 'assets/poker-reader.css', 'assets/poker-library.js', 'downloads/poker-short-stack-record.md', 'downloads/poker-study-cycle.md', 'downloads/poker-results-review.md', 'downloads/poker-episode-plan.md', 'downloads/poker-watch-along.md', 'downloads/poker-viewer-reference.md', 'assets/poker.css', 'poker/feed.xml', 'downloads/poker-session-debrief.md', 'assets/hubs.css', 'downloads/poker-hand-review.md', 'downloads/poker-hand-review-example-ak.md', 'downloads/poker-hand-review-example-64o.md', 'downloads/poker-hand-review-example-77.md', 'downloads/poker-hand-review-practice-01.md', 'downloads/poker-hand-review-practice-01-key.md', 'downloads/poker-hand-review-practice-01.html', 'downloads/poker-hand-review-practice-01-key.html', 'assets/contact.js', 'assets/site.css', 'styles.css', 'favicon.svg', 'robots.txt', 'feed.xml', 'sitemap.xml', 'nolan-kido.vcf', 'card/qr.svg', '.well-known/security.txt']
    assets += ['downloads/poker-pot-odds-sensitivity-workbook.md',
               'downloads/poker-pot-odds-sensitivity-verify.py',
               'downloads/poker-pot-odds-sensitivity-lab.html']
    assets += ['downloads/' + name + '.md' for name in ['poker-event-planner', 'poker-hand-capture', 'poker-resource-check']]
    assets += ['assets/search-visibility.css', 'assets/first-steps.css', 'downloads/creative-brief.txt']
    assets += ['assets/workflow-time.js', 'assets/workflow-evidence.css', 'assets/project-fragment-arrivals.js', 'downloads/workflow-time-review.txt', 'downloads/website-check-reproduction.py', 'downloads/website-check-evidence.json', 'downloads/website-check-offline-runbook.md']
    assets += ['assets/review-reply-pilot.css', 'assets/review-reply-pilot.js']
    assets += ['downloads/ai-workflow-pilot-blank.csv',
               'downloads/ai-workflow-pilot-example.csv',
               'downloads/ai-workflow-pilot-audit.py',
               'downloads/review-reply-paired-pilot-instructions.md',
               'downloads/review-reply-paired-pilot-blank.csv',
               'downloads/ai-operations-exception-source.json',
               'downloads/ai-operations-exception-worksheet.md']
    assets += ['downloads/living-well-wine-tasting-notes.md']
    assets += ['assets/incremental-game-loop.css', 'assets/incremental-game-loop.js',
               'downloads/incremental-game-first-minute-playtest.md']
    assets += ['assets/incremental-upgrade-payback.css', 'assets/incremental-upgrade-payback.js',
               'downloads/incremental-upgrade-payback-worksheet.md']
    assets += ['downloads/ai-search-visibility-monthly-worksheet.md',
               'downloads/ai-financial-analysis-benchmark-protocol.md',
               'downloads/afri-001-costco-reference.json', 'downloads/afri-001-intended-prompts.md', 'downloads/afri-001-verify.py',
               'downloads/afri-study-register.json', 'downloads/afri-citation-reproduction-guide.md', 'downloads/ai-research-evidence-matrix.json']
    assets += ['downloads/review-reply-owner-approval-checklist.md', 'downloads/review-reply-time-break-even.md']
    assets += ['downloads/ai-citation-panel-audit.py',
               'downloads/ai-citation-panel-blank.csv',
               'downloads/ai-citation-panel-synthetic.csv']
    assets += ['downloads/ai-answer-sprint-25-prompts.csv',
               'downloads/ai-answer-sprint-25-blank.csv',
               'downloads/ai-answer-sprint-25-audit.py',
               'downloads/ai-answer-sprint-25-roster-blank.csv',
               'downloads/ai-answer-sprint-25-submitted-prompts-blank.csv']
    assets += ['technology/feed.xml', 'assets/practical-discovery.css', 'assets/work/task-brief-preview.png', 'assets/work/ai-time-savings-preview.png']
    assets += ['assets/ai-task-choice.css', 'assets/ai-task-choice.js', 'downloads/should-i-use-ai.txt', 'favicon.png', 'apple-touch-icon.png']
    assets += ['assets/summary-review.css', 'downloads/ai-summary-review.txt']
    assets += ['assets/answer-review.css', 'downloads/ai-answer-review.txt',
               'downloads/ai-answer-quick-check.txt', 'downloads/ai-stop-rules-field-guide.md']
    assets += ['assets/search-entrypoints.css', 'assets/author-archive.css', 'assets/resources-reader.css', 'assets/living-well-reader.css']
    assets += ['assets/standalone-section-arrivals.css']
    # Exact release checks for the original worksheets and social topic
    # cards linked from the two separately published book pages.
    assets += ['downloads/ten-bb-playbook-icm-verify.py',
               'downloads/ten-bb-tournament-checklist.md']
    assets += ['downloads/one-workflow-ai-pilot-worksheet.md',
               'downloads/ai-human-decision-review-worksheet.md',
               'downloads/holdem-river-call-check-worksheet.md',
               'assets/book-reader-journey.css',
               'downloads/nolan-kido-book-edition-verification.md',
               'downloads/nolan-kido-book-edition-evidence.json',
               'assets/social/ai-time-savings.png',
               'assets/social/reader-poker-no-limit-holdem-guide.png',
               'assets/social/reader-creative.png',
               'assets/social/practical-ai.png',
               'assets/social/keep-the-judgment.png',
               'assets/social/reader-poker-tournament-equity.png']
    assets += ['assets/practical-ai-path.css', 'downloads/practical-ai-workbook.txt']
    assets += ['assets/visibility-projects.css', 'assets/projects/preflight-holmes-report.png',
               'downloads/book-continuity-editorial-review-log.md',
               'assets/projects/preflight-LICENSE.txt', 'assets/projects/dinner-on-time-preview.jpg',
               'assets/projects/rightsreceipt-harbor.svg',
               'downloads/rightsreceipt-local-software-acceptance.md',
               'downloads/local-ai-test-record.json',
               'downloads/local-hosted-ai-comparison-protocol.md',
               'downloads/local-hosted-ai-comparison-blank.csv',
               'downloads/public-notes-action-record.txt']
    assets += ['fad988cb80ec4bc36cf2965cf1c64577.txt']
    assets += ['assets/practical-ai-navigation.css', 'downloads/poker-beginner-study-card.txt', 'assets/poker-beginner-path.css']
    assets += ['downloads/poker-beginner-checkpoint.txt', 'assets/poker-comics.css']
    assets += [p.relative_to(root).as_posix() for p in sorted((root / 'assets/poker/comics').glob('*')) if p.is_file()]
    assets += ['assets/poker-uncertainty.css', 'downloads/poker-under-uncertainty-reproduce.py', 'downloads/poker-under-uncertainty-evidence.json',
               'downloads/poker-opponent-frequency-evidence-workbook.md', 'downloads/poker-opponent-frequency-verify.py']
    assets += ['assets/poker-session.css', 'downloads/poker-first-session.md']
    assets += ['assets/poker-budget.css', 'downloads/poker-tournament-trip-budget.md']
    assets += ['assets/poker-discovery.css']
    assets += ['assets/poker-course.css', 'assets/poker-course.js', 'assets/poker-beginner-practice.css', 'assets/poker-beginner-practice.js', 'assets/poker-hand-lab.css', 'assets/poker-hand-lab.js', 'assets/poker-round-practice.css', 'assets/poker-round-practice.js']
    assets += ['assets/poker-progress.css', 'assets/poker-progress.js']
    assets += ['downloads/reply-audit-boundary-probes.py',
               'downloads/review-reply-independent-audit.py']
    assets += ['downloads/portland-meadows-ep1-scene-claims.json',
               'downloads/poker-vlog-fact-gate.py',
               'downloads/poker-vlog-truth-to-screen-qa.md',
               'downloads/nolanpoker-content-production-receipt.md',
               'downloads/nolanpoker-content-production-evidence-ledger.md',
               'downloads/portland-meadows-public-transcript-audit-2026-11-20.json',
               'downloads/nolanpoker-video-title-link-audit-2026-11-20.json',
               'downloads/nolanpoker-local-video-qa.html',
               'downloads/nolanpoker-public-youtube-review.html',
               'downloads/portland-meadows-organizer-schedule-2026.json',
               'downloads/portland-meadows-result-source-audit-2026-11-20.json',
               'downloads/portland-meadows-aug20-event-results-confirmation-request.md']
    assets += ['downloads/portland-meadows-standoff-ak-source-ledger.json',
               'downloads/portland-meadows-standoff-ak-gate.py']
    assets += ['downloads/reserve-day1-public-source-ledger.json']
    assets += ['assets/poker/video-thumbnails/reserve-day-1.jpg']
    assets += ['downloads/source-notes-audit.py',
               'downloads/identity-evidence-gate.py',
               'downloads/identity-evidence-case-workbook.md',
               'downloads/nolan-kido-public-profile-kit.md']
    assets += ['downloads/gsc-monthly-local-audit.py',
               'downloads/gsc-period-compare.py',
               'downloads/visibility-private-scorecard.py',
               'downloads/gsc-download-verify.py',
               'downloads/gsc-synthetic-dates.csv',
               'downloads/gsc-synthetic-pages.csv']
    assets += ['assets/poker-school.css', 'assets/poker-school-interest.js']
    assets += ['assets/poker-venue.css', 'downloads/thunder-valley-first-visit.md']
    assets += ['assets/poker-multiway.css', 'downloads/poker-multiway-review.md']
    assets += ['assets/poker-short-stack.css', 'downloads/short-stack-icm-example.py',
               'downloads/tournament-equity-three-player-verify.py',
               'downloads/poker-multiway-icm-workbook.md', 'downloads/poker-multiway-icm-verify.py',
               'downloads/eight-bb-shove-branch-verify.py',
               'downloads/ten-bb-bubble-icm.py', 'downloads/ten-bb-bubble-study-sheet.md',
               'downloads/poker-tournament-prize-pool-ledger.md',
               'downloads/poker-plo-wrap-enumerator.py', 'downloads/poker-plo-after-play-review.md']
    assets += ['downloads/poker-plo-flush-pair-enumerator.py',
               'downloads/poker-plo-flush-after-play.md']
    assets += ['downloads/poker-omaha-hilo-split-enumerator.py',
               'downloads/poker-omaha-hilo-split-review.md']
    assets += ['downloads/poker-stud8-razz-seven-card-check.py',
               'downloads/poker-stud8-razz-seven-card-review.md']
    # PBG-10: real public downloads used by the exact clean-outs turn lesson.
    assets += ['downloads/holdem-clean-outs-turn-study.md',
               'downloads/holdem-clean-outs-turn-verify.py']
    assets += ['assets/poker/uncertainty-' + name + '.png' for name in ['precision', 'bayes', 'boundary']]
    assets += ['assets/site-fonts.css', 'assets/page-sharing.css', 'assets/page-sharing.js']
    assets += [entry['path'] for entry in build.font_delivery.local_files(root)]
    assets += ['assets/task-brief.css', 'assets/task-brief.js', 'downloads/ai-task-brief.txt']
    assets += ['assets/entrypoints.css', 'assets/site-find.css', 'assets/site-find.js', 'assets/reading.css', 'writing.xml']
    assets += ['downloads/' + name + '.md' for name in ['decision-record', 'tool-trust-check', 'learning-loop']]
    assets += ['assets/living-well.css', 'living-well/feed.xml', 'assets/living-well-directory.css', 'assets/living-well-directory.js']
    assets += [str(path) for path in build.living_well.worksheet_exports()]
    assets += [str(path) for path in build.living_well.utility.worksheet_exports(build.living_well.load(root))]
    assets += ['assets/everyday-tasks.css', 'assets/site-core.css', 'assets/public-profile.css', 'assets/public-profile.js', 'assets/about-reader.css']
    assets += [str(path) for path in build.public_profile.EXPORTS.values()]
    # Verify the public machine-readable author/book graph as an exact release asset.
    assets += ['assets/nolan-kido-identity.jsonld']
    sharing = build.presentation.load(root, pages)
    assets += sorted({card['src'].lstrip('/') for card in [sharing['default'], *sharing['pages'].values()]})
    catalog = build.poker_content.load(root)
    assets += sorted({e['image']['src'].lstrip('/') for e in catalog['entries'] if e.get('image')})
    for path in build.ai_investment_tools.public_assets(root):
        if path in assets or '/' + path in result:
            raise ValueError('Investment tool duplicates an existing release target: ' + path)
        assets.append(path)
    for path in assets:
        result['/' + path] = (200, (root / path).read_bytes())
    not_found = (root / '404.html').read_bytes()
    for route in ['/review-no-such-page-20261005/', '/SITE_REVIEW.md', '/_source/site.json', '/_scripts/build.py']:
        result[route] = (404, not_found)
    return result


class SameOriginRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url = urlsplit(newurl)
        if url.scheme != 'https' or url.netloc != 'nolankido.com':
            raise urllib.error.URLError('Unexpected cross-origin redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check(route: str, expected: tuple[int, bytes]) -> tuple[bool, str]:
    if not route.startswith('/') or route.startswith('//') or '?' in route or '#' in route:
        return False, 'Invalid local route'
    request = urllib.request.Request(ORIGIN + route + '?release-check=' + str(time.time_ns()), headers={
        'Cache-Control': 'no-cache', 'Accept-Encoding': 'identity', 'User-Agent': 'NolanKidoReleaseCheck/1.0'
    }, method='GET')
    opener = urllib.request.build_opener(SameOriginRedirect())
    try:
        try:
            response = opener.open(request, timeout=12)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            status, body = response.code, response.read(LIMIT + 1)
            final_url = urlsplit(response.geturl())
        if status != expected[0]:
            return False, 'HTTP ' + str(status) + ', expected ' + str(expected[0])
        # Same-origin redirects may still serve identical bytes from another
        # route. For SEO and downloads, those bytes do not verify the requested
        # canonical URL. A query-only rewrite is harmless; a path hop is not.
        if (final_url.scheme != 'https' or final_url.netloc != 'nolankido.com'
                or final_url.path != route):
            return False, 'HTTP ' + str(status) + '; final URL changed registered route'
        if body != expected[1]:
            return False, 'Response bytes do not match the checked-out release'
        return True, 'HTTP ' + str(status) + '; exact release bytes'
    except (OSError, urllib.error.URLError) as error:
        return False, type(error).__name__



def selected_targets(available: dict[str, tuple[int, bytes]], only: list[str] | None) -> dict[str, tuple[int, bytes]]:
    """Keep only explicitly registered public routes; no arbitrary URLs or redirects."""
    if not only:
        return available
    if len(only) != len(set(only)):
        raise ValueError('Duplicate --only route')
    unknown = [route for route in only if route not in available]
    if unknown:
        raise ValueError('Unknown release target: ' + ', '.join(unknown))
    return {route: available[route] for route in only}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--attempts', type=int, default=1)
    parser.add_argument('--interval', type=int, default=10)
    parser.add_argument('--only', action='append', metavar='/PATH',
                        help='Verify only this registered public route; repeat for multiple routes')
    args = parser.parse_args()
    if not 1 <= args.attempts <= 12 or not 0 <= args.interval <= 30:
        parser.error('attempts must be 1..12 and interval must be 0..30 seconds')
    try:
        pending = selected_targets(targets(), args.only)
    except ValueError as error:
        parser.error(str(error))
    total = len(pending)
    failures = {}
    for attempt in range(args.attempts):
        def run(item):
            route, value = item
            return route, *check(route, value)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(run, list(pending.items())))
        for route, ok, message in results:
            if ok:
                print('PASS ' + route + ': ' + message, flush=True)
                pending.pop(route)
                failures.pop(route, None)
            else:
                failures[route] = message
        if not pending:
            print(f'PASS {total}/{total} live targets. Public GET requests only; no form submissions.', flush=True)
            return 0
        if attempt + 1 < args.attempts:
            print(f'Waiting for {len(pending)} live targets; attempt {attempt + 1}.', flush=True)
            time.sleep(args.interval)
    for route, message in failures.items():
        print('FAIL ' + route + ': ' + message, flush=True)
    return 1

if __name__ == '__main__':
    raise SystemExit(main())
