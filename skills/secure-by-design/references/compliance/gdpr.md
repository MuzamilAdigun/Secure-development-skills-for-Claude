# GDPR — what it imposes on code and data models

**When to read this.** Read before designing a data model, API, log format, analytics event or third-party integration that touches personal data of people in the EU.
Treat as personal data every field that relates to an identifiable person, indirect identifiers included: account and device IDs, IP addresses, cookie IDs, location, free text (definition: GDPR Art. 4).

*Engineering guidance, not legal advice: the organisation's own compliance owner (DPO or equivalent) decides scope, legal bases and retention periods; when one is unknown, ask in the threat model instead of assuming.*

Text used: Regulation (EU) 2016/679 as published in OJ L 119, 4.5.2016. Every article number in this file was read on EUR-Lex on 2026-11-28.

## Collect less: schema, purpose, defaults

- Keep a data inventory file in the repository (`field, purpose, legal basis, retention, recipients, source`) and add a line for every personal-data column in the same change that creates it. A column with no stated purpose is not created (Art. 5(1)(c)); the file is also the raw material for the record of processing (Art. 30(1)).
- Choose the coarsest field that serves the feature: `birth_year` or an `is_adult` flag instead of `birth_date`, country instead of full address, city instead of coordinates. No "may be useful later" columns; make optional whatever the feature works without.
- Do not reuse a field for a second purpose (the 2FA phone number for marketing, support messages for profiling). A new purpose is a new inventory line, a decision by the compliance owner and, where consent is the basis, a new consent (Art. 5(1)(b), Art. 6(1)).
- Store consent as rows, not a boolean: `consents(subject_id, purpose, policy_version, granted_at, withdrawn_at, source)`, one row per purpose, so that consent can be demonstrated (Art. 7(1)). Withdrawal is one action in the place where consent was given, and it stops that processing (Art. 7(3)).
- Privacy by default (Art. 25(2)): a new account starts with the most protective values — profile not public and not searchable, optional sharing and analytics off, marketing unchecked. Nothing becomes visible to other users or the public without an action by the person.
- Build API responses from the explicit field list of API-03 and leave out personal fields the screen does not show; internal admin and support views get the same treatment, not `SELECT *`.

## Protect what is stored

- Disk-level encryption and TLS are INF-05. In addition, encrypt at field level in the application (authenticated encryption per API-16, key held in a KMS, key ID stored next to the ciphertext so keys can rotate) the columns whose leak hurts most: special categories, government identifiers, precise location, free-text notes (Art. 32(1)(a)).
- When an encrypted field must be searchable, store a keyed HMAC of the normalised value in a separate index column, under a different key; do not decrypt rows to search.
- Special categories (Art. 9(1): health, genetic data, biometric data used to identify a person, racial or ethnic origin, political opinions, religious or philosophical beliefs, trade union membership, sex life or sexual orientation): keep them in their own table or store with their own access role, write an audit event on every read, and keep them out of tokens, URLs, caches, search indexes and analytics.
- A feature that stores or infers a special category needs the compliance owner to confirm an Art. 9(2) condition, and an impact assessment when the processing is large-scale (Art. 35(3)(b)). Put the question in the threat model and wait for the answer.
- Pseudonymise for analytics, reporting and data science: replace the direct identifier with a random surrogate or a keyed HMAC, and keep the mapping table or key in a separate store with separate access (Art. 4 definition: the additional information is kept separately). An unsalted hash of an email is not pseudonymisation: anyone can recompute it.
- Never copy production personal data into development, staging, fixtures or seed files; generate synthetic data (environment separation: INF-14).

## Retention and deletion

- Every table that holds personal data has a retention rule in the inventory and a column the purge job can filter on (`created_at`, `last_active_at`, `closed_at` or `delete_after`). "Forever" is not a value (Art. 5(1)(e)).
- Write the purge job in the same change as the table: scheduled, idempotent, deleting or anonymising in batches, logging counts only, alerting when it fails or has not run. Where the store has a native TTL (cache expiry, object-storage lifecycle rule, log retention setting), set it explicitly in code or IaC.
- Erasure (Art. 17): one `erase_subject(subject_id)` routine driven by the inventory, covering primary tables, search indexes, caches, uploaded files, queues and the data warehouse, and calling the deletion API of each recipient that received the data (Art. 19). Test it: create a subject with data in every store, erase, assert nothing is left.
- Shape the schema so erasure is possible: personal data lives in rows keyed by the subject and is referenced by ID elsewhere, never copied into denormalised documents, event payloads or append-only ledgers. Where a store is immutable, encrypt per subject and delete the key.
- `deleted_at` is not erasure: pair every soft delete with a hard-delete deadline handled by the purge job.
- Data the organisation must keep by law (invoices, accounting records; Art. 17(3)(b)): move only those fields to a restricted archive with a stated reason and its own expiry, and erase the rest.
- Backups cannot be edited: set their retention explicitly, and keep a tombstone list of erased subject IDs (IDs only) that is re-applied after every restore.

## Data-subject requests

- Create a `subject_requests` table: `id, subject_id, type (access|export|rectify|erase|restrict|object), received_at, due_at, identity_verified_at, completed_at, outcome, handled_by`. `due_at` defaults to one month after receipt (Art. 12(3)); alert before it passes.
- Access and export (Art. 15, Art. 20): one `export_subject(subject_id)` routine driven by the same inventory as erasure, producing a structured, machine-readable file (JSON or CSV with documented field names). For access, include purposes, recipients, retention and, for data not collected from the person, its source — hence the `source` column in the inventory.
- The export must not disclose other people's data (Art. 15(4), Art. 20(4)): filter shared objects such as message threads and group records down to the requester's own part.
- Export and erase endpoints are high-value targets for account takeover: check ownership (API-01), require fresh authentication and throttle per account (API-10), and deliver the file through an expiring authenticated download, never an email attachment.
- Rectification (Art. 16): every personal field has an update path, and the update reaches the copies (search index, cache, processors).
- Restriction and objection (Art. 18, Art. 21): a `processing_restricted_at` flag on the subject that every batch job, mailing, analytics pipeline and recommendation query filters on, and a marketing opt-out checked at send time, not when the list was built.

## Logs, analytics, third parties and location

- API-13 already bans full personal records in logs. Go further: log the internal subject ID only — no email, name, phone, address, free text or request and response bodies. Configure the logger with an allow-list of fields, and set log retention explicitly.
- Error trackers, APM and session replay: turn off default capture of user details, scrub bodies, headers, cookies and query strings in the client-side hook before the event is sent, attach the subject ID only, and mask every input in replays.
- Keep personal data out of URLs (path and query): they are copied to access logs, browser history, referrers and analytics. Send it in the request body or reference it by opaque ID.
- Analytics events carry a pseudonymous ID and an allow-list of properties; where consent is the basis, no event is sent before the consent row exists (mobile: MOB-12; device logs and crash reports: MOB-02).
- Every third party that receives personal data (email and SMS providers, analytics, error tracker, support tool, AI or enrichment API) is an inventory line with the fields sent, the purpose and the hosting region. Adding one is a decision the compliance owner takes before merge (Art. 28): surface it in the threat model and send the minimum fields.
- Pin the region of every datastore, bucket, backup, log sink and replica in IaC to the location the organisation chose; no implicit multi-region or global replication. A recipient or region outside the EU needs an adequacy decision or safeguards such as standard data protection clauses (Art. 44–46): flag it, do not decide it.

## Breach detection hooks

- Notification runs on a 72-hour clock from the moment the organisation becomes aware (Art. 33(1)), so detection has to exist. On top of the events of API-13, emit and alert on: bulk reads or exports of personal data per actor above a threshold, reads of special-category tables, admin impersonation, downloads of subject exports.
- Make scoping possible afterwards: audit records of reads of personal data carry actor, subject ID or query scope, and data category, so that "which people, which categories, how many records" can be answered (Art. 33(3)(a)).
- Record in the inventory which fields are encrypted at field level with keys held outside the datastore: whether leaked data was unintelligible changes what must be communicated to the people concerned (Art. 34(3)(a)).
- When the product processes data on behalf of customers, store a security contact per tenant and build the query that lists the tenants affected by an incident, so they can be told without undue delay (Art. 33(2)).

## Add to the threat model

- Which fields are personal data, which are special-category, and what are the purpose, legal basis and retention period of each?
- Where is each field copied (logs, caches, search, analytics, warehouse, backups, third parties), and do erasure and export reach every copy?
- Which third parties receive personal data, which fields, and in which region? Is any datastore, replica or recipient outside the EU?
- How is an access, export, erasure or restriction request answered for this feature within one month, and what cannot be erased, for what stated reason?
- If this data leaked, which signal would reveal it, and could the affected people and data categories be listed from the audit records?

Sources: Regulation (EU) 2016/679 (General Data Protection Regulation), OJ L 119, 4.5.2016, English text on EUR-Lex, https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679 (ELI: https://eur-lex.europa.eu/eli/reg/2016/679/oj), accessed 2026-11-28. Later corrigenda were not compared.
