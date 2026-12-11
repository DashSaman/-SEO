# Accepting targeted HTML and CTA edits in multilingual WordPress
Reviewed 2026-12-11. Reusable across sites. The unit of change is a customer journey (not each string). Do not store site logs, account data or credentials in this document.

1. Save a version of the exact source and its revision. Confirm whether the public page renders that source or an editor-managed field. Keep layout, classes, metadata and unrelated markup unchanged.
2. Select by exact literal or stable element identifier. Require exactly one match. Never mix string character offsets with byte slices in UTF-8. Prefer parsed node edits or a literal replacement with an exact inverse; run the inverse and require byte-for-byte equality.
3. Before writing, test fixtures for a valid anchor, an orphan closing anchor, and a duplicate opening fragment combined with visible block-editor text. A text pattern is only a smoke test; use an HTML parser or inspect DOM for the actual anchor and compiled markup.
4. In preview and after publishing, compare the ordinary public URL on desktop and mobile. Verify the exact visible label, href and destination anchor, as well as a target form's intended preselection. Preserve neighboring links. A correct HTTP 200 on the destination is insufficient. Verify form route only; do not submit customer tickets.
5. If editor content is correct but public content is old, keep the change pending and recheck with an ordinary uncached fetch. Do not trigger a global cache purge for a scoped edit. If any verified public regression occurs, revert just the edit, then retest and record the result.

Smoke-test results (synthetic Persian snippets; no external changes): valid anchor accepted, unmatched closing anchor rejected, duplicate opening fragment with editor-marker text rejected. Production acceptance still requires the separate desktop/mobile and destination checks. Do not infer rankings, traffic, or conversions from this QA.
