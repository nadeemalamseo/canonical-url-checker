# Security

Report vulnerabilities privately through GitHub's private vulnerability reporting feature when available. Do not include credentials, private URLs, personal data, or confidential page content in public issues.

## Network request safety

The command-line checker makes requests to the URL supplied by the operator and, by default, to the canonical URL declared by that page. It does not crawl links or require authentication.

The checker now:
- accepts only HTTP(S) URLs;
- rejects embedded URL credentials, whitespace, malformed ports, localhost names, and non-public IP literals;
- manually follows redirects with a configurable maximum (10 by default), validating every redirect destination;
- applies a request timeout and a 2 MiB response-body limit by default;
- closes response and session resources on success and failure.

These controls are defense-in-depth, not a complete SSRF boundary. Hostnames can resolve to private addresses, DNS rebinding is possible, and a hostile network environment can change routing. Do not expose this CLI directly as a public server-side URL-fetching service without network-level egress controls, DNS/IP validation at connection time, and isolation. Use only against destinations you are authorized to inspect.
