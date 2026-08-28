#!/usr/bin/env python3
"""Validate and summarize a Zoho ↔ Shopify connection file."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from connection_config import ConfigError, default_config_path, load_config


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=default_config_path())
    args = parser.parse_args()
    path = args.config.expanduser()
    try:
        data = load_config(path)
    except ConfigError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if os.name == "posix" and path.stat().st_mode & 0o077:
        print(f"WARNING: tighten permissions with chmod 600 {path}", file=sys.stderr)
    for profile in data["profiles"]:
        policy_value = profile.get("policy_path")
        if policy_value:
            policy_path = Path(policy_value).expanduser()
            if not policy_path.is_absolute():
                policy_path = path.parent / policy_path
            if not policy_path.is_file():
                print(
                    f"ERROR: Policy file for {profile['id']} not found: {policy_path}",
                    file=sys.stderr,
                )
                return 2
    print(f"OK: {len(data['profiles'])} profile(s) in {path}")
    for profile in data["profiles"]:
        aliases = profile["zoho"]["aliases"]
        alias_text = f" aliases={','.join(aliases)}" if aliases else ""
        print(
            f"- {profile['id']}: {profile['zoho']['mailbox']}{alias_text}"
            f" -> {profile['shopify']['store_domain']}"
            f" (zoho=mcp:{profile['zoho']['mcp_server']}, shopify=cli)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
