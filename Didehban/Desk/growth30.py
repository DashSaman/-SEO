"""Local read model and fixed sales review jobs. Never opens a network connection."""
from pathlib import Path
import csv,datetime as dt,hashlib,html,io,json,os,re,sqlite3,sys,time,uuid
from contextlib import contextmanager
import daily as a
import growth_signals as signals

BASE=Path(__file__).resolve().parent
DIR=a.DATA/'Growth30'
SITES=('mytel.one','tehnet.ir')
START=dt.date(2026,12,20)
TZ=dt.timezone(dt.timedelta(hours=3,minutes=30))
CHANNELS=('organic','referral','returning','social','direct','other')
FIELDS='day site channel inquiries qualified consults offers contracts customers receipts refunds delivery_cost acquisition_cost overhead tax proof'.split()
MONEY=FIELDS[9:15]
def stamp(ts):return dt.datetime.fromtimestamp(ts,TZ)
def iso(ts):return stamp(ts).isoformat(timespec='seconds')
def pack(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(s):return hashlib.sha256(s.encode('utf8')).hexdigest()
def atomic(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_name(p.name+'.'+uuid.uuid4().hex+'.tmp')
 with t.open('x',encoding='utf8')as f:
  f.write(s);f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def check(d):
 if d not in SITES:raise ValueError('site')
@contextmanager
def db():
 DIR.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(DIR/'ledger.sqlite3',timeout=6);c.row_factory=sqlite3.Row
 try:
  c.executescript("""PRAGMA journal_mode=WAL;PRAGMA synchronous=FULL;
  CREATE TABLE IF NOT EXISTS jobs(k TEXT PRIMARY KEY,site TEXT,state TEXT,at INTEGER,attempt INTEGER,owner TEXT,error TEXT);
  CREATE TABLE IF NOT EXISTS entries(day TEXT,site TEXT,channel TEXT,proof TEXT UNIQUE,record TEXT,PRIMARY KEY(day,site,channel));
  CREATE TABLE IF NOT EXISTS closed(day TEXT,site TEXT,PRIMARY KEY(day,site));
  CREATE TABLE IF NOT EXISTS expense(proof TEXT PRIMARY KEY,paid INTEGER);
  CREATE TABLE IF NOT EXISTS pause(site TEXT PRIMARY KEY);
  CREATE TABLE IF NOT EXISTS reports(site TEXT,day TEXT,data TEXT,PRIMARY KEY(site,day));
  CREATE TABLE IF NOT EXISTS history(k TEXT PRIMARY KEY,data TEXT);
  CREATE TABLE IF NOT EXISTS policy(id TEXT PRIMARY KEY,data TEXT);""")
  with c:yield c
 finally:c.close()
def daycheck(day):
 when=dt.date.fromisoformat(day)
 if when.isoformat()!=day or not START<=when<=stamp(time.time()).date():raise ValueError('date')
def proof(s):
 if not re.fullmatch('[a-f0-9]{64}',s):raise ValueError('evidence digest')
def count(s):
 if not re.fullmatch('0|[1-9][0-9]{0,14}',s):raise ValueError('unsigned integer')
 return int(s)
def ingest(path):
 if path.stat().st_size>1500000:raise ValueError('size')
 with path.open(encoding='utf-8-sig',newline='')as f,db()as c:
  rows=csv.DictReader(f);n=0
  if rows.fieldnames!=FIELDS:raise ValueError('schema')
  c.execute('BEGIN IMMEDIATE')
  for row in rows:
   if None in row or None in row.values():raise ValueError('columns')
   day,d,ch=[row[k]for k in FIELDS[:3]];daycheck(day);check(d);proof(row['proof'])
   if ch not in CHANNELS:raise ValueError('channel')
   for k in FIELDS[3:-1]:row[k]=count(row[k])
   key=(day,d,ch);old=c.execute('SELECT record FROM entries WHERE day=? AND site=? AND channel=?',key).fetchone()
   if old and old[0]==pack(row):continue
   if old or c.execute('SELECT 1 FROM closed WHERE day=? AND site=?',key[:2]).fetchone():raise ValueError('conflict')
   if c.execute('SELECT 1 FROM expense WHERE proof=?',(row['proof'],)).fetchone():raise ValueError('duplicate evidence')
   c.execute('INSERT INTO entries VALUES(?,?,?,?,?)',(*key,row['proof'],pack(row)));n+=1
  return n
def close(day,d):
 daycheck(day);check(d)
 if day>=stamp(time.time()).date().isoformat():raise ValueError('open day')
 with db()as c:
  c.execute('BEGIN IMMEDIATE')
  if c.execute('SELECT count(*) FROM entries WHERE day=? AND site=?',(day,d)).fetchone()[0]!=len(CHANNELS):raise ValueError('incomplete')
  c.execute('INSERT OR IGNORE INTO closed VALUES(?,?)',(day,d))
def subscription(toman,receipt):
 proof(receipt);amount=count(toman)
 if not amount:raise ValueError('amount')
 with db()as c:
  c.execute('BEGIN IMMEDIATE')
  if c.execute('SELECT count(*) FROM expense').fetchone()[0]:raise ValueError('already recorded')
  if c.execute('SELECT 1 FROM entries WHERE proof=?',(receipt,)).fetchone():raise ValueError('duplicate evidence')
  c.execute('INSERT INTO expense VALUES(?,?)',(receipt,amount))
def totals(entries):
 sums={k:sum(r[k]for r in entries)for k in FIELDS[3:-1]}
 sums['balance']=sums['receipts']-sum(sums[k]for k in MONEY[1:])
 return sums
def period(c,d,start,end):
 closed=[r[0]for r in c.execute('SELECT day FROM closed WHERE site=? AND day BETWEEN ? AND ?',(d,start,end))]
 expected=(dt.date.fromisoformat(end)-dt.date.fromisoformat(start)).days+1
 rows=[json.loads(r[0])for r in c.execute('SELECT e.record FROM entries e JOIN closed c USING(site,day) WHERE site=? AND day BETWEEN ? AND ?',(d,start,end))]
 ready=len(closed)==expected and expected>0
 return dict(start=start,end=end,closed=len(closed),expected=expected,totals=totals(rows)if ready else None,channels={ch:totals([r for r in rows if r['channel']==ch])for ch in CHANNELS}if ready else {})
def customer_goal(c,today):
 end=min(today-dt.timedelta(days=1),START+dt.timedelta(days=29))
 expected=max(0,(end-START).days+1)
 by_site={}
 for site in SITES:
  rows=[r[0]for r in c.execute("SELECT e.record FROM entries e JOIN closed c USING(site,day) WHERE site=? AND day BETWEEN ? AND ?",(site,str(START),str(end)))]
  closed=c.execute("SELECT count(*) FROM closed WHERE site=? AND day BETWEEN ? AND ?",(site,str(START),str(end))).fetchone()[0]
  by_site[site]=dict(verifiedDays=closed,expectedDays=expected,customers=sum(json.loads(r)["customers"]for r in rows)if closed else None)
 known=[x["customers"]for x in by_site.values()if x["customers"]is not None]
 return dict(target=5,windowStart=str(START),windowEnd=str(START+dt.timedelta(days=29)),through=str(end)if expected else None,
             verifiedSubtotal=sum(known)if known else None,coverageComplete=expected>0 and all(x["verifiedDays"]==expected for x in by_site.values()),sites=by_site)
def review(c,d,today):
 elapsed=(today-START).days;end=today-dt.timedelta(days=1)
 offset=elapsed//7*7
 out=dict(week=None,focus=None,combined=None,customerGoal=customer_goal(c,today))
 if offset:
  last=START+dt.timedelta(days=offset-1)
  wk=period(c,d,str(last-dt.timedelta(days=6)),str(last));out['week']=wk
  eligible=[(v['balance'],ch)for ch,v in wk['channels'].items()if v['contracts']>=2 and v['balance']>0]
  if eligible and sum(1 for v,_ in eligible if v==max(eligible)[0])==1:out['focus']=max(eligible)[1]
 if elapsed>0:
  last=min(end,START+dt.timedelta(days=29));both=[period(c,s,str(START),str(last))for s in SITES]
  sub=c.execute('SELECT paid FROM expense').fetchone()
  if sub and all(x['totals']for x in both):
   total=sum(x['totals']['balance']for x in both)
   out['combined']=dict(through=str(last),paid=sub[0],before=total,net=total-sub[0],multipleAfterCost=round((total-sub[0])/sub[0],3))
 return out
def metric(points):
 if not points:return None
 by={str(dt.date.fromisoformat(t)):(int(x),int(y))for t,x,y in points}
 end=dt.date.fromisoformat(max(by))
 def calc(n,shift):
  dates=[str(end-dt.timedelta(days=i+shift))for i in range(n)]
  if not all(t in by for t in dates):return None
  x,y=map(sum,zip(*(by[t]for t in dates)))
  return dict(clicks=x,impressions=y,ctr=round(x*100/y,2)if y else None)
 return dict(through=str(end),windows={str(n):[calc(n,0),calc(n,n)]for n in [1,7,28,90]})
def policy(items):
 # External strings are only fingerprinted. No HTML, commands or roles imported.
 return {digest(x['url'])[:24]:digest(' '.join(str(x.get('item')or '').casefold().split())+'|'+str(x.get('signature','')))for x in items if x.get('ok')and x.get('url','').startswith('https://')}
def policy_delta(old,new):
 return dict(changed=sorted(k for k in old.keys()&new.keys()if old[k]!=new[k]),added=sorted(new.keys()-old.keys()),missing=sorted(old.keys()-new.keys()),effect='review-only')
def load_skill(name):
 if name not in ('conversion-review','search-evidence','policy-review','competitor-diff','weekly-allocation'):raise ValueError('skill')
 idx=json.loads((BASE/'growth-skills.lock').read_text('utf8'))
 p=BASE/'growth-os'/'skills'/name/'SKILL.md'
 if p.is_symlink()or BASE.resolve()not in p.resolve().parents:raise ValueError('scope')
 b=p.read_bytes()
 if hashlib.sha256(b).hexdigest()!=idx[name]['sha256']:raise ValueError('pin')
 return name
def run_skill(name,ctx):
 name=load_skill(name);pl=ctx['pl']
 if name=='search-evidence':return metric(signals.accumulate(ctx['db'],ctx['d'],pl.get('gsc')or {},ctx['today']))
 if name=='competitor-diff':
  z=pl.get('competitors',[]);r={digest(x['url'])[:20]:str(x.get('fingerprint')or '') for x in z if x.get('ok')and x.get('url')}
  return dict(count=len(z),ok=len(r),changed=sum(x.get('changed')is True and bool(x.get('ok'))for x in z),hashes=r,at=max((x.get('at',0)for x in z if x.get('ok')),default=None),oldest=min((x.get('at',0)for x in z if x.get('ok')),default=None))
 if name=='policy-review':
  x=policy(ctx['lib'].get('items',[]));c=ctx['db'];last=c.execute('SELECT data FROM policy ORDER BY rowid DESC LIMIT 1').fetchone()
  delta=policy_delta(json.loads(last[0])if last else x,x)
  if x and (not last or last[0]!=pack(x)):c.execute('INSERT INTO policy VALUES(?,?)',(uuid.uuid4().hex,pack(x)))
  return dict(count=len(x),version=digest(pack(x)),delta=delta,at=ctx['lib'].get('at'))
 if name=='weekly-allocation':return review(ctx['db'],ctx['d'],ctx['today'])
 if name=='conversion-review':
  c,d,t=ctx['db'],ctx['d'],ctx['today'];prev=str(t-dt.timedelta(days=1))
  return dict(yesterday=period(c,d,prev,prev)if t>START else None,entered=c.execute('SELECT count(*) FROM entries WHERE day=? AND site=?',(str(t),d)).fetchone()[0])
def traffic(window,d,day):
 # Only full UTC hours inside each Tehran day. The two boundary half-hours are excluded.
 data=window.get('sites',{}).get(d,{})
 start=int(dt.datetime.combine(day,dt.time(),TZ).timestamp())
 keys=[str(h)for h in range(((start+3599)//3600)*3600,start+86400-3599,3600)]
 valid=[data.get('rows',{}).get(k)for k in keys];seen=[r for r in valid if r is not None]
 return dict(hours=len(seen),expected=len(keys),at=window.get('at'),limited=data.get('limited'),counts=list(map(sum,zip(*seen)))if seen and not data.get('limited')else None)
def brief(d,today,stats,opps,pl):
 plan=json.loads((BASE/'growth-plan.json').read_text('utf8'))[d]
 n=(today-START).days;cycle,reason=signals.choose(d,stats,opps,pl,n);chosen=plan[cycle]
 return dict(path=chosen[0],question=chosen[1],action=chosen[2],sample=chosen[3],source='https://'+d+chosen[0],version=digest(pack(chosen))[:16],reason=reason)
def build(c,d,t,pl,lib,window):
 today=stamp(t).date();n=(today-START).days+1;prev=today-dt.timedelta(days=1)
 ctx=dict(pl=pl,db=c,d=d,today=today,lib=lib)
 data={name:run_skill(name,ctx)for name in ['weekly-allocation','conversion-review','search-evidence','policy-review','competitor-diff']}
 g=data['search-evidence'];comp=data['competitor-diff'];week=data['weekly-allocation'];f=data['conversion-review']
 traffic_y=traffic(window,d,prev);today_v=traffic(window,d,today)
 old=c.execute('SELECT data FROM reports WHERE site=? AND day=?',(d,str(prev))).fetchone()
 old=json.loads(old[0])if old else None
 drift=None if not old else policy_delta(old['skills']['competitor-diff']['hashes'],comp['hashes'])
 src=pl.get('gsc')or {}
 opps=signals.opportunities(d,src) if g and not src.get('partial')and src.get('end')==g['through']and 0<=(today-dt.date.fromisoformat(g['through'])).days<=5 else {}
 current=brief(d,today,week,opps,pl);tomorrow=brief(d,today+dt.timedelta(days=1),week,opps,pl)
 label='روز '+str(n)+' از ۳۰'if 1<=n<=30 else 'پایش پس از دوره'
 q=[label+' • '+str(today)+' • '+d]
 if d=='mytel.one':
  accepted=a.read('growth30:mytel-accepted',{})
  if accepted.get('ok')and 0<=t-accepted.get('at',0)<7200:
   f['accepted_mail']=accepted
   count=sum(x['accepted_mail']for x in accepted['rows'])
   q.append('پایش فرم مایتل از '+accepted['start']+' • '+str(count)+' پذیرش ارسال ایمیل ثبت شد. تحویل به صندوق، مشتری یکتا و دادهٔ قبل از فعال‌سازی مشخص نیست.')
  elif accepted:q.append('آخرین شمارش پذیرش ارسال فرم مایتل تازه یا تأییدشده نیست.')
 if d=='tehnet.ir':
  counts=a.read('growth30:tn-handling',{})
  if counts.get('ok')and 0<=t-counts.get('at',0)<108000:
   h=counts['counts'];f['handling']=counts
   if h['older_24h_open']:
    q.append('اولویت پیگیری • '+str(h['older_24h_open'])+' درخواست خدمات بیش از ۲۴ ساعت باز است. ابتدا سوابق پاسخ تلفنی، آزمایشی بودن و رضایت پیگیری را تطبیق دهید.')
   q.append('۳۰ روز منتهی به '+iso(counts['at'])[:16]+' • درخواست خدمات {service}، باز {open}، پاسخ‌داده‌شده {answered}، بسته {closed}. وضعیت تیکت، فروش یا نبود تماس تلفنی را ثابت نمی‌کند.'.format(**h))
  else:q.append('وضعیت فعلی درخواست‌های خدمات تأیید نشده است.')
 if g:
  x,y=g['windows']['7'];age=(today-dt.date.fromisoformat(g['through'])).days
  q.append('گوگل تا '+g['through']+' • '+str(age)+' روز فاصله'+(' • دادهٔ قدیمی'if age>5 else ''))
  if x and y:q.append('۷ روز اخیر و ۷ روز قبل • کلیک '+str(x['clicks'])+' در برابر '+str(y['clicks'])+' • نمایش '+str(x['impressions'])+' در برابر '+str(y['impressions']))
  x,y=g['windows']['1']
  if x and y:q.append('آخرین روز ثبت‌شده و روز پیش از آن • کلیک '+str(x['clicks'])+' و '+str(y['clicks'])+' • نمایش '+str(x['impressions'])+' و '+str(y['impressions']))
 else:q.append('دادهٔ سرچ کنسول در دسترس نیست.')
 q.append('صفحات رقبا • '+str(comp['ok'])+' از '+str(comp['count'])+' خوانده شد • '+('بخشی از شواهد بیش از ۳۶ ساعت عمر دارد'if not comp['oldest']or t-comp['oldest']>129600 else 'آخرین بررسی '+iso(comp['at'])[:16])+(' • تغییر نسبت به دیروز '+str(len(drift['changed']))if drift else ' • بدون مبنای روز قبل'))
 for label_v,x in [('دیروز',traffic_y),('امروز',today_v)]:
  if x['counts']:
   u=x['counts'];q.append(label_v+' • '+str(x['hours'])+' ساعت کامل • درخواست از ارجاع گوگل '+str(u[1])+'، صفحات تجاری '+str(u[2])+'، صفحهٔ فرم '+str(u[3])+' • بدون تأیید ارسال یا کاربر یکتا')
  else:q.append(label_v+' • تعداد درخواست‌های معتبر در دسترس نیست.')
 features=signals.latest_ai(d,today)
 if features:
  q.append('امکانات مولد گوگل • {start} تا {end} • {impressions} نمایش و {clicks} کلیک. این آمار شمار استناد نیست.'.format(**features))
 q.append('اشاره و استناد هوش مصنوعی • اندازه‌گیری معتبر روزانه موجود نیست.')
 q.append('دلیل انتخاب مسیر • '+current['reason'])
 z=f['yesterday'];tot=z and z['totals']
 if tot:q.append('دیروز • درخواست {inquiries}، واجد شرایط {qualified}، مشاوره {consults}، پیشنهاد {offers}، قرارداد {contracts}، مشتری {customers}، وصول {receipts:,} و ماندهٔ نقدی {balance:,} تومان'.format(**tot))
 else:q.append('سرنخ معتبر، مشتری، وصول و سود دیروز نامشخص است. کانال‌های واردشده امروز '+str(f['entered'])+' از ۶.')
 goal=week['customerGoal']
 if goal['verifiedSubtotal'] is None:
  q.append('هدف ۳۰ روزه هر دو برند • ۵ مشتری واقعی؛ شمار مشتری مستند هنوز نامشخص است.')
 else:
  coverage=sum(x['verifiedDays']for x in goal['sites'].values())
  expected=sum(x['expectedDays']for x in goal['sites'].values())
  q.append('هدف ۳۰ روزه هر دو برند • '+str(goal['verifiedSubtotal'])+' مشتری ثبت‌شده در روزهای تأییدشده از هدف ۵؛ پوشش '+str(coverage)+' از '+str(expected)+' روز-برند. جمع بر پایه شمارش دفتر فروش است و تکرار بین برندها باید کنترل شود.')
 if week['combined']:
  x=week['combined'];q.append('هر دو برند تا '+x['through']+' • ماندهٔ نقدی پس از کسر اشتراک '+format(x['net'],',')+' تومان • نسبت به هزینهٔ واقعی '+str(x['multipleAfterCost'])+' برابر. انتساب علت نیازمند بررسی است.')
 else:q.append('بازده اشتراک هنوز قابل محاسبه نیست. برای محاسبه، روزهای بستهٔ هر دو برند و رسید اشتراک لازم است.')
 if week['focus']:q.append('اولویت این هفته با توجه به ماندهٔ نقدی و قراردادها • '+week['focus'])
 else:q.append('اولویت براساس قصد خرید است. برای جابه‌جایی منابع شواهد کافی نداریم.')
 q+=['اقدام محلی امروز • مقایسهٔ جست‌وجو، رقبا و مسیر فروش و انتخاب پیش‌نویس '+current['path'],current['question'],current['sample'],'گام امروز • '+current['action'],'فردا • '+tomorrow['action']+' '+tomorrow['path']]
 return dict(day=str(today),at=iso(t),site=d,dayNumber=n,customerGoal=goal,skills=data,requestWindows=[traffic_y,today_v],diff=drift,aiCitations=None,googleFeatures=features,opportunities=opps,brief=current,tomorrow=tomorrow,lines=q,release='blocked')
def claim(c,k,d,t):
 c.execute('BEGIN IMMEDIATE')
 if c.execute('SELECT 1 FROM pause WHERE site=?',(d,)).fetchone():return
 r=c.execute('SELECT * FROM jobs WHERE k=?',(k,)).fetchone()
 if r and (r['state']=='done'or r['attempt']>=3 or r['at']+(300 if r['state']=='working' else 60)>t):return
 owner=uuid.uuid4().hex
 c.execute('INSERT OR REPLACE INTO jobs VALUES(?,?,?,?,?,?,?)',(k,d,'working',t,1+r['attempt']if r else 1,owner,''));return owner
def publish_local(c,r):
 d=r['site'];folder=DIR/'Daily'/r['day'];text='\n'.join(r['lines'])
 page='<!doctype html><html dir="rtl" lang="fa"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+d+'</title><style>body{font:16px/2 Tahoma;max-width:760px;margin:4% auto;padding:18px;color:#113749}h1{font-size:23px}p{border-bottom:1px solid #ccdfe2;padding-bottom:8px}a{color:#056859}@media(prefers-color-scheme:dark){body{background:#10232d;color:#eef6fa}a{color:#78eed9}}</style><h1>گزارش رشد و فروش</h1>'+''.join('<p>'+html.escape(s)+'</p>'for s in r['lines'])+'<a href="'+html.escape(r['brief']['source'],quote=True)+'">صفحهٔ منتخب امروز</a></html>'
 atomic(folder/(d+'.json'),pack(r));atomic(folder/(d+'.html'),page)
 if r['dayNumber']>1 and ((r['dayNumber']-1)%7==0 or r['dayNumber']==31):
  atomic(DIR/'Reviews'/(r['day']+'-'+d+'.json'),pack(r['skills']['weekly-allocation']))
 c.execute('INSERT OR REPLACE INTO reports VALUES(?,?,?)',(d,r['day'],pack(r)))
 a.save('growth30:'+d,dict(day=r['day'],at=r['at'],lines=r['lines']))
def cycle(d,t=None):
 check(d);t=int(t or time.time());row=a.project(d)
 if not row['active']or stamp(t).date()<START:return 'paused'
 slot=stamp(t).strftime('%Y-%m-%dT%H');k=d+'|'+slot+'|signals-v1'
 if d=='tehnet.ir':
  with db()as c:
   if c.execute('SELECT 1 FROM pause WHERE site=?',(d,)).fetchone():return 'skip'
  import growth_counts
  growth_counts.refresh()
  snap=a.read(growth_counts.KEY,{})
  if snap:k+='|'+str(snap.get('at',0))
 elif d=='mytel.one':
  import growth_counts
  growth_counts.refresh_mytel()
  snap=a.read(growth_counts.MYTEL_KEY,{})
  if snap:k+='|'+str(snap.get('at',0))
 with db()as c:owner=claim(c,k,d,t)
 if not owner:return 'skip'
 try:
  pl=json.loads(row['payload']);lib=a.read('library',{});traffic_rows=a.read('request-window-v1',{})
  with db()as c:
   c.execute('BEGIN IMMEDIATE')
   if not c.execute("SELECT 1 FROM jobs WHERE k=? AND owner=? AND state='working'",(k,owner)).fetchone():return 'lost'
   if not a.project(d)['active']or c.execute('SELECT 1 FROM pause WHERE site=?',(d,)).fetchone():return 'paused'
   r=build(c,d,t,pl,lib,traffic_rows);publish_local(c,r)
   receipt=dict(id=k,site=d,at=iso(t),skills=list(r['skills']),hash=digest(pack(r)),release='blocked',result='local-report',next=r['tomorrow']['path'])
   c.execute('INSERT INTO history VALUES(?,?)',(k,pack(receipt)))
   atomic(DIR/'Receipts'/r['day']/(digest(k)[:20]+'.json'),pack(receipt))
   c.execute("UPDATE jobs SET state='done' WHERE k=?",(k,))
  return 'done'
 except Exception as e:
  with db()as c:c.execute("UPDATE jobs SET state='error',error=? WHERE k=? AND owner=?",(type(e).__name__,k,owner))
  raise
def snapshot():
 date=str(stamp(time.time()).date());dst=DIR/'Snapshots'/(date+'.sqlite3')
 if dst.exists()and dst.with_suffix('.sha256').exists():return
 dst.parent.mkdir(exist_ok=True,parents=True);tmp=dst.with_suffix('.'+uuid.uuid4().hex+'.tmp')
 with db()as src:
  cp=sqlite3.connect(tmp)
  try:
   src.backup(cp)
   if cp.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('snapshot')
   cp.execute('PRAGMA journal_mode=DELETE')
  finally:cp.close()
 if dst.exists():raise ValueError('incomplete previous snapshot')
 os.replace(tmp,dst)
 atomic(dst.with_suffix('.sha256'),hashlib.sha256(dst.read_bytes()).hexdigest())
def run():
 result={}
 for d in SITES:
  try:
   result[d]=cycle(d)
   if result[d]=='done':a.report(d)
  except Exception as e:
   result[d]=type(e).__name__;a.log(d,'error','گزارش تجاری محلی کامل نشد • '+type(e).__name__)
 if 'done'in result.values():snapshot()
 return result
def main(argv):
 if argv==['run']:print(pack(run()));return
 if argv==['status']:
  with db()as c:print(pack([dict(r)for r in c.execute('SELECT site,state,at,attempt,error FROM jobs ORDER BY at DESC LIMIT 8')]))
  return
 if len(argv)==2 and argv[0]in ('pause','resume'):
  check(argv[1])
  with db()as c:c.execute('INSERT OR IGNORE INTO pause VALUES(?)'if argv[0]=='pause'else'DELETE FROM pause WHERE site=?',(argv[1],))
  return
 if argv==['import']:print(ingest(DIR/'sales.csv'));return
 if len(argv)==3 and argv[0]=='close':close(*argv[1:]);return
 if len(argv)==3 and argv[0]=='subscription':subscription(*argv[1:]);return
 if argv==['self-test']:
  import growth_check
  growth_check.test();return
 raise ValueError('unknown action')
if __name__=='__main__':main(sys.argv[1:])

