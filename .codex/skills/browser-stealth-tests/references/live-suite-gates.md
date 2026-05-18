# Live Suite Gates

Live and visual suites are intentionally disabled by default.

Before running them, confirm:

- `live.enabled` is `true` in the config
- the user has authorization to test the target browser/session
- a browser binary, source checkout, or CDP endpoint is configured
- proxy use is intentional and permitted
- failures will be treated as diagnostics, not absolute proof

Recommended dry runs:

```bash
PYTHONPATH=. python -m bstk run --suite live --adapter playwright-python --dry-run
PYTHONPATH=. python -m bstk run --suite live --adapter playwright-js --dry-run
PYTHONPATH=. python -m bstk run --suite live --adapter puppeteer-js --dry-run
PYTHONPATH=. python -m bstk run --suite integration --adapter cdp --dry-run
```

For real live runs, copy `browser-stealth-testkit.config.example.json` to
`browser-stealth-testkit.config.json`, set `live.enabled` to `true`, and fill
the appropriate browser field:

- `browser.binaryPath` for local binary-backed Playwright/Puppeteer runs
- `browser.cdpUrl` for CDP adapter runs
- `browser.proxy` when tests should use a specific proxy

Live detection results may change because of site updates, IP reputation,
regional routing, proxy quality, headless/headed mode, fonts, and browser
version.
