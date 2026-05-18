# Browser Stealth TestKit

Reusable browser stealth and human-behavior tests extracted from
`CloakHQ/CloakBrowser`.

The vendored source snapshot includes upstream tests, examples, wrapper source,
and license files. It does not include the compiled CloakBrowser binary.

Use Python 3.10 or newer for the runner; upstream test files use modern type
syntax during pytest collection.

## Commands

```bash
python -m bstk catalog --check
python -m bstk sync --from references/CloakBrowser
python -m bstk run --suite unit --adapter playwright-python --dry-run
python -m bstk run --suite unit --adapter playwright-js --dry-run
```

Live detection suites are disabled by default. Copy
`browser-stealth-testkit.config.example.json` to
`browser-stealth-testkit.config.json`, set `live.enabled` to `true`, and provide
`browser.binaryPath` or a target source checkout that can obtain the browser
binary before running `--suite live` or `--suite visual`.

## Suites

- `unit`: mock-heavy pytest and Vitest coverage for arguments, proxy parsing,
  update checks, GeoIP, humanization math, and stealth wiring. The Python unit
  runner intentionally excludes real launch tests and two DNS-dependent Lambda
  URL validation cases, even when upstream has not marked them slow.
- `integration`: launch and persistent-context tests that may require a local
  browser binary.
- `live`: Sannysoft, Incolumitas, BrowserScan, deviceandbrowserinfo,
  FingerprintJS, reCAPTCHA v3, and README-derived detection probes.
- `visual`: headed human-behavior scripts that show cursor trails and timing.

## License Boundary

The upstream source is MIT licensed. The compiled CloakBrowser binary is under a
separate Binary License and is not redistributed by this testkit. See
`vendor/cloakbrowser-tests/THIRD_PARTY_NOTICES.md`.
