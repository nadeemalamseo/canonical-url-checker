# Methodology

This checker evaluates canonicalization signals visible in the supplied page's HTTP response and HTML. It is a diagnostic aid, not a search-engine canonical-selection simulator.

## Checks

1. Validate the input as an absolute HTTP(S) URL and normalize scheme, hostname, default ports, path, query, and fragment.
2. Fetch the page with a manually controlled redirect loop; record the requested URL, final URL, status, redirect chain, content type, and bytes read.
3. Parse HTML for `<link rel="canonical" href="...">` elements, including relative references resolved against the final page URL.
4. Report missing, empty, invalid, multiple, duplicate, and conflicting canonical elements.
5. Compare the first valid canonical URL with the normalized final page URL.
6. Flag HTTP canonicals on HTTPS pages and hostname differences.
7. When the canonical differs from the page URL, optionally fetch its target and report status, content type, and redirects.

## Interpretation

A self-canonical is an observable implementation pattern, not a ranking guarantee. A cross-URL canonical may be intentional; the tool reports the difference for review. Multiple canonical elements are reported as an error because the tool cannot determine which one should be preferred. Conflicting canonical targets are separately identified.

The checker compares normalized URLs; it does not establish that two pages have equivalent content or that a search engine will select the declared canonical. JavaScript is not rendered, authenticated content is not accessed, and crawler-specific behavior is not simulated.

## Safety limits

- Response bodies are limited to 2 MiB by default (`--max-bytes`).
- Request timeout defaults to 15 seconds (`--timeout`).
- Redirects are manually followed and limited to 10 by default (`--max-redirects`).
- Embedded credentials, malformed ports, whitespace, localhost names, and non-public IP literals are rejected.
- The tool does not crawl links, sitemap URLs, or an entire domain.
- DNS names are not resolved and validated against private ranges at connection time. DNS rebinding and network routing risks remain; server-side deployments require network-level egress controls.

## Exit codes

- 0: no errors or warnings
- 1: warnings found
- 2: an error was found or input could not be processed

Exit codes describe checker findings, not indexing or ranking outcomes.
