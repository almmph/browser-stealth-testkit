from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List


REQUIRED_TOP_LEVEL = {"schemaVersion", "upstream", "vendorRoot", "sources"}
REQUIRED_LICENSES = ("LICENSE", "BINARY-LICENSE.md", "THIRD_PARTY_NOTICES.md")


def load_catalog(path: str | Path) -> Dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def default_catalog_path(testkit_root: Path) -> Path:
    return testkit_root / "catalog" / "test-catalog.json"


def iter_missing_paths(testkit_root: Path, catalog: Dict[str, Any]) -> Iterable[str]:
    vendor_root = testkit_root / catalog["vendorRoot"]
    for license_file in REQUIRED_LICENSES:
        if not (vendor_root / license_file).exists():
            yield str(vendor_root / license_file)

    for source in catalog["sources"]:
        vendored_path = source.get("vendoredPath")
        if vendored_path and not (vendor_root / vendored_path).exists():
            yield str(vendor_root / vendored_path)


def validate_catalog(testkit_root: Path, catalog_path: Path | None = None) -> List[str]:
    catalog_path = catalog_path or default_catalog_path(testkit_root)
    errors: List[str] = []

    if not catalog_path.exists():
        return [f"catalog not found: {catalog_path}"]

    catalog = load_catalog(catalog_path)
    missing_keys = REQUIRED_TOP_LEVEL - set(catalog)
    if missing_keys:
        errors.append(f"missing catalog keys: {', '.join(sorted(missing_keys))}")

    if not isinstance(catalog.get("sources"), list) or not catalog.get("sources"):
        errors.append("catalog.sources must be a non-empty list")

    if "sources" in catalog and "vendorRoot" in catalog:
        for missing in iter_missing_paths(testkit_root, catalog):
            errors.append(f"missing vendored path: {missing}")

    return errors


def summarize(catalog: Dict[str, Any]) -> Dict[str, Any]:
    sources = catalog.get("sources", [])
    by_language = Counter(source.get("language", "unknown") for source in sources)
    by_suite = Counter(source.get("suite", "unknown") for source in sources)
    by_kind = Counter(source.get("kind", "unknown") for source in sources)
    slow = sum(1 for source in sources if source.get("slowGated"))
    network = sum(1 for source in sources if source.get("requiresNetwork"))
    browser = sum(1 for source in sources if source.get("requiresBrowser"))
    return {
        "total": len(sources),
        "byLanguage": dict(sorted(by_language.items())),
        "bySuite": dict(sorted(by_suite.items())),
        "byKind": dict(sorted(by_kind.items())),
        "slowGated": slow,
        "requiresNetwork": network,
        "requiresBrowser": browser,
    }
