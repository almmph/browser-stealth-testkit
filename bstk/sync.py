from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple


COPY_DIRS: Tuple[Tuple[str, str], ...] = (
    ("bin", "bin"),
    ("tests", "tests"),
    ("examples", "examples"),
    ("cloakbrowser", "cloakbrowser"),
    ("js/tests", "js/tests"),
    ("js/examples", "js/examples"),
    ("js/src", "js/src"),
)

COPY_FILES: Tuple[Tuple[str, str], ...] = (
    ("LICENSE", "LICENSE"),
    ("BINARY-LICENSE.md", "BINARY-LICENSE.md"),
    ("README.md", "README.md"),
    ("pyproject.toml", "pyproject.toml"),
    ("js/package.json", "js/package.json"),
    ("js/package-lock.json", "js/package-lock.json"),
    ("js/tsconfig.json", "js/tsconfig.json"),
    ("js/README.md", "js/README.md"),
)

README_PROBES: Tuple[Tuple[str, str], ...] = (
    ("recaptcha-v3", "reCAPTCHA v3 score must stay above the configured threshold."),
    ("cloudflare-turnstile", "Cloudflare Turnstile should pass non-interactive checks."),
    ("fingerprintjs", "FingerprintJS demo should serve data and not block as bot traffic."),
    ("browserscan", "BrowserScan bot detection should report normal checks."),
    ("sannysoft", "bot.sannysoft.com should show no failed fingerprint rows."),
    ("incolumitas", "bot.incolumitas.com should have no unexpected failures."),
    ("deviceandbrowserinfo", "deviceandbrowserinfo.com should report isBot=false."),
    ("navigator-webdriver", "navigator.webdriver must be false or absent."),
    ("cdp-detection", "CDP automation artifacts must not leak into the page."),
    ("tls-fingerprint", "TLS fingerprint should match a real Chrome profile."),
)


def _git(source_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(source_root), *args],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return result.stdout.strip()


def copy_upstream(source_root: Path, vendor_root: Path) -> None:
    vendor_root.mkdir(parents=True, exist_ok=True)

    for source, dest in COPY_DIRS:
        src = source_root / source
        dst = vendor_root / dest
        if not src.exists():
            continue
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "node_modules", "dist"))

    for source, dest in COPY_FILES:
        src = source_root / source
        if not src.exists():
            continue
        dst = vendor_root / dest
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def ensure_notice(vendor_root: Path, upstream_url: str, commit: str) -> None:
    notice = vendor_root / "THIRD_PARTY_NOTICES.md"
    notice.write_text(
        "\n".join(
            [
                "# Third Party Notices",
                "",
                "This test snapshot directly reuses source files from CloakBrowser.",
                "",
                f"- Upstream: {upstream_url}",
                f"- Pinned commit: {commit}",
                "- Source license: MIT, see `LICENSE`.",
                "- Binary license: see `BINARY-LICENSE.md`.",
                "",
                "The compiled CloakBrowser binary is not vendored here. Users must obtain it",
                "from official CloakHQ distribution channels or point the runner at a local",
                "binary path through `browser.binaryPath`.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def _file_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="replace")


def _suite_for(path: str, text: str) -> str:
    if "human_visual" in path:
        return "visual"
    if "stealth_test" in path or "test_stealth.py" in path or "stealth-test.ts" in path:
        return "live"
    if "recaptcha" in path or "fingerprint_scan" in path:
        return "live"
    if "launch.py" in path or "launch.test.ts" in path or "persistent" in path:
        return "integration"
    if "@pytest.mark.slow" in text and "pytestmark = pytest.mark.slow" in text:
        return "live"
    return "unit"


def _adapters_for(path: str) -> List[str]:
    if path.endswith(".py"):
        return ["playwright-python"]
    if "puppeteer" in path:
        return ["puppeteer-js"]
    if path.endswith(".ts") or path.endswith(".mjs"):
        return ["playwright-js"]
    if path.endswith(".md"):
        return ["playwright-python", "playwright-js", "puppeteer-js", "cdp"]
    return ["playwright-python"]


def _framework_for(path: str) -> str:
    if path.endswith(".py"):
        return "pytest"
    if path.endswith(".test.ts"):
        return "vitest"
    if path.endswith(".mjs"):
        return "node"
    if path.endswith(".md"):
        return "documentation"
    return "example"


def _kind_for(path: str) -> str:
    if "/tests/" in f"/{path}" or path.startswith("tests/"):
        return "test"
    if "/examples/" in f"/{path}" or path.startswith("examples/"):
        return "example"
    if path.endswith(".md"):
        return "doc-probe"
    return "support"


def _entry(vendor_root: Path, rel_path: str, source_rel: str | None = None) -> Dict[str, Any]:
    path = vendor_root / rel_path
    text = _file_text(path)
    language = "python" if rel_path.endswith(".py") else "javascript" if rel_path.endswith((".ts", ".mjs")) else "markdown"
    return {
        "id": re.sub(r"[^a-z0-9]+", "-", rel_path.lower()).strip("-"),
        "kind": _kind_for(rel_path),
        "sourcePath": source_rel or rel_path,
        "vendoredPath": rel_path,
        "language": language,
        "framework": _framework_for(rel_path),
        "suite": _suite_for(rel_path, text),
        "adapters": _adapters_for(rel_path),
        "requiresNetwork": any(token in text.lower() for token in ["network access", "https://", "recaptcha", "bot detection"]),
        "requiresBrowser": any(token in text.lower() for token in ["launch(", "new_page", "newpage", "browser", "playwright", "puppeteer"]),
        "slowGated": any(token in text for token in ["@pytest.mark.slow", "describeIfSlow", "pytestmark = pytest.mark.slow", "SLOW ==="]),
        "notes": "",
    }


def iter_catalog_files(vendor_root: Path) -> Iterable[str]:
    patterns = (
        "tests/test_*.py",
        "tests/test_*.mjs",
        "js/tests/*.test.ts",
        "examples/*.py",
        "js/examples/*.ts",
    )
    for pattern in patterns:
        for path in sorted(vendor_root.glob(pattern)):
            yield path.relative_to(vendor_root).as_posix()


def build_catalog(source_root: Path, vendor_root: Path) -> Dict[str, Any]:
    upstream_url = _git(source_root, "remote", "get-url", "origin") or "https://github.com/CloakHQ/CloakBrowser.git"
    commit = _git(source_root, "rev-parse", "HEAD") or "unknown"
    last_commit = _git(source_root, "log", "-1", "--format=%cI %an") or "unknown"

    sources = [_entry(vendor_root, rel_path) for rel_path in iter_catalog_files(vendor_root)]
    for probe_id, note in README_PROBES:
        sources.append(
            {
                "id": f"readme-probe-{probe_id}",
                "kind": "doc-probe",
                "sourcePath": "README.md",
                "vendoredPath": "README.md",
                "language": "markdown",
                "framework": "documentation",
                "suite": "live",
                "adapters": ["playwright-python", "playwright-js", "puppeteer-js", "cdp"],
                "requiresNetwork": True,
                "requiresBrowser": True,
                "slowGated": True,
                "notes": note,
            }
        )

    return {
        "schemaVersion": 1,
        "upstream": {
            "name": "CloakHQ/CloakBrowser",
            "url": upstream_url,
            "commit": commit,
            "lastCommit": last_commit,
        },
        "vendorRoot": "vendor/cloakbrowser-tests",
        "sources": sources,
    }


def write_catalog(testkit_root: Path, catalog: Dict[str, Any]) -> Path:
    catalog_path = testkit_root / "catalog" / "test-catalog.json"
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_text(json.dumps(catalog, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return catalog_path


def sync(source_root: Path, testkit_root: Path) -> Path:
    vendor_root = testkit_root / "vendor" / "cloakbrowser-tests"
    copy_upstream(source_root, vendor_root)
    upstream_url = _git(source_root, "remote", "get-url", "origin") or "https://github.com/CloakHQ/CloakBrowser.git"
    commit = _git(source_root, "rev-parse", "HEAD") or "unknown"
    ensure_notice(vendor_root, upstream_url, commit)
    return write_catalog(testkit_root, build_catalog(source_root, vendor_root))
