# Shared reverse proxy: startup DNS outage and recovery

Recorded 2026-12-10. Scope: reusable lessons only. No customer or infrastructure identifiers.

## Observed incident
Two independent sites returned 502 through a shared proxy. Their applications responded locally; the public listener was stopped. The startup log showed a download-only upstream name failed resolution during configuration loading. Disk exhaustion was checked and not observed. The initiating DNS failure was not identified.

## Applied and verified
A read-only config test passed on the unchanged config after DNS resolved. Started only the stopped proxy. Confirmed active state and 12 public HTTP 200 responses across both sites, including business routes and an actual XML sitemap. No running service restart, file deletion or config edit. A separate 404 was recorded, not attributed to the proxy failure. HTTP results do not verify Google indexing, local-region availability or every URL.

## Repeatable procedure
1. Sample an independent public route per domain, recording the numeric status, destination, body type and timestamp. A generic error document is not a successful page.
2. Check free blocks/inodes, listeners, service state and recent logs read-only. Separate the incident window from historical warnings. Probe application availability from the allowed administrative path.
3. If the stopped service is necessary and the existing config passes its validation, start only that service with authorized access; confirm status and public pages. If validation fails, stop and preserve evidence. Do not reboot or purge to guess at a fix.
4. Track complete discovered/checked/failing counts separately by domain; recheck stable commercial URL samples and representative sitemaps before normal publication.

## Permanent mitigation — pending, not applied
Before any change, save and verify a restorable config and check conflicting work. In staging, isolate the optional upstream so an intentionally unresolvable download host does not prevent startup of business listeners. Verify HTTPS identity/SNI and range downloads after DNS recovers. Verify priority site routes and certificate behavior in both upstream conditions. Roll back by restoring the saved config, validating, and applying only the relevant service config if the acceptance checks fail. Do not fault-inject on the production server.
