# Evidence from an upstream error page without a transport status

Reviewed 2026-12-05.

A web extractor may return a successful tool response even when the fetched document is an error page. Treat the outcome of the tool call and the HTTP status of the destination as separate facts.

## Observed case

On two independently requested public commercial URLs, one extraction service gave only dated cached content. A subsequent server-rendered HTML fetch returned a document titled “Upstream Error - Bad Gateway” for each URL and found no requested main content. It did not expose the numerical transport status. The observation establishes an upstream error document on the tested path, not a new numerical 502 measurement, a global outage, or a root cause.

## Release decision

- Do not use dated cached content to clear an incident or confirm a CTA was published.
- A wrapper response with an error document does not clear a production edit, even if the wrapper itself did not report an error.
- Before a release, verify status and expected body separately on the public homepage, target page, and conversion destination. Record the observed region when known. Do not retry broadly while error documents persist.
- If the origin, proxy, or user network cannot be inspected safely, report the observed surface and leave the diagnosis open. Do not change indexation or shared infrastructure to compensate for an unconfirmed cause.
