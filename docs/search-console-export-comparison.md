# Compare equal Search Console windows from export

Reviewed 2026-12-05

When a read-only connector rejects data on an account-plan limit, no returned example or placeholder is a real measurement. Keep access intact; use the authorized native Search Console export instead, or mark current metrics unavailable.

1. Choose the same property, search type, country/device scope and equal non-overlapping date windows ending on finalized days. Do not compare a new weekly result against a historical 90-day baseline.
2. Keep the chart totals separate from the query table. Missing query rows are unknown, not zero. Query anonymization, row limits and filtering can prevent query totals from matching chart totals.
3. For each query, use clicks divided by impressions if impressions are positive. Report reach, clicks and ranking bands as observations, not proof of cause. A small or missing sample cannot establish a position.
4. Before routing to a page edit, confirm the query-to-page relationship and current service scope. Keep property-level aggregation, query rows, and page rows separate.

Six synthetic checks covered ranking bins, absent historical rows, CTR with and without impressions, previous CTR, duplicate rows and impossible click counts. No public client data or credentials are needed to reproduce these cases.

[Official instructions for exporting Search Console reports](https://support.google.com/webmasters/answer/12919797?hl=en)  
[Official explanation of chart and query discrepancies](https://support.google.com/webmasters/answer/17010575?hl=en)
