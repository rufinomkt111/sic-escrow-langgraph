"""Command-line entry point (skeleton)."""

from __future__ import annotations

import argparse
import json

from .safety import SafetyError, config_from_env


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sic-langgraph")
    parser.add_argument("--version", action="version", version="0.1.0")
    parser.add_argument("--check-config", action="store_true", help="print the effective safety config without secrets")
    args = parser.parse_args(argv)
    if not args.check_config:
        parser.print_help()
        return 0
    try:
        cfg = config_from_env()
    except SafetyError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    print(json.dumps({
        "ok": True,
        "allow_writes": cfg.allow_writes,
        "mainnet_enabled": cfg.mainnet_enabled,
        "max_task_usdc": cfg.max_task_usdc,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
