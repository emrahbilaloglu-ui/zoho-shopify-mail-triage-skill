from __future__ import annotations

import json
import stat
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from connection_config import ConfigError, load_config, validate_config, write_config  # noqa: E402


def valid_config() -> dict:
    return {
        "version": 1,
        "profiles": [
            {
                "id": "example",
                "zoho": {
                    "mailbox": "support@example.com",
                    "aliases": ["help@example.com"],
                    "data_center": "eu",
                    "connection_mode": "browser",
                    "browser": "Opera",
                },
                "shopify": {
                    "store_domain": "example.myshopify.com",
                    "connection_mode": "browser",
                    "browser": "Opera",
                },
            }
        ],
    }


class ConnectionConfigTests(unittest.TestCase):
    def test_valid_config(self) -> None:
        self.assertEqual(validate_config(valid_config())["version"], 1)

    def test_rejects_secret_like_key(self) -> None:
        data = valid_config()
        data["profiles"][0]["shopify"]["access_token"] = "should-not-exist"
        with self.assertRaisesRegex(ConfigError, "Secret-like key"):
            validate_config(data)

    def test_rejects_ambiguous_alias(self) -> None:
        data = valid_config()
        second = json.loads(json.dumps(data["profiles"][0]))
        second["id"] = "second"
        second["zoho"]["mailbox"] = "other@example.com"
        data["profiles"].append(second)
        with self.assertRaisesRegex(ConfigError, "ambiguous"):
            validate_config(data)

    def test_rejects_non_shopify_domain(self) -> None:
        data = valid_config()
        data["profiles"][0]["shopify"]["store_domain"] = "example.com"
        with self.assertRaisesRegex(ConfigError, "myshopify"):
            validate_config(data)

    def test_secure_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "connections.json"
            write_config(path, valid_config())
            self.assertEqual(load_config(path), valid_config())
            if sys.platform != "win32":
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)


if __name__ == "__main__":
    unittest.main()
