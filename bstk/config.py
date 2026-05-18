from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict


DEFAULT_CONFIG: Dict[str, Any] = {
    "adapter": "playwright-python",
    "browser": {
        "binaryPath": "",
        "cdpUrl": "",
        "headless": True,
        "proxy": "",
    },
    "live": {
        "enabled": False,
        "recaptchaMinScore": 0.7,
    },
}


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged: Dict[str, Any] = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: str | os.PathLike[str] | None) -> Dict[str, Any]:
    config = DEFAULT_CONFIG
    if path:
        config_path = Path(path)
        if config_path.exists():
            with config_path.open("r", encoding="utf-8") as handle:
                config = deep_merge(config, json.load(handle))
    return config


def env_from_config(config: Dict[str, Any]) -> Dict[str, str]:
    env = dict(os.environ)
    browser = config.get("browser", {})
    live = config.get("live", {})

    binary_path = browser.get("binaryPath")
    if binary_path:
        env["CLOAKBROWSER_BINARY_PATH"] = str(binary_path)

    proxy = browser.get("proxy")
    if proxy:
        env["CLOAKBROWSER_TEST_PROXY"] = str(proxy)

    if live.get("enabled"):
        env["SLOW"] = "1"

    score = live.get("recaptchaMinScore")
    if score is not None:
        env["BSTK_RECAPTCHA_MIN_SCORE"] = str(score)

    headless = browser.get("headless")
    if headless is not None:
        env["BSTK_HEADLESS"] = "1" if headless else "0"

    return env
