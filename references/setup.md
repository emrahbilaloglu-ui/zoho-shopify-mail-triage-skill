# Connection Setup

Profiles map a specific Zoho mailbox or alias to an exact Shopify `.myshopify.com` domain. The mapping file stores identifiers and operating preferences only—never credentials.

## Requirements

- Codex with local computer-use capability.
- A browser signed in separately to the required Zoho Mail and Shopify Admin accounts.
- Optional: Shopify CLI 3.93.0 or later for CLI-based Admin GraphQL reads/writes.

Browser login and Shopify CLI authentication remain in their own secure local stores. Do not copy cookies or tokens into this skill or its profile file.

## Configure a profile

From the skill directory:

```bash
python3 scripts/configure_connection.py \
  --profile example-store \
  --zoho-mailbox support@example.com \
  --zoho-data-center eu \
  --shopify-store example-store.myshopify.com \
  --shopify-mode browser \
  --browser "Opera"
```

Add repeatable `--zoho-alias alias@example.com` flags when needed. Use `--policy policies/example.md` for an existing private business-specific policy relative to the connection file. The configurator rejects a missing policy path. The default connection file is:

```text
~/.config/zoho-shopify-mail-triage/connections.json
```

Override it with `--config <path>` or the task-specific `ZOHO_SHOPIFY_MAIL_CONNECTIONS` environment variable. The script writes mode `0600`, replaces an existing profile only with `--replace`, rejects secret-like fields, and never accepts a credential argument.

Validate:

```bash
python3 scripts/validate_connections.py
```

## How selection works

1. Observe the current Zoho mailbox identity in the signed-in browser.
2. Match it exactly against one profile's `zoho.mailbox` or `zoho.aliases`.
3. Select that profile's exact `shopify.store_domain`.
4. Verify Shopify identity before every read/write:
   - Browser mode: visually confirm the active Shopify Admin store/domain.
   - CLI mode: authenticate to the exact store with `shopify store auth --store <domain> --scopes <minimum-scopes>` and run a small read-only identity check.
5. If matching or identity is ambiguous, stop. Similar names and storefront domains are not sufficient.

Multiple Zoho mailboxes may intentionally point to one Shopify store. A mailbox or alias cannot belong to two different profiles because that would make automatic selection ambiguous.

## Connection file shape

```json
{
  "version": 1,
  "profiles": [
    {
      "id": "example-store",
      "zoho": {
        "mailbox": "support@example.com",
        "aliases": ["help@example.com"],
        "data_center": "eu",
        "connection_mode": "browser",
        "browser": "Opera"
      },
      "shopify": {
        "store_domain": "example-store.myshopify.com",
        "connection_mode": "browser",
        "browser": "Opera"
      },
      "policy_path": "policies/example.md"
    }
  ]
}
```

Do not add `password`, `token`, `secret`, `cookie`, `api_key`, or similar fields. The validator rejects them.
