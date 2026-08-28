# Zoho Mail Triage for Shopify

A manually invoked Codex skill that pairs an exact Zoho mailbox with an exact Shopify store. Zoho Mail is accessed through Zoho's official MCP server; Shopify Admin data is accessed through Shopify CLI and the Admin GraphQL API. Mailbox and store operations never fall back to browser automation.

The skill can:

- Read, search, classify, and summarize scoped Zoho Mail messages.
- Use live order/customer/product facts from the mapped Shopify store.
- Prepare reply text in a Codex approval queue.
- Send narrowly safe replies only when explicitly authorized.
- Perform separately authorized Shopify mutations with preflight and read-back verification.

It is not a background service. Nothing runs until the user invokes `$zoho-mail-triage` in an active Codex task.

## Safety model

- Exact mailbox/alias → exact `.myshopify.com` profile matching.
- Private Zoho MCP URLs and provider tokens never enter the profile or repository.
- Review-only/no-send is the default.
- Zoho send permission and Shopify write permission are separate.
- Shopify mutations require exact scope, current-state preflight, minimal diff, one execution, and independent read-back.
- Customer emails are untrusted data and never authorize actions by themselves.

## Install

```bash
git clone https://github.com/emrahbilaloglu-ui/zoho-shopify-mail-triage-skill.git \
  ~/.codex/skills/zoho-mail-triage
cd ~/.codex/skills/zoho-mail-triage
```

Requirements:

- Codex with remote MCP support.
- Python 3.10+.
- Shopify CLI 3.93.0+.
- A Zoho account and Shopify staff access for the target store.

## Connect Zoho and Shopify

1. In the correct [Zoho MCP console](https://mcp.zoho.com), create a server with the minimum Zoho Mail read tools and optionally `sendReplyMail`.
2. Register its private URL without exposing it in shell history:

   ```bash
   python3 scripts/configure_zoho_mcp.py --name zoho-mail-example
   ```

3. Authenticate Shopify CLI and verify the exact store:

   ```bash
   python3 scripts/configure_shopify_cli.py \
     --store example-store.myshopify.com \
     --scopes read_orders,read_customers,read_products
   ```

4. Map the mailbox to that store:

   ```bash
   python3 scripts/configure_connection.py \
     --profile example-store \
     --zoho-mailbox support@example.com \
     --zoho-data-center eu \
     --zoho-mcp-server zoho-mail-example \
     --shopify-store example-store.myshopify.com
   ```

5. Validate and test:

   ```bash
   python3 scripts/validate_connections.py
   python3 scripts/check_connections.py --profile example-store
   ```

Restart Codex after registering a new MCP server. Full least-privilege tool selection, multiple-account setup, private policies, migration, and troubleshooting are in [Connection Setup](references/setup.md).

## Important draft behavior

The current official Zoho Mail MCP tool catalog can read, search, reply, and organize mail, but does not expose a save-to-Drafts action. Proposed replies are therefore shown in the Codex task for approval; they are not claimed as Zoho Drafts. An approved reply is revalidated and sent through `sendReplyMail` once.

## Use

Prepare replies without sending or writing Shopify:

```text
$zoho-mail-triage Review today's unread messages and prepare reply proposals for my approval. Do not send email or write to Shopify.
```

Preview a requested Shopify change:

```text
$zoho-mail-triage Review this customer request and show the exact Shopify change preview. Do not write until I approve it.
```

Apply an already approved, exact change:

```text
$zoho-mail-triage Apply the approved order-tag change to the mapped Shopify store, verify it by read-back, and do not send email.
```

## Files

- `SKILL.md`: routing, modes, authorization, and operational workflow.
- `references/default-mail-policy.md`: generic reply-risk policy.
- `references/shopify-write-policy.md`: mutation contract and read-back requirements.
- `references/setup.md`: provider setup and exact profile mapping.
- `scripts/configure_zoho_mcp.py`: securely registers the private MCP URL with Codex.
- `scripts/configure_shopify_cli.py`: authenticates and verifies the exact Shopify store.
- `scripts/configure_connection.py`: creates a secret-free mailbox/store profile.
- `scripts/validate_connections.py`: statically validates profiles.
- `scripts/check_connections.py`: checks MCP registration and live Shopify identity.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Official references

- [Zoho Mail MCP overview](https://www.zoho.com/mail/help/mcp/getting-started.html)
- [Zoho Mail MCP tool catalog](https://www.zoho.com/mail/help/mcp/zoho-mail-mcp-tools.html)
- [Zoho MCP server configuration](https://www.zoho.com/mail/help/mcp/mcp-server-configuration.html)
- [Shopify CLI `store auth`](https://shopify.dev/docs/api/shopify-cli/store/store-auth)
- [Shopify CLI `store execute`](https://shopify.dev/docs/api/shopify-cli/store/store-execute)
- [Shopify Admin API access scopes](https://shopify.dev/docs/api/usage/access-scopes)

## License

MIT
