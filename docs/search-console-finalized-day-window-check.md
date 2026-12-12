# Compare finalized Search Console daily totals

2026-12-12 · Reusable local calculation. No query or account data, no network requests. Start with the Dates table for one property, search type and filter set. Supply each reporting date as shown by Search Console (Pacific reporting date), not its converted local time. Supply the last day confirmed finalized by the report. An unexplained missing date is rejected rather than filled with zero. This compares calendar periods; it does not identify causes or exclude outage/update dates automatically. Annotate those separately and avoid treating contaminated days as clean controls. See [export comparison](search-console-export-comparison.md).

```javascript
function compareFinalizedDays(rows, lastFinalizedDay, window=7) {
  function day(s) {
    if(typeof s!=="string"||!/^\d{4}-\d\d-\d\d$/.test(s)) throw Error("Use YYYY-MM-DD reporting dates");
    const x=Date.parse(s+"T00:00:00Z");
    if(!Number.isFinite(x)||new Date(x).toISOString().slice(0,10)!==s) throw Error("Invalid reporting date");
    return x;
  }
  if(![7,28,90].includes(window))throw Error("Use 7, 28 or 90 days");
  const end=day(lastFinalizedDay), map=new Map(), ms=86400000;
  for(const row of rows){
    const t=day(row.date);
    if(t>end||t<end-(2*window-1)*ms)continue;
    if(map.has(t))throw Error("Duplicate day: "+row.date);
    const {clicks,impressions,position}=row;
    if(!Number.isSafeInteger(clicks)||!Number.isSafeInteger(impressions)||clicks<0||impressions<clicks||
      (impressions>0&&(!Number.isFinite(position)||position<1)))throw Error("Invalid row: "+row.date);
    map.set(t,row);
  }
  function summarize(last){
    let clicks=0,impressions=0,weighted=0;
    for(let i=window-1;i>=0;i--){
      const t=last-i*ms,row=map.get(t);
      if(!row)throw Error("Missing finalized date: "+new Date(t).toISOString().slice(0,10));
      clicks+=row.clicks; impressions+=row.impressions;
      if(row.impressions)weighted+=row.impressions*row.position;
    }
    return {start:new Date(last-(window-1)*ms).toISOString().slice(0,10),end:new Date(last).toISOString().slice(0,10),clicks,impressions,ctr:impressions?clicks/impressions:null,position:impressions?weighted/impressions:null};
  }
  return {current:summarize(end),previous:summarize(end-window*ms)};
}
```

Input: rows such as `{date:"2026-03-01",clicks:0,impressions:10,position:6}`. No input data should be uploaded to a public repo. Output CTR is a fraction; multiply by 100 for a percentage. Position is impression-weighted and may vary slightly from the native total when input daily positions are rounded. Chart totals aren't reconstructed from query rows.

Verified with seven synthetic checks: weighted metrics for both windows, missing day, duplicate day, invalid date, exclusion of a partial tail, and null CTR when no impressions. Real comparison remains pending authorized finalized data.
