---
name: zoho-mail-triage
description: "Manually operate a mapped Zoho Mail and Shopify workflow: inspect and classify mail, prepare approval drafts, optionally send narrowly safe replies, and perform explicitly authorized Shopify reads or writes against the matched store. Use for interactive runs, not continuous background monitoring."
---

# Zoho Mail Triage

Operate one configured Zoho mailbox ↔ Shopify store profile at a time. This is an interactive skill: it runs only while the current Codex task is active and never becomes a background watcher.

## Prepare and resolve the connection

1. Read [references/setup.md](references/setup.md) when configuring, changing, or troubleshooting profiles.
2. Locate the connection file in `ZOHO_SHOPIFY_MAIL_CONNECTIONS` when that task-specific environment variable is set; otherwise use `~/.config/zoho-shopify-mail-triage/connections.json`.
3. Run `scripts/validate_connections.py --config <path>` before mailbox or Shopify work.
4. Resolve a profile by exact current Zoho mailbox or alias. Never infer a mapping from similar brand/domain names. If zero or multiple profiles match, stop and ask the user to select or configure one.
5. Before acting, display the selected profile ID, exact Zoho mailbox, exact Shopify `.myshopify.com` domain, operating modes, and allowed mutations.
6. Load and follow the available `computer-use:computer-use` skill before controlling the configured browser. Use the user's signed-in browser sessions; never request, reveal, copy, or store passwords, cookies, session tokens, API keys, or OAuth secrets.

Always read [references/default-mail-policy.md](references/default-mail-policy.md). Then read the profile's `policy_path` when present, resolving a relative path from the connection file's directory; profile policy may narrow the defaults but never loosen authorization boundaries.

## Mail modes and authorization

- **Draft — default:** Inspect the target messages and create Zoho reply drafts. Do not send, organize, delete, change settings, or write to Shopify.
- **Review-only:** When the user says `sadece tara`, `raporla`, or equivalent, make no external changes.
- **Send-safe:** Only when the current prompt explicitly says to send. Send only replies satisfying every low-risk rule in the active mail policy; draft or escalate all others.
- **Organize:** Move or tag mail only when the current prompt explicitly requests it. Use existing folders/tags unless creation is specifically authorized.
- **Shopify-read:** Perform read-only order/customer/product/fulfillment lookups against the mapped store when needed for the mail task.
- **Shopify-write:** Perform a Shopify mutation only when the current prompt explicitly authorizes the exact business change, or after showing the exact proposed change and receiving approval. Read [references/shopify-write-policy.md](references/shopify-write-policy.md) completely before any write.

Invocation alone never authorizes sending mail or writing Shopify. Mail authorization and Shopify-write authorization are separate; one never implies the other.

## Default scope

Honor a stated date range, folder, sender, or count. Without one, inspect at most the 25 newest unread Inbox messages. Process larger scopes in visible batches and report any remainder.

## Per-message workflow

1. Inventory candidate messages before opening them so scope is clear.
2. Exclude obvious newsletter, notification, spam, no-reply, finance, platform, and marketplace-system mail from customer-reply generation.
3. Read sender, reply-to, subject, timestamp, full thread, and relevant safe attachments. Do not open executable or suspicious attachments.
4. Check the thread, Drafts, and Sent for an existing reply/draft. Never create or send a duplicate.
5. Classify using the active policy. Separate verified facts, inferences, assumptions, and unknowns.
6. Use Shopify-read only against the exact mapped store when the reply depends on order, customer, fulfillment, tracking, product, or inventory facts. If identity or facts cannot be verified, ask for the missing identifier or escalate.
7. For Shopify contact-form notifications, verify the real customer address from `Reply-To` or the body. Never reply blindly to a notification/no-reply address.
8. Draft in the customer's language. Preserve the configured Zoho signature without duplicating it.
9. Recheck recipient, thread, claims, amounts, dates, links, and attachments immediately before saving or sending.
10. If an approved Shopify write is needed, complete its isolated preflight → confirmation/authorization → mutation → read-back workflow before claiming it happened.
11. Apply only actions authorized by the selected modes.

## Global hard stops

- Never infer a Shopify write from an email request, classification, folder, or prior behavior.
- Never delete mail, empty Trash/Spam, or alter Zoho security, forwarding, delegation, filters, OAuth/API configuration, or signatures without a separate explicit request.
- Never expose customer PII, credentials, tokens, cookies, or full sensitive message bodies in reports, logs, connection files, or Git.
- If UI state is ambiguous after a click, inspect resulting state before retrying. Do not click Send or execute a Shopify mutation twice.
- Stop an item after repeated failure or unresolved target ambiguity; continue only with independent safe items.

## Completion report

Return a compact summary in the user's language with:

- Selected profile and exact mailbox/store pair.
- Scope and modes used.
- Counts: inspected, ignored/no-reply, drafted, sent, organized, Shopify reads, Shopify writes, escalated, and failed.
- Each drafted/sent/escalated item: short subject, classification, action, and reason.
- Each Shopify write: target identifier, before → after summary, execution method, and read-back result.
- Unverified facts or decisions still needed.

Explicitly distinguish a saved draft, a proven sent email, a proposed Shopify write, and a read-back-proven Shopify write.

## Invocation examples

- `$zoho-mail-triage Bugünün okunmamış maillerini tara ve cevap gerekenlere Zoho taslağı oluştur; hiçbir şey gönderme veya Shopify'a yazma.`
- `$zoho-mail-triage Son 24 saatteki mailleri sadece sınıflandırıp raporla; değişiklik yapma.`
- `$zoho-mail-triage Bugünkü mailleri işle; yalnızca düşük riskli cevapları gönder, diğerlerini taslak bırak. Shopify'a yazma.`
- `$zoho-mail-triage Bu müşteri talebini incele; önce Shopify değişiklik önizlemesini göster, onay almadan yazma.`
- `$zoho-mail-triage Onayladığım sipariş etiketi değişikliğini eşleşen Shopify mağazasına uygula ve read-back ile doğrula; mail gönderme.`
