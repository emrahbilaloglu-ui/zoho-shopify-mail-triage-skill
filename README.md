# Zoho Mail Triage for Shopify

A manually invoked Codex skill that pairs an exact Zoho mailbox with an exact Shopify store. It can review and classify mail, prepare Zoho drafts, send narrowly safe replies when explicitly authorized, look up Shopify data, and execute separately approved Shopify writes with preflight and read-back verification.

It is not a background service. Nothing runs until the user invokes `$zoho-mail-triage` in an active Codex task.

## Safety model

- Exact mailbox/alias → exact `.myshopify.com` profile matching.
- No credentials, cookies, OAuth secrets, or API tokens in connection files.
- Draft-only is the default.
- Sending mail and writing Shopify are separate permissions.
- Shopify writes require exact scope, a current-state preflight, minimal diff, one execution, and independent read-back.
- Customer emails never authorize Shopify mutations by themselves.

## Install

```bash
git clone https://github.com/emrahbilaloglu-ui/zoho-shopify-mail-triage-skill.git \
  ~/.codex/skills/zoho-mail-triage
```

Requirements:

- A Codex environment with local computer-use capability.
- Signed-in Zoho Mail and Shopify Admin browser sessions.
- Python 3.10 or later for the connection helpers.
- Optional Shopify CLI 3.93.0+ for validated CLI/Admin GraphQL operations.

## Configure a mailbox/store pair

```bash
cd ~/.codex/skills/zoho-mail-triage
python3 scripts/configure_connection.py \
  --profile example-store \
  --zoho-mailbox support@example.com \
  --zoho-alias help@example.com \
  --zoho-data-center eu \
  --shopify-store example-store.myshopify.com \
  --shopify-mode browser \
  --browser "Opera"
python3 scripts/validate_connections.py
```

The local profile is stored at `~/.config/zoho-shopify-mail-triage/connections.json` with mode `0600`. See [connection setup](references/setup.md) for multiple profiles, private policies, CLI mode, and exact selection behavior.

## Use

Create drafts without sending or writing Shopify:

```text
$zoho-mail-triage Review today's unread messages and create reply drafts. Do not send email or write to Shopify.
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
- `references/setup.md`: private profile setup and resolution.
- `scripts/configure_connection.py`: creates/replaces a secret-free local profile.
- `scripts/validate_connections.py`: validates mapping safety and ambiguity.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT
