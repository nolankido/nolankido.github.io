"""Offline negative controls for the investment center's post-release receipts.

No HTTP requests are made. Full local generation and separate live checks are
still mandatory before and after an approved release, respectively.
"""
from hashlib import sha256
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
sys.path.insert(0, str(ROOT / '_tests'))
import diagnose_live_crawl as live
import live_indexability_audit as crawl

HUB = '/technology/ai-investment-decision-center/'
TOOLS = {
    '/downloads/ai-investment-decision-center/economics.html',
    '/downloads/ai-investment-decision-center/scenarios.html',
    '/downloads/ai-investment-decision-center/risk.html',
    '/downloads/ai-investment-decision-center/decision-worksheet.html',
}
CONTEXT = {'/technology/', '/technology/ai-workflow-pilot/', '/resources/',
           '/books/one-workflow-at-a-time/'}
REQUIRED = {HUB, '/find/', '/sitemap.xml', *TOOLS, *CONTEXT}


def inventory():
    return {route: (404 if route == '/review-no-such-page-20261005/' else 200,
                    route.encode('utf-8')) for route in live.PRIORITY}


def row(path, **changes):
    result = {'path': path, 'status': 200, 'final_url': crawl.BASE + path,
              'canonical': [crawl.BASE + path], 'title': 'Fixture', 'h1': 1,
              'mime': 'text/html; charset=utf-8', 'schema_types': {'WebPage': 1},
              'robots': [], 'x_robots': [], 'internal_links': ['/', HUB]}
    result.update(changes)
    return result


def excluded_rows():
    return [row(p, canonical=[], schema_types={}, robots=[('robots', 'noindex')])
            for p in crawl.EXCLUDED]


class InvestmentReceiptTests(unittest.TestCase):
    def test_priority_includes_all_changed_public_surfaces(self):
        self.assertEqual(len(live.PRIORITY), len(set(live.PRIORITY)))
        self.assertTrue(REQUIRED <= set(live.PRIORITY), REQUIRED - set(live.PRIORITY))

    def test_missing_required_route_fails_before_any_get(self):
        for path in sorted(REQUIRED):
            fixture = inventory()
            fixture.pop(path, None)
            with self.subTest(path=path), \
                    patch.object(live.check_live, 'targets', return_value=fixture), \
                    patch.object(live.check_live, 'check') as check:
                with self.assertRaisesRegex(ValueError, 'Priority release targets are not registered'):
                    live.audit('priority', 1, 0, 1, only=['/'])
                check.assert_not_called()

    def test_complete_priority_receipts_bind_all_changed_bytes(self):
        fixture = inventory()
        with patch.object(live.check_live, 'targets', return_value=fixture), \
                patch.object(live.check_live, 'check', return_value=(True, 'fixture exact bytes')):
            report = live.audit('priority', 1, 0, 1)
        self.assertEqual(report['status'], 'pass')
        for path in REQUIRED:
            self.assertEqual(report['verified_routes'][path]['source_sha256'],
                             sha256(fixture[path][1]).hexdigest())

    def test_stale_or_missing_new_target_cannot_pass(self):
        for path in sorted({HUB, *TOOLS, *CONTEXT}):
            for message in ('HTTP 404, expected 200',
                            'Response bytes do not match the checked-out release'):
                def check(route, expected):
                    return (False, message) if route == path else (True, 'fixture exact bytes')
                with self.subTest(path=path, message=message), \
                        patch.object(live.check_live, 'targets', return_value=inventory()), \
                        patch.object(live.check_live, 'check', side_effect=check):
                    report = live.audit('priority', 1, 0, 1)
                self.assertEqual(report['status'], 'fail')
                self.assertEqual(report['observed_failure_routes'], [path])
                self.assertNotIn(path, report['verified_routes'])

    def test_transport_failure_not_misclassified(self):
        target = HUB
        def check(route, expected):
            return (False, 'URLError') if route == target else (True, 'fixture exact bytes')
        with patch.object(live.check_live, 'targets', return_value=inventory()), \
                patch.object(live.check_live, 'check', side_effect=check), \
                patch.object(live, 'inspect_transport', return_value='fixture DNS failure'):
            report = live.audit('priority', 1, 0, 1)
        self.assertEqual(report['status'], 'inconclusive')
        self.assertEqual(report['observed_failure_routes'], [])
        self.assertEqual(report['inconclusive_routes'], [target])

    def test_indexable_hub_and_excluded_tools_are_required(self):
        self.assertIn(HUB, crawl.SAMPLE)
        self.assertTrue(TOOLS <= set(crawl.EXCLUDED))
        self.assertTrue(TOOLS.isdisjoint(crawl.SAMPLE))
        self.assertEqual(len(crawl.SAMPLE), len(set(crawl.SAMPLE)))
        self.assertEqual(len(crawl.EXCLUDED), len(set(crawl.EXCLUDED)))

    def test_missing_hub_is_reported_even_when_not_in_sitemap(self):
        paths = [p for p in crawl.SAMPLE if p != HUB]
        issues, _ = crawl.assess(paths, [row(p) for p in paths], excluded=[])
        self.assertIn([HUB, 'priority sample missing from sitemap'], issues)
        self.assertIn([HUB, 'non-200 or fetch error'], issues)

    def test_hub_is_indexable_and_reachable_in_valid_fixture(self):
        paths = ['/', HUB]
        rows = [row(p) for p in paths] + excluded_rows()
        self.assertEqual(crawl.assess(paths, rows, priority=paths)[0], [])

    def test_hub_noindex_and_wrong_canonical_fail(self):
        paths = ['/', HUB]
        for changes, message in (
                ({'robots': [('robots', 'noindex')]}, 'unexpected noindex'),
                ({'canonical': [crawl.BASE + '/technology/']}, 'canonical mismatch')):
            issues, _ = crawl.assess(paths, [row('/'), row(HUB, **changes)],
                                     priority=paths, excluded=[])
            self.assertIn([HUB, message], issues)

    def test_each_tool_requires_global_noindex_and_exact_html(self):
        paths = ['/', HUB]
        for tool in sorted(TOOLS):
            for changes, message in (
                    ({'robots': []}, 'excluded utility missing noindex'),
                    ({'robots': [('googlebot', 'noindex')]}, 'excluded utility missing noindex'),
                    ({'status': 404}, 'excluded utility fetch/status failure'),
                    ({'mime': 'text/plain'}, 'excluded utility HTML response failure'),
                    ({'final_url': crawl.BASE + HUB}, 'excluded utility redirect or final URL differs')):
                with self.subTest(tool=tool, change=changes):
                    rows = [row(p) for p in paths] + excluded_rows()
                    next(r for r in rows if r['path'] == tool).update(changes)
                    issues, _ = crawl.assess(paths, rows, priority=paths)
                    self.assertIn([tool, message], issues)

    def test_tools_must_not_enter_sitemap(self):
        for tool in sorted(TOOLS):
            paths = ['/', HUB, tool]
            rows = [row('/'), row(HUB)] + excluded_rows()
            issues, _ = crawl.assess(paths, rows, priority=['/', HUB])
            self.assertIn([tool, 'excluded utility in sitemap'], issues)


if __name__ == '__main__':
    unittest.main()
