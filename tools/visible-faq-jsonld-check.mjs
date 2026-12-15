/**
 * Compare saved JSON-LD script blocks with independently copied visible FAQ pairs.
 * Input: checkFaq([parsedJsonLdBlock,...], [{question,answer},...]).
 * Supply all parsed JSON-LD blocks from one render; JSON parse failures must fail the
 * calling process. Copy visible text from the same render after any client hydration.
 * Local/read-only; this does not test eligibility for Google rich results.
 */
export function checkFaq(blocks, visible) {
  const clean = s => {
    if (typeof s !== 'string' || !s.trim()) throw Error('Empty question or answer');
    if (/u(?:0[56][0-9a-f]{2}|200[cd])/i.test(s)) throw Error('Broken Persian escape sequence');
    return s.normalize('NFC').replace(/\s+/gu, ' ').trim();
  };
  if (!Array.isArray(blocks) || !Array.isArray(visible) || !visible.length) throw Error('Missing input');
  const found = [];
  function visit(o) {
    if (!o || typeof o !== 'object') return;
    if (Array.isArray(o)) return o.forEach(visit);
    if ([o['@type']].flat().includes('FAQPage')) found.push(o);
    Object.values(o).forEach(visit);
  }
  visit(blocks);
  if (found.length !== 1) throw Error('Expected exactly one FAQPage, got ' + found.length);
  const items = found[0].mainEntity;
  if (!Array.isArray(items) || items.length !== visible.length) throw Error('Different FAQ count');
  const byQuestion = new Map(visible.map(o => [clean(o.question), clean(o.answer)]));
  if (byQuestion.size !== visible.length) throw Error('Duplicate visible questions');
  for (const o of items) {
    if (![o?.['@type']].flat().includes('Question') ||
        ![o.acceptedAnswer?.['@type']].flat().includes('Answer')) throw Error('Unexpected FAQ node types');
    const question = clean(o.name), answer = clean(o.acceptedAnswer.text);
    if (byQuestion.get(question) !== answer) throw Error('FAQ differs from visible text');
    byQuestion.delete(question);
  }
  return {matched:items.length, faqBlocks:1};
}

/**
 * Localize which captured layer first exposes FAQPage, without guessing the plugin.
 * Each provided value is an array of parsed JSON-LD script blocks from the same
 * page/version. Omit a layer if unavailable; [] means captured and none detected.
 * Capture/JSON parsing errors must be handled by the caller, not converted to [].
 */
export function locateFaqLayer({editable, head, body} = {}) {
  const count = blocks => {
    if (blocks === undefined) return null;
    if (!Array.isArray(blocks)) throw Error('Layer must contain parsed script blocks');
    let n = 0;
    function visit(node) {
      if (!node || typeof node !== 'object') return;
      if (Array.isArray(node)) return node.forEach(visit);
      if ([node['@type']].flat().includes('FAQPage')) ++n;
      Object.values(node).forEach(visit);
    }
    visit(blocks);
    return n;
  };
  const counts = { editable:count(editable), head:count(head), body:count(body) };
  const {editable: e, head: h, body: b} = counts;
  let classification;
  if (h === null || b === null) classification = 'incomplete-render';
  else if (h+b > 1) classification = 'duplicate-rendered-faq';
  else if (h+b === 0) classification = 'no-rendered-faq';
  else if (e === null) classification = 'editable-source-unavailable';
  else if (e > 0) classification = 'editable-faq-present-do-not-infer-producer';
  else classification = h === 1 ? 'rendered-head-only' : 'rendered-body-only';
  return {classification, counts};
}
