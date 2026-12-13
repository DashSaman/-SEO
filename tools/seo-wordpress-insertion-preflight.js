/* Reusable offline stage gate. Usage: node tools/seo-wordpress-insertion-preflight.js
 * This tests text replacement, not HTML rendering, source provenance, or live links.
 * Use with docs/seo-anchor-change-acceptance.md. Never embed actual credentials or page exports. */
/* Exact, reversible text insertion for an offline WordPress staging fixture.
 * Does not read files, call the network, or write to WordPress. */
"use strict";
function seoInsertionPreflight({body, expectedRevision, actualRevision, marker, replacement, requiredHref}) {
  const count = (s, part) => s.split(part).length - 1;
  if (![body, expectedRevision, actualRevision, marker, replacement, requiredHref].every(x => typeof x === "string" && x.length)) return {ok:false, reason:"invalid preflight input"};
  if (expectedRevision !== actualRevision) return {ok:false, reason:"revision drift"};
  if (replacement === marker || count(replacement, marker) !== 1) return {ok:false, reason:"replacement must keep one marker"};
  if (count(body, marker) !== 1) return {ok:false, reason:"marker count is not one"};
  if (count(body, requiredHref) !== 1) return {ok:false, reason:"required link count is not one"};
  if (body.includes(replacement)) return {ok:false, reason:"already applied"};
  const after = body.replace(marker, () => replacement);
  if (count(after, requiredHref) !== 1) return {ok:false, reason:"required link changed"};
  if (count(after, replacement) !== 1 || after.replace(replacement, () => marker) !== body) return {ok:false, reason:"non-reversible substitution"};
  return {ok:true, after};
}
if (typeof module !== "undefined") module.exports = {seoInsertionPreflight};

if (typeof require !== "undefined" && require.main === module) {
  const assert = require("node:assert/strict");
  const x = {body:'<p>مرحلهٔ اول</p>\nMARK\n<a href="/services/#request">درخواست</a>',
    expectedRevision:"a",actualRevision:"a",marker:"MARK",replacement:"<p>هزینه $& و نیم‌فاصله</p>\nMARK",
    requiredHref:'href="/services/#request"'};
  const r = seoInsertionPreflight(x);
  assert.ok(r.ok && r.after.includes("$&"));
  assert.equal(r.after.replace(x.replacement,()=>x.marker),x.body);
  const failures = [
    {actualRevision:"b"}, {body:x.body+x.marker}, {body:x.body.replace(x.marker,"")},
    {body:x.body+x.requiredHref}, {body:x.body.replace(x.requiredHref,"no")},
    {body:r.after}, {replacement:x.replacement+x.requiredHref},
    {replacement:"missing"}, {marker:""}
  ];
  failures.forEach(p=>assert.equal(seoInsertionPreflight({...x,...p}).ok,false));
  console.log("11 offline checks passed.");
}
