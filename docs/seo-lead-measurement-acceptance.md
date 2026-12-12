# Contact-event measurement acceptance checklist
Reviewed 2026-12-12. Proposed test contract, not production instrumentation. Eight synthetic cases passed; zero site submissions or analytics writes.

| Signal | Counts as | Does not establish |
| --- | --- | --- |
| Click on a telephone link | Contact intent | Connected call, qualified lead or sale |
| Accepted form with a success receipt | Candidate for one confirmed intake record | Sale, email delivery or qualified lead |
| Form open, validation error, retry of the same accepted receipt | No new accepted intake record | Lost leads or absence of leads |
| Search Console click | Click in Google Search | A qualified enquiry or tracked website session |

## Acceptance
1. Inspect one real destination for its success signal; a client data-layer event alone does not establish delivery to the reporting destination. Do not equate clicking Submit with acceptance.
2. In staging or an explicitly approved non-customer test, verify a phone click, no event on form open or validation failure, one success for a valid accepted test, and no duplicate on retry or refresh. Compare a confirmed backend receipt against the event; keep the receipt-identification and deduplication local. Do not send customer phone, name, email, free-text, receipt IDs or full query strings to analytics.
3. Verify the destination analytics stream separately, after allowed consent. Never treat missing data as zero conversions. Keep each domain and paid/organic/unknown source separate. Treat tracked call clicks apart from call-provider records.
4. Production QA needs an authorized target and a rollback for the relevant event rule only. Do not submit a live form or enable a tracker merely to complete this checklist.

Synthetic assertions: telephone intent; form open; absent success receipt; validation failure; no consent; first valid acceptance; duplicate acceptance; unrelated valid acceptance. All eight passed in an isolated decision function with fictitious identifiers.
