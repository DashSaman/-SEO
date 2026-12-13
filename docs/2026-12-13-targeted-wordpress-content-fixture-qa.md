# Targeted WordPress insertions: offline fixture QA

2026-12-13. Two separate candidate snapshots were checked in an isolated cloud workspace using a local DOM parser (lxml 6.1.1). The source revisions matched their respective candidate baselines. No source dumps or account data are retained in this evidence.

| Candidate | Checks | Scope |
|---|---:|---|
| TEHNET branch-link guide | 6 passed | preserved existing CTA and all other parsed links |
| MYTEL Issabel guide | 6 passed | exactly one new general-guide link, with all other parsed links preserved |

For each candidate the checks were: unique marker / no duplicate prior insertion, exact inverse, correct link cardinality, old links unchanged, heading text/levels unchanged, and the proposed paragraph present once in the parsed candidate. Both checks are offline HTML validation, not a WordPress or mobile layout pass. Headless rendering could not run in this workspace; native blocks, responsive appearance, form selector, CI, and release approval remain pending. No production changes, no form submissions, no publication and no traffic or rank claim.
