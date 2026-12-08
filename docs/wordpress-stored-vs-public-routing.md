# WordPress CTA routing: stored content versus public behavior

Reviewed 2026-12-08. Use when an editor or WordPress API reports a different destination from the one visitors see. This procedure reads only, except for a separately authorized one-link fix. It never submits a production form.

1. Copy the exact URL and CTA text, including whether the CTA is in the article body or a shared header. Record the stored link, the same link in a fresh public page, and the final address after an ordinary click. Do not equate REST-rendered output with the visitor-facing page.
2. On the destination, confirm its form identifier, the selected service, and an available submit control. For animated scrolling or late-rendered content, measure the target after layout has settled as well as on the initial render. Treat form arrival and successful receipt as separate outcomes.
3. If the stored link looks wrong but the public link and service are correct, leave it unchanged. The discrepancy does not prove a specific cache or frontend filter. If the stored edit is correct but the public page is old, record “stored, not verified live”; do not save again or purge the whole cache. Recheck the canonical URL once in a later cycle.
4. Save the original exact link before an approved fix, change one occurrence, and verify that reversing the replacement reproduces the original text. Confirm the public link and mobile display; keep lab performance separate from a real mobile interaction test or conversion result.
5. Log timestamp, source surface, old/new destination, final selected service, whether submission was attempted, and the exact rollback. Keep client information, secrets, request contents, and private analytics out of shared repositories.

Validation: on two support pages, internal stored destinations differed from the public ones, but public selection matched the service. In a separate case, an anchor initially appeared to leave the form below the fold; after layout settled it landed near the top. Another one-link edit required a later unauthenticated recheck before it could count as live.

Rollback: this document changes no site configuration. Revert the documentation commit on its branch if the procedure does not apply.
