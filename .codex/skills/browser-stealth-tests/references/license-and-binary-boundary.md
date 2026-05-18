# License And Binary Boundary

The upstream CloakBrowser wrapper source is MIT licensed. The testkit directly
reuses that source and must preserve:

- `vendor/cloakbrowser-tests/LICENSE`
- `vendor/cloakbrowser-tests/BINARY-LICENSE.md`
- `vendor/cloakbrowser-tests/THIRD_PARTY_NOTICES.md`

The compiled CloakBrowser binary is not MIT licensed. It is covered by the
upstream Binary License and must not be vendored, repackaged, or redistributed
by this testkit.

Allowed behavior:

- copy or adapt MIT-licensed source tests with attribution
- ask the user to point `browser.binaryPath` at a local binary
- let upstream tooling download a binary from official CloakHQ channels
- run tests against a user-provided CDP endpoint

Disallowed behavior:

- commit downloaded browser binaries
- place binaries into release archives or npm/PyPI packages
- mirror or redistribute the binary as part of this testkit
- remove upstream copyright or license notices
