# GitHub SEO tooling intake — 2026-12-05

Companion register to [Open-source SEO tooling](open-source-seo.md). GitHub API reported all 15 named repositories public and not archived at observation. The Git commit pins the snapshot, not an assurance of a latest tagged release or safety. License labels describe the top-level text observed, not all dependencies or linked projects. For discoveredlabs, neither LICENSE nor LICENSE.md was located at the inspected locations; do not copy code or text under an assumed license. Repositories at metadata-only depth are **DISCOVERED**, not deployment candidates.

| Repository | Default-head snapshot | Top-level license text | Review depth |
| --- | --- | --- | --- |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | [`b209a0976b2b`](https://github.com/AgriciDaniel/claude-seo/commit/b209a0976b2bf5b1363c537c2505a53c2680316f) | MIT | One skill inspected as text |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | [`68882ca594fc`](https://github.com/coreyhaines31/marketingskills/commit/68882ca594fc09dccb6385118df4b06ded66a26e) | MIT | One skill inspected as text |
| [seranking/seo-skills](https://github.com/seranking/seo-skills) | [`a681ed55113e`](https://github.com/seranking/seo-skills/commit/a681ed55113e92449fc9328337c8e1ce13509cfa) | MIT | One skill inspected as text |
| [discoveredlabs/awesome-aeo-seo-tools](https://github.com/discoveredlabs/awesome-aeo-seo-tools) | [`a4b37d702601`](https://github.com/discoveredlabs/awesome-aeo-seo-tools/commit/a4b37d7026016cf10c48719799cc52d315ed1880) | Not verified | Metadata and license pass only |
| [gaznil/seo-skills-by-gaznil](https://github.com/gaznil/seo-skills-by-gaznil) | [`903f61799ff0`](https://github.com/gaznil/seo-skills-by-gaznil/commit/903f61799ff0464a9610264359816815c8806c0e) | MIT | Metadata and license pass only |
| [AgriciDaniel/claude-blog](https://github.com/AgriciDaniel/claude-blog) | [`cb1e6b6006a9`](https://github.com/AgriciDaniel/claude-blog/commit/cb1e6b6006a902424e72820e25b5a5b37ab25825) | MIT | Metadata and license pass only |
| [GoogleChrome/lighthouse](https://github.com/GoogleChrome/lighthouse) | [`4997c65e2595`](https://github.com/GoogleChrome/lighthouse/commit/4997c65e25955a62e50a40dd4cfa63b43c01fe78) | Apache-2.0 | Tool documentation reviewed |
| [eliasdabbas/advertools](https://github.com/eliasdabbas/advertools) | [`59dc2be7a98a`](https://github.com/eliasdabbas/advertools/commit/59dc2be7a98ab3bab2a711efacd5023f8ecffa14) | MIT | Tool documentation reviewed |
| [ZensInk/awesome-open-source-seo](https://github.com/ZensInk/awesome-open-source-seo) | [`c1d644b5b46c`](https://github.com/ZensInk/awesome-open-source-seo/commit/c1d644b5b46c7b3dc455096f7b4db2440c9889ba) | CC0-1.0 | Metadata and license pass only |
| [sasateguh/awesome-ai-search-visibility](https://github.com/sasateguh/awesome-ai-search-visibility) | [`efe2e4110419`](https://github.com/sasateguh/awesome-ai-search-visibility/commit/efe2e4110419c64843079c7c2a2b00b12b131e1b) | CC0-1.0 | Metadata and license pass only |
| [iannuttall/seo](https://github.com/iannuttall/seo) | [`fc57bdea009f`](https://github.com/iannuttall/seo/commit/fc57bdea009f67271d033520eb5707645a1e27dc) | Apache-2.0 | Metadata and license pass only |
| [TheSmokeDev/geo-skills](https://github.com/TheSmokeDev/geo-skills) | [`35810d3ee8aa`](https://github.com/TheSmokeDev/geo-skills/commit/35810d3ee8aa6cf1de151c9ea79265237c71df7b) | MIT | Metadata and license pass only |
| [Bhanunamikaze/Agentic-SEO-Skill](https://github.com/Bhanunamikaze/Agentic-SEO-Skill) | [`445c46c268d9`](https://github.com/Bhanunamikaze/Agentic-SEO-Skill/commit/445c46c268d947fac25c4b57d38aaf723129fe62) | MIT | Metadata and license pass only |
| [staksoft/geo-seo-aeo-skill](https://github.com/staksoft/geo-seo-aeo-skill) | [`003b5145fd79`](https://github.com/staksoft/geo-seo-aeo-skill/commit/003b5145fd79fe8996c18a9f02d94fe08d7c6e80) | MIT | Metadata and license pass only |
| [jstanx/aeo-toolkit](https://github.com/jstanx/aeo-toolkit) | [`d76492eb9eb8`](https://github.com/jstanx/aeo-toolkit/commit/d76492eb9eb8dee414f41bfdb2a8ac7e23d80437) | MIT | Metadata and license pass only |

## Adoption decision

- **Lighthouse:** start with Chrome DevTools on an authorized public URL when healthy; record device/emulation and distinguish lab results from field data. Prefer this narrowly scoped tool over unrelated installer scripts.
- **Advertools:** useful for deterministic sitemap/robots inputs after reviewing dependency lock and runtime. Use on known public hosts, low rate, with an explicit request budget. Do not reuse mixed-brand raw corpus.
- **Community skills:** the audit and CRO methods can be translated into native steps without running any external framework. SE Ranking's reference requires its MCP server; neither access nor expense is assumed. The independent panel below cannot be called a market-wide or vendor-equivalent share of voice.
- No installer, external project script, API call requiring secrets, or production command was executed in this intake. No repository is cleared for execution on an origin host. Before a runtime trial: pin a revision; inspect entry points, hooks, lockfile, network calls and data retention; use least privilege and synthetic inputs in isolation; keep artifacts free of credentials. Recheck license and release/security notes before redistribution.
