# Read-only audit: from a contact button to a followed-up request

Reviewed 2026-12-07. Use this when a form opens correctly but lead counts or follow-up are not otherwise measurable. Do not send test requests on production or read customer details beyond what the authorized aggregate check needs.

| Stage | Evidence | Not evidence of |
|---|---|---|
| Click | Verified link destination or event | A call, submitted form, or sale |
| Accepted request | A genuine, deduplicated record in the official intake queue | Staff notification, reply, or paid work |
| Follow-up | A recorded staff reply, or verified log in the actual follow-up channel | No follow-up elsewhere if a record lacks an in-panel reply |
| Acquisition | A verified attribution field or independently tagged route | Google origin when only service category or a common phone number is known |

1. Use authorized access and the exact date range/timezone. Count genuine service requests separately from product inquiries, ordinary support, suspected tests and duplicates. Keep unclassifiable rows separate; a plausible request is not automatically a qualified lead. If the list caps results, inspect permitted filters or say coverage is partial.
2. Count open with/without an in-system reply. Confirm who owns the queue and which staff notification route is actually enabled. A customer confirmation or optional integration notice is not proof of staff receipt; do not activate or send anything as part of this audit.
3. For a shared phone number, leave caller origin unassigned unless an existing verified route or attribution mechanism distinguishes it. Compare equal time windows, and report unknown sources separately.
4. Save only aggregate evidence privately. Never copy names, addresses, contact data, ticket text, receipts, or signed links into SEO reports, analytics or public repositories. If measuring receipt in staging later, avoid exporting receipt-query tokens and deduplicate by a first-party success signal; simply opening a form or refreshing a success page does not create another lead.
5. The audit is read-only. Report counts and a next decision: review the open queue, verify alert delivery with an approved test, or enable attribution only through a separately approved implementation.

Related: [SEO evidence gates](dot-seo-evidence-gates.md).
