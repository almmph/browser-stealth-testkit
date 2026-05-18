from __future__ import annotations

import argparse
import json
from pathlib import Path

from .catalog import default_catalog_path, load_catalog, summarize, validate_catalog
from .config import load_config
from .runners import ADAPTERS, SUITES, build_command, run_command
from .sync import sync


def testkit_root_from_here() -> Path:
    return Path(__file__).resolve().parents[1]


def cmd_catalog(args: argparse.Namespace) -> int:
    testkit_root = Path(args.root).resolve() if args.root else testkit_root_from_here()
    catalog_path = Path(args.catalog).resolve() if args.catalog else default_catalog_path(testkit_root)
    errors = validate_catalog(testkit_root, catalog_path)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    catalog = load_catalog(catalog_path)
    print(json.dumps(summarize(catalog), indent=2, sort_keys=True))
    return 0


def cmd_sync(args: argparse.Namespace) -> int:
    testkit_root = Path(args.root).resolve() if args.root else testkit_root_from_here()
    source_root = Path(args.source).resolve()
    catalog_path = sync(source_root, testkit_root)
    print(f"synced catalog: {catalog_path}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    testkit_root = Path(args.root).resolve() if args.root else testkit_root_from_here()
    config = load_config(args.config)
    adapter = args.adapter or config.get("adapter", "playwright-python")
    source_root = Path(args.source).resolve() if args.source else testkit_root / "vendor" / "cloakbrowser-tests"
    command, cwd, env = build_command(adapter, args.suite, source_root, testkit_root, config)
    return run_command(command, cwd, env, dry_run=args.dry_run)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bstk", description="Browser Stealth TestKit CLI")
    parser.add_argument("--root", help="Path to browser-stealth-testkit root.")
    sub = parser.add_subparsers(dest="command", required=True)

    catalog = sub.add_parser("catalog", help="Inspect or validate the test catalog.")
    catalog.add_argument("--catalog", help="Catalog JSON path.")
    catalog.add_argument("--check", action="store_true", help="Validate catalog and vendored paths.")
    catalog.set_defaults(func=cmd_catalog)

    sync_parser = sub.add_parser("sync", help="Sync tests and catalog from a CloakBrowser checkout.")
    sync_parser.add_argument("--from", dest="source", required=True, help="Path to CloakBrowser source checkout.")
    sync_parser.set_defaults(func=cmd_sync)

    run = sub.add_parser("run", help="Run a suite through an adapter.")
    run.add_argument("--suite", choices=sorted(SUITES), required=True)
    run.add_argument("--adapter", choices=sorted(ADAPTERS))
    run.add_argument("--config", default="browser-stealth-testkit.config.json")
    run.add_argument("--from", dest="source", help="Path to an upstream-compatible source root.")
    run.add_argument("--dry-run", action="store_true", help="Print the command without executing it.")
    run.set_defaults(func=cmd_run)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
