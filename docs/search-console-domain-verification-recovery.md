# Recover a Search Console Domain property without disrupting DNS

Reviewed: 2026-12-11. Scope: a Domain property shows “Ownership verification failed” and names an absent DNS record. Applies only to an authorized domain owner. No account data, DNS values, or customer data recorded here.

1. Record the exact property and distinguish a Domain property from an HTTPS URL-prefix property. Check whether a verified owner can still open the existing property; granting the appropriate account access is usually safer than editing DNS. Use the lowest permission sufficient for the job.
2. If a DNS change is necessary, read the current public NS and apex TXT or CNAME, using the type actually provided by Google. Confirm which provider is authoritative; email or proxy entries do not identify the DNS host. Record only whether the expected record is present, not the value. Treat cached answers and recent changes with care. Missing verification alone is not evidence that pages were deindexed or ranks dropped.
3. With owner approval, add only Google's exact verification record in the authoritative zone. For apex TXT, use the provider's root-name convention. Keep SPF, DKIM, DMARC, A/AAAA, CNAME, MX, NS and other verification records unchanged. Do not remove the existing property or request a new account password.
4. Check public DNS again, then verify using the intended Google account. Acceptance: the existing Domain property opens and displays its report; if not, keep current traffic metrics unavailable. Remove only a newly added incorrect record when rolling back, never existing records used by other owners.
5. A URL-prefix property can use other verification methods, but it does not restore access to the Domain property's aggregate reports. Keep historical and later exports separate until property, time windows and scope match.

Observed test: the failure showed an unrelated TXT record; a public TXT and NS lookup reproduced that evidence and identified the DNS host. No zone change was performed, so restoration is not claimed.

Primary references: [Verify your site ownership](https://support.google.com/webmasters/answer/9008080), [Manage owners, users and permissions](https://support.google.com/webmasters/answer/7687615).
