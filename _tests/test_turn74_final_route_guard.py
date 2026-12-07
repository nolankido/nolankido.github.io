"""Turn 74: a matching body is not proof of the requested canonical route.

Use an in-memory opener only. No public HTTP request, credentials, external
tools, CI or assumptions about actual current deployment are involved.
"""
from email.message import Message
from pathlib import Path
import sys
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
sys.path.insert(0, str(ROOT / '_tests'))
import check_live
import diagnose_live_crawl


class Response:
    def __init__(self, status: int, body: bytes, final_url: str, robots_headers):
        self.code = status
        self._body = body
        self._url = final_url
        self.headers = Message()
        for value in robots_headers:
            self.headers['x-robots-tag'] = value

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self, limit: int):
        return self._body[:limit]

    def geturl(self):
        return self._url


class Opener:
    def __init__(self, response):
        self.response = response
        self.requests = []

    def open(self, request, timeout=12):
        self.requests.append(request)
        return self.response


class Turn74FinalRoute(unittest.TestCase):
    def inspect(self, route, expected, status, body, final_url, robots_headers=()):
        opener = Opener(Response(status, body, final_url, robots_headers))
        with patch.object(check_live.urllib.request, 'build_opener',
                          return_value=opener), \
             patch.object(check_live.time, 'time_ns', return_value=1234):
            result = check_live.check(route, expected)
        self.assertEqual(len(opener.requests), 1)
        self.assertEqual(opener.requests[0].get_method(), 'GET')
        self.assertEqual(opener.requests[0].full_url,
                         check_live.ORIGIN + route + '?release-check=1234')
        return result

    def test_matching_bytes_on_original_url_pass(self):
        self.assertEqual(self.inspect(
            '/start-here/', (200, b'<main>start</main>'), 200,
            b'<main>start</main>',
            'https://nolankido.com/start-here/?release-check=1234'),
            (True, 'HTTP 200; exact release bytes'))

    def test_query_stripping_does_not_fail_canonical_path(self):
        self.assertEqual(self.inspect(
            '/start-here/', (200, b'page'), 200, b'page',
            'https://nolankido.com/start-here/'),
            (True, 'HTTP 200; exact release bytes'))

    def test_redirect_to_different_path_cannot_claim_success(self):
        ok, reason = self.inspect(
            '/start-here/', (200, b'identical'), 200, b'identical',
            'https://nolankido.com/technology/')
        self.assertFalse(ok)
        self.assertEqual(reason,
                         'HTTP 200; final URL changed registered route')
        self.assertEqual(diagnose_live_crawl.classify_failure(reason),
                         'observed_mismatch')

    def test_html_file_alias_does_not_pass_for_directory_canonical(self):
        ok, reason = self.inspect(
            '/poker/10bb/', (200, b'guide'), 200, b'guide',
            'https://nolankido.com/poker/10bb/index.html')
        self.assertFalse(ok)
        self.assertIn('final URL changed registered route', reason)

    def test_expected_404_on_original_path_passes(self):
        self.assertEqual(self.inspect(
            '/review-no-such-page-20261005/', (404, b'error'), 404, b'error',
            'https://nolankido.com/review-no-such-page-20261005/'),
            (True, 'HTTP 404; exact release bytes'))

    def test_expected_404_redirect_to_another_error_path_fails(self):
        ok, reason = self.inspect(
            '/review-no-such-page-20261005/', (404, b'error'), 404, b'error',
            'https://nolankido.com/404.html')
        self.assertFalse(ok)
        self.assertIn('final URL changed registered route', reason)

    def test_status_mismatch_is_reported_before_any_redirect_question(self):
        self.assertEqual(self.inspect(
            '/books/', (200, b'expected'), 404, b'expected',
            'https://nolankido.com/404.html'),
            (False, 'HTTP 404, expected 200'))

    def test_byte_mismatch_still_fails_without_false_redirect_error(self):
        self.assertEqual(self.inspect(
            '/books/', (200, b'expected'), 200, b'other',
            'https://nolankido.com/books/'),
            (False, 'Response bytes do not match the checked-out release'))

    def test_redirect_handler_rejects_cross_origin_even_for_identical_bytes(self):
        handler = check_live.SameOriginRedirect()
        request = urllib.request.Request('https://nolankido.com/start-here/')
        with self.assertRaisesRegex(urllib.error.URLError, 'Unexpected cross-origin'):
            handler.redirect_request(
                request, None, 301, 'Moved', {},
                'https://www.nolankido.com/start-here/')

    def test_registered_static_asset_route_can_pass(self):
        self.assertEqual(self.inspect(
            '/downloads/ten-bb-tournament-checklist.md',
            (200, b'# worksheet'), 200, b'# worksheet',
            'https://nolankido.com/downloads/ten-bb-tournament-checklist.md'),
            (True, 'HTTP 200; exact release bytes'))

    def test_blocking_header_fails_even_with_matching_bytes(self):
        for route, headers, directive in (
            ('/about/', ('max-snippet:50', 'NoSnippet'), 'nosnippet'),
            ('/poker/10bb/', ('Googlebot: Max-Snippet : 0, follow',), 'max-snippet:0'),
            ('/about/', ('bingbot: index, googlebot: none',), 'none'),
            ('/about/', ('noindex, follow',), 'noindex'),
        ):
            with self.subTest(route=route, headers=headers):
                ok, reason = self.inspect(route, (200, b'page'), 200, b'page',
                                          check_live.ORIGIN + route, headers)
                self.assertFalse(ok)
                self.assertEqual(reason,
                                 f'HTTP 200; X-Robots-Tag blocks Google indexing or snippets ({directive})')
                self.assertEqual(diagnose_live_crawl.classify_failure(reason), 'observed_mismatch')

    def test_header_rules_for_other_crawlers_and_allowed_google_previews_pass(self):
        headers = ('googlebot-news: nosnippet, max-snippet:0',
                   'otherbot: none', 'googlebot: max-snippet:50, max-image-preview:none',
                   'max-video-preview:0')
        self.assertEqual(self.inspect('/about/', (200, b'page'), 200, b'page',
                                      check_live.ORIGIN + '/about/', headers),
                         (True, 'HTTP 200; exact release bytes'))

    def test_noindex_header_on_routes_outside_the_sitemap_preserves_byte_receipt(self):
        for route in ('/find/', '/downloads/poker-hand-review-practice-01.html'):
            with self.subTest(route=route):
                self.assertEqual(self.inspect(route, (200, b'page'), 200, b'page',
                                              check_live.ORIGIN + route, ('noindex, nosnippet',)),
                                 (True, 'HTTP 200; exact release bytes'))

    def test_manual_runner_and_evidence_boundary(self):
        runner = (ROOT / '_scripts/local_release_checks.py').read_text(
            encoding='utf-8')
        self.assertIn('test_turn74_final_route_guard.py', runner)
        src = (ROOT / '_scripts/check_live.py').read_text(encoding='utf-8')
        self.assertIn('final_url = urlsplit(response.geturl())', src)
        self.assertIn('final_url.path != route', src)
        workflows = ROOT / '.github/workflows'
        self.assertFalse(workflows.exists() and any(
            p.suffix.lower() in ('.yaml', '.yml') for p in workflows.iterdir()
        ))


if __name__ == '__main__':
    unittest.main()
