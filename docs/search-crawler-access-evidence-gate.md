# Evidence gate: robots policy, crawler access, and AI visibility

Observed 2026-12-13 09:01 UTC cycle. Read-only technical check; keep release counts and search outcomes separate.

| Public policy | Status | Commercial test URL | Rule selection |
| --- | --- | --- | --- |
| [MyTel robots.txt](https://mytel.one/robots.txt) | 200, text/plain | /voip-support/ | Named group for all four tested agents |
| [TehNet robots.txt](https://tehnet.ir/robots.txt) | 200, text/plain | /services/network-support-tehran/ | Wildcard fallback for all four |

Offline fixture: evaluated the fetched policy text against Googlebot, Bingbot, OAI-SearchBot and PerplexityBot. All 24 checks matched expectations: the respective commercial URL isn't disallowed, /wp-admin/ is disallowed, and the longer /wp-admin/admin-ajax.php rule allows that specific URL. Parser exercised only rule syntax seen in these two snapshots, not claimed as a fully compliant robots implementation. No crawler identity was impersonated or tested against a live server; no admin URL was requested.

## Decision steps
1. At each relevant origin, check final HTTP response and the applicable robots group (specific groups first, wildcard fallback). Evaluate the exact URL including query string when a rule uses it. Treat HTTP success carrying an error template as a separate failure.
2. On commercial URLs, separately check canonical, HTML meta robots, and HTTP X-Robots-Tag. An allowed path can still be noindex, canonicalized elsewhere, or rejected by edge/origin by geography or crawler identity.
3. For Google, use authenticated URL Inspection where authorized; distinguish live test from the indexed result. For other providers use authorized, independently verified crawler evidence when available. Never infer edge access from spoofed User-Agent or a public robots file. If logs are not available, mark actual bot access unknown.
4. Only revise a robots rule in a branch or staging when an unintended block is established. Use an exact diff, preserve admin and crawl-safety rules, and re-run release checks. No change or rollback required for this observation.
5. Separately measure appearance/citation, referral and conversion. None is proved by this file or test. No evidence here supports adding duplicate named rules to TehNet or widening access.

Primary references: [Google robots specification](https://developers.google.com/search/docs/crawling-indexing/robots/robots_txt), [OpenAI crawlers](https://platform.openai.com/docs/bots).