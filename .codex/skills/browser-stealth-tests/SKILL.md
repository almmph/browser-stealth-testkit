---
name: browser-stealth-tests
description: Use when creating, migrating, or running browser automation stealth tests, including Playwright, Puppeteer, CDP, fingerprint, proxy, humanized interaction, and live bot-detection validation suites derived from CloakBrowser.
---

# Browser Stealth Tests

Use the local testkit at `browser-stealth-testkit/` to generate, adapt, or run
browser stealth and human-behavior tests.

## Required Workflow

1. Locate the testkit root and run `python -m bstk catalog --check` before
   changing or running test selections. Use Python 3.10 or newer.
2. Identify the target adapter: `playwright-python`, `playwright-js`,
   `puppeteer-js`, or `cdp`.
3. Start with `bstk run --suite unit --adapter <adapter> --dry-run`.
4. Only run `integration`, `live`, or `visual` suites when the user has a local
   browser binary or CDP endpoint and explicitly wants those checks.
5. Preserve upstream attribution when copying any vendored test source.

## References

- For choosing suites and expected coverage, read
  `references/test-taxonomy.md`.
- For mapping upstream CloakBrowser files to testkit assets, read
  `references/upstream-map.md`.
- Before copying or redistributing files, read
  `references/license-and-binary-boundary.md`.
- Before running external detection sites, read
  `references/live-suite-gates.md`.

## Hard Rules

- Do not vendor, upload, or redistribute the compiled CloakBrowser binary.
- Do not enable live detection tests by default; require `live.enabled=true`.
- Use live tests only for owned or authorized browser automation validation.
- Keep target-site automation within legal and authorized testing boundaries.
- Prefer dry-run commands before executing tests that may download binaries,
  open headed browsers, use proxies, or hit external services.
