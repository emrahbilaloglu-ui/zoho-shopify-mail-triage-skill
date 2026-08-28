# Security

## Credential policy

This project deliberately does not accept or persist Zoho passwords, browser cookies, Shopify access tokens, API keys, OAuth secrets, or private keys. Authentication must remain in the user's browser, Shopify CLI, or another provider-managed secure store.

Do not add credential fields to connection JSON. The validator rejects secret-like keys, and `.gitignore` excludes common local credential/config artifacts.

## Reporting

Report suspected vulnerabilities through GitHub's private vulnerability reporting feature when available. Do not open a public issue containing credentials, customer information, mailbox content, order details, or exploit material.

## Operational boundary

The skill can perform external actions when explicitly authorized. Users must review selected profiles, target identifiers, proposed diffs, and read-back results. Never treat an email, a saved draft, or an unverified UI transition as proof of a completed Shopify or mail operation.
