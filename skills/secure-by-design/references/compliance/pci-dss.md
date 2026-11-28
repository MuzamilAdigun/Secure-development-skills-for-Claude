# PCI DSS — payment card data in code and design

**When to read this.** Read before designing a checkout, a stored-payment-method feature, a refund or payout flow, or anything that could see a card number (PAN), expiry date or security code.
The first design question is always how to keep card data off your pages and servers; the rest of this file applies in full only when that fails.

*Engineering guidance, not legal or audit advice: the organisation's own compliance owner (with its acquirer or assessor) decides PCI scope and the validation type.*

Version: PCI DSS v4.0.1 is the standard listed in the PCI SSC Document Library on 2026-11-28 (announced 11 June 2024; v4.0 was retired on 31 December 2024). Requirement numbers are deliberately omitted: the standard's PDF sits behind a licence agreement and its requirement text was not read. Themes below come from the Council's public pages listed under Sources.

## Default design: card data never reaches your systems

- Use the payment provider's hosted payment page (redirect), hosted fields or iframe, or its mobile SDK, so that PAN, expiry and security code travel from the customer's browser or device straight to the provider. Your backend receives a token or payment-method ID plus display data (brand, last four digits, expiry).
- Never write a card-number or security-code `<input>` in your own DOM, a server endpoint that accepts a PAN, or a proxy that forwards card fields to the provider. Every element that collects card data must originate directly from the provider, inside its frame; one field of your own on that form puts your page and servers in scope.
- If a requirement seems to need the raw PAN (provider migration, several providers, phone orders typed by staff, card scanning), stop and raise it in the threat model. Handling PAN is a scope decision for the compliance owner, not a coding choice; ask the provider for its vault, forwarding or migration feature first.
- Create the payment session on the server with the amount computed there (WEB-11), verify the signature of every provider webhook before trusting a payment status (API-15), and ship only the provider's publishable key to the client (WEB-07, MOB-10).
- Mobile: use the provider's card form or the platform wallet; no custom card text fields and no card capture through your own camera code.
- People type card numbers where they should not (chat, support tickets, order notes, search boxes). On free-text inputs that reach storage, detect 13–19 digit sequences that pass the Luhn check and reject or redact them before saving.

## What may be stored

- Sensitive authentication data — the card security code (CVV2, CVC2, CID), full track data, PINs and PIN blocks — is never written to any persistent store once the payment is authorised: no database column, cache, queue, session, log, crash dump, analytics event or backup. Encrypting it does not make storing it acceptable.
- Card-on-file and recurring payments do not need the security code: charge the provider's stored payment-method token.
- With a hosted integration the card schema is `payment_methods(id, user_id, provider, provider_token, brand, last4, exp_month, exp_year)`. No `card_number` or `cvv` column, not even nullable, and no such field in a DTO, form model or event payload that could be serialised.
- A provider token can spend money through your API: check ownership on every use (API-01), never return another user's token, and throttle card-add and payment attempts per account, because attackers use these endpoints to test stolen cards (API-10).
- Only if the compliance owner has approved storing PAN: make it unreadable wherever it rests, backups and exports included — a provider or vault token, truncation, or strong encryption (API-16) with keys in a KMS or HSM, held apart from the data and rotated. If a hash is needed for matching, use a keyed hash with the key in the KMS; a plain digest of a PAN can be reversed by enumeration.
- Stored payment methods follow a retention rule: delete the row and detach the token at the provider when the account closes or the method is removed.

## Display and transmission

- Show at most the last four digits everywhere a card appears: UI, receipts, emails, PDFs, admin and support tools, CSV exports. The Council's ceiling for display is the BIN plus the last four digits, and more only for roles with a documented, approved business need; default to the last four.
- Take `last4` and `brand` from the provider's response. Code that derives them by slicing a card number means the PAN reached your code.
- Masking (hiding digits on display) and truncation (permanently removing digits from what is stored) are different controls: masking a column in the UI does not protect the stored value.
- Card data never travels by email, chat, SMS or push notification, and never in a URL.
- Card data moves only over TLS with certificate validation on (API-14, INF-05, MOB-05). The page that hosts the provider's frame or triggers the redirect is HTTPS-only as well, with no mixed content.

## Payment-page integrity

- The page that embeds the provider's frame or performs the redirect is the e-skimming target: a modified script can swap the frame or overlay a fake form. Outsourcing the form does not outsource that page.
- On that page, serve the CSP of WEB-03 with `script-src`, `frame-src`, `connect-src` and `form-action` restricted to your origin and the provider's documented hosts, and control who may frame it (WEB-10).
- Keep a script inventory for payment pages in the repository: each script, why it is needed, who approved it, its hash or pinned version. CI fails when the built page loads a script that is not in the inventory.
- No tag manager, chat widget, A/B-testing, analytics or advertising script on payment pages: each can inject code after review (WEB-06).
- Load the provider's own payment script from the provider's host exactly as its documentation says. Providers usually forbid self-hosting and serve an unversioned loader that cannot carry SRI: it is the one script exempt from the pinning of WEB-06. List it in the inventory and contain it with the CSP.
- Detect tampering: send CSP violation reports to an endpoint that alerts, and run a scheduled check that loads the payment page as a customer would, compares its scripts and security headers with the inventory, and alerts on any difference.

## Logs and access

- No card data in logs: add card-number and security-code field names to the logger's redaction list (API-13), and add a pattern scrubber (Luhn-valid 13–19 digit sequences) to the log pipeline and the error tracker as a backstop. Do not log raw provider requests, responses or webhook bodies: log the event ID and type. Device logs and screenshots: MOB-02.
- Write an audit event for every action on payment objects: payment method added or removed, charge, refund, payout destination changed, provider API key created or used by an admin tool, payment details viewed by staff. Record who, what, when, which object, from where and the outcome, in the format of `iso27001-soc2.md`, shipped to a store the application cannot alter (INF-14).
- Refunds and payout-destination changes are privileged actions: role-checked on the server (API-02), throttled, and alerting above a threshold.
- Use provider API keys restricted to the permissions the service calls, with separate test and live keys per environment (INF-14), stored and rotated as secrets (API-16, INF-07).

## Add to the threat model

- Does any page, app screen, endpoint, log, queue or support channel of ours see a PAN or security code, even in transit? If yes, why can the provider's hosted field or redirect not take it?
- Which integration type is used (redirect, hosted fields or iframe, direct API), and has the compliance owner confirmed the PCI scope that results?
- Exactly which columns do we store about a card, and is each one of: provider token, brand, last four digits, expiry?
- Which scripts run on the page that hosts the payment form or redirect, who approved each, and how is a change detected?
- Who can refund, change payout details or read payment records, and where is each of those actions logged?

Sources (PCI Security Standards Council, pcisecuritystandards.org, accessed 2026-11-28): Document Library (lists PCI DSS v4.0.1); blog "Just Published: PCI DSS v4.0.1" (11 June 2024); Glossary; FAQ 1438, payment page in an iframe (September 2016); FAQ 1492, PAN masking and truncation (April 2024); blog FAQ on storing card verification codes (2 November 2017); blog on e-commerce requirements effective after 31 March 2025 (26 March 2025); SAQ A for PCI DSS v4.0 (April 2022, retired version, read for the outsourcing criteria only).
