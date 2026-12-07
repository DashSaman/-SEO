# Search Console sitemap states are separate
Reviewed 2026-12-07. Read-only decision guide after a separately authorized submission.

1. Record the exact canonical property/sitemap URL, submission acknowledgement, row status, last read date, and discovered URL count. Confirm this is the intended sitemap and that real child maps exist; do not treat a public fetch as Google processing.
2. If the current table and details disagree, log both verbatim. Check again after a reasonable interval without changing the map, settings or submission. In one observed case, the detail indicated processing while the row displayed a fetch failure and no discovery; the existing row later showed Success with a positive count after no further submission. This is one observation, not a guarantee of how long processing takes.
3. Success confirms Google's last fetch and read of the sitemap. Discovery is a list of URLs parsed, not proof of crawl or index inclusion. Track the latter separately in Page indexing and exact URL Inspection; this is also not a traffic or ranking metric.
4. Escalate a persistent failure only after identifying the exact error, comparing the active and legacy maps, and verifying the expected property. Do not remove legacy maps or mutate production by default.

No production change is made by this procedure. [Google Search Console: Sitemaps report](https://support.google.com/webmasters/answer/7451001).
