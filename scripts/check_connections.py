#!/usr/bin/env python3
"""Check local Zoho MCP registration and live Shopify CLI identity safely."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from configure_shopify_cli import (
    check_shopify_version,
    find_shopify,
    scope_is_granted,
    verify_store_identity,
)
from configure_zoho_mcp import find_codex
from connection_config import ConfigError, default_config_path, load_config


def load_mcp_entries(codex: str) -> dict[str, dict]:
    process = subprocess.run(
        [codex, "mcp", "list", "--json"],
        check=False,
        capture_output=True,
        text=True,
    )
    if process.returncode != 0:
        raise ValueError("Could not read Codex MCP configuration")
    try:
        entries = json.loads(process.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("Codex returned invalid MCP configuration JSON") from exc
    if not isinstance(entries, list):
        raise TypeError("Unexpected Codex MCP configuration shape")
    return {
        item["name"]: item
        for item in entries
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }


def resolve_profiles(data: dict, profile_id: str | None) -> list[dict]:
    if profile_id is None:
        return data["profiles"]
    matches = [profile for profile in data["profiles"] if profile["id"] == profile_id]
    if not matches:
        raise ValueError(f"Profile not found: {profile_id}")
    return matches


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--config", type=Path, default=default_config_path())
    result.add_argument("--profile")
    result.add_argument("--codex", help="Path to the Codex executable")
    result.add_argument("--shopify", help="Path to the Shopify executable")
    result.add_argument("--skip-shopify", action="store_true")
    return result


def main() -> int:
    args = parser().parse_args()
    try:
        data = load_config(args.config.expanduser())
        profiles = resolve_profiles(data, args.profile)
        codex = find_codex(args.codex)
        mcp_entries = load_mcp_entries(codex)
        shopify = None if args.skip_shopify else find_shopify(args.shopify)
        shopify_version = None if shopify is None else check_shopify_version(shopify)

        results: list[tuple[dict, dict | None, dict | None]] = []
        errors: list[str] = []
        for profile in profiles:
            server_name = profile["zoho"]["mcp_server"]
            entry = mcp_entries.get(server_name)
            if entry is None:
                errors.append(
                    f"Profile {profile['id']}: Zoho MCP server {server_name!r} is not configured"
                )
            elif entry.get("enabled") is False:
                errors.append(
                    f"Profile {profile['id']}: Zoho MCP server {server_name!r} is disabled"
                )

            identity = None
            if shopify is not None:
                try:
                    identity = verify_store_identity(
                        shopify, profile["shopify"]["store_domain"]
                    )
                    granted = set(identity["scopes"])
                    missing = [
                        scope
                        for scope in profile["shopify"]["required_scopes"]
                        if not scope_is_granted(scope, granted)
                    ]
                    if missing:
                        errors.append(
                            f"Profile {profile['id']}: Shopify CLI is missing required scope(s): "
                            + ",".join(missing)
                        )
                except ValueError as exc:
                    errors.append(f"Profile {profile['id']}: {exc}")
            results.append((profile, entry, identity))
    except (ConfigError, OSError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Checked {len(results)} profile connection(s)")
    if shopify_version:
        print(f"Shopify CLI: {shopify_version}")
    for profile, entry, identity in results:
        if entry:
            auth_status = entry.get("auth_status", "unknown")
            print(
                f"- {profile['id']}: Zoho MCP {profile['zoho']['mcp_server']} "
                f"configured (auth={auth_status})"
            )
        else:
            print(f"- {profile['id']}: Zoho MCP not configured")
        if identity:
            print(
                f"  Shopify verified: {identity['name']} "
                f"({identity['myshopifyDomain']})"
            )
            write_scopes = [
                scope for scope in identity["scopes"] if str(scope).startswith("write_")
            ]
            if write_scopes:
                print(
                    "  Shopify capability warning: granted write scope(s): "
                    + ",".join(write_scopes)
                )
        elif shopify is None:
            print("  Shopify check skipped")
        else:
            print("  Shopify check failed")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 2
    print("OK: all configured connection checks passed")
    print("Zoho tool availability must also be confirmed inside the active Codex task.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
