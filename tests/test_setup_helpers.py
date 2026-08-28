from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from configure_shopify_cli import (
    parse_scopes,
    parse_version,
    scope_is_granted,
)
from configure_zoho_mcp import validate_mcp_url


class ZohoMcpSetupTests(unittest.TestCase):
    def test_accepts_official_eu_url(self) -> None:
        value = "https://mcp.zoho.eu/server/example?apikey=redacted"
        self.assertEqual(validate_mcp_url(value), value)

    def test_accepts_official_root_url_with_private_query(self) -> None:
        value = "https://mcp.zoho.eu/?apikey=redacted"
        self.assertEqual(validate_mcp_url(value), value)

    def test_rejects_non_zoho_host(self) -> None:
        with self.assertRaisesRegex(ValueError, "official Zoho"):
            validate_mcp_url("https://example.com/server/example")

    def test_rejects_http(self) -> None:
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            validate_mcp_url("http://mcp.zoho.eu/server/example")

    def test_rejects_non_standard_port(self) -> None:
        with self.assertRaisesRegex(ValueError, "standard HTTPS"):
            validate_mcp_url("https://mcp.zoho.eu:8443/server/example")


class ShopifySetupTests(unittest.TestCase):
    def test_parses_and_deduplicates_scopes(self) -> None:
        self.assertEqual(
            parse_scopes("read_orders,read_customers,read_orders"),
            ("read_orders", "read_customers"),
        )

    def test_rejects_malformed_scope(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid Shopify"):
            parse_scopes("read_orders;whoami")

    def test_parses_cli_version(self) -> None:
        self.assertEqual(parse_version("3.94.3"), (3, 94, 3))

    def test_write_scope_covers_matching_read_scope(self) -> None:
        self.assertTrue(scope_is_granted("read_orders", {"write_orders"}))
        self.assertFalse(scope_is_granted("write_orders", {"read_orders"}))


if __name__ == "__main__":
    unittest.main()
