from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

from .config import env_from_config


SUITES = {"unit", "integration", "live", "visual"}
ADAPTERS = {"playwright-python", "playwright-js", "puppeteer-js", "cdp"}

PYTHON_UNIT_FILES = [
    "tests/test_backend.py",
    "tests/test_build_args.py",
    "tests/test_cloakserve.py",
    "tests/test_config.py",
    "tests/test_extension_loading.py",
    "tests/test_extract.py",
    "tests/test_geoip.py",
    "tests/test_humanize_unit.py",
    "tests/test_lambda_security.py",
    "tests/test_launch_context.py",
    "tests/test_persistent_context.py",
    "tests/test_proxy.py",
    "tests/test_stealth_unit.py",
    "tests/test_update.py",
]

PYTHON_UNIT_FILTER = "not test_accepts_http_and_https and not test_rejects_unresolvable_hostname"


def _python_command(suite: str) -> Tuple[List[str], str]:
    if suite == "unit":
        return [
            sys.executable,
            "-m",
            "pytest",
            *PYTHON_UNIT_FILES,
            "-v",
            "-m",
            "not slow",
            "-k",
            PYTHON_UNIT_FILTER,
        ], "."
    if suite == "integration":
        return [
            sys.executable,
            "-m",
            "pytest",
            "tests/test_launch.py",
            "tests/test_launch_context.py",
            "tests/test_persistent_context.py",
            "-v",
            "-m",
            "not slow",
        ], "."
    if suite == "live":
        return [
            sys.executable,
            "-m",
            "pytest",
            "tests/test_stealth.py",
            "tests/test_stealth_reproduction_110.py",
            "-v",
            "-m",
            "slow",
        ], "."
    return [sys.executable, "tests/test_human_visual.py"], "."


def _js_command(adapter: str, suite: str) -> Tuple[List[str], str]:
    if suite == "unit" and adapter == "puppeteer-js":
        return ["npm", "test", "--", "puppeteer.test.ts", "stealth.puppeteer.test.ts"], "js"
    if suite == "unit":
        return ["npm", "test"], "js"
    if suite == "integration":
        return ["npm", "test", "--", "launch.test.ts"], "js"
    if suite == "live" and adapter == "puppeteer-js":
        return ["npm", "test", "--", "stealth.puppeteer.test.ts", "--testTimeout=60000"], "js"
    if suite == "live":
        return ["npm", "test", "--", "stealth.test.ts", "--testTimeout=60000"], "js"
    return ["node", "tests/test_human_visual.mjs"], "."


def build_command(adapter: str, suite: str, source_root: Path, testkit_root: Path, config: Dict[str, Any]) -> Tuple[List[str], Path, Dict[str, str]]:
    if adapter not in ADAPTERS:
        raise ValueError(f"unknown adapter: {adapter}")
    if suite not in SUITES:
        raise ValueError(f"unknown suite: {suite}")

    if suite in {"live", "visual"} and not config.get("live", {}).get("enabled"):
        raise ValueError("live.enabled must be true before running live or visual suites")

    env = env_from_config(config)
    if suite in {"live", "visual"}:
        env["SLOW"] = "1"

    if adapter == "playwright-python":
        command, relative_cwd = _python_command(suite)
        return command, source_root / relative_cwd, env

    if adapter in {"playwright-js", "puppeteer-js"}:
        command, relative_cwd = _js_command(adapter, suite)
        return command, source_root / relative_cwd, env

    cdp_url = config.get("browser", {}).get("cdpUrl")
    if not cdp_url:
        raise ValueError("browser.cdpUrl is required for the cdp adapter")
    command = ["node", str(testkit_root / "scripts" / "cdp-smoke.mjs"), str(cdp_url)]
    return command, source_root / "js", env


def run_command(command: List[str], cwd: Path, env: Dict[str, str], dry_run: bool = False) -> int:
    payload = {"cwd": str(cwd), "command": command}
    if dry_run:
        print(json.dumps(payload, indent=2))
        return 0
    print(json.dumps(payload))
    return subprocess.call(command, cwd=str(cwd), env=env)
