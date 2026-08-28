#!/usr/bin/env python3
"""Authenticate Shopify CLI to one exact store and verify its identity read-only."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from connection_config import SHOPIFY_RE, normalize_store

DEFAULT_READ_SCOPES = ("read_orders", "read_customers", "read_products")
SCOPE_RE = re.compile(r"^(?:read|write)_[a-z0-9_]+$")
MINIMUM_CLI_VERSION = (3, 93, 0)
IDENTITY_QUERY = (
    "query ConnectionCheck { "
    "shop { name myshopifyDomain } "
    "currentAppInstallation { accessScopes { handle } } "
    "}"
)


def parse_scopes(value: str) -> tuple[str, ...]:
    scopes = tuple(
        dict.fromkeys(part.strip() for part in value.split(",") if part.strip())
    )
    if not scopes:
        raise ValueError("At least one Shopify Admin API scope is required")
    invalid = [scope for scope in scopes if not SCOPE_RE.fullmatch(scope)]
    if invalid:
        raise ValueError(f"Invalid Shopify scope(s): {', '.join(invalid)}")
    return scopes


def parse_version(value: str) -> tuple[int, int, int]:
    match = re.search(r"(\d+)\.(\d+)\.(\d+)", value)
    if not match:
        raise ValueError(f"Could not parse Shopify CLI version: {value.strip()}")
    return tuple(int(part) for part in match.groups())


def find_shopify(explicit: str | None) -> str:
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise ValueError(f"Shopify executable not found: {path}")
        return str(path)
    discovered = shutil.which("shopify")
    if not discovered:
        raise ValueError("shopify executable not found in PATH")
    return discovered


def check_shopify_version(shopify: str) -> str:
    process = subprocess.run(
        [shopify, "version"], check=False, capture_output=True, text=True
    )
    if process.returncode != 0:
        raise ValueError("Could not read Shopify CLI version")
    version_text = process.stdout.strip() or process.stderr.strip()
    if parse_version(version_text) < MINIMUM_CLI_VERSION:
        required = ".".join(str(part) for part in MINIMUM_CLI_VERSION)
        raise ValueError(f"Shopify CLI {required}+ is required; found {version_text}")
    return version_text


def verify_store_identity(shopify: str, store: str) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="shopify-identity-") as temp_dir:
        output = Path(temp_dir) / "identity.json"
        process = subprocess.run(
            [
                shopify,
                "store",
                "execute",
                "--store",
                store,
                "--query",
                IDENTITY_QUERY,
                "--json",
                "--output-file",
                str(output),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if process.returncode != 0 or not output.is_file():
            raise ValueError(
                "Shopify identity query failed; authenticate the exact store and retry"
            )
        try:
            payload = json.loads(output.read_text(encoding="utf-8"))
            shop = payload["shop"]
            actual = normalize_store(shop["myshopifyDomain"])
            name = str(shop["name"])
            scopes = sorted(
                str(item["handle"])
                for item in payload["currentAppInstallation"]["accessScopes"]
            )
        except (KeyError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError(
                "Shopify identity query returned an unexpected response"
            ) from exc
        if actual != store:
            raise ValueError(
                f"Shopify identity mismatch: expected {store}, received {actual}"
            )
        return {"name": name, "myshopifyDomain": actual, "scopes": scopes}


def scope_is_granted(requested: str, granted: set[str]) -> bool:
    if requested in granted:
        return True
    if requested.startswith("read_"):
        return f"write_{requested.removeprefix('read_')}" in granted
    return False


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--store", required=True)
    result.add_argument(
        "--scopes",
        default=",".join(DEFAULT_READ_SCOPES),
        help="Comma-separated Admin API scopes; defaults to basic read scopes",
    )
    result.add_argument("--shopify", help="Path to the Shopify executable")
    result.add_argument("--verify-only", action="store_true")
    return result


def main() -> int:
    args = parser().parse_args()
    try:
        store = normalize_store(args.store)
        if not SHOPIFY_RE.fullmatch(store):
            raise ValueError("--store must be an exact .myshopify.com domain")
        scopes = parse_scopes(args.scopes)
        shopify = find_shopify(args.shopify)
        version = check_shopify_version(shopify)

        if not args.verify_only:
            print(f"Authenticating Shopify CLI to {store} with: {','.join(scopes)}")
            auth = subprocess.run(
                [
                    shopify,
                    "store",
                    "auth",
                    "--store",
                    store,
                    "--scopes",
                    ",".join(scopes),
                    "--json",
                ],
                check=False,
            )
            if auth.returncode != 0:
                raise ValueError("Shopify CLI authentication did not complete")

        identity = verify_store_identity(shopify, store)
        granted = set(identity["scopes"])
        if not args.verify_only:
            missing = [
                scope for scope in scopes if not scope_is_granted(scope, granted)
            ]
            if missing:
                raise ValueError(
                    f"Shopify did not grant requested scope(s): {', '.join(missing)}"
                )
            unexpected_writes = sorted(
                scope
                for scope in granted
                if scope.startswith("write_") and scope not in scopes
            )
            if unexpected_writes:
                print(
                    "WARNING: existing Shopify CLI auth retains additional write scope(s): "
                    + ",".join(unexpected_writes),
                    file=sys.stderr,
                )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Shopify CLI: {version}")
    print(f"Verified store: {identity['name']} ({identity['myshopifyDomain']})")
    print(f"Granted scopes: {','.join(identity['scopes'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
