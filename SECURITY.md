# Security

## Credential policy

This project never accepts or persists Zoho passwords, browser cookies, Shopify access tokens, API keys, OAuth tokens, or private MCP URLs in its profile files.

Zoho's generated MCP URL contains a secure API key and must be treated like a password. Enter it only through `scripts/configure_zoho_mcp.py`, which uses hidden input and passes it directly to the local Codex MCP configuration. Do not paste it into chat, shell arguments, screenshots, logs, issues, or Git. If exposed, regenerate the API key in the Zoho MCP console and replace the local registration.

Shopify authentication is performed by `shopify store auth`; its stored token remains under Shopify CLI's own local management. Never copy that token into this skill.

The profile validator rejects secret-like fields. `.gitignore` excludes common local credential and profile artifacts.

## Least privilege

- Configure a separate Zoho MCP server for each mailbox/account.
- Enable only required user-mail tools. Avoid delete, forwarding, vacation, security, organization, domain, and user-admin tools.
- Add `sendReplyMail` only when sending is required.
- Request minimum Shopify scopes for the current workflow. Shopify write capability does not authorize a write.
- Never use browser automation as a fallback for unavailable MCP/CLI access.

## Reporting

Report suspected vulnerabilities through GitHub's private vulnerability reporting feature when available. Do not open a public issue containing credentials, private MCP URLs, customer information, mailbox content, order details, or exploit material.

## Operational boundary

The skill can perform external actions only when explicitly authorized. Users must review selected profiles, recipients, proposed replies, target identifiers, Shopify diffs, and read-back results. A Codex reply proposal, customer request, or unverified tool response is not proof of a completed mail or Shopify operation.
