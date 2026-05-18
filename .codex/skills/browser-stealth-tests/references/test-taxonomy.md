# Test Taxonomy

The testkit catalog groups CloakBrowser-derived checks into four suites.

## unit

Fast, mostly mock-based checks. Use these first for regressions in:

- launch argument construction and stealth flag deduplication
- backend selection and environment overrides
- proxy URL parsing, SOCKS handling, and GeoIP resolution
- auto-update URL, checksum, and cache behavior
- humanized mouse, keyboard, scroll, element-handle, and frame patching
- isolated-world and trusted keyboard-event wiring

## integration

Local browser or wrapper behavior checks. Use when a project has a browser
binary or an upstream-compatible launch layer:

- launch and close lifecycle
- persistent context configuration
- extension loading and profile behavior
- storage state, viewport, locale, timezone, and user-agent forwarding

## live

External detection services and README-derived probes. These are flaky by
design because network quality, proxy reputation, and third-party page changes
affect results:

- Sannysoft
- Incolumitas
- BrowserScan
- deviceandbrowserinfo
- FingerprintJS web-scraping demo
- reCAPTCHA v3 score
- Cloudflare Turnstile, CDP, TLS, webdriver, and related README probes

## visual

Headed human-behavior scripts that make cursor movement visible and verify
timing-sensitive interactions such as typing, drag-and-drop, checkbox changes,
dropdowns, and clear/fill flows.
