# Evidence gates for audit, conversion, and AI visibility

Reviewed 2026-12-05. These are native workflows, not copied skills or instructions to install a runtime.

## Availability before an audit

1. On one public host at a time, sample homepage, sitemap, a commercial URL and contact. Record timestamp, coverage, observation surface, numerical HTTP status when available, final URL and what the body showed. Record an inaccessible tool or missing transport status as unknown, not as a server error.
2. On confirmed repeat 5xx, stop the relevant production edits and heavy crawling. Use a second approved observation surface if available. If robots cannot be read because the server is failing, do not treat it as permission for a bulk crawl.
3. When stable, queue sitemap and internal-link URLs with bounded concurrency. Flag loops, unexpected 4xx/5xx and fake-success error pages separately. Count only visited URLs; describe missing input. Never count the audit as a published change.
4. Save a restorable before-state for any later approved change. After it, retest contact and the commercial path from outside. If the check worsens, revert that specific change and record the result.

Community inspiration: [SEO audit skill at pinned revision](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo-audit/SKILL.md). HTTP interpretation: [Google Search crawling HTTP codes](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes).

## Conversion without inflated tracking

1. Pick one page goal. Match the action label to cost, demo, support, or consultation. Confirm the destination opens on mobile and desktop, with no unexpected new request.
2. Measure click intent, verified form submission, qualified lead and sales separately. Do not create a real lead during production QA. Run a submission only against an approved test recipient or staging environment.
3. Use the same-sized baseline and comparison window. If either measurement is unavailable, mark it unknown. Roll back via the saved page revision; do not fix a failed link by changing a shared form or plugin without approval.

Community inspiration: [CRO skill at pinned revision](https://github.com/coreyhaines31/marketingskills/blob/68882ca594fc09dccb6385118df4b06ded66a26e/skills/cro/SKILL.md).

## Independent, non-paid AI panel

Freeze the non-brand prompts, locale, engine and run conditions before measurement. Retain the answer and actual sources. Score name mention, distinct recommendation and direct linked citation apart. Use accepted runs per engine as denominator; first recommendation only uses explicit recommendation prompts with a valid answer. Report the sample size, no-response count and confidence limits; do not extrapolate to market share. Do not use branding or conversational memory to prime a baseline.

The [reference skill](https://github.com/seranking/seo-skills/blob/a681ed55113e92449fc9328337c8e1ce13509cfa/skills/seo-ai-search-share-of-voice/SKILL.md) uses a vendor data connection; this substitute does not reproduce that leaderboard. [Google AI search guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) is the authoritative source for Google surfaces, not vendor repository claims.

## Saved edit versus public output

An editor can correctly show a published revision while readers still receive the preceding body. This was observed after two small copy changes on separate pages. It supports a delivery mismatch, not a diagnosis of a cache, template, or index issue.

- Record a unique, non-sensitive text marker, the exact previous text, the intended public route, and the conversion destination. Confirm the editor saved the marker, then independently read the public response without relying on the editor preview. Check the marker in the expected content section, not elsewhere in shared site text.
- Record editor state and public state separately. The public marker plus a working conversion route confirms public delivery; the mobile check is separate. If the editor has the marker but the public body is old, record “saved, public display unconfirmed.” Do not reapply the same edit or count it as shipped. If the public response is an error document, record availability as blocked instead.
- Compare public, preview, and editable versions using approved read-only surfaces. Treat caching and a different renderer as hypotheses until evidence distinguishes them. Do not clear shared caches, change template or plugin settings, or alter the origin without separate authorization and an assessed rollback.
- A manual rollback should restore only the original section after checking that no unrelated changes would be lost. If readers still see the old text, that is not proof the editor rollback has already happened.

The state distinction was exercised against six synthetic cases: public match with and without a mobile check, saved revision with old public body, old public body with no editor proof, error document, and unavailable public response. Synthetic results do not prove a specific site's cache behavior.

### Confirmed builder case

One builder-managed page served an older HTML widget even though the normal content editor stored the revised text. The builder preview reproduced the old text and identified a single responsible widget. After retaining the original text, a one-sentence edit in that widget made the marker appear in the responsive preview and at the real public URL, with the conversion link unchanged. No cache purge or global change was needed. This is evidence for that page only; do not assume the same cause on other URLs. Before publishing, verify that replacing the inserted sentence with the original gives back the full widget content, allowing for line-ending normalization only.

## Contextual form links: verify four separate outcomes

Reviewed 2026-12-06. Repeated public checks distinguished arrival at the intended route from proof that the form selected the intended service.

1. Before editing, locate the specific service URL in the public service index and keep the original link and wording for rollback. Do not invent a query parameter or use the preview URL as the destination.
2. In a responsive editor preview, verify the label is visible and the text fits. If a builder renders a non-interactive preview control, record presentation only; check the actual href on the published page.
3. After publishing, open the exact live link. Record separately: final URL and retained query/fragment; visible form or target section; visible selected service or another explicit field-level signal. A retained parameter or a visible form alone is not proof of preselection. If selected state is not exposed, record it as unverified. Do not alter the shared form to close an evidence gap.
4. Production QA ends before submission. Never claim a received lead, sent email, or counted conversion from these checks. If the link or destination is wrong, restore the original link instead of guessing at a replacement.

## RTL clipping inside a narrow viewport

Reviewed 2026-12-06. An RTL text block or CTA can extend past the usable width even when the page has no horizontal scrollbar. This matters when overflow is hidden or a wrapper is sized in viewport units.

1. Save the original widget or block and record its visible links. At the actual mobile preview width, compare the bounds of the rendered text lines and CTA boxes with the document element's client width. Do not rely on element width, scroll width or the mobile-mode label alone.
2. If the measured edge is outside the visible area, scope any spacing correction to the affected existing section and to a mobile media query. Do not change global styles to fix one page. Retest the original destinations and the updated text. Keep the edit unpublished if any relevant control still clips.
3. After publishing, reload the public URL and confirm the exact text, retained links and any scoped style. One case measured a link edge at 479 CSS px in a 464 CSS px preview; local padding brought the edge to 463 CSS px. This is a preview result, not a physical-device test or a ranking claim. To roll back, restore the original block and remove only its scoped style.
