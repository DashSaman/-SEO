# Runbook: historical exclusion vs live Google fetch

Reviewed 2026-12-06. Scope: read-only triage of a public canonical URL using the site's authorized Search Console property. No sitemap submission, indexing request, or production configuration change is part of this runbook.

1. Inspect the exact public URL. Record the date of the last recorded crawl, its fetch and indexing verdicts, referring/sitemap data if shown, and Google-selected canonical if shown. Do not treat a missing value as a negative finding.
2. Check the public response on the agreed external surface. Verify actual content and destination plus the canonical and robots directives; when HTTP headers are unavailable, write “not measured,” not “none.”
3. Use a live test when a consequential stale verdict conflicts with current evidence. Save the test timestamp and exact verdict. A successful test shows the test fetch passed and Google could index the page under the tested conditions; it is not proof of index inclusion, canonical selection, rankings, sitemap discovery, or stable availability.
4. If the live test returns a server connection error, record the exact error and compare against one known-good URL in the same property and a public check. If a later pair succeeds, keep an intermittent observation with cause unconfirmed. Compare dates on host crawl summaries; use authorized logs for root-cause work, not guesses. Do not keep rerunning an unchanged test each cycle.
5. If the historic verdict is noindex but the live test passes, verify sitemap membership and at least one relevant internal link independently. Recheck the reported index after a reasonable crawl window rather than repeatedly requesting indexing. Make technical changes or submissions only if separately authorized.

Anonymized validation: an older crawl recorded a robots-meta exclusion, while a later public page exposed no such meta directive and the live test returned eligible. This distinguishes old exclusion from current fetch; inclusion remains pending until the index report changes. A second case had a live connection failure followed by a successful paired check, so no single outage cause was inferred.

Rollback: the runbook itself changes no production settings. Revert this documentation commit on its branch if it proves misleading. Source: [Google Search Console URL Inspection](https://support.google.com/webmasters/answer/9012289/).
