# Software structured data: check eligibility before publication

Reviewed 2026-12-13. Applies to legitimate software pages, especially quote-only products.

1. Parse all rendered JSON-LD script blocks in a public snapshot. Record parse errors independently of entity coverage. Check publisher and provider identifiers on sampled pages; consistent references do not themselves prove eligibility.
2. Compare the candidate type to the page's actual visible subject. An informational service or quote page does not need a fabricated transaction or fake rating to describe the offering.
3. For a Google software-app rich-result candidate, check the exact required properties in the [Google software application documentation](https://developers.google.com/search/docs/appearance/structured-data/software-app), including the visible supporting evidence for offers or ratings. Do not equate an unposted or quote-only price to zero. A valid Schema.org type and Google rich-result eligibility are distinct checks.
4. Retain the current accurate WebPage or service description if evidence is missing. Do not add a different SEO plugin or duplicate a node to “complete” a graph. Verify any staged change with fresh HTML and applicable rich-result validation.
5. Log eligibility, actual rich-result appearance, AI citation, referral and lead as separate signals. Google's [AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) does not prescribe special AI schema.

Read-only rehearsal: six public pages returned 200 and their JSON-LD parsed without errors; two service pages pointed to the same provider ID as their home page. This is an HTML snapshot check only, not a Google eligibility or visibility result. No production changes.
