"""Bounded local actions using evidence already collected by the existing monitor."""
from __future__ import annotations
import hashlib
import json
import time
import uuid
from pathlib import Path
import execution as q

MAX_ATTEMPTS = 3
LEASE = 300
BACKOFF = 900
CACHE_AGE = 36 * 3600
KINDS = {"catalog", "query"}


def schema(c):
    c.execute("""CREATE TABLE IF NOT EXISTS local_action(
      id TEXT PRIMARY KEY, task TEXT NOT NULL, site TEXT NOT NULL, kind TEXT NOT NULL,
      revision TEXT NOT NULL, evidence_hash TEXT NOT NULL, state TEXT NOT NULL,
      attempts INTEGER NOT NULL, due INTEGER NOT NULL, owner TEXT NOT NULL,
      result TEXT NOT NULL, updated INTEGER NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS local_action_log(
      seq INTEGER PRIMARY KEY, id TEXT NOT NULL, state TEXT NOT NULL, at INTEGER NOT NULL,
      detail TEXT NOT NULL)""")


def record(c, key, state, now, detail):
    c.execute("INSERT INTO local_action_log(id,state,at,detail) VALUES(?,?,?,?)",
              (key, state, now, detail))


def claim(c, task, revision, kind, evidence_hash, now):
    if kind not in KINDS or not task["id"].startswith("OBS-"):
        raise ValueError("unapproved local action")
    schema(c)
    c.execute("BEGIN IMMEDIATE")
    current = c.execute("SELECT state,revision FROM tasks WHERE id=?", (task["id"],)).fetchone()
    if current is None or current["state"] != "READY" or current["revision"] != revision:
        return None
    key = q.digest("|".join((task["id"], revision, kind, evidence_hash)))
    prior = c.execute("SELECT * FROM local_action WHERE id=?", (key,)).fetchone()
    if prior and (prior["state"] in ("done", "dead") or prior["due"] > now):
        return None
    if prior and prior["attempts"] >= MAX_ATTEMPTS:
        c.execute("UPDATE local_action SET state='dead',owner='',updated=? WHERE id=?", (now,key))
        record(c,key,"dead",now,"attempt limit")
        return None
    attempt = prior["attempts"] + 1 if prior else 1
    owner = uuid.uuid4().hex
    c.execute("""INSERT OR REPLACE INTO local_action
        VALUES(?,?,?,?,?,?,'working',?,?,?,'',?)""",
        (key,task["id"],task["site"],kind,revision,evidence_hash,attempt,now+LEASE,owner,now))
    record(c,key,"working",now,"bounded local evidence review")
    return key, owner


def finish(c, key, owner, result, now, failure=False):
    schema(c)
    c.execute("BEGIN IMMEDIATE")
    row = c.execute("SELECT state,attempts,revision,task,owner FROM local_action WHERE id=?", (key,)).fetchone()
    if row is None or row["owner"] != owner or row["state"] != "working":
        return False
    current = c.execute("SELECT revision,state FROM tasks WHERE id=?", (row["task"],)).fetchone()
    if current is None or current["revision"] != row["revision"] or current["state"] != "READY":
        state = "dead"
        result = {"reason": "task superseded"}
    elif failure:
        state = "dead" if row["attempts"] >= MAX_ATTEMPTS else "retry"
    else:
        state = "done"
    due = now + BACKOFF * row["attempts"] if state == "retry" else now
    payload = q.encode(result)
    if len(payload) > 16000:
        raise ValueError("receipt size")
    c.execute("UPDATE local_action SET state=?,due=?,owner='',result=?,updated=? WHERE id=?",
              (state,due,payload,now,key))
    record(c,key,state,now,result.get("reason","review saved"))
    return state == "done"


def source(task, catalog, project, now):
    """Select only fields needed for local assessment. Never execute page text."""
    uri = q.public_destination(task["destination"],task["site"])
    rows = {r["url"]:r for r in catalog.get("rows",[]) if isinstance(r,dict) and r.get("url")}
    row = rows.get(uri)
    if not row or not row.get("ok") or row.get("status") != 200:
        return None
    observed = row.get("at",0)
    if type(observed) is not int:
        return None
    if not 0 <= now-observed <= CACHE_AGE:
        return None
    page = {k:row.get(k) for k in ("at","title","heading","digest","status","sitemap")}
    if row.get("kind") == "کالا" and row.get("gaps"):
        peers = []
        for uri in row.get("peers",[]):
            try:
                q.public_destination(uri,task["site"])
            except (TypeError,ValueError):
                continue
            if uri in rows:
                peers.append(rows[uri])
        result = dict(kind="catalog",page=page,gaps=row["gaps"],
                      peers=[{"url":r["url"],"title":r.get("title"),"digest":r.get("digest")} for r in peers],
                      verify=row.get("verify",[]))
    else:
        gsc = project.get("gsc") or {}
        terms = [{"query":r.get("q"),"impressions":r.get("imp"),"clicks":r.get("clicks")}
                 for r in project.get("kw",[]) if r.get("url")==uri and r.get("imp") and r.get("clicks")==0]
        if not terms:
            return None
        result = dict(kind="query",page=page,period=[gsc.get("start"),gsc.get("end")],terms=terms[:8])
    return result


def assess(evidence):
    if evidence["kind"] == "catalog":
        return {"decision":"REVIEW_REQUIRED", "reason":"مدل، واحد فروش و پیوند بین کدها فقط با سند همان کالا تعیین شود.",
                "next":"عکس برچسب، کد سازنده و واحد فروش را تطبیق دهید؛ ادغام خودکار انجام نشود.",
                "evidence":evidence,"publicWrites":0}
    return {"decision":"MEASURE", "reason":"دادهٔ نمایشی صفحه و عبارت ثبت شد؛ نتیجهٔ تغییر CTR هنوز اندازه‌گیری نشده است.",
            "next":"بازهٔ جدید و متن فعلی را با دادهٔ پایه مقایسه کنید؛ در نمونهٔ کم تغییر فوری ندهید.",
            "evidence":evidence,"publicWrites":0}


def cycle(active, limit=2, now=None):
    """At most two local reviews per active site per supervisor run."""
    import daily
    now=int(time.time() if now is None else now)
    receipts=[]
    for site in active:
        candidates=[t for t in q.worklist() if t["site"]==site and t["eligible"] and t["id"].startswith("OBS-") and t.get("destination")]
        if not candidates:
            continue
        catalog=daily.read("catalog:"+site,{})
        project=json.loads(daily.project(site)["payload"])
        count=0
        for task in candidates:
            if count>=limit:
                break
            evidence=source(task,catalog,project,now)
            if evidence is None:
                continue
            with q.db() as c:
                revision=c.execute("SELECT revision FROM tasks WHERE id=?", (task["id"],)).fetchone()[0]
                claimed=claim(c,task,revision,evidence["kind"],q.digest(q.encode(evidence)),now)
            if not claimed:
                continue
            key, owner=claimed
            count+=1
            try:
                result=assess(evidence)
                result.update(task=task["id"],site=site,url=task["destination"],classLevel="A",receipt=key)
                with q.db() as c:done=finish(c,key,owner,result,now)
                if done:
                    receipts.append(key)
            except Exception as exc:
                with q.db() as c:finish(c,key,owner,{"reason":type(exc).__name__},now,True)
    return receipts


def status(site=None, details=True):
    with q.db() as c:
        schema(c)
        where=" WHERE site=?" if site else ""
        params=(site,) if site else ()
        totals={r[0]:r[1] for r in c.execute("SELECT state,COUNT(*) FROM local_action"+where+" GROUP BY state",params)}
        results=[json.loads(r[0]) for r in c.execute("SELECT result FROM local_action WHERE state='done'"+(" AND site=?" if site else "")+" ORDER BY updated DESC LIMIT 20",params)] if details else []
    return {"counts":totals, "recent":results, "paidCalls":0, "externalWrites":0}

