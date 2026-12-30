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
3. Use the same-sized baseline and comparison window. If either measurement is unavailable, mark it unknown. Roll back from an exact, verified active-source snapshot (or a revision whose required fields are proven equivalent); do not fix a failed link by changing a shared form or plugin without approval.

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

## Cross-path gateway incident and release recovery gate

Reviewed 2026-12-26. **FACT-OFFICIAL:** Google's [HTTP status guidance](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes) distinguishes temporary crawl slowdown on server failures from possible removal of URLs that persistently fail. The [Sitemaps report documentation](https://support.google.com/webmasters/answer/7451001) distinguishes fetching the sitemap itself from indexing its listed URLs. Neither establishes that a particular crawler experienced a specific incident or that rankings recovered.

**OBSERVED (redacted, bounded):** an external response reported 200 but exposed only title/metadata, without the expected page body or intake controls; an independent rendered request reported 502. A subsequent repeated cross-route observation returned gateway errors on separate homepage, sitemap and commercial destinations. A proxy and an independent route exposed different intermediary headers. These observations establish failed delivery for the sampled requests, not the failed component or all users' reachability. Raw project observations, correlation identifiers, operational infrastructure, and credentials remain in private incident records.

Use the following ordered gate. This is a conservative operational procedure, not a Google ranking formula.

| State to verify | Minimum evidence | If missing |
| --- | --- | --- |
| Public delivery | Low-rate GET of the actual homepage and commercial URL, with final URL, UTC, status, response content type and expected main content. Independently render the same route. | Record the affected samples and hold nonessential publishing; cached excerpts and title-only output are not recovery. |
| Discovery | Parse the real sitemap index and representative referenced child maps as XML; inspect the actual robots declaration, canonical locations and expected URL coverage. | Do not accept an HTML error body as XML or assume the sitemap status proves indexation. |
| Application path | Read only a documented public API endpoint, if applicable, and parse the expected response; confirm the actual link, destination section and selected intake state on mobile and desktop. | Mark the missing layer separately. A homepage response cannot clear an API or inquiry-path failure. |
| Server diagnosis | In authorized logs, correlate request UTC, host/path, response code and available request IDs at intermediary and origin; inspect storage capacity/inodes, service and application errors, resource pressure and recent releases without mutating unrelated services. | Mark root cause unknown. A named response intermediary, common response body or repeated status is insufficient to identify the failed component. |
| Recovery | Repeat low-rate checks from independent approved vantage points after the scoped fix; preserve before/after evidence and verify the actual changed component with a defined rollback. | Keep incident open; avoid repeated edits, broad restarts, DNS/WAF/cache changes or origin bypass without separate authorization. |
| Search follow-up | Once delivery is stable, check the exact sitemap's last-read/status and Search Console crawl and URL inspection evidence where available. | Distinguish stale crawl evidence, live availability and subsequent indexation; do not repeatedly resubmit an unchanged sitemap or infer a ranking change. |
| Intake delivery | Verify navigation and field selection without production submission. Separately use a labeled, authorized staging test and verify the actual receipt or recording if delivery assurance is required. | Mark inquiry delivery and leads unverified; a displayed form is not a delivered request. |

Operational reporting: record affected paths and distinct evidence layers privately; alert once for materially new impact or verified recovery. Timeouts without target status, stale extracts and unavailable logs remain unknown, not invented successes or failures. Require a consistent, corroborated recovery window before resuming the queued release. Search and conversion impact remains PENDING until measured; no production action or rollback was performed for this knowledge-only work unit.

### Forbidden responses: distinguish robots rules from page retrieval

Reviewed 2026-12-26. [Google's robots.txt specification](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec#handling-of-errors-and-http-status-codes) treats 4xx responses other than 429 as absence of a usable robots file, not a site-wide Disallow. [Google's HTTP status documentation](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes) separately states that Google does not use content received with page-level 4xx responses, and previously indexed URLs can be removed over time. Do not equate these two outcomes.

| Observation | Evidence-based disposition |
| --- | --- |
| robots.txt 403, page retrieval unknown | Repair discovery availability; never assert robots disallow or page-level Googlebot denial. |
| Page 403 from public client, Google fetch unknown | Critical sampled user-delivery failure; obtain authorized exact-URL Google live-test evidence when possible. |
| Page 403 from documented Google fetch | Confirmed retrieval barrier for that sample; prioritize verified origin/intermediary diagnosis, not title edits. |
| Homepage 200, robots/sitemap or contact unavailable | Partial recovery only; preserve release hold on the affected host. |
| Public bodies and Google inspection succeed | Recheck actual sitemap read, previously affected URL samples, and customer-intake rendering before resuming the scoped queue; index and lead outcomes remain pending. |

A successful indexing request is merely a request receipt, not proof of indexation. Never reconstruct or repeat a peer's accepted request just because a secondary extraction is stale. Use authorized first-party inspection after a reasonable interval and keep crawl, index, ranking and conversion outcomes distinct. For concurrent changes, confirm a unique new body marker and actual destination before retiring the overlapping queued proposal; do not infer form selection or delivery from a 200 response.

### CDN allowlist mismatch: preserve the trust boundary

Reviewed 2026-12-27 (Asia/Tehran). **FACT-OFFICIAL:** a CDN operator may publish a current address-range list, for example [ParsPack's published CDN IP list](https://parspack.com/cdnips.txt). It establishes the provider's published ranges at retrieval time, not the identity or authorization of an arbitrary address seen in traffic.

**OBSERVED (redacted, bounded):** an authorized operator reported a host-specific Nginx deny decision and one discrepancy between its configured ranges and the provider list. A scoped correction was recorded, but ordinary public requests continued to return 403. A later source address could not be established as an authorized CDN egress. This is a partial diagnosis and a failed recovery gate, not a basis to broaden access.

- Compare the current operator-published list against the actual authorized host policy using normalized network membership, not string counts. Record the source date, baseline and exact difference privately; compare affected virtual-host policy and logs separately from an unaffected site sharing infrastructure.
- Do not infer trusted egress from a CDN error page, an IP's network registration, forward headers, or the fact that another site works. Correlate with authorized origin logs and request identifiers; escalate any out-of-list address to the provider.
- An authorized, narrowly scoped correction requires backup, syntax validation, bounded deployment and rollback. Preserve other hosts and controls. Never add an unverified range, disable a deny rule, expose origin routes, or use alternate access to evade a denial.
- A successful configuration test or reload is not a successful restoration. Re-run the public body, sitemap, robots, application and intake gates above; search outcomes remain pending.

No private addresses, configuration, customer data or provider correspondence are included here. No site change was made by this documentation work.

## Item-specific inquiry links: verify selection, not only arrival

Observed a quote-only catalog where a card advertised an inquiry for a particular product but its deep link only expanded a generic inquiry list. The public script's hash handler set the list open; it did not select that product. A fresh empty browsing state therefore reached a zero-item list. The item's HTTP response and target element were both valid, so neither a 404 check nor a generic form check detects this semantic failure.

- Capture the rendered card's label, URL, intended product identity and explicit add/selection control. In a fresh test session, follow the actual card link. Record the item count, identity and visible enabled state separately from URL, fragment and the appearance of the form. Do not send an inquiry in production.
- If the link's intent is view-and-select, route it to the actual product selection step and label it accordingly. Do not silently add an item merely to make the count nonzero, and do not manufacture a customer request. If the intended behavior is direct add, require the user-facing action and correct SKU and quantity.
- Check the empty list, one-item selection, removal back to zero, existing list preservation, mobile/desktop and no-JavaScript behavior. Ensure the unrelated form and order flow remain unchanged. Actual delivery is a separate authorized staging test.
- The versioned public JavaScript asset and its hash establish the observed client behavior, not the current server-side source that generates the card. Do not deploy from a repository snapshot that cannot be matched to the active build. Acquire the authorized current source, make the smallest markup change, preserve rollback and prove the same behavior on an approved preview before any production change.

This was a bounded public observation; project-specific paths, version identifiers and operational details remain in the project evidence. No live correction, submission or conversion outcome is claimed.

## Archive reachability beyond the sitemap

A complete sitemap HTTP check can still overlook paginated navigation. A separate public archive examination found a healthy collection with ordinary anchor links reaching every archive page and every post listed in the associated post sitemap. No indexing conclusion follows from this observation.

1. Extract the actual child-sitemap URL set; distinguish content entries from archive, filter and utility routes. Start at the canonical public archive, not guessed page numbers. Traverse real same-site anchor links with a bounded, low-rate queue; record status, final URL, distinct canonical and robots directives per page.
2. Verify each sequential forward link and reachable last page, plus back-navigation to the first page where present. Directly testing enumerated URLs alone does not establish that the collection is discoverable. Test URL normalization without collapsing different pagination pages into the same canonical.
3. Compare the union of content links discovered across the archive to the exact post-sitemap set. Record unique covered, missing, duplicate and unexpected items separately. Do not equate missing from one archive with a globally orphaned URL: check other stable discovery paths before proposing a correction.
4. Google's [pagination guidance](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading) recommends sequential crawlable links and distinct canonical URLs for pagination; ordinary collection pages can be valid discovery routes even when they are not listed in a content sitemap. Do not add all pagination or filter URLs to a sitemap merely to inflate coverage. Do not change index directives without scope-specific authorization.
5. A healthy navigation graph, valid map, and successful public response establish public discoverability in the observed path, not Google's selected canonical, fetched status, indexed count, or rankings. Verify those independently in Search Console. Preserve known intentional exclusions and avoid unnecessary repeat crawling.

Evidence: ordinary GET, parsed anchors, distinct canonical and a set comparison validated the complete archive path; no site-specific metrics, URLs, credentials or production changes included. Recheck only after relevant release, sitemap delta, or new crawl evidence.

## WordPress revision fidelity: verify the active source before rollback

Reviewed 2026-12-28 (Asia/Tehran). [WordPress Page Revisions REST reference](https://developer.wordpress.org/rest-api/reference/page-revisions/) defines page revisions as separate records from the current page. It does not establish that a specific connector, page builder, revision or other stored representation can reconstruct every active field.

**MEASURED (redacted):** a current authenticated page body and its latest revision, with the same modification timestamp, contained the same newly added editorial section but differed in three scoped responsive style blocks. The current body retained all three; the public HTML also retained them. Restoring the revision alone would not have been demonstrably equivalent. The cause of the revision representation difference is unknown; do not generalize it into a WordPress-core defect.

- Capture the active native source, relevant builder/meta fields, modification identity, and a private exact restorable copy; compare source hashes and structure with the proposed rollback. A revision ID, matching timestamp, and matching visible text are insufficient.
- When a peer updates a page, invalidate the old full-body candidate. Rebase only the intended unique edit against the fresh source. Check exact inverse, link count/order, block boundaries, scripts/styles and peer additions. Reject stale, missing and multiple matches.
- Validate actual rollback in an authorized preview/staging environment, including responsive style markers, mobile/desktop and both themes if supported. Read the resulting public HTML independently. Never replay a previous full snapshot over newer additions or rely on a revision that omitted required fields.

No production change or rollback was performed for this knowledge work. The observed discrepancy does not prove a live rendering regression; actual release and commercial outcomes remain separate.

## Reconcile a historical noindex report against current responses

[Google's noindex documentation](https://developers.google.com/search/docs/crawling-indexing/block-indexing) distinguishes meta directives and HTTP headers from the last crawler observation. Before treating historical exclusions as current defects, collect exact listed URLs and last-crawl date; compare with the current canonical XML sitemap set. Use bounded ordinary GETs, record final response, HTTP status, applicable robots meta and X-Robots-Tag, and declared canonical. Classify live indexable candidates, deliberate exclusions, redirects, legacy errors and actual current blocks separately. A measured complete sample found that all current sitemap members in the historical noindex group were live 200 without noindex, while off-map utilities retained deliberate noindex directives; other legacy routes required separate treatment. This evidence establishes current public directive state only, not Google fetch or index membership. Use a scoped authorized URL Inspection and, if appropriate, the owner's specific recrawl approval; do not request indexing of account/cart/utility routes or automatically validate all historical exclusions. [Google recrawl guidance](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl) explains that submitting a request does not guarantee inclusion.

## Preserve intent and immediate-page attribution as separate values

Reviewed 2026-12-28 (Asia/Tehran). A customer-facing contact link may encode an allowed request intent and a different allowed source label. A label identifying the preceding page is useful for triage but is not the visitor's first acquisition source or the session channel. [GA4 traffic-source dimension scopes](https://support.google.com/analytics/answer/11080067) distinguish user, session and event scopes; never relabel an on-site navigation source as organic acquisition.

**MEASURED (redacted):** four public sales links on one existing resource page used another page's source key, although the request type remained correct. The contact script rejected unknown sources, so changing only the links would have suppressed useful prefill. The paired candidate corrected one allowlist entry and four exact link values. Twenty-four offline actual-script/DOM-fixture guards passed, including preserved request type, legitimate prior source, bare contact, unknown keys, existing user input, inverse and independent edit composition. A real browser fixture was not successfully executed; staging, release and data receipt remain pending. No missed or recovered lead is asserted.

Acceptance sequence: capture exact published links and destination code; map intent separately from immediate-page source; require supported keys on both sides; keep other links, forms, prices and markup intact. Test the changed cases, unchanged prior route and bare/invalid negative controls; reject stale and overlapping sources. Never send a synthetic production inquiry. Where an approved release cannot be atomic, extend the allowlist first, then change links, and reverse links before removing the mapping on rollback. Confirm actual mobile/desktop rendering and selected category/message without submission.

Measurement sequence: public link click, client-side event, event received by analytics, form processing success, inbox/ticket receipt, qualified request, sale and revenue are distinct states. [Contact Form 7's documented DOM events](https://contactform7.com/dom-events/) identify mail-success/failure/spam signals for its own submission flow; a queued data-layer event alone does not establish GA4 ingestion, recipient delivery or a qualified customer. Keep unrelated brands, form implementations and metrics separate. Use authorized de-identified inbox/ticket/commercial evidence for actual leads; if access is absent, mark unknown, not zero. Preserve existing consent and privacy controls; no new tracking code or permissions are implied.

## Verify the visible main heading, not only its HTML count

A successful HTTP response and a single H1 in source can still conceal the page title from readers. A broad theme-header hiding rule can apply to an article's semantic `header` as well as the site masthead. Read the actual rendered heading, computed display on it and ancestors, nonzero bounding rectangle, and accessible heading in mobile/desktop and light/dark. Distinguish ordinary theme titles from custom authored H1s; use a deliberately scoped selector with positive and negative controls and do not unhide the masthead or add duplicate titles. A read-only selector match proves targeting, not the result of applying CSS; mark staging/render tests NOT_RUN if unavailable. Capture exact source and verified rollback before any release, and check navigation, colors, layout, metadata and canonical URL independently. [Google Search Central title-link guidance](https://developers.google.com/search/docs/appearance/title-link) treats the main visually displayed title and headings as inputs to automated title-link generation; a missing visible title is a UX and semantic-heading defect, not proof of rank or index loss.

## Connector fallback: identify the site and prove the operation tier

When a WordPress bridge reports zero remaining rolling quota, stop calling its content endpoints; do not reset or purchase capacity without authority. For a separately configured authorized connector, first discover its actual abilities, then use a minimal read-only site-info call and match the canonical domain. Read one known published record and reconcile its ID, timestamp and destination against independent public evidence. Keep a capability matrix: discovered/advertised, authenticated metadata read, complete native source read, draft write, preview/restore, approved production release. List metadata does not constitute a complete native source backup; a write ability being advertised does not demonstrate that it works or grant permission to invoke it. If the fallback provides metadata only, continue public audits and branch-based preparation rather than guessing raw content or replaying a stale full snapshot. Preserve the same-site scope, preview, restore, explicit approval and no-duplicate gates even when another route becomes available.

## Coordinate publishers with a canonical URL reservation ledger

Before a worker edits a live or staging page for a content gap, reconcile the user's question with the current published text, previous release receipts, pending candidates and the shared queue. Store the normalized canonical URL, independent site identity, normalized question/theme, evidence, owner or accountable slot, reservation time, and state. A transactional reservation with a uniqueness constraint on the canonical page while reserved prevents concurrent conflicting writes; a separate per-site normalized-theme constraint and similarity check help reject duplicate intent across different URLs. A historical/protected URL, unresolved attempt or reference/control page is a hold until the responsible publisher explicitly reconciles it. Never claim that a private task list or mere scheduler success establishes cross-worker exclusivity. Use the existing supported queue interface, not ad hoc database updates, force-unlocks or independent publishers.

Reserve only a genuinely authorized, ready-to-execute change in the assigned publication window. Other intervals can measure, research, reconcile and prepare independent candidates without occupying a reservation unnecessarily. If reservation, exact native backup/restore, staged QA or scope-specific release authority cannot be confirmed, fail closed for publication and record the precise missing gate. Do not retry an uncertain release until the ledger and actual public page have been reconciled. A URL may legitimately need a different correction later, but do not override a protected row or bypass the reservation system; coordinate a new revision explicitly.

A finished record requires URL, exact topic/visible change, timestamp, baseline window and data availability, HTTP/canonical/indexability checks, before/after hashes of recoverable source, and mobile/desktop rendered verification. Independently compare returned receipts with the actual public content and intended destination, and preserve the original actor attribution. A successful body/anchor read is not by itself a rendered quality check. A browser receipt must state the scope of its assertions: a displayed added H2 and the count of HTML H1 elements do not establish that the main article title is actually visible. Measure the main H1's computed styles, ancestor visibility and nonzero geometry independently of the newly added answer; keep targeted-content QA distinct from whole-page regression QA. When a recent content cohort overlaps a known template defect, reconcile the shared ledger and retain the outstanding template gate rather than treating a passing answer receipt as a fix. Compare distinct changes against prior cohorts without double-counting. Record partial or missing evidence separately; an unseen query or unavailable metric is unknown, not zero. Raw HTTP requests by the server, filtered Google-referrer requests in a defined URL cohort, Search Console clicks in its dated reporting window, organic sessions and actual leads remain separate measures. Do not attribute a change in traffic to a fresh release until post-release data covers the relevant period.

## Validate scheduled collection and dependency integrity separately

A scheduler's successful return code only proves that the scheduled process returned successfully. Compare each site's actual worker receipt, last completed report timestamp, pending work, and application error counts within a dated window. A wrapper may catch exceptions and still return success; a no-change receipt is not a published edit. When a report loader requires a pinned integrity manifest and reports a missing-file exception, check whether the manifest and the expected source files actually exist before attributing the failure. A missing required manifest is a confirmed precondition failure even if additional failures are unknown. Recover the exact trusted manifest from the corresponding verified build or source revision, compare every pinned file's digest, test isolated report generation, and verify a new dated receipt. Do not generate a replacement pin from unverified current files, remove the validation, or count a stale report as current. Keep collection errors and publication receipts independent, and avoid re-running a production publisher just to diagnose a reporting failure.

## Align Search Console comparison windows to the actual release day

The Search Analytics API defines inclusive dates in Pacific Time, not the publisher's local clock ([Google Search Analytics query reference](https://developers.google.com/webmaster-tools/v1/searchanalytics/query)). Record the actual verified release timestamp with its offset, convert it using America/Los_Angeles (including daylight saving), and classify the containing Pacific calendar day as mixed unless release occurred precisely at its start. The preceding full day is the latest wholly pre-release day; the following full day is the earliest wholly post-release day. A scheduled slot is not the release timestamp. Wait for finalized, comparable full days before interpreting effects; use equal-length weekday-matched windows, note outages and other concurrent changes, and do not infer algorithmic causation from a before/after comparison alone.

For authenticated native CSV fallback, preserve the original archive, property, Web search type, exact inclusive date range, filters and chart totals. Confirm the archive's daily rows cover the expected dates and reconcile clicks and impressions against the same unfiltered property view before import. Do not combine overlapping windows, treat missing query/page rows as zero, or reconstruct property totals from top-row dimensions: Google documents row limitations and the property chart uses different aggregation from page/query rows. Report stale automatic collection separately from a validated manual snapshot. A pre-release export establishes a baseline, not an outcome; keep raw server requests, Google-referrer requests, Search Console clicks, organic sessions and confirmed leads separate.

## Distinguish new publication from correction of an existing page

For a newly planned canonical URL, verify its pre-release availability and check the existing content inventory, related query intent and publisher reservation before creating it. A recorded 404 is evidence that the requested URL did not resolve at that time, not evidence that no other page covers the topic. Preserve the timestamped pre-release response digest, reviewed source, intended slug, taxonomy, links and release receipt; do not describe an absence receipt as a backup of an existing page. Record the new post identifier and a scoped, authorized withdrawal/rollback procedure without assuming any deletion is permitted. For an existing page edit, retain the actual previous active source instead.

Validate the new post through its published WordPress identity, exact title, rendered body, intended taxonomy and link destinations; independently verify the canonical URL returns HTTP 200. On each required viewport, check the actual visible H1, the intended H2s and link, the expected text and horizontal overflow. A heading count alone is insufficient. Verify exact inclusion in the appropriate sitemap separately; it proves discovery eligibility, not search-engine indexing. After a publication batch, reread the current sitemap index: a single former child may have split into numbered children. Compare the union of the newly referenced child maps rather than an old child alias. If an ordinary canonical XML response differs by observation point, retain each URL set, time and available intermediary headers; check newly missing URLs independently. A current complete response at one point does not prove every client or crawler has received it. Avoid unconditional cache purges or sitemap resubmissions merely because one observed copy lags. A reserved job or duplicate URL is not a completed publication. Report genuinely new articles separately from edits of existing pages, and treat missing historical page metrics as unavailable, not zero. Preserve the actual publication timestamp separately from later verification and the scheduled slot.


## Verify rendered-layer ownership and coverage scope

A valid live answer may be injected by a template, plugin, filter, or separate content owner rather than stored in the page editor. Compare the exact rendered text and marker against freshly read authenticated native content and identify the active layer before preparing a replacement. If the rendered text is absent in the native source, do not insert a duplicate into the editor or treat an older source snapshot as a rollback. Correlate with the shared publisher and test the actual responsible layer in an authorized environment. An existing reference link or contextual intake path should remain intact.

Reconcile each sitemap type separately (posts, pages, products and other relevant public types) against the shared ledger. A completely covered post cohort does not establish that service or product pages were reviewed, nor does an absent ledger record prove a content defect or authorize modifying it. Prioritize commercially relevant uncovered URLs using real search and customer-path evidence; do not reserve or publish them until the required ownership, backup, safe staging and approval are confirmed.


## Validate landing-source coverage before counting organic leads

A correct service-intent link does not establish that the visitor's first acquisition source survives the navigation. For each in-scope entry page, test a clean external-search arrival, an internal transition to the correct form, and the expected retained landing identifier. Include a known working entry and uncovered entry as controls; reuse the existing authorized classifier and loader rather than installing a second tracker or adding internal organic campaign tags.

A search-engine referrer alone does not distinguish paid and unpaid search. Include a synthetic marker-only case for the Google Ads auto-tag parameter GCLID and a paid-medium case before declaring a client-side label organic. [Google Ads auto-tagging documentation](https://support.google.com/google-ads/answer/1752125?hl=en) identifies the auto-tag parameter as advertising attribution. Handle ambiguous markers conservatively, without retaining raw click identifiers in test logs or assuming an actual campaign exists. A mock classification or hidden form field is not a recorded ticket; verify a clearly marked staging receipt and deduplicated qualified requests before reporting conversion or revenue. Uncovered and historic sources remain unknown.


## Preserve functional taxonomy routes when consolidating duplicate archive pages

Compare full product identity sets across all pagination, not merely the first page or equal item counts. Verify canonical and indexing signals independently for clean archives and filtered variants. A historical noindex result, an unknown URL, or absent page metrics does not establish current noindex, zero clicks, or ranking cannibalization. Before selecting a preferred archive, evaluate actual search evidence, the merchandise hierarchy and planned expansion.

A taxonomy term can remain a functional parent, breadcrumb element, and filter choice even if its clean archive duplicates another archive. Preserve descendant routes, selected filters and sorting, product identity and inquiry destinations. If a staged and authorized consolidation is warranted, evaluate exact route mappings from corresponding first and subsequent pages, not path-prefix redirects or all-pages-to-page-one redirects. Compare the complete inventory, pagination, links, sitemap and canonical signals, and verify a reversible rollback. Keep deliberately noindexed faceted URLs separate from the clean archive decision. See [Google duplicate URL guidance](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls).


## Check intent preservation when a quote worksheet loads a sample

A sample size button can reset service selections and silently change the intended inquiry destination, even when the underlying route classifier is correct. Test all available service modes and the expected summary and destination, then manually change one numeric field and confirm other choices persist. Next select a sample and compare every numeric and nonnumeric field, the copyable request text, and the final link. Record actual browser behavior at a mobile width; a source inspection or a mock alone does not establish a rendered defect.

If a sample is intentionally a complete scenario, explain the reset clearly before the controls; if it is only a numeric shortcut, preserve independent service choices in the scoped widget. Keep a distinct prose-link correction separate, and regression-test unrelated calculators before changing shared code. Do not submit a production inquiry, infer a lost lead, or promise contractual availability from a simulated selection. Use staging and a reversible change only after confirming intended behavior and release scope.


## Check inquiry help against the selected service intent

A correct preselected service does not guarantee that the next instruction is useful. On the rendered destination, read the selected option, adjacent example, field placeholder, required fields and privacy notice at mobile and desktop widths. Compare recurring support, fault diagnosis and new implementation routes. If a single fault-only example appears on every route, record a copy mismatch separately from any routing error; do not infer a lost inquiry or search-ranking effect.

Prefer a neutral shared prompt or a short clearly illustrative example near the relevant CTA that asks for approximate scope, critical hours or desired visit cadence, without suggesting a price, service guarantee or additional required field. Confirm the active rendering layer before editing shared code; keep existing field names, selected options, privacy wording and submission behavior unchanged. Compare the same routes in a permitted staging environment with reversible edits and never submit a production test inquiry. Measure actual qualified inquiry outcomes separately after the authorized release.


## Separate category archive indexing from member-post discovery

A category archive can return HTTP 200 with a self-canonical URL and noindex while every member post is present in the current post sitemap. Check the term's actual ID, status, robots directive and saved URL Inspection outcome separately from the member posts. Reconcile all member URLs against the union of current post-sitemap children, not just the first sitemap or archive page. A complete membership match establishes a sitemap discovery path, not actual indexing or inherited robots directives for each article.

When planning recategorization, keep post canonical URLs, existing terms, breadcrumbs, navigation, and archive pagination stable unless an authorized change explicitly covers them. Record the original term IDs and exact memberships; verify lossless rollback and live post directives in staging. Do not remove noindex or empty an indexed default category automatically merely because another category is a better editorial fit. Review whether the archive is intentionally excluded, which pages remain useful to searchers, and the risk to existing entry points. Measure the archive and articles separately.


## Distinguish the last successful robots fetch from rolling host health

When Crawl Stats reports a recent host failure, first inspect the exact scheme and hostname in the authenticated [robots.txt report](https://support.google.com/webmasters/answer/6062598). Record the last checked date, local display time, status, file length and parsing issues; open Versions to find the newest recorded failure and the following success. The history lists changed content or changed fetch results, not every request. An ordinary public HTTP 200 is a useful independent control but not proof that Google's fetch succeeded. A later successful Google fetch establishes recovery of that particular fetch, not uninterrupted availability or indexing of every page.

Use a current live URL Inspection on one important eligible page after an observed recovery, retaining the older stored crawl/index result separately. Do not request indexing or robots recrawl as a routine diagnostic. Compare a confirmed fresh Google failure window against authorized edge/origin evidence before changing any network configuration. [Crawl Stats](https://support.google.com/webmasters/answer/9679690) includes some proposed crawls abandoned when robots.txt was unavailable; redirects may count separately and coverage can differ from access logs. Do not equate its total with actual server requests, and do not subtract HTTP 200 share to infer a server-error share. Keep real server requests, search referrals, search clicks and lead/session metrics distinct.


### Reconcile standalone FAQ markup with the actual visible FAQ (2026-12-30)

- When an edited guide changes its factual distinctions, compare every rendered JSON-LD script, including independent head blocks and graph nodes, with the current visible questions and answers. A valid JSON parser result alone is not sufficient. A read-only live check found an old standalone two-question FAQ with a narrower product description than the updated article, even though the primary article graph was valid.
- Read the authenticated source and registered metadata separately from the rendered response. If neither contains the stale block, inspect versioned deployment records for a template, hook, snippet or must-use plugin that may emit static mappings. Historical ownership is a lead, not proof of the active file; avoid editing the article to match obsolete markup. Do not inject a second FAQ block or disable a sitewide emitter merely to correct one URL.
- Prefer removal of the single obsolete mapping if the block has no current purpose; if retaining it, derive the exact question and answer strings from the visible FAQ. In an isolated candidate verify question count and uniqueness, exact source matches, serialization round-trip, and absence of obsolete claims. Before any authorized rollout, identify the active emitter, reserve the exact URL, save a rollback copy, test the affected route and unaffected control pages on staging, and preserve the primary graph, canonical, visible body, links and layout. Count publication only after public readback. This is factual consistency work, not evidence of a ranking recovery, rich-result eligibility or AI citations.
- Source: [Google Search Central, general structured data guidelines](https://developers.google.com/search/docs/appearance/structured-data/sd-policies), checked 2026-12-30.

## Check that a visible title repair does not duplicate the article introduction

- Compare the actual rendered hero description against the first substantial body paragraph, normalizing whitespace without changing meaning. In a verified responsive example the title was visible at both widths, but the exact introductory paragraph appeared twice at desktop width; mobile CSS hid the hero copy. A second article with the same title override and no hero description was a useful negative control. The presence of two strings in HTML alone does not establish that both are visible.
- Identify whether the active publisher sets the excerpt or the theme derives it, then test a single scoped guard on staging rather than making repetitive per-article edits. Preserve the existing title repair, body paragraph, excerpt, metadata, canonical and related links. Suppress only an identical visible hero description; retain a genuinely distinct teaser. Include desktop and mobile geometry checks, the no-hero control and a different-teaser control. No global setting change, release or count until source ownership, coordinated reservation, backup, exact scope and public verification are established. Treat it as readability QA, not proven ranking or conversion harm.
