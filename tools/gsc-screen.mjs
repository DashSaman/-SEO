// Input: finalized Web Search Analytics rows grouped together by query and page,
// one property and one common filter scope. Never merge independent Pages/Queries tabs.
// JSON: {property,start,end,searchType:'web',finalized:true,rows:[{query,page,clicks,impressions,position}]}.
// Mark finalized only after checking the data source; this script does not check Google.
// Run locally: node gsc-screen.mjs input.json 10 > private-output.json
// Do not commit the input or output. Candidates are not rankings or forecasts.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
export function screen(d, minimum = 10) {
  const validDay = x => typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x)
    && Number.isFinite(Date.parse(x)) && new Date(x).toISOString().slice(0,10) === x;
  if (!Number.isSafeInteger(minimum) || minimum < 1 || d?.finalized !== true || d.searchType !== 'web'
    || !validDay(d.start) || !validDay(d.end) || d.start > d.end || !Array.isArray(d.rows)
    || typeof d.property !== 'string') throw Error('Expected finalized Web data and a positive threshold');
  let matches;
  if (d.property.startsWith('sc-domain:')) {
    const host = d.property.slice(10).toLowerCase();
    if (!/^[a-z0-9-]+(?:\.[a-z0-9-]+)+$/i.test(host)) throw Error('Invalid domain');
    matches = u => u.hostname === host || u.hostname.endsWith('.' + host);
  } else {
    const base = new URL(d.property);
    if (!/^https?:$/.test(base.protocol) || base.search || base.hash || base.username || base.password)
      throw Error('Invalid URL prefix');
    matches = u => u.href.startsWith(base.href);
  }
  const seen = new Set(), pages = new Map(), picks = [];
  for (const {query,page,clicks,impressions,position} of d.rows) {
    if (typeof query !== 'string' || !query.trim() || typeof page !== 'string'
      || !Number.isSafeInteger(clicks) || clicks < 0 || !Number.isSafeInteger(impressions)
      || impressions < 1 || clicks > impressions || !Number.isFinite(position) || position < 1)
      throw Error('Invalid row');
    const u = new URL(page);
    if (!/^https?:$/.test(u.protocol) || u.username || u.password || u.hash || !matches(u))
      throw Error('Page outside property');
    const key = JSON.stringify([query,u.href]);
    if (seen.has(key)) throw Error('Duplicate query-page');
    seen.add(key);
    if (!pages.has(query)) pages.set(query,new Set());
    pages.get(query).add(u.href);
    if (impressions >= minimum && position >= 4 && position <= 20)
      picks.push({query,page:u.href,clicks,impressions,position,ctrPct:clicks/impressions*100,
        band:position <= 10 ? '4–10' : 'over 10–20'});
  }
  const candidates = picks.sort((a,b) => b.impressions-a.impressions || a.ctrPct-b.ctrPct || a.position-b.position)
    .map(r => ({...r,multipleObservedPages:pages.get(r.query).size > 1}));
  return {property:d.property,start:d.start,end:d.end,minimum,receivedQueryPageRows:seen.size,
    matchedQueryPageRows:candidates.length,candidates,
    note:'Screening only. Review commercial intent and verify duplicate page ownership. Observed rows do not cover all Google queries.'};
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href)
  console.log(JSON.stringify(screen(JSON.parse(readFileSync(process.argv[2],'utf8')),
    process.argv[3] === undefined ? 10 : Number(process.argv[3])),null,2));
