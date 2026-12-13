# Form context QA: visible category and request intent are separate

2026-12-13. Rehearsed using read-only public HTML on valid customer routes. No form was submitted or script run.

1. Copy the exact CTA destination including parameters and anchor. A successful response and a visible form are not enough.
2. Check the initial HTML's category and any documented browser-side mapping to a more specific request subject or message. Test ordinary desktop and mobile separately. Without a DOM run, mark the effective browser state unverified.
3. Compare two known contexts and a control. A broad default category can be correct even when the intent is specific. A generic selector can also intentionally ask the visitor to choose, while a fault link should preselect an existing matching option.
4. Verify that category, readable context and source are preserved in staging. Do not send a real request and do not infer delivery, leads, or conversion from a preselection. Do not redesign a shared form to remove an apparent issue seen in one HTML layer.

Rehearsal results: the quote/demo paths returned 200 and contained the same broad initial category, while public inline mappings for two demo routes had distinct subjects. An institutional general-service path had the choose-a-service placeholder; its fault path selected network support. The effective browser field and downstream routing remain unverified. No production changes.
