#!/usr/bin/env python3
"""Register a private Zoho MCP URL in Codex without putting it in shell history."""

from __future__ import annotations

import argparse
import getpass
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

from connection_config import MCP_SERVER_RE

ALLOWED_ZOHO_MCP_HOSTS = {
    "mcp.zoho.com",
    "mcp.zoho.eu",
    "mcp.zoho.in",
    "mcp.zoho.com.au",
    "mcp.zoho.jp",
    "mcp.zoho.com.cn",
    "mcp.zoho.ae",
    "mcp.zoho.sa",
    "mcp.zohocloud.ca",
}


def validate_mcp_url(value: str) -> str:
    candidate = value.strip()
    parsed = urlsplit(candidate)
    if parsed.scheme != "https":
        raise ValueError("Zoho MCP URL must use HTTPS")
    if parsed.hostname not in ALLOWED_ZOHO_MCP_HOSTS:
        raise ValueError(
            "Zoho MCP URL host does not match an official Zoho MCP data-center host"
        )
    if parsed.port not in (None, 443):
        raise ValueError("Zoho MCP URL must use the standard HTTPS port")
    if parsed.username or parsed.password:
        raise ValueError("Zoho MCP URL must not contain URL user-info")
    if (not parsed.path or parsed.path == "/") and not parsed.query:
        raise ValueError("Zoho MCP URL appears incomplete")
    if parsed.fragment:
        raise ValueError("Zoho MCP URL must not contain a fragment")
    return candidate


def find_codex(explicit: str | None) -> str:
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_file():
            raise ValueError(f"Codex executable not found: {path}")
        return str(path)
    discovered = shutil.which("codex")
    if not discovered:
        raise ValueError("codex executable not found in PATH")
    return discovered


def configured_server_names(codex: str) -> set[str]:
    process = subprocess.run(
        [codex, "mcp", "list", "--json"],
        check=False,
        capture_output=True,
        text=True,
    )
    if process.returncode != 0:
        raise ValueError("Could not read the local Codex MCP configuration")
    try:
        entries = json.loads(process.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("Codex returned invalid MCP configuration JSON") from exc
    if not isinstance(entries, list):
        raise TypeError("Unexpected Codex MCP configuration shape")
    return {
        item["name"]
        for item in entries
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument(
        "--name", required=True, help="Local, non-secret MCP server name"
    )
    result.add_argument("--codex", help="Path to the Codex executable")
    result.add_argument("--replace", action="store_true")
    result.add_argument("--skip-login", action="store_true")
    return result


def main() -> int:
    args = parser().parse_args()
    name = args.name.strip()
    try:
        if not MCP_SERVER_RE.fullmatch(name):
            raise ValueError(
                "MCP name may contain only letters, digits, dot, underscore, and hyphen"
            )
        codex = find_codex(args.codex)
        existing = configured_server_names(codex)
        if name in existing and not args.replace:
            raise ValueError(
                f"MCP server {name!r} already exists; use --replace to replace it"
            )

        print("Paste the private URL from Zoho MCP Console > Connect.")
        print(
            "Input is hidden and the URL will not be written to this skill's profile or repository."
        )
        mcp_url = validate_mcp_url(getpass.getpass("Zoho MCP URL: "))

        if name in existing:
            removed = subprocess.run(
                [codex, "mcp", "remove", name],
                check=False,
                capture_output=True,
                text=True,
            )
            if removed.returncode != 0:
                raise ValueError(f"Could not replace MCP server {name!r}")

        added = subprocess.run(
            [codex, "mcp", "add", name, "--url", mcp_url],
            check=False,
            capture_output=True,
            text=True,
        )
        if added.returncode != 0:
            detail = (
                (added.stderr or added.stdout).replace(mcp_url, "<redacted>").strip()
            )
            raise ValueError(
                f"Codex could not add the MCP server: {detail or 'unknown error'}"
            )

        if not args.skip_login:
            print("Starting the one-time Zoho authorization flow...")
            login = subprocess.run([codex, "mcp", "login", name], check=False)
            if login.returncode != 0:
                print(
                    f"WARNING: server was added, but authorization did not finish. "
                    f"Retry: codex mcp login {name}",
                    file=sys.stderr,
                )
                return 3
    except (OSError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Configured Zoho MCP server: {name}")
    print("The private MCP URL was not saved in the skill connection profile.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
