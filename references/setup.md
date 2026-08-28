# Connection Setup

Each profile maps one exact Zoho mailbox (plus optional aliases) to one exact Shopify `.myshopify.com` store. Mail operations use Zoho's official remote MCP server. Shopify Admin operations use Shopify CLI. There is no browser fallback.

## 1. Requirements

- Codex with remote MCP support and the `codex mcp` commands.
- Python 3.10 or later.
- Shopify CLI 3.93.0 or later. Current Shopify CLI installation requirements also include Node.js 22.12+ and Git 2.28+.
- A valid Zoho Mail account.
- Staff access to the target Shopify store with permission to approve the requested Admin API scopes.

Provider login/consent may open a browser once during setup. Normal skill runs do not read or operate either service through a browser.

## 2. Create a least-privilege Zoho Mail MCP server

Open the Zoho MCP console for the mailbox's data center:

| Data center | Console |
|---|---|
| US | `https://mcp.zoho.com` |
| EU | `https://mcp.zoho.eu` |
| India | `https://mcp.zoho.in` |
| Australia | `https://mcp.zoho.com.au` |
| Japan | `https://mcp.zoho.jp` |
| Canada | `https://mcp.zohocloud.ca` |
| China | `https://mcp.zoho.com.cn` |
| UAE | `https://mcp.zoho.ae` |
| Saudi Arabia | `https://mcp.zoho.sa` |

Create one MCP server per Zoho mailbox/account. Choose **Add Tools → Zoho Mail → All Tools** and add only what the workflow needs.

Minimum review tools:

- `getMailAccounts`
- `getAccountDetails`
- `getAllFolders`
- `listEmails`
- `SearchEmails`
- `getMessageContent`
- `getMessageAttachmentInfo`

Optional actions:

- Add `sendReplyMail` only if this installation may send approved replies.
- Add `sendEmail` only if new outbound messages, rather than replies, are required.
- Add `applyLabelToMessages`, `flagMessages`, `moveMessages`, or `archiveMessage` only if the user needs those organization actions.

Do not add `deleteEmail`, forwarding, vacation-reply, security, organization, domain, user-management, or other admin tools for this workflow.

In **Connect**, copy the generated private MCP URL. Treat it like a password: do not paste it into chat, a profile JSON, source code, an issue, or Git. From the skill directory run:

```bash
python3 scripts/configure_zoho_mcp.py --name zoho-mail-example
```

Paste the URL into the hidden prompt. The helper registers it with the installed Codex CLI and starts the one-time authorization flow. To replace a rotated URL:

```bash
python3 scripts/configure_zoho_mcp.py --name zoho-mail-example --replace
```

Restart Codex or start a new task after adding the server so its tools are loaded. The profile stores only the harmless local name `zoho-mail-example`; Codex stores the private endpoint in its own local MCP configuration.

## 3. Authenticate Shopify CLI to the exact store

Install or update Shopify CLI if necessary:

```bash
npm install -g @shopify/cli@latest
```

Use the permanent `.myshopify.com` domain, not the public storefront domain. Authenticate with the minimum read scopes normally needed for customer-mail triage:

```bash
python3 scripts/configure_shopify_cli.py \
  --store example-store.myshopify.com \
  --scopes read_orders,read_customers,read_products
```

The helper runs `shopify store auth` and then a read-only identity query. Shopify order access is normally limited to the recent order window; do not request `read_all_orders` unless older orders are genuinely required and Shopify has granted the necessary permission.

The helper also reports all currently granted scopes. Shopify CLI can retain/merge scopes from an earlier authentication, so review any unexpected `write_*` scope. Possessing a write scope is only technical capability and never authorizes this skill to use it.

For a later write, authenticate only the scope validated for that exact operation. A write scope includes read access to the same resource, so do not request both. Example for an explicitly authorized order mutation:

```bash
python3 scripts/configure_shopify_cli.py \
  --store example-store.myshopify.com \
  --scopes write_orders,read_customers,read_products
```

This only grants CLI capability. It does not authorize the skill to execute a mutation; the active user prompt must still authorize the exact change.

## 4. Create the secret-free mailbox/store profile

```bash
python3 scripts/configure_connection.py \
  --profile example-store \
  --zoho-mailbox support@example.com \
  --zoho-alias help@example.com \
  --zoho-data-center eu \
  --zoho-mcp-server zoho-mail-example \
  --shopify-store example-store.myshopify.com
```

Add repeatable `--zoho-alias` flags as needed. To use a private business policy, pass `--policy policies/example.md`; relative paths resolve from the directory containing the connection file.

The default connection file is:

```text
~/.config/zoho-shopify-mail-triage/connections.json
```

Override it with `--config <path>` or the task-specific `ZOHO_SHOPIFY_MAIL_CONNECTIONS` environment variable. The configurator writes mode `0600`, replaces a profile only with `--replace`, rejects secret-like fields, and never accepts a token, password, private MCP URL, or Shopify access token.

Version 1 browser profiles are intentionally rejected. Re-run `configure_connection.py` with the MCP/CLI fields above to migrate them.

## 5. Validate and test

Static profile validation:

```bash
python3 scripts/validate_connections.py
```

Local MCP registration plus live Shopify identity check:

```bash
python3 scripts/check_connections.py --profile example-store
```

The connection checker never prints the private MCP URL. Zoho authorization and exact tool availability must also be confirmed inside an active Codex task. The first safe test is:

```text
$zoho-mail-triage List only the five newest unread messages and report sender, subject, and date. Do not send, organize, or write to Shopify.
```

Then test a Shopify read separately. Do not test sending or mutations until read-only behavior and exact profile selection are proven.

## Selection and multiple accounts

1. Match the requested mailbox exactly against one profile's `zoho.mailbox` or `zoho.aliases`.
2. Confirm `getMailAccounts` exposes that same account; an MCP server authenticated to another mailbox is a hard stop.
3. Select only that profile's exact Shopify domain.
4. Re-run the Shopify identity query before reads/writes.

Multiple Zoho mailboxes may point to one Shopify store, but each mailbox/account should have its own Zoho MCP server and profile. A mailbox or alias cannot belong to two profiles.

## Why MCP instead of IMAP or a custom REST client?

Zoho's official MCP server handles OAuth and refresh-token lifecycle and exposes purpose-specific mail tools without placing a mailbox password in this project. IMAP would also require SMTP for sending and either an application password or a separate OAuth implementation. The tradeoff is that the current official MCP tool catalog cannot save a reply into Zoho Drafts; this skill therefore keeps proposed replies in Codex until approval. If persistent Zoho Drafts become mandatory, add a separately reviewed Zoho REST API adapter rather than a browser fallback.
