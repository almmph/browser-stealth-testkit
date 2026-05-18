import json
import tempfile
import unittest
from pathlib import Path

from bstk.catalog import summarize, validate_catalog
from bstk.config import deep_merge
from bstk.runners import build_command


ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_catalog_is_valid(self):
        errors = validate_catalog(ROOT)
        self.assertEqual(errors, [])

    def test_catalog_contains_expected_families(self):
        catalog = json.loads((ROOT / "catalog" / "test-catalog.json").read_text())
        summary = summarize(catalog)
        self.assertGreaterEqual(summary["byKind"].get("test", 0), 30)
        self.assertGreaterEqual(summary["byKind"].get("example", 0), 10)
        self.assertGreaterEqual(summary["byKind"].get("doc-probe", 0), 6)

    def test_live_suite_requires_explicit_enable(self):
        with self.assertRaises(ValueError):
            build_command("playwright-python", "live", ROOT / "vendor" / "cloakbrowser-tests", ROOT, {"live": {"enabled": False}})

    def test_dry_run_command_uses_adapter(self):
        config = deep_merge(
            {
                "adapter": "playwright-python",
                "browser": {"binaryPath": "", "cdpUrl": "", "headless": True, "proxy": ""},
                "live": {"enabled": False, "recaptchaMinScore": 0.7},
            },
            {},
        )
        command, cwd, _env = build_command("playwright-js", "unit", ROOT / "vendor" / "cloakbrowser-tests", ROOT, config)
        self.assertEqual(command[:2], ["npm", "test"])
        self.assertEqual(cwd.name, "js")


if __name__ == "__main__":
    unittest.main()
