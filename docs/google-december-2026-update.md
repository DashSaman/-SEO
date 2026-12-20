# Google December 2026 ranking turbulence — incident response and AI Search measurement

Reviewed 2026-12-13. Workstream google-december-2026. **Research snapshot; NOT site recovery verification.**

## 0. Official rollout correction — verified 2026-12-19

The December core update was released on **December 2, 2026** and finished on **December 18, 2026**. November 24 is the preannouncement, not rollout start. The historical December 13 snapshot below is retained for auditability and is superseded only on this point. [Official incident](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X)

The January 2027 entry is a preannouncement, not evidence that rollout has begun. [Official incident](https://status.search.google.com/incidents/fU879N8NogSGvAqh2dqp)

For a weekday-matched Web search read, compare **Dec 19–25 vs Nov 25–Dec 1** (Pacific reporting dates) only after all seven post-rollout days are finalized in Search Console. Review each property separately with page/query, brand mix and device controls; keep separately verified downtime, releases and indexing changes in the timeline. If data is sparse, report counts and uncertainty, not a causal conclusion. P0 remediation does not wait. [Google guidance](https://developers.google.com/search/docs/ranking/core-updates)

## 1. Verified timeline and confidence

| Date (2026) | Class | Event |
|---|---|---|
| Nov 10–24 | FACT-OFFICIAL D01 | November core update completed (13d20h). |
| Nov 24 | FACT-OFFICIAL D02 | December core preannounced: better relevance for complex/long questions and personalization for opted-in users; all supported locations/languages. |
| Dec 1 | FACT-OFFICIAL D03 | AI query groups/impression share, AI clicks/CTR and property-group/social reporting announced. |
| Dec 8–9 | FACT-OFFICIAL D04 | Global/all-language spam update began Dec 8 00:29 PST; completion notice Dec 9 04:43 PST; incident end 04:45 PST. |
| Dec 9 | FACT-OFFICIAL D05 | Search Analytics API generative AI scope and platform properties announced. |
| Dec 10 | PRACTITIONER D06,D07 | Quality rater guidelines updated; Google described a minor clarification including multipart queries. |
| Dec 10–11 | PRACTITIONER D08 | Several industry trackers reported substantial ranking turbulence and webmaster traffic-loss anecdotes. |

**December core rollout start is NOT confirmed in the official incident text reviewed Dec 13.** The incident start/active label refers to the preannouncement; never use it as an actual rollout date. Check primary incident messages for subsequent start/end. No specific new spam target or ranking-weight change was announced. Rater guidelines are not a direct ranking algorithm. Multiple tracker spikes corroborate turbulence, not causation or the fraction of sites affected. US/global samples cannot establish Persian/Iran-specific losses. No fresh first-party site GSC/GA4/log data obtained; no diagnosis of either site. Distinguish algorithmic changes, demand, SERP presentation, indexing, technical regressions, reporting and conversion. No universal AI content penalty, special AI schema, E-E-A-T numerical score or word count established.

## 2. Incident response (P0) and evidence preservation

Export finalized GSC daily metrics, GA4 organic landing pages and qualified conversions, sitemap and index status, release/config history and server/CDN/WAF logs. Check manual actions and security separately. Verify DNS, TLS, HTTP status, 5xx/429/403, robots/noindex, canonical, sitemap, redirects, mobile rendered main content, crawlable links and verified-bot access. Sample affected and unaffected control pages. Independently verified technical regressions should be fixed immediately within existing approval and rollback controls; do not wait for an algorithm rollout to end to fix an outage. [D09,D10]

| Observed matched-cohort pattern | Hypothesis (not proof) | Validation |
|---|---|---|
| Clicks/impressions down, position worse | Ranking/intent/competition | Same query-page-country-device cohort; actual SERP comparison, index checks |
| Clicks down, impressions/position stable, CTR lower | SERP layout, snippets, AI answers, ads | AI scope vs overall, matched query cohort, manual SERP samples |
| Impressions/clicks down, rank stable | Demand, seasonality or query mix | Google Trends, previous year, brand/nonbrand split |
| Index coverage or crawl success down | Technical/canonical/access problem | URL Inspection, HTTP/render/log evidence, release diff |
| GSC clicks stable, GA4 sessions down | Analytics/consent/attribution | Verify tags, landing redirects, consent behavior |
| Traffic stable, qualified leads down | Intent mix, pricing, intake/UX | Authorized staging journey checks and event definitions |
| Only one device/country/template affected | Regional availability, UX or template issue | Segment-level technical and market tests |

### Measurement windows and methods

- Context: Nov 25–Dec 7 (post-Nov-core/pre-Dec-spam); compare Dec 1–7 vs Dec 8–14 when finalized, same weekdays. At review the latter is incomplete. Use 28-day and prior-year comparisons when comparable; annotate outages, deployments, promotions, holidays and actual rollout dates. GSC dates are Pacific; reconcile GA4 property timezone and log timestamps; never compare incomplete days.
- After actual core completion, wait at least one full week before comparing that week to the week before the actual rollout start [D09]. This is a final-impact analysis gate, not a reason to delay P0.
- Segment brand/nonbrand, URL, query, device, country, search type/appearance, commercial/educational/support, template, changed/unchanged and new/established pages. Use stable matched query-page cohorts to mitigate composition effects; document privacy omission, top-row limits, property/page aggregation, missing data and extraction date.
- Sum clicks/impressions; weighted CTR = summed clicks / summed impressions. Change % = (post-pre)/pre ×100, zero baseline N/A; include absolute change and denominators. Larger numeric average position means worse position, not fixed SERP rank.
- Descriptive click-change decomposition for comparable cohorts: (I_post-I_pre)*CTR_pre + I_post*(CTR_post-CTR_pre). Not causal attribution. Use CTR fractions. Small samples require weekly aggregation and low-confidence labels.
- Proposed internal alert (not Google rule): >=20% matched-week click loss with >=100 baseline clicks, or any verified index/availability failure regardless of volume. Tune by site and seasonal variance.
- Rank issue priority by verified technical severity, lost nonbrand clicks, qualified lead contribution, business relevance and evidence quality.

## 3. Content recovery / multipart intent

INFERENCE from D02,D06,D07 and existing people-first guidance: prioritize pages that genuinely solve multi-part tasks, not keyword permutations.

1. Establish market/device-specific intent and expected task/page type; map explicit subquestions, constraints and decision points. Compare several competitors, record date/query/locale/device, and distinguish SERP observations from causes.
2. Keep the existing canonical owner if suitable; answer directly, provide prerequisites, alternatives, compatibility, steps, diagnostic trees and limitations where useful. Link distinct tasks instead of stuffing every intent into one URL.
3. Add actual original diagrams, tested configurations, versioned screenshots and benchmarks where available. Distinguish lab/demo/simulation from real customer outcomes. No invented experts, reviews, guarantees or case studies.
4. Review stale/misleading claims and actual last verification date; never change dates merely to simulate freshness. Preserve useful historic content with context. Improve mobile readability, clear service scope, ownership/contact and contextual internal links.
5. Check overlapping intent using query-page evidence before merging or redirecting; retain valuable inbound links and useful pages. Do not mass-delete/noindex or rewrite successful pages because a tracker spikes.
6. Editorial gate: factual sources, original user value, clear owner, valid HTTP/canonical/index settings, working links, pre/post baseline and rollback. No AI-only rewrite, arbitrary word targets or keyword density.
7. For meaningful site-wide sustained rank loss assess overall usefulness rather than isolated cosmetic tricks; improvements can take weeks/months and no rank is guaranteed [D09,D12].

## 4. Spam-policy audit (not a claim about newly targeted categories)

FACT-OFFICIAL D04,D11,D12: check scaled low-value content (human or AI), doorway/location clones, scraped/lightly rewritten text, expired-domain misuse, site reputation abuse, manipulative links, hidden text, cloaking and hacked pages. AI assistance by itself is not evidence of spam. Preserve evidence, stop abusive generation, fix affected templates, remove/consolidate only verified violations, repair security and validate URLs. Distinguish manual actions from algorithmic effects. Do not buy links, fabricate reviews or use spam-evasion techniques. Do not disavow routinely based on third-party toxicity scores; consult existing official disavow guidance.

## 5. AI Search measurement upgrade

FACT-OFFICIAL D03,D05,D13: Dec 1 AI reporting now adds clicks/CTR, query-group insights, impression-share bands and cross-property overview. Impression share = fraction of AI responses for the query group containing at least one property link; 20-point bands for groups over 100 impressions. Gradual rollout: unavailable does not equal zero. Query groups are privacy-preserving semantic groups, not individual prompts.

Dec 9 API optional scope "generativeAi" returns clicks, impressions and CTR for supported Web text, Web multimodal and Discover types, historical availability from May 18, 2026. Individual queries and average position are not included. Use supported date/page/device/country dimensions, verify actual access/API schema, and distinguish missing vs zero. Platform properties use returned sc-creator-profile: ID for supported verified YouTube/Instagram/TikTok/X accounts. Do not treat platform clicks as website clicks.

Illustrative request (not executed):
```json
{"startDate":"2026-12-01","endDate":"2026-12-07","type":"web","scope":"generativeAi","dimensions":["date","page"],"rowLimit":25000}
```
Call searchanalytics.query for an authorized property. Compare standard performance with matching date/type/aggregation, handle pagination and missing rows. AI scope is a subset where definitions align; do not add it to total Search clicks or subtract incompatible aggregations. Store AI metrics alongside organic clicks, impressions, lead metrics and source labels; never manufacture AI rank or prompts. Existing Google-specific foundational SEO guidance remains applicable; no special llms.txt, AI schema, forced chunking or manufactured mentions.

## 6. TehNet / MyTel application (PROPOSAL, not deployment)

- TehNet: rank existing service owners by actual lost clicks/qualified leads; investigate networking, branch connectivity, server support, VoIP and firewall. Add useful topology, prerequisites, setup steps, versions, compatibility, limitations, troubleshooting and verified evidence. Distinguish lab work from customer outcomes.
- MyTel: prioritize existing PBX/SIP/VoIP product and support owners after actual GSC review. Compare installation/migration, security, compatibility, troubleshooting, transparent cost components and support scope where known. Production READ_ONLY pending approval; preserve intentional noindex/payment and security/credential/history/origin gates.
- Both: investigate Persian spacing/half-space, transliteration, brand/nonbrand and intent without building duplicates. Compare actual target region and mobile/desktop. No US tracker used as local rank evidence. Keep commercial and educational/support pages distinct; connect via useful crawlable links; retain conversion journey.
- No production edits or publication of private analytics, customer data or credentials in this public repo.

## 7. Operational phases and acceptance

| Phase | Deliverable | Acceptance |
|---|---|---|
| Day 0–2 | Incident timeline, finalized baseline exports, P0 technical evidence | Dates, scope, missing access explicit, verified blockers assigned |
| Day 2–7 | Segment loss table, affected URL/query owners, competitor/intent and spam audit | Reproducible issue, severity, owner, hypothesis separate from proof |
| Day 7–14 | Small prioritized remediation batch, staging/rollback and editorial/technical checks | Existing approvals honored; no regression |
| Confirmed rollout end + full week | Matched comparison | Actual official dates and finalized data; baseline/control retained |
| Day 28/56 | Trend and lead quality | Weekly nonbrand clicks, impressions, CTR, matched position, AI visibility/clicks and qualified leads; uncertainty recorded |

Issue register fields: ID, URL, query cluster, date, baseline/post metrics, evidence class, hypothesis, owner, action, acceptance test, rollback, status, retest date. Status: UNKNOWN / INVESTIGATING / VERIFIED_ISSUE / STAGED / DEPLOYED_VERIFIED / OUTCOME_PENDING / OUTCOME_MEASURED. Deployment is not SEO recovery; rebound is not proof of cause. No universal recovery deadline or guarantee.

## 8. Sources and scope

Reviewed 2026-12-13. Master ledger IDs GGL-DEC26-D01 through D13. Primary sources outrank practitioner articles for incident status. No original PDF audit or first-party site metric export in this unit.

- **D01 OFFICIAL** [Google Ranking history](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history?k=EAIaIQobChMI5fTM-cmj9QIVVcmUCR07wQYrEAAYAAEgIw-PD_BwE) — Google, 2026-11-24; November core duration 13d20h; dates Nov 10–24.
- **D02 OFFICIAL** [December core preannouncement](https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X) — Google, 2026-11-24; Complex queries, relevance, opt-in personalization; rollout start not confirmed.
- **D03 OFFICIAL** [December AI insights](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights) — Google, 2026-12-01; AI query groups, share bands, clicks/CTR and property groups; gradual availability.
- **D04 OFFICIAL** [December spam update](https://status.search.google.com/incidents/heo3hA3QQ3rnMjqxFW5z) — Google, 2026-12-09; Dec 8–9 global/all-language rollout; target categories unspecified.
- **D05 OFFICIAL** [AI performance API](https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms) — Google, 2026-12-09; generativeAi scope, historical coverage and platform properties; no query/position.
- **D06 PRACTITIONER** [Rater guideline update](https://searchengineland.com/google-updates-search-quality-raters-guidelines-updated-for-multipart-queries-504142) — Search Engine Land, 2026-12-10; Reported minor clarification incl multipart queries; not ranking weights.
- **D07 PRACTITIONER** [Rater guideline update](https://www.seroundtable.com/google-search-quality-raters-guidelines-updated-42734.html) — Search Engine Roundtable, 2026-12-10; Corroborative reporting; original PDF not audited.
- **D08 PRACTITIONER** [Pre-core volatility](https://www.seroundtable.com/google-pre-core-update-volatility-42744.html) — Search Engine Roundtable, 2026-12-11; Tracker spikes and webmaster anecdotes; no causal/global estimate.
- **D09 OFFICIAL** [Core updates guidance](https://developers.google.com/search/docs/ranking/core-updates?hl=en) — Google, —; Wait at least full week after completion before final comparison; avoid drastic edits on small drops.
- **D10 OFFICIAL** [Traffic drops diagnostics](https://developers.google.com/search/docs/monitor-debug/debugging-search-traffic-drops) — Google, —; Investigate algorithmic, technical, security, demand and reporting causes.
- **D11 OFFICIAL** [Spam policies](https://developers.google.com/search/docs/essentials/spam-policies) — Google, —; Audit policy categories; no December-specific weights inferred.
- **D12 OFFICIAL** [Spam updates guidance](https://developers.google.com/search/docs/ranking/spam-updates?hl=en) — Google, —; Policy compliance and recovery limits; no guarantees.
- **D13 OFFICIAL** [Search documentation updates](https://developers.google.com/search/updates?hl=en) — Google, 2026-12-09; Reporting and developer docs changes are not ranking incidents.

## Persian summary

آپدیت ضداسپم ۸ تا ۹ دسامبر قطعی است؛ شروع رسمی Core Update دسامبر تا زمان بررسی تأیید نشده. نوسان ابزارهای خارجی دلیل قطعی افت سایت فارسی نیست. داده واقعی سرچ کنسول، ایندکس، لاگ و تبدیل را تفکیک کنید؛ سپس صفحات افت‌کرده را بر اساس نیاز واقعی، پاسخ چندبخشی، شواهد فنی و ارزش اختصاصی بهبود دهید. گزارش و API جدید AI Search را به پایش اضافه کنید؛ بدون تغییر گسترده، حذف جمعی صفحات، تاریخ‌سازی یا تضمین رتبه.
