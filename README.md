# Canonical URL Checker

A lightweight Python command-line utility for inspecting canonical URL implementation, redirects, HTTP/HTTPS consistency, canonical targets, and common canonicalization issues.

## What it checks

- HTTP status, final URL, content type, and redirect chain
- Missing, empty, invalid, multiple, duplicate, and conflicting canonical elements
- Relative canonical references resolved against the final page URL
- Self-canonical versus cross-URL canonical signals
- HTTP canonical declarations on HTTPS pages
- Canonical hostname differences
- Optional canonical-target status, content type, and redirects
- JSON output for scripts and audit workflows

## Requirements and installation

- Python 3.10+
- `requests`
- `beautifulsoup4`

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python canonical_url_checker.py https://example.com/
python canonical_url_checker.py https://example.com/page --json
python canonical_url_checker.py https://example.com/page --timeout 10
python canonical_url_checker.py https://example.com/page --max-bytes 1048576
python canonical_url_checker.py https://example.com/page --max-redirects 5
python canonical_url_checker.py https://example.com/page --no-target-fetch
python canonical_url_checker.py https://example.com/page https://example.org/
```

The checker fetches the supplied page and, by default, the first valid canonical target when it differs from the final page URL. Use `--no-target-fetch` to avoid that second request.

## Safety defaults

- 15-second request timeout (`--timeout`)
- 2 MiB maximum response body per request (`--max-bytes`)
- 10 manually followed redirects maximum per request (`--max-redirects`)
- Rejects embedded URL credentials, whitespace, malformed ports, localhost names, and non-public IP literals
- Closes HTTP responses and the session on success and failure

These are defense-in-depth controls, not a complete SSRF boundary. Hostnames are not resolved and validated against private IP ranges at connection time; DNS rebinding and network-routing risks remain. Do not expose this command-line utility as a public server-side URL-fetching service without network-level egress restrictions and connection-time destination validation. See [SECURITY.md](SECURITY.md).

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | No errors or warnings |
| 1 | Warnings were found |
| 2 | An error finding or processing error occurred |

Exit codes describe observable findings, not search-engine indexing or ranking results.

## Important limitations

The checker analyzes only the HTTP response and HTML it can observe. It does not render JavaScript, authenticate to private pages, crawl a whole site, compare page content, determine indexing status, or establish which canonical a search engine selected. Search engines may use other signals and may select a different canonical URL.

## Methodology and development

See [docs/methodology.md](docs/methodology.md) for comparison rules, interpretation, and limits.

Run tests locally:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions tests Python 3.10, 3.11, and 3.12.

## Project links

- [Live project landing page](https://nadeemalamseo.github.io/canonical-url-checker/)
- [Download latest main-branch source ZIP](https://github.com/nadeemalamseo/canonical-url-checker/archive/refs/heads/main.zip)
- [GitHub repository](https://github.com/nadeemalamseo/canonical-url-checker)
- [Historical v0.1.0 release](https://github.com/nadeemalamseo/canonical-url-checker/releases/tag/v0.1.0) — this tagged snapshot may not include the latest main-branch changes.

## License

MIT. See [LICENSE](LICENSE).