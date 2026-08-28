#!/usr/bin/env python3
"""Secret-free Zoho MCP and Shopify CLI profile validation/storage."""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

CONFIG_VERSION = 2
CONFIG_ENV = "ZOHO_SHOPIFY_MAIL_CONNECTIONS"
DEFAULT_CONFIG = (
    Path.home() / ".config" / "zoho-shopify-mail-triage" / "connections.json"
)
PROFILE_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
MCP_SERVER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,62}[A-Za-z0-9])?$")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
SHOPIFY_RE = re.compile(r"^[a-z0-9][a-z0-9-]*\.myshopify\.com$")
SHOPIFY_SCOPE_RE = re.compile(r"^(?:read|write)_[a-z0-9_]+$")
ALLOWED_DATA_CENTERS = {"us", "eu", "in", "au", "jp", "ca", "cn", "ae", "sa"}
SECRET_KEY_PARTS = {
    "password",
    "passwd",
    "token",
    "secret",
    "cookie",
    "api_key",
    "apikey",
    "authorization",
    "credential",
    "private_key",
}
FORBIDDEN_KEYS = {"mcp_url", "endpoint_url", "access_url"}


class ConfigError(ValueError):
    """Raised when a connection file is unsafe or ambiguous."""


def default_config_path() -> Path:
    configured = os.environ.get(CONFIG_ENV, "").strip()
    return Path(configured).expanduser() if configured else DEFAULT_CONFIG


def normalize_email(value: str) -> str:
    return value.strip().lower()


def normalize_store(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"^https?://", "", value).split("/", 1)[0]
    return value


def _reject_secret_keys(value: Any, path: str = "root") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_")
            if normalized in FORBIDDEN_KEYS or any(
                part in normalized for part in SECRET_KEY_PARTS
            ):
                raise ConfigError(f"Secret-like key is forbidden at {path}.{key}")
            _reject_secret_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_secret_keys(child, f"{path}[{index}]")


def _require_keys(
    obj: dict[str, Any], allowed: set[str], required: set[str], path: str
) -> None:
    missing = required - obj.keys()
    unknown = obj.keys() - allowed
    if missing:
        raise ConfigError(f"Missing key(s) at {path}: {', '.join(sorted(missing))}")
    if unknown:
        raise ConfigError(f"Unknown key(s) at {path}: {', '.join(sorted(unknown))}")


def validate_config(data: Any) -> dict[str, Any]:
    _reject_secret_keys(data)
    if not isinstance(data, dict):
        raise ConfigError("Config root must be a JSON object")
    _require_keys(data, {"version", "profiles"}, {"version", "profiles"}, "root")
    if data["version"] != CONFIG_VERSION:
        raise ConfigError(
            f"Only config version {CONFIG_VERSION} is supported; rerun configure_connection.py"
        )
    if not isinstance(data["profiles"], list) or not data["profiles"]:
        raise ConfigError("profiles must be a non-empty array")

    profile_ids: set[str] = set()
    mailbox_owners: dict[str, str] = {}

    for index, profile in enumerate(data["profiles"]):
        path = f"profiles[{index}]"
        if not isinstance(profile, dict):
            raise ConfigError(f"{path} must be an object")
        _require_keys(
            profile,
            {"id", "zoho", "shopify", "policy_path"},
            {"id", "zoho", "shopify"},
            path,
        )

        profile_id = profile["id"]
        if not isinstance(profile_id, str) or not PROFILE_RE.fullmatch(profile_id):
            raise ConfigError(
                f"{path}.id must use lowercase letters, digits, and hyphens"
            )
        if profile_id in profile_ids:
            raise ConfigError(f"Duplicate profile id: {profile_id}")
        profile_ids.add(profile_id)

        zoho = profile["zoho"]
        if not isinstance(zoho, dict):
            raise ConfigError(f"{path}.zoho must be an object")
        _require_keys(
            zoho,
            {"mailbox", "aliases", "data_center", "connection_mode", "mcp_server"},
            {"mailbox", "aliases", "data_center", "connection_mode", "mcp_server"},
            f"{path}.zoho",
        )
        if zoho["connection_mode"] != "mcp":
            raise ConfigError(f"{path}.zoho.connection_mode must be mcp")
        if not isinstance(zoho["mcp_server"], str) or not MCP_SERVER_RE.fullmatch(
            zoho["mcp_server"]
        ):
            raise ConfigError(
                f"{path}.zoho.mcp_server is not a valid local MCP server name"
            )
        if zoho["data_center"] not in ALLOWED_DATA_CENTERS:
            raise ConfigError(
                f"Unsupported Zoho data center at {path}.zoho.data_center"
            )
        if not isinstance(zoho["mailbox"], str) or not EMAIL_RE.fullmatch(
            zoho["mailbox"]
        ):
            raise ConfigError(f"Invalid email at {path}.zoho.mailbox")
        if not isinstance(zoho["aliases"], list) or not all(
            isinstance(alias, str) and EMAIL_RE.fullmatch(alias)
            for alias in zoho["aliases"]
        ):
            raise ConfigError(f"{path}.zoho.aliases must contain valid email strings")

        addresses = [zoho["mailbox"], *zoho["aliases"]]
        if len(addresses) != len(set(addresses)):
            raise ConfigError(f"Duplicate mailbox/alias inside profile {profile_id}")
        for address in addresses:
            owner = mailbox_owners.get(address)
            if owner and owner != profile_id:
                raise ConfigError(
                    f"Mailbox or alias {address} is ambiguous across {owner} and {profile_id}"
                )
            mailbox_owners[address] = profile_id

        shopify = profile["shopify"]
        if not isinstance(shopify, dict):
            raise ConfigError(f"{path}.shopify must be an object")
        _require_keys(
            shopify,
            {"store_domain", "connection_mode", "required_scopes"},
            {"store_domain", "connection_mode", "required_scopes"},
            f"{path}.shopify",
        )
        if not isinstance(shopify["store_domain"], str) or not SHOPIFY_RE.fullmatch(
            shopify["store_domain"]
        ):
            raise ConfigError(
                f"Invalid .myshopify.com domain at {path}.shopify.store_domain"
            )
        if shopify["connection_mode"] != "cli":
            raise ConfigError(f"{path}.shopify.connection_mode must be cli")
        if (
            not isinstance(shopify["required_scopes"], list)
            or not shopify["required_scopes"]
        ):
            raise ConfigError(
                f"{path}.shopify.required_scopes must be a non-empty array"
            )
        if not all(
            isinstance(scope, str) and SHOPIFY_SCOPE_RE.fullmatch(scope)
            for scope in shopify["required_scopes"]
        ):
            raise ConfigError(
                f"{path}.shopify.required_scopes contains an invalid scope"
            )
        if len(shopify["required_scopes"]) != len(set(shopify["required_scopes"])):
            raise ConfigError(f"{path}.shopify.required_scopes contains duplicates")

        if "policy_path" in profile and (
            not isinstance(profile["policy_path"], str)
            or not profile["policy_path"].strip()
        ):
            raise ConfigError(f"{path}.policy_path must be a non-empty path string")

    return data


def load_config(path: Path, allow_missing: bool = False) -> dict[str, Any]:
    path = path.expanduser()
    if not path.exists():
        if allow_missing:
            return {"version": CONFIG_VERSION, "profiles": []}
        raise ConfigError(f"Connection file not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in {path}: {exc}") from exc
    return validate_config(data)


def write_config(path: Path, data: dict[str, Any]) -> None:
    validate_config(data)
    path = path.expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        temp_path.chmod(0o600)
        os.replace(temp_path, path)
        path.chmod(0o600)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
