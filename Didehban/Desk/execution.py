"""Durable local execution queue and optional Marketing interchange.
No implicit network connections, payment, remote writes or contact data.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import csv
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile
import time
from urllib.parse import urlsplit, urlencode
import uuid

HOME = Path(__file__).resolve().parent
DATA = Path(os.environ.get("DIDBAN_EXECUTION_DATA", Path(os.environ.get("PERSIAN_DESK_TEST_DATA", HOME / "Data")) / "Execution"))
STATES = {"READY", "WAITING", "BLOCKED", "DONE", "PARTIAL", "BROKEN", "UNKNOWN"}
SCHEMA = 1
TZ = dt.timezone(dt.timedelta(hours=3, minutes=30))
MAX_IMPORT = 150_000

def stamp():
    return dt.datetime.now(TZ).isoformat(timespec="seconds")

def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2)

def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def atomic(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    with temporary.open("x", encoding="utf-8") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)

@contextmanager
def db():
    DATA.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATA / "queue.sqlite3", timeout=12)
    connection.row_factory = sqlite3.Row
    try:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(
            id TEXT PRIMARY KEY, spec TEXT NOT NULL, state TEXT NOT NULL,
            evidence TEXT NOT NULL DEFAULT '', revision TEXT NOT NULL, updated TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS history(
            seq INTEGER PRIMARY KEY, id TEXT NOT NULL, at TEXT NOT NULL,
            state TEXT NOT NULL, evidence TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS campaigns(
            id TEXT PRIMARY KEY, site TEXT NOT NULL, payload TEXT NOT NULL, created TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS event(
            id TEXT PRIMARY KEY, site TEXT NOT NULL, campaign TEXT NOT NULL,
            stage TEXT NOT NULL, at TEXT NOT NULL, fixture INTEGER NOT NULL CHECK(fixture=1)
        );
        CREATE TABLE IF NOT EXISTS exchange(
            digest TEXT PRIMARY KEY, site TEXT NOT NULL, imported TEXT NOT NULL, revision INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS briefs(
            site TEXT NOT NULL, day TEXT NOT NULL, task TEXT NOT NULL,
            payload TEXT NOT NULL, PRIMARY KEY(site,day)
        );
        """)
        with connection:
            yield connection
    finally:
        connection.close()

def validate_task(task):
    required = {"id","site","title","action","acceptance","sources","priority","impact","risk","state","reason","depends"}
    if not required <= set(task) or set(task) - required - {"destination"}:
        raise ValueError("task schema")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,60}",task["id"]) or task["state"] not in STATES:
        raise ValueError("task key/state")
    if not all(type(task[k]) is int and 0 <= task[k] <= 5 for k in ("priority","impact","risk")):
        raise ValueError("task rank")
    if not all(type(task[k]) is str and len(task[k]) < 3000 for k in ("site","title","action","acceptance","reason")):
        raise ValueError("task text")
    if not all(isinstance(task[k], list) and all(isinstance(s,str) and len(s)<180 for s in task[k]) for k in ("sources","depends")):
        raise ValueError("task lists")
    if task["site"] != "shared" and not re.fullmatch(r"[a-z0-9.-]{3,100}", task["site"]):
        raise ValueError("site")
    if "destination" in task:
        public_destination(task["destination"],task["site"])

def public_destination(value, site):
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+",site):
        raise ValueError("site")
    u = urlsplit(value)
    if u.scheme != "https" or u.hostname != site or u.netloc != site or u.query or u.fragment or not u.path.startswith("/"):
        raise ValueError("destination")
    if len(value)>350 or re.search(r"[<>\s\\]",value):
        raise ValueError("destination")
    return value

def ingest(tasks):
    for task in tasks:
        validate_task(task)
    if len({task["id"] for task in tasks}) != len(tasks):
        raise ValueError("duplicate task IDs")
    with db() as c:
        existing = {row["id"] for row in c.execute("SELECT id FROM tasks")}
        all_ids = existing | {task["id"] for task in tasks}
        for task in tasks:
            if task["id"] in task["depends"] or not set(task["depends"]) <= all_ids:
                raise ValueError("unknown/self dependency")
        for task in tasks:
            payload = encode(task)
            revision = digest(payload)
            r = c.execute("SELECT revision FROM tasks WHERE id=?", (task["id"],)).fetchone()
            if r is None:
                c.execute("INSERT INTO tasks VALUES(?,?,?,?,?,?)",(task["id"],payload,task["state"],task["reason"],revision,stamp()))
                c.execute("INSERT INTO history(id,at,state,evidence) VALUES(?,?,?,?)",(task["id"],stamp(),task["state"],task["reason"]))
            elif r["revision"] != revision:
                # Revised descriptions never erase a decision or its evidence.
                c.execute("UPDATE tasks SET spec=?,revision=?,updated=? WHERE id=?",(payload,revision,stamp(),task["id"]))
    return len(tasks)

def seed(path):
    if path.stat().st_size>1_000_000:
        raise ValueError("seed too large")
    return ingest(json.loads(path.read_text(encoding="utf-8-sig")))

def mark(id,state,evidence):
    if not evidence or len(evidence)>1200 or state not in STATES:
        raise ValueError("explicit result and evidence required")
    with db() as c:
        row=c.execute("SELECT state,evidence FROM tasks WHERE id=?",(id,)).fetchone()
        if row is None:
            raise KeyError(id)
        if (row["state"],row["evidence"])==(state,evidence):
            return False
        c.execute("UPDATE tasks SET state=?,evidence=?,updated=? WHERE id=?",(state,evidence,stamp(),id))
        c.execute("INSERT INTO history(id,at,state,evidence) VALUES(?,?,?,?)",(id,stamp(),state,evidence))
    return True

def worklist():
    with db() as c:
        records=[]
        for row in c.execute("SELECT * FROM tasks"):
            item=json.loads(row["spec"])
            item.update(state=row["state"],evidence=row["evidence"],updated=row["updated"])
            records.append(item)
    states={item["id"]:item["state"] for item in records}
    for item in records:
        item["eligible"]=item["state"]=="READY" and all(states.get(k)=="DONE" for k in item["depends"])
    records.sort(key=lambda t:(t["priority"], -t["impact"], t["risk"], t["id"]))
    return records

def refresh_suggestions(brand, roadmap):
    """Import changed local observations once. No external research/requests."""
    if not isinstance(roadmap,dict):
        return 0
    tasks=[]
    current=worklist()
    known={x.get("destination") for x in current if x["site"]==brand and x["state"] not in ("DONE",)}
    for item in roadmap.get("items",[])[:15]:
        try:
            url=public_destination(item["url"],brand)
            if url in known:continue
            action=str(item["action"])[:500]
            reason=str(item["why"])[:300]
            # Do not execute text from websites. Store it as review evidence.
            if not action or not reason:continue
            id="OBS-"+digest(brand+"|"+url+"|"+reason+"|"+action)[:18]
            tasks.append(dict(id=id,site=brand,title="بازبینی تغییر مشاهده‌شده",action=action,acceptance="بازبینی انسانی، تطبیق نسخه و آزمون",sources=["دیدبان:roadmap"],priority=2,impact=3,risk=1,state="READY",reason=reason,depends=[],destination=url))
            known.add(url)
        except (ValueError,TypeError,KeyError):continue
    return ingest(tasks) if tasks else 0

def summary():
    items=worklist()
    counts={state:sum(x["state"]==state for x in items) for state in sorted(STATES)}
    with db() as c:
        campaigns=c.execute("SELECT count(*) FROM campaigns").fetchone()[0]
        events=c.execute("SELECT count(*) FROM event").fetchone()[0]
        changes=c.execute("SELECT count(*) FROM history").fetchone()[0]
        briefs=c.execute("SELECT count(*) FROM briefs").fetchone()[0]
        check=c.execute("PRAGMA quick_check").fetchone()[0]
    import autopilot
    local=autopilot.status(details=False)["counts"]
    return dict(localActions=local,schema=SCHEMA,at=stamp(),tasks=len(items),counts=counts,eligible=sum(t["eligible"] for t in items),acceptancePercent=round(100*counts["DONE"]/max(1,len(items)),1),campaigns=campaigns,testEvents=events,briefs=briefs,history=changes,integrity=check,marketingExternal="BLOCKED",paidCalls=0)

def snapshot(destination):
    """Verified private SQLite backup. The destination must be a new local file."""
    destination=Path(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination.name)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with db() as source:
        target=sqlite3.connect(destination)
        try:
            source.backup(target)
            check=target.execute("PRAGMA integrity_check").fetchone()[0]
            if check!="ok":raise ValueError("backup integrity")
        finally:
            target.close()
    return hashlib.sha256(destination.read_bytes()).hexdigest()

BRANDS={
    "mytel.one":dict(name="مایتل", title="برای برآورد مرکز تماس از ظرفیت واقعی شروع کنید", text="تعداد داخلی، تماس هم‌زمان و نیاز به گزارش صف را مشخص کنید. تجهیزات، راه‌اندازی و اشتراک را جداگانه بپرسید.", cta="بررسی تعرفه و مشاوره", destination="https://mytel.one/pricing/", color="#17394f",accent="#079a87", audience="مدیر فروش یا پشتیبانی دفتر و سازمان"),
    "tehnet.ir":dict(name="تهران نتورک",title="پشتیبانی شبکه متناسب با نیاز دفتر",text="تعداد کاربران، دستگاه‌ها و نوع قطعی یا کندی را مشخص کنید. برای استعلام، محدودهٔ خدمت و زمان پاسخ را جداگانه بپرسید.",cta="مشاهدهٔ خدمات پشتیبانی", destination="https://tehnet.ir/services/network-support-tehran/",color="#173449",accent="#0073aa",audience="مدیر فناوری یا مسئول شبکه سازمان"),
}

def export_campaign(site):
    brand=BRANDS[site]
    url=public_destination(brand["destination"],site)
    key="organic-"+site+"-20261220-v1"
    utm=dict(utm_source="didban",utm_medium="organic",utm_campaign=key)
    payload=dict(version=1,id=key,site=site,brand=brand["name"],audience=brand["audience"],title=brand["title"],copy=brand["text"],cta=brand["cta"],destination=url,tracked=url+"?"+urlencode(utm),channel="organic",budget=0,status="DRAFT",goal="مشاورهٔ واجد شرایط",stop="اگر صفحه یا مسیر تماس قابل استفاده نیست بازبینی شود",calendar=[dict(day=1,channel="website",task="بازبینی مقصد و پیش‌نمایش"),dict(day=3,channel="organic",task="پیش‌نویس پست"),dict(day=7,channel="report",task="مقایسه داده‌های کامل"),dict(day=14,channel="report",task="بازبینی عملکرد"),dict(day=30,channel="report",task="تطبیق سرنخ و درآمد تأییدشده")],video=[dict(seconds="0–4",caption=brand["title"]),dict(seconds="4–10",caption=brand["text"]),dict(seconds="10–15",caption=brand["cta"])])
    encoded=encode(payload)
    with db() as c:
        c.execute("INSERT OR IGNORE INTO campaigns VALUES(?,?,?,?)",(key,site,encoded,stamp()))
        actual=c.execute("SELECT payload FROM campaigns WHERE id=?",(key,)).fetchone()[0]
        if actual!=encoded:raise ValueError("campaign version changed")
    folder=DATA/"Campaigns"/site
    e=html.escape
    atomic(folder/"campaign.json",encoded)
    atomic(folder/"email-draft.html",f'<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><body style="font:16px/1.9 Tahoma;color:#17394f;max-width:620px;margin:24px auto;padding:16px"><h1>{e(brand["title"])}</h1><p>{e(brand["text"])}</p><p><a href="{e(payload["tracked"],quote=True)}">{e(brand["cta"])}</a></p><p>پیش‌نویس داخلی. مسیر لغو اشتراک باید در سرویس ارسال مجاز تنظیم شود.</p></body></html>')
    atomic(folder/"preview.html",f'<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(brand["name"])} | پیش‌نمایش</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#f1f5f9;font:18px/1.9 Tahoma,Arial;color:#17394f}}main{{max-width:800px;margin:24px auto;padding:24px}}article{{background:{brand["color"]};color:#fff;padding:clamp(24px,6vw,65px);border-radius:20px;border-bottom:8px solid {brand["accent"]}}}h1{{line-height:1.55;font-size:clamp(25px,5vw,40px)}}a{{display:inline-block;background:#fff;color:{brand["color"]};border-radius:10px;padding:12px 20px;font-weight:bold;text-decoration:none}}small{{display:block;margin-bottom:12px;color:#d9f1f2}}p{{max-width:570px}}</style><main><article><small>{e(brand["name"])}</small><h1>{e(brand["title"])}</h1><p>{e(brand["text"])}</p><a href="{e(payload["tracked"],quote=True)}">{e(brand["cta"])}</a></article><p>پیش‌نمایش داخلی کمپین ارگانیک • بودجه صفر • انتشار در انتظار بازبینی</p></main></html>')
    return payload

def fixture_event(campaign, stage):
    """Only synthetic QA; financial ledger and real conversions are excluded."""
    if stage not in ("preview","click","request_received","consulted","quote","contract","received"):
        raise ValueError("stage")
    event_id=digest(campaign["id"]+"|fixture|"+stage)
    with db() as c:
        c.execute("INSERT OR IGNORE INTO event VALUES(?,?,?,?,?,1)",(event_id,campaign["site"],campaign["id"],stage,stamp()))
    return event_id

def exchange_import(path, allowed_sites):
    """Manual import of a strictly typed aggregate opportunity. No instructions are executed."""
    if path.stat().st_size>MAX_IMPORT:raise ValueError("size")
    envelope=json.loads(path.read_text("utf-8"))
    if set(envelope)!={"version","site","observations"} or type(envelope["version"]) is not int or envelope["version"]!=1:
        raise ValueError("exchange schema")
    site=envelope["site"]
    if site not in allowed_sites or type(envelope["observations"]) is not list or len(envelope["observations"])>40:raise ValueError("scope")
    data=[]
    for o in envelope["observations"]:
        if set(o)!={"url","impressions","clicks","days"}:raise ValueError("aggregate fields")
        url=public_destination(o["url"],site)
        if not all(type(o[k]) is int for k in ("impressions","clicks","days")) or not 1<=o["days"]<=90 or not 0<=o["clicks"]<=o["impressions"]<=1000000000:raise ValueError("aggregate values")
        id="IMP-"+digest(site+"|"+url+"|"+str(o["days"])+"|"+str(o["impressions"])+"|"+str(o["clicks"]))[:18]
        data.append(dict(id=id,site=site,title="بازبینی ورودی تجمیعی Marketing",action="تطبیق آمار با منبع و صفحه؛ بررسی فرصت کلیک",acceptance="منبع و بازه تأیید و نتیجه بازبینی ثبت شود",sources=["manual-exchange"],priority=2,impact=3,risk=0,state="READY",reason=f"{o['days']} روز، {o['impressions']} نمایش، {o['clicks']} کلیک",depends=[],destination=url))
    h=digest(encode(envelope))
    # Idempotent tasks even if a process stops between commits.
    ingest(list({item["id"]:item for item in data}.values()))
    with db() as c:
        c.execute("INSERT OR IGNORE INTO exchange VALUES(?,?,?,?)",(h,site,stamp(),1))
    return h

def daily_brief(site, day=None):
    """Create one local, source-bound editorial review per active site per Tehran day."""
    day=day or dt.datetime.now(TZ).date().isoformat()
    if dt.date.fromisoformat(day).isoformat()!=day:raise ValueError("day")
    items=[t for t in worklist() if t["site"]==site and t["eligible"] and t.get("destination")]
    with db() as c:
        previous=c.execute("SELECT payload FROM briefs WHERE site=? AND day=?",(site,day)).fetchone()
        if previous is None:
            past={r[0] for r in c.execute("SELECT task FROM briefs WHERE site=? ORDER BY day DESC LIMIT 7",(site,))}
            items=[t for t in items if t["id"] not in past]
            if not items:return None
            t=items[0]
            payload=dict(schema=1,site=site,day=day,task=t["id"],destination=public_destination(t["destination"],site),
                         title=t["title"],action=t["action"],sources=t["sources"],evidence=t["evidence"],acceptance=t["acceptance"],
                         status="REVIEW_REQUIRED",autoPublished=False,paidCalls=0)
            c.execute("INSERT OR IGNORE INTO briefs VALUES(?,?,?,?)",(site,day,t["id"],encode(payload)))
            previous=c.execute("SELECT payload FROM briefs WHERE site=? AND day=?",(site,day)).fetchone()
        payload=json.loads(previous["payload"])
    atomic(DATA/"Briefs"/site/(day+".json"),encode(payload))
    return payload

def report():
    result=summary()
    items=worklist()
    e=html.escape
    table="".join("<tr>"+"".join("<td>"+e(str(z))+"</td>" for z in (x["id"],x["site"],"P"+str(x["priority"]),x["title"],x["state"],x["evidence"],"؛ ".join(x["sources"])))+"</tr>" for x in items)
    atomic(DATA/"latest.json",encode(dict(result,queue=items)))
    atomic(DATA/"index.html",'<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>صف اجرای دیدبان</title><style>body{background:#f4f7fa;color:#17394f;font:15px/1.8 Tahoma;margin:4vw}section{overflow:auto}table{border-collapse:collapse;width:100%;background:white}th,td{padding:10px;border:1px solid #dfe7ed;text-align:start}th{background:#17394f;color:white}td:nth-child(4),td:nth-child(6){min-width:170px}a{color:#065782}</style><h1>صف اجرای دیدبان و Marketing</h1><p>'+e(result["at"])+" • "+str(result["tasks"])+" کار • "+str(result["counts"]["DONE"])+' تأیید شده • '+str(result["eligible"])+' آماده اجرا</p><p>نتایج مالی و ترافیکی در گزارش اصلی‌اند. رویدادهای آزمایشی به آمار فروش وارد نمی‌شوند.</p><p><a href="Campaigns/mytel.one/preview.html">کمپین مایتل</a> · <a href="Campaigns/tehnet.ir/preview.html">کمپین تهران نتورک</a></p><section><table><thead><tr><th>شناسه</th><th>سایت</th><th>اولویت</th><th>کار</th><th>وضعیت</th><th>شاهد</th><th>مبدأ</th></tr></thead><tbody>'+table+'</tbody></table></section></html>')
    return result

def review_cycle():
    """Called by the existing two-hour supervisor. Never triggers an additional crawler."""
    import daily
    active=[d["d"] for d in daily.directory() if d["active"]]
    for site in active:
        refresh_suggestions(site,daily.read("roadmap:"+site,{}))
        daily_brief(site)
    import autopilot
    autopilot.cycle(active)
    return report()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["seed","status","report","cycle","draft","mark","import","backup"])
    parser.add_argument("args",nargs="*")
    p=parser.parse_args()
    args=p.args
    if p.command=="seed":print(seed(Path(args[0])))
    elif p.command=="mark":print(mark(*args))
    elif p.command=="draft":print(encode(export_campaign(args[0])))
    elif p.command=="import":print(exchange_import(Path(args[0]),set(BRANDS)))
    elif p.command=="backup":print(snapshot(Path(args[0])))
    elif p.command=="cycle":print(encode(review_cycle()))
    else:print(encode(report() if p.command=="report" else summary()))

if __name__=="__main__":
    main()

