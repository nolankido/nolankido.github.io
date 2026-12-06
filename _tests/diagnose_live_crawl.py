#!/usr/bin/env python3
"""Bounded public GET diagnostics for priority routes or the full release.

This supplements the frozen production verifier. It never submits forms or
uses private credentials. Network errors are inconclusive and must never
be reported as observed HTTP 404s. Only public GET responses are checked.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import check_live

PRIORITY = (
    '/', '/about/', '/about/accounting-research/', '/bio/', '/start-here/', '/technology/',
    '/technology/ai-research/', '/downloads/ai-financial-analysis-benchmark-protocol.md',
    '/technology/ai-research/afri/', '/downloads/afri-study-register.json',
    '/downloads/afri-citation-reproduction-guide.md',
    '/downloads/ai-research-evidence-matrix.json',
    '/technology/ai-research/afri-001-costco/', '/downloads/afri-001-costco-reference.json',
    '/downloads/afri-001-intended-prompts.md', '/downloads/afri-001-verify.py',
    '/technology/checking-ai-website-changes/',
    '/technology/ai-website-visibility/', '/technology/ai-workflow-pilot/',
    # Turn 35: the canonical hub, four noindex tools and every changed reader entry.
    '/technology/ai-investment-decision-center/', '/resources/',
    '/downloads/ai-investment-decision-center/economics.html',
    '/downloads/ai-investment-decision-center/scenarios.html',
    '/downloads/ai-investment-decision-center/risk.html',
    '/downloads/ai-investment-decision-center/decision-worksheet.html',
    '/ai-in-real-life/', '/poker/', '/poker/free-poker-learning-path/', '/poker/10bb/', '/books/',
    '/books/ai/',
    '/books/one-workflow-at-a-time/',
    '/books/how-to-play-no-limit-texas-holdem/',
    '/books/ai-works-human-decides/',
    '/books/the-definitive-guide-to-icm/',
    '/creative/', '/find/', '/notes/keep-the-judgment/',
    '/assets/social/reader-creative.png',
    '/assets/social/practical-ai.png',
    '/assets/social/ai-time-savings.png',
    '/assets/social/reader-poker-no-limit-holdem-guide.png',
    '/assets/social/keep-the-judgment.png',
    '/assets/social/reader-poker-tournament-equity.png',
    '/downloads/ai-human-decision-review-worksheet.md',
    '/downloads/nolan-kido-book-edition-verification.md',
    '/downloads/nolan-kido-book-edition-evidence.json',
    '/assets/nolan-kido-identity.jsonld', '/assets/book-reader-journey.css',
    '/technology/local-ai-review-replies/',
    '/technology/ai-book-continuity-checker/',
    '/technology/dinner-on-time/',
    '/technology/task-brief/', '/technology/check-ai-answers/',
    '/downloads/one-workflow-ai-pilot-worksheet.md',
    '/downloads/holdem-river-call-check-worksheet.md',
    '/downloads/website-check-offline-runbook.md',
    '/downloads/ten-bb-tournament-checklist.md',
    '/downloads/ten-bb-playbook-icm-verify.py',
    '/downloads/gsc-period-compare.py',
    '/downloads/gsc-download-verify.py',
    '/robots.txt', '/sitemap.xml',
    '/assets/social/nolan-kido-ai.png',
    '/review-no-such-page-20261005/',
)


def inspect_transport(route: str) -> str:
    """Retry a failed transport once with a readable, bounded reason.

    This is diagnostic only. It cannot replace an exact-byte pass from the
    production verifier, even if the endpoint now responds with HTTP 200.
    """
    request = urllib.request.Request(
        check_live.ORIGIN + route + '?diagnostic=' + str(time.time_ns()),
        headers={'Cache-Control': 'no-cache', 'Accept-Encoding': 'identity',
                 'User-Agent': 'NolanKidoReleaseCheck/1.0'}, method='GET')
    try:
        opener = urllib.request.build_opener(check_live.SameOriginRedirect())
        with opener.open(request, timeout=12) as response:
            return 'separate diagnostic HTTP ' + str(response.code) + ' (bytes not compared)'
    except urllib.error.HTTPError as error:
        return 'separate diagnostic HTTP ' + str(error.code) + ' (bytes not compared)'
    except (OSError, urllib.error.URLError) as error:
        reason = str(getattr(error, 'reason', error)).replace('\n', ' ').strip()
        return type(error).__name__ + ': ' + reason[:160]


def classify_failure(message: str) -> str:
    """Only actual HTTP errors or byte differences establish a release mismatch.

    DNS, TLS, timeout and unrecognized tool failures remain inconclusive.
    A later diagnostic GET is not an exact-byte comparison of the failed GET.
    """
    if message.startswith('HTTP ') or message == 'Response bytes do not match the checked-out release':
        return 'observed_mismatch'
    return 'inconclusive'


def exit_code(report: dict) -> int:
    return {'pass': 0, 'fail': 1, 'inconclusive': 2}[report['status']]


def audit(scope: str, attempts: int, interval: int, workers: int,
          only: list[str] | None = None) -> dict:
    # CLI argument choices do not protect callers that invoke audit() directly.
    # A zero-target audit must never certify an empty release as a 0/0 pass.
    if scope not in ('priority', 'all'):
        raise ValueError('Release scope must be priority or all')
    if not 1 <= attempts <= 8 or not 0 <= interval <= 30 or not 1 <= workers <= 4:
        raise ValueError('Invalid bounded release retry settings')
    all_targets = check_live.targets()
    if scope == 'priority':
        missing = [route for route in PRIORITY if route not in all_targets]
        if missing:
            raise ValueError('Priority release targets are not registered: ' + ', '.join(missing))
    targets = {route: all_targets[route] for route in PRIORITY} if scope == 'priority' else all_targets
    if only:
        if len(only) != len(set(only)):
            raise ValueError('Duplicate --only route')
        unknown = [route for route in only if route not in targets]
        if unknown:
            raise ValueError('Unknown selected release route: ' + ', '.join(unknown))
        targets = {route: targets[route] for route in only}
    if not targets:
        raise ValueError('Release audit has no registered targets to verify')
    pending = dict(targets)
    # The strongest failure is the evidence used for classification.
    # A later transport error cannot erase an earlier observed HTTP/byte
    # mismatch. The most recent result is separately preserved for diagnosis.
    failures = {}
    latest_failures = {}
    verified = {}
    for index in range(attempts):
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(lambda item: (item[0], *check_live.check(*item)), pending.items()))
        for route, passed, message in results:
            if passed:
                # This is a completed status-bearing GET and exact-byte
                # comparison from check_live.check(), not a cached HTML extract.
                expected_status, expected_body = targets[route]
                verified[route] = {
                    'http_status': expected_status,
                    'source_sha256': sha256(expected_body).hexdigest(),
                    'verified_attempt': index + 1,
                    'evidence': message,
                }
                pending.pop(route)
                failures.pop(route, None)
                latest_failures.pop(route, None)
            else:
                latest_failures[route] = message
                if (route not in failures
                        or classify_failure(message) == 'observed_mismatch'
                        or classify_failure(failures[route]) != 'observed_mismatch'):
                    failures[route] = message
        if not pending:
            break
        if index + 1 < attempts:
            time.sleep(interval)
    diagnostics = {}
    for route, message in latest_failures.items():
        if message in {'URLError', 'OSError'}:
            diagnostics[route] = inspect_transport(route)
    observed = sorted(route for route, message in failures.items()
                      if classify_failure(message) == 'observed_mismatch')
    inconclusive = sorted(route for route, message in failures.items()
                          if classify_failure(message) == 'inconclusive')
    state = 'fail' if observed else ('inconclusive' if inconclusive else 'pass')
    return {'scope': scope, 'selection': 'explicit' if only else scope,
            'status': state, 'total': len(targets),
            'attempts_configured': attempts, 'attempts_used': index + 1,
            'retry_interval_seconds': interval,
            'passed': len(verified), 'failed': len(pending),
            'verified_routes': {route: verified[route] for route in sorted(verified)},
            'observed_failed': len(observed), 'inconclusive_count': len(inconclusive),
            'observed_failure_routes': observed, 'inconclusive_routes': inconclusive,
            'failures': failures,
            'latest_failures': {route: latest_failures[route] for route in sorted(latest_failures)},
            'transport_diagnostics': diagnostics,
            'read_only': True, 'exact_byte_comparison': True}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', choices=('priority', 'all'), default='priority')
    # Manual long-window checks can outlast GitHub Pages propagation after
    # a successful build. Keep the original fast defaults and a hard ceiling.
    parser.add_argument('--attempts', type=int, choices=range(1, 9), default=2,
                        help='Attempts per remaining target, 1..8 (default: 2)')
    parser.add_argument('--interval', type=int, choices=range(0, 31), default=2,
                        help='Seconds between attempts, 0..30 (default: 2)')
    parser.add_argument('--workers', type=int, choices=range(1, 5), default=2)
    parser.add_argument('--only', action='append', metavar='/PATH',
                        help='Check only named registered routes; repeat to select multiple')
    args = parser.parse_args(argv)
    try:
        report = audit(args.scope, args.attempts, args.interval, args.workers,
                       only=args.only)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, sort_keys=True, indent=2))
    return exit_code(report)


if __name__ == '__main__':
    raise SystemExit(main())
