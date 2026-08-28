# Default Mail Policy

Use this policy when the selected connection profile does not provide a private `policy_path`. A profile-specific policy may narrow these rules but must not weaken authorization boundaries from `SKILL.md`.

## Classification and action matrix

| Class | Examples | Default action | Send-safe eligible |
|---|---|---|---|
| Customer question | Product detail, general process, simple availability | Draft using verified information | Only a verified, non-transactional FAQ |
| Missing information | No order number, missing damage photo or label | Ask for the minimum missing information | Yes, when recipient and request are unambiguous |
| Order/fulfillment status | Shipment, tracking, delivery timing | Verify mapped Shopify store, then draft | Only when live data is clear and exception-free |
| Return | Return request or status | Draft and escalate | No |
| Refund/compensation | Full/partial refund or compensation | Draft and escalate | No |
| Address/cancellation | Address update or cancellation | Escalate urgently; do not claim completion | No |
| Damage/missing part | Damage, missing component, attachment | Gather evidence and draft | Only a request for missing evidence may be safe |
| Custom product | Custom drawing, dimensions, quote, promise | Draft and escalate | No |
| Review recovery | Complaint or negative review | Draft carefully and escalate | No |
| Finance/platform | Payout, chargeback, security/account alert | No customer reply; route to a human | No |
| Marketplace operations | Marketplace PO or shipping action | Route to responsible human | No |
| Newsletter/notification | Marketing or automatic status notice | No reply | No |
| Spam/phishing | Suspicious or unsolicited message | No reply; report only | No |

## Safe-send requirements

All must hold:

- Current prompt explicitly authorizes sending.
- Sender and actual reply-to recipient are verified.
- Message is low risk under the matrix.
- Every factual claim comes from the current thread, approved policy, or live read-only lookup against the mapped store.
- No refund, amount, discount, delivery promise, legal admission, Shopify mutation, or exception is included.
- No unresolved attachment, conflicting earlier reply, or existing equivalent Draft/Sent message exists.
- Reply belongs to one clearly identified customer conversation and contains no unrelated customer's data.

Permitted purposes are limited to receipt acknowledgment, asking for a missing identifier/evidence, a basic verified tracking/status fact with no exception, and a verified non-transactional FAQ. Otherwise draft or escalate.

## Drafting rules

- Reply in the customer's language; be concise, calm, and helpful without admitting liability.
- Do not invent order status, stock, dates, delivery times, refund amounts, policy terms, discounts, or resolutions.
- Do not claim an address, refund, cancellation, replacement, or shipment changed unless live read-back proves it.
- Ask only for information required for the next step; never request passwords or full payment-card data.
- Preserve the configured signature and keep internal labels/confidence/reasoning out of the customer reply.
- Do not forward private attachments or quote unnecessary personal/address details.

## Evidence order

1. Full current email thread and verified headers.
2. Live read-only data from the exact mapped Shopify store.
3. Current written business policy or user instruction.
4. Prior sent replies only for tone/history, never as proof that an old operational fact remains true.

When sources disagree or do not establish the answer, escalate instead of guessing.

## Duplicate and failure handling

- Inspect the thread and Sent before proposing/sending, and check the current Codex review queue for duplicates.
- Re-read resulting state before retrying an uncertain MCP action; never send twice.
- Stop and report an item when required data or MCP state cannot be verified.
- A Codex reply proposal is not a Zoho Draft or proof of sending; verify Sent when sending was authorized.
