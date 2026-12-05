# Validate a contextual call-to-action before publishing

Reviewed 2026-12-05. A link can reach the expected page and still fail to open the intended form or to tell the form which service was selected. Treat URL, target element, and visible outcome as separate checks.

## Preview gate

1. Resolve the visible link against its actual source page. Reject blank links, unexpected origins, and a known wrong route. Do not send a request or follow an unexpected origin.
2. Compare the pathname and the expected service parameter. Require exactly one value for that key. A repeated key with identical values can still be ambiguous; do not silently accept it. Other analytics parameters are outside this comparison.
3. Compare the target fragment with the intended element ID and require exactly one matching element in the **destination** document. Inspect the final destination after redirects separately.
4. Open the public page on mobile once availability is confirmed. Check that the right section appears, that any service selection is shown in the form, and that page styling stays intact. Do not submit a production form for this check.

## Synthetic check coverage

Two local case sets exercised 13 inputs in total: valid destination; wrong path or origin; wrong, missing, or repeated ID; absent, wrong, or repeated context; blocked route; and blank input. The check was run on test values after URL parsing, not on live pages. Parsing edge cases, redirects, mobile focus, rendered form state and actual lead delivery are not verified by these cases.

## Release record

Keep preview and live outcomes separate. Save the previous editable revision before changing a link. If the live path does not match the intended action, revert that link and confirm the prior behavior; do not change a shared form to make the check pass.
