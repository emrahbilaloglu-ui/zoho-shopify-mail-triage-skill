#!/usr/bin/env python3
"""Create or replace a secret-free Zoho ↔ Shopify connection profile."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from connection_config import (
    ConfigError,
    default_config_path,
    load_config,
    normalize_email,
    normalize_store,
    validate_config,
    write_config,
)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--config", type=Path, default=default_config_path())
    result.add_argument("--profile", required=True)
    result.add_argument("--zoho-mailbox", required=True)
    result.add_argument("--zoho-alias", action="append", default=[])
    result.add_argument("--zoho-data-center", default="eu")
    result.add_argument("--shopify-store", required=True)
    result.add_argument("--shopify-mode", choices=("browser", "cli"), default="browser")
    result.add_argument("--browser", default="Opera")
    result.add_argument("--policy")
    result.add_argument("--replace", action="store_true")
    return result


def main() -> int:
    args = parser().parse_args()
    try:
        data = load_config(args.config, allow_missing=True)
        profile = {
            "id": args.profile.strip(),
            "zoho": {
                "mailbox": normalize_email(args.zoho_mailbox),
                "aliases": sorted({normalize_email(alias) for alias in args.zoho_alias}),
                "data_center": args.zoho_data_center.strip().lower(),
                "connection_mode": "browser",
                "browser": args.browser.strip(),
            },
            "shopify": {
                "store_domain": normalize_store(args.shopify_store),
                "connection_mode": args.shopify_mode,
            },
        }
        if args.shopify_mode == "browser":
            profile["shopify"]["browser"] = args.browser.strip()
        if args.policy:
            policy_value = args.policy.strip()
            policy_path = Path(policy_value).expanduser()
            if not policy_path.is_absolute():
                policy_path = args.config.expanduser().parent / policy_path
            if not policy_path.is_file():
                raise ConfigError(f"Policy file not found: {policy_path}")
            profile["policy_path"] = policy_value

        matches = [index for index, item in enumerate(data["profiles"]) if item["id"] == profile["id"]]
        if matches and not args.replace:
            raise ConfigError(f"Profile {profile['id']} already exists; use --replace to update it")
        if matches:
            data["profiles"][matches[0]] = profile
        else:
            data["profiles"].append(profile)
        data["profiles"].sort(key=lambda item: item["id"])
        validate_config(data)
        write_config(args.config, data)
    except ConfigError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Configured profile: {profile['id']}")
    print(f"Zoho: {profile['zoho']['mailbox']} ({profile['zoho']['data_center']})")
    print(f"Shopify: {profile['shopify']['store_domain']} ({profile['shopify']['connection_mode']})")
    print(f"Saved: {args.config.expanduser()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
