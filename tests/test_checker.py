import unittest
from unittest.mock import patch
from canonical_url_checker import check_url, exit_code, normalize_url


class FakeResponse:
    def __init__(self, url, body="", status=200, content_type="text/html; charset=utf-8",
                 headers=None, encoding="utf-8"):
        self.url = url
        self.status_code = status
        self.headers = {"Content-Type": content_type, **(headers or {})}
        self.history = []
        self.encoding = encoding
        self._body = body.encode()
        self.closed = False

    def iter_content(self, chunk_size=65536):
        yield self._body

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, responses):
        self.responses = responses
        self.headers = {}
        self.calls = []
        self.closed = False

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.responses[url]

    def close(self):
        self.closed = True


class CanonicalCheckerTests(unittest.TestCase):
    def test_normalize_and_default_port(self):
        self.assertEqual(normalize_url("HTTPS://Example.COM:443#section"), "https://example.com/")
        self.assertEqual(normalize_url("/page#x", "https://example.com/base"), "https://example.com/page")

    def test_rejects_credentials_bad_ports_and_whitespace(self):
        for value in ("https://user:pass@example.com/", "https://example.com:99999/",
                      "https://example.com/a b", "https://example.com/\n"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_url(value)

    def test_rejects_local_hosts(self):
        for value in ("http://localhost/", "http://127.0.0.1/", "http://10.0.0.2/"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_url(value)

    def test_self_canonical(self):
        url = "https://example.com/page"
        session = FakeSession({url: FakeResponse(url, '<link rel="canonical" href="https://example.com/page">')})
        with patch("canonical_url_checker.requests.Session", return_value=session):
            result = check_url(url)
        self.assertEqual(result.summary["errors"], 0)
        self.assertIn("self-canonical", {x.code for x in result.issues})
        self.assertEqual(exit_code(result), 0)
        self.assertTrue(session.closed)

    def test_missing_canonical(self):
        url = "https://example.com/page"
        session = FakeSession({url: FakeResponse(url, "<html><head><title>Test</title></head></html>")})
        with patch("canonical_url_checker.requests.Session", return_value=session):
            result = check_url(url)
        self.assertIn("missing-canonical", {x.code for x in result.issues})
        self.assertEqual(exit_code(result), 2)

    def test_multiple_conflicting_canonicals(self):
        url = "https://example.com/page"
        body = '<link rel="canonical" href="/page"><link rel="canonical" href="/other">'
        with patch("canonical_url_checker.requests.Session", return_value=FakeSession({url: FakeResponse(url, body)})):
            result = check_url(url, fetch_target=False)
        codes = {x.code for x in result.issues}
        self.assertIn("multiple-canonicals", codes)
        self.assertIn("conflicting-canonicals", codes)

    def test_http_canonical_on_https(self):
        url = "https://example.com/page"
        body = '<link rel="canonical" href="http://example.com/page">'
        with patch("canonical_url_checker.requests.Session", return_value=FakeSession({url: FakeResponse(url, body)})):
            result = check_url(url, fetch_target=False)
        self.assertIn("http-canonical-on-https", {x.code for x in result.issues})

    def test_different_target(self):
        page, target = "https://example.com/page", "https://example.com/preferred"
        responses = {page: FakeResponse(page, f'<link rel="canonical" href="{target}">'),
                     target: FakeResponse(target, "<title>Target</title>")}
        session = FakeSession(responses)
        with patch("canonical_url_checker.requests.Session", return_value=session):
            result = check_url(page)
        self.assertIsNotNone(result.canonical_target)
        self.assertEqual(result.canonical_target.status, 200)
        self.assertIn("cross-url-canonical", {x.code for x in result.issues})
        self.assertTrue(all(call[1]["allow_redirects"] is False for call in session.calls))

    def test_bad_target(self):
        page, target = "https://example.com/page", "https://example.com/missing"
        responses = {page: FakeResponse(page, f'<link rel="canonical" href="{target}">'),
                     target: FakeResponse(target, "not found", 404)}
        with patch("canonical_url_checker.requests.Session", return_value=FakeSession(responses)):
            result = check_url(page)
        self.assertIn("canonical-target-error", {x.code for x in result.issues})
        self.assertEqual(exit_code(result), 2)

    def test_redirects_are_bounded_and_closed(self):
        start, end = "https://example.com/start", "https://example.com/end"
        redirect = FakeResponse(start, status=302, headers={"Location": end})
        final = FakeResponse(end, '<link rel="canonical" href="/end">')
        session = FakeSession({start: redirect, end: final})
        with patch("canonical_url_checker.requests.Session", return_value=session):
            result = check_url(start, fetch_target=False, max_redirects=1)
        self.assertEqual(result.page.final_url, end)
        self.assertEqual(len(result.page.redirect_chain), 2)
        self.assertTrue(redirect.closed)
        self.assertTrue(final.closed)

    def test_redirect_limit(self):
        a, b = "https://example.com/a", "https://example.com/b"
        session = FakeSession({a: FakeResponse(a, status=302, headers={"Location": b}),
                               b: FakeResponse(b, status=302, headers={"Location": a})})
        with patch("canonical_url_checker.requests.Session", return_value=session):
            with self.assertRaisesRegex(ValueError, "Redirect limit exceeded"):
                check_url(a, max_redirects=1)

    def test_redirect_to_local_address_is_rejected(self):
        start = "https://example.com/start"
        session = FakeSession({start: FakeResponse(start, status=302,
                                                    headers={"Location": "http://127.0.0.1/admin"})})
        with patch("canonical_url_checker.requests.Session", return_value=session):
            with self.assertRaisesRegex(ValueError, "non-public IP"):
                check_url(start)

    def test_invalid_scheme(self):
        with self.assertRaises(ValueError):
            normalize_url("ftp://example.com/page")


if __name__ == "__main__":
    unittest.main()
