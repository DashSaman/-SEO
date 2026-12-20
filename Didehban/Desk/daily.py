"""Independent, local SEO jobs. Website access is GET only. Publication is a separate opt-in queue."""
from compare import *
from contextlib import contextmanager
import sqlite3,os,sys,datetime as dt,threading,base64,shutil,tempfile
import n8n_local
import learning
DATA=Path(os.environ.get('PERSIAN_DESK_TEST_DATA',HOME/'Data'))
DATA.mkdir(exist_ok=True,parents=True)
DB=DATA/'daily.sqlite3';HISTORY=DATA/'Reports'
def now():return int(time.time())
def day(ts=None):return dt.datetime.fromtimestamp(ts or time.time()).date().isoformat()
def enc(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
@contextmanager
def db():
 c=sqlite3.connect(DB,timeout=15);c.row_factory=sqlite3.Row
 try:
  with c:yield c
 finally:c.close()
def init():
 with db() as c:
  c.executescript('''CREATE TABLE IF NOT EXISTS projects(d TEXT PRIMARY KEY, label TEXT, active INTEGER, created INTEGER, due INTEGER, lease INTEGER DEFAULT 0, rivals TEXT, payload TEXT DEFAULT '{}', error TEXT DEFAULT '',last INTEGER DEFAULT 0);
  CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY,d TEXT,ts INTEGER,kind TEXT,msg TEXT);
  CREATE TABLE IF NOT EXISTS reports(d TEXT,day TEXT,content TEXT,PRIMARY KEY(d,day));
  CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY,v TEXT);
  CREATE TABLE IF NOT EXISTS decisions(d TEXT,id TEXT,stage TEXT,PRIMARY KEY(d,id));
  CREATE TABLE IF NOT EXISTS posts(d TEXT,id TEXT,network TEXT,state TEXT,created INTEGER,details TEXT,PRIMARY KEY(d,id,network));''')
  for d,v in BASE.items():c.execute('INSERT OR IGNORE INTO projects(d,label,active,created,due,rivals) VALUES(?,?,0,?,0,?)',(d,v['name'],now(),enc(competitors(d))))
def read(k,default=None):
 with db() as c:r=c.execute('SELECT v FROM kv WHERE k=?',(k,)).fetchone()
 return json.loads(r[0]) if r else default
def save(k,v):
 with db() as c:c.execute('INSERT OR REPLACE INTO kv VALUES(?,?)',(k,enc(v)))
def log(d,kind,msg):
 with db() as c:c.execute('INSERT INTO events(d,ts,kind,msg)VALUES(?,?,?,?)',(d,now(),kind,clean(msg,460)))
def project(d):
 with db() as c:r=c.execute('SELECT * FROM projects WHERE d=?',(d,)).fetchone()
 if not r:raise RuntimeError('سایت در فهرست نیست.')
 return dict(r)
def directory():
 with db() as c:return [dict(r) for r in c.execute('SELECT d,label,active,created,due,lease,error,last FROM projects ORDER BY created,rowid')]
def add_site(url,name=''):
 try:
  d,path=split(url)
  if path!='/':raise ValueError()
  addresses(d)
 except Exception:raise RuntimeError('فقط دامنهٔ عمومی معتبر وارد کنید. نشانی داخلی، پورت و مسیر پذیرفته نمی‌شود.')
 if any(allowed_host(i['d'],d) for i in directory()):raise RuntimeError('این سایت قبلاً ثبت شده است.')
 with db() as c:c.execute('INSERT INTO projects(d,label,active,created,due,rivals)VALUES(?,?,1,?,0,?)',(d,clean(name,55) or d,now(),'[]'))
 log(d,'project','سایت جدید ثبت شد. کشف خودکار صفحه‌ها در صف است.');return d
def add_rival(d,url,target):
 try:
  u=canonical(url);h,_=split(u);addresses(h)
  dest=canonical(target or 'https://'+d+'/')
  if allowed_host(h,d) or not allowed_host(split(dest)[0],d):raise ValueError()
 except Exception:raise RuntimeError('نشانی عمومی رقیب و صفحهٔ مرتبط همین سایت را وارد کنید.')
 row=project(d);r=json.loads(row['rivals'])
 if len(r)>=24 or any(x['url']==u for x in r):raise RuntimeError('نشانی تکراری است یا ظرفیت ۲۴ صفحه تکمیل شده است.')
 r.append(dict(name=h,url=u,target=dest))
 with db() as c:c.execute('UPDATE projects SET rivals=?,due=0 WHERE d=?',(enc(r),d))
 log(d,'compare','نشانی رقیب ثبت شد • '+h)
def own_sample(d,prev):
 reader=Reader();root=reader.page('https://'+d+'/')
 if root['status']!=200:raise RuntimeError('پاسخ صفحهٔ اصلی HTTP '+str(root['status']))
 choices=reader.sitemap(root['url'])
 choices=list(dict.fromkeys(u for u in root['links'][:12]+choices+root['links'] if u.rstrip('/')!=root['url'].rstrip('/')))
 offset=prev.get('cursor',0)%max(1,len(choices));picks=(choices[offset:]+choices[:offset])[:18]
 rows=[root];bad=[];unread=0;stamp=now()
 for u in picks:
  try:
   p=reader.page(u);rows.append(p)
   if p['status']==404:bad.append(dict(url=u,**{'from':root['url'] if u in root['links'] else 'Sitemap'}))
  except Exception:unread+=1
  if time.time()-stamp>125:break
 for r in rows:r.pop('links',None)
 return dict(pages=rows,source='نمونهٔ گردشی',stamp=day(),epoch=stamp,found=len(choices)+1,broken=bad,unread=unread,cursor=(offset+len(rows)-1+unread)%max(1,len(choices)))
def diff_pages(prev,new):
 old={p['url']:p for p in prev};changes=[]
 for p in new:
  u=p['url']
  if u not in old:continue
  for k in ('title','h1','desc','issues','status'):
   if old[u].get(k)!=p.get(k):changes.append(dict(url=u,field=k,before=old[u].get(k),after=p.get(k)))
 return changes[:120]
def reduce_topics(gsc,prev):
 if not prev or not gsc or gsc['end']==prev['end'] or gsc.get('partial')!=prev.get('partial'):return []
 b={norm(i['q']):i for i in prev['queries']};moves=[]
 for q in gsc['queries']:
  i=b.get(norm(q['q']))
  if i and i['imp']>=5 and q['imp']>=5:moves.append(dict(q=q['q'],clicks=q['clicks']-i['clicks'],position=round(i['pos']-q['pos'],2),before=prev['end'],after=gsc['end']))
 return sorted(moves,key=lambda m:-abs(m['clicks']))[:25]
def update_site(d,up,seed=None):
 row=project(d);prev=json.loads(row['payload'])
 with db() as c:
  if not c.execute('UPDATE projects SET lease=? WHERE d=? AND active=1 AND lease<? AND due<=?',(now()+1050,d,now(),now())).rowcount:return False
 log(d,'start','شروع بازبینی مستقل')
 try:
  src=None;notice=''
  origin=public_monitor_root(d,up)
  if origin:
   try:
    src=growth(d,origin)
    if not up and src['epoch']<1797764400:src=None;raise ValueError('pre-release sample')
    if now()-src['epoch']>36*3600:notice='خزش SiteOne قدیمی است. این نوبت از نمونهٔ زنده استفاده شد.';src=None
   except Exception:notice='گزارش SiteOne در دسترس نبود. نمونهٔ محدود بررسی شد.'
  if not src:src=own_sample(d,prev)
  pages=src.pop('pages')
  # Retain page-level evidence only while the upstream crawl predates the verified release.
  overlay=read('verified-pages:'+d,{})
  if overlay and src.get('epoch',0)<overlay['at']:
   for page in pages:
    if page['url']in overlay['h1']:
     page['h1']=overlay['h1'][page['url']];page['verified_live']=overlay['at']
     page['issues']=[issue for issue in page['issues']if 'H1'not in issue]
   src['broken']=[x for x in src['broken'] if [x.get('from'),x.get('url')]not in overlay['resolved']]
  log(d,'crawl',f"{src['source']} • اطلاعات {len(pages)} صفحه و {len(src['broken'])} نشانی ۴۰۴ دریافت شد.")
  gsc=latest_gsc(d,prev.get('gsc'),up)
  log(d,'google',('آخرین بازهٔ معتبر تا '+gsc['end']) if gsc else 'گزارش معتبر گوگل در دسترس نیست.')
  competitors_now=json.loads(row['rivals'])
  if seed:
   active=json.loads((seed/(d+'.comp.json')).read_text(encoding='utf8'));assert [a['url']for a in active]==[a['url']for a in competitors_now]
  else:active=compare_all(competitors_now)
  rivals=diffs(active,pages,prev.get('competitors',[]))
  kw=keywords(d,pages,gsc);items=proposals(d,pages,src['broken'],kw,rivals)
  changes=diff_pages(prev.get('pages',[]),pages)
  compare_n=sum(x['ok'] for x in rivals);new=sum(x.get('changed') is True for x in rivals)
  moves=reduce_topics(gsc,prev.get('gsc')) or (prev.get('moves',[]) if gsc and prev.get('gsc',{} ) and gsc['end']==prev['gsc']['end'] else [])
  log(d,'compare',f'رقبا • {compare_n} خوانده شد، {len(rivals)-compare_n} ناموفق، {new} تغییر قابل مقایسه.')
  log(d,'keywords',f'نقشهٔ {len(kw)} عبارت به‌روز شد. برای {sum(bool(k["url"])for k in kw)} مورد مقصد مشخص یا پیشنهاد شد.')
  pl=dict(src,pages=pages,competitors=rivals,kw=kw,gsc=gsc,items=items,moves=moves,changes=changes,notice=notice)
  learning.discover(d,pl,prev)
  log(d,'draft',f'{len(items)} مورد بررسی و {len(pl["briefs"])} طرح محتوا آماده شد. تغییر سایت زنده صفر.')
  with db() as c:
   c.execute('UPDATE projects SET payload=?,last=?,due=?,lease=0,error=? WHERE d=?',(enc(pl),now(),now()+86400,'',d))
  log(d,'done','تحلیل روزانه ثبت شد. تغییرات قابل مشاهده در نمونه • '+str(len(changes)))
  return True
 except Exception as e:
  err=str(e)[:95] if isinstance(e,RuntimeError) else short_error(e)
  with db() as c:c.execute('UPDATE projects SET error=?,lease=0,due=? WHERE d=?',(err,now()+3600,d))
  log(d,'error',err+' • آخرین دادهٔ سالم حفظ شد.');return False
def knowledge_job(seed=None):
 stamp=now();old=read('library',{});prev={v['url']:v for v in old.get('items',[])}
 due={url for _,url in DOCS if prev.get(url,{}).get('next',0)<=stamp}
 if seed:items=json.loads((seed/'knowledge.json').read_text(encoding='utf8'))
 else:
  fresh={x['url']:x for x in knowledge(due)}
  items=[fresh[url]if url in fresh else prev[url]for _,url in DOCS]
 for x in items:
  if not seed and x['url']not in due:continue
  p=prev.get(x['url'],{})
  comparable=bool(p.get('signature')and x['ok']and p.get('scheme')==x.get('scheme'))
  x['changed']=p['signature']!=x.get('signature') if comparable else None
  if not x['ok']and p:
   for k in ('item','link','signature','checked','scheme','published','last_change'):
    if k in p:x[k]=p[k]
  if x['ok']:x['checked']=stamp
  x['next']=stamp+(86400 if x['ok']else 21600)
  if x.get('changed'):
   x['was']=p.get('item','');x['last_change']=stamp
  elif p.get('last_change'):x['last_change']=p['last_change']
 save('library',dict(at=stamp,items=items,next_check=min((v['next']for v in items),default=stamp+21600)))
 log('*','knowledge',f"از {len(items)} منبع رسمی {sum(x['ok'] for x in items)} منبع قابل خواندن است. تغییر متن برای بررسی {sum(x['changed'] is True and x.get('checked')==stamp for x in items)} مورد. اجرای خودکار کد خارجی غیرفعال است.")
def social(d,pl,send=False):
 import publishing
 if send:publishing.sync_feed(d)
 return publishing.prepare(d,pl,send)
def report(d):
 import publishing
 started=time.time_ns()
 row=project(d);pl=json.loads(row['payload']);g=pl.get('gsc') or {}
 feed=read('feed:'+d,{})
 reserved={r['id'] for r in publishing.state(d)}
 queued=[{k:x[k] for k in ('title','url','source')} for x in publishing.drafts(d,pl) if x['id'] not in reserved]
 with db() as c:
  events=[dict(x)for x in c.execute("SELECT ts,kind,msg FROM events WHERE d in (?, '*') AND ts>=? ORDER BY ts,id",(d,int(dt.datetime.combine(dt.date.today(),dt.time()).timestamp())))]
  posts=[dict(x) for x in c.execute('SELECT network,state,details,created FROM posts WHERE d=? ORDER BY created DESC',(d,))]
  for p in posts:
   x=json.loads(p.pop('details'));p.update(title=x.get('title'),url=x.get('permalink'),published=x.get('published'),source=x.get('url'))
  posts=[p for p in posts if day(p['created'])==day() or (p['published'] and day(p['published'])==day())]
  data=dict(day=day(),domain=d,generated=now(),analysis=row['last'],error=row['error'],source=pl.get('source'),pages=len(pl.get('pages',[])),found=pl.get('found'),competitors=[{k:v.get(k) for k in ('name','url','topic','target','ok','changed','gap','error','at')} for v in pl.get('competitors',[])],keywords=len(pl.get('kw',[])),terms=pl.get('kw',[])[:20],gsc={k:g.get(k)for k in ('start','end','clicks','impressions','position','source','partial')},items=pl.get('items',[])[:30],changes=pl.get('changes',[]),events=events,posts=posts,production_edits=0,library=read('library'),workflow=read('workflow'))
  data['catalog']={k:v for k,v in read('catalog:'+d,{}).items()if k!='rows'}
  data['maintenance']=read('maintenance',{})
  data['managed_edits']=read('live:'+d+':'+day(),[])
  data['manager']=read('review:'+d,{})
  data['opportunities']=read('roadmap:'+d,{}).get('items',[])[:20]
  data.update(ai=pl.get('ai'),briefs=pl.get('briefs',[]),topics=pl.get('topics',[]),moves=pl.get('moves',[]),review=[dict(i) for i in c.execute('SELECT id,stage FROM decisions WHERE d=?',(d,))],health=read('monitor:'+d,{}))
  data.update(snapshot=read('snapshot',{}),queued=queued,feed=dict(ok=feed.get('ok'),checked=feed.get('ts'),count=len(feed.get('items',[]))),delivery=publishing.setting(d))
  import progress
  try:data['progress']=progress.compose(d,data,pl,c)
  except Exception as e:
   log(d,'error','خطای پردازش گزارش پیشرفت • '+type(e).__name__)
  data['revision']=str(started)
  c.execute('BEGIN IMMEDIATE')
  existing=c.execute('SELECT content FROM reports WHERE d=? AND day=?',(d,data['day'])).fetchone()
  if existing and int(json.loads(existing[0]).get('revision',0))>started:return json.loads(existing[0])
  root=(DATA if os.environ.get('PERSIAN_DESK_TEST_DATA') else HOME.parent)/'Daily-Progress'
  if data.get('progress'):
   try:
    q=data['progress']
    if q['gap']:
     history=[z for z in q['history'] if z<data['day']]
     q['missed']=[(dt.date.fromisoformat(max(history))+dt.timedelta(days=i)).isoformat() for i in range(1,min(91,(dt.date.fromisoformat(data['day'])-dt.date.fromisoformat(max(history))).days))] if history else []
     progress.delayed(root,d,history,data['day'],data['generated'])
    progress.export(data,root)
   except Exception as e:
    c.execute('INSERT INTO events(ts,d,kind,msg) VALUES(?,?,?,?)',(now(),d,'error','خطای خروجی پیشرفت • '+type(e).__name__))
  c.execute('INSERT OR REPLACE INTO reports VALUES(?,?,?)',(d,data['day'],enc(data)))
  dest=HISTORY/d;dest.mkdir(exist_ok=True,parents=True)
  export=dest/(data['day']+'.json')
  progress.atomic(export,json.dumps(data,ensure_ascii=False,indent=2).encode('utf8'))
  from readable import render
  progress.atomic(export.with_suffix('.html'),render(data,row['label']).encode('utf8'))
 return data
def public_monitor_root(d,up):
 # This source is read-only. Availability must never enable n8n, private APIs or delivery.
 if d not in ORIG or os.environ.get('PERSIAN_DESK_TEST_DATA'):return None
 if up:return ROOT
 try:
  import subprocess
  running=subprocess.check_output(['wsl.exe','--list','--running','--quiet'],timeout=5,creationflags=subprocess.CREATE_NO_WINDOW,stderr=subprocess.DEVNULL).decode('utf-16le',errors='ignore').split()
  if 'Ubuntu-24.04-Growth' not in running:return None
  public=Path(r'\\wsl.localhost\Ubuntu-24.04-Growth\opt\growth-os\state')
  if not public_snapshot_ok(small(public/'visibility/summary.json'),d,now()):return None
  return public
 except (OSError,ValueError,TypeError,KeyError,AttributeError,subprocess.SubprocessError):return None
def public_snapshot_ok(record,d,current):
 try:
  site=record['sites'][ORIG[d]]
  if site['domain']!=d or type(site['home']) is not int or site['home']!=200:return False
  for value in (record['time'],site['observed']):
   t=dt.datetime.fromisoformat(value)
   if t.tzinfo is None or not 0<=current-t.timestamp()<=2400:return False
  return True
 except (OSError,TypeError,ValueError,KeyError,AttributeError):return False
def heartbeat(d,up):
 t=read('monitor:'+d,{})
 if now()-t.get('ts',0)<720:return
 try:
  origin=public_monitor_root(d,up)
  if origin:
   files=origin/'sites'/ORIG[d]/'baselines'
   b=small(max(files.glob('*.json')));stamp=int(dt.datetime.fromisoformat(b['collected_at']).timestamp())
   if b['site_id']!=ORIG[d] or now()-stamp>2400:raise ValueError()
   data=dict(http=b['root'].get('status'),ts=now(),observed=stamp,method='Growth OS' if up else 'Growth OS • بازیابی')
   try:
    summary=small(origin/'visibility/summary.json')['sites'][ORIG[d]]['checks']
    if now()-summary['epoch']<8*3600:data['sample']=summary
   except Exception:pass
  else:
   p=Reader().page('https://'+d+'/');data=dict(http=p['status'],ts=now(),observed=now(),method='GET')
   if p.get('bots'):data['sample']=dict(epoch=now(),pages=[dict(path='/',bots=p['bots'],status=p['status'])])
 except Exception as e:
  data=dict(http=None,ts=now(),observed=None,method='نامعلوم',error=short_error(e))
  if d in ORIG:
   try:
    p=Reader().page('https://'+d+'/');data=dict(http=p['status'],ts=now(),observed=now(),method='GET')
   except Exception:pass
 if t.get('http')!=data['http'] or not t:log(d,'monitor','وضعیت پایش • '+str(data.get('http') or 'نامشخص'))
 save('monitor:'+d,data)
def snapshot(export_folder=None):
 # Export only public analysis and local editorial state. Restores cannot resume publishing.
 stamp=day();folder=export_folder or DATA/'Snapshots';folder.mkdir(exist_ok=True)
 final=folder/('didban-'+stamp+'.sqlite3')
 old=read('snapshot',{})
 if not export_folder and old.get('day')==stamp and old.get('ok') and final.exists():return old
 temp=folder/('pending-'+str(os.getpid())+'.tmp')
 try:
  if temp.exists():temp.unlink()
  with db() as src:
   src.execute('BEGIN')
   dst=sqlite3.connect(temp)
   try:
    for tbl in ('projects','events','reports','decisions','posts','kv'):
     dst.execute(src.execute('SELECT sql FROM sqlite_master WHERE type=? AND name=?',('table',tbl)).fetchone()[0])
     q='SELECT * FROM '+tbl
     if tbl=='kv':q+=" WHERE k NOT LIKE 'private:%' AND k NOT LIKE 'bind:%' AND k<>'snapshot'"
     rows=src.execute(q)
     dst.executemany('INSERT INTO '+tbl+' VALUES('+','.join('?'*len(rows.description))+')',rows)
     if dst.execute('SELECT count(*) FROM '+tbl).fetchone()[0]!=src.execute('SELECT count(*) FROM ('+q+')').fetchone()[0]:raise ValueError('copy')
    dst.execute('UPDATE projects SET lease=0')
    if export_folder:dst.execute('UPDATE projects SET active=0')
    dst.commit()
   finally:dst.close()
  check=sqlite3.connect(temp.as_uri()+'?mode=ro',uri=True)
  try:
   if check.execute('PRAGMA integrity_check').fetchall()!=[('ok',)] or check.execute("SELECT count(*) FROM kv WHERE k LIKE 'private:%' OR k LIKE 'bind:%'").fetchone()[0]:raise ValueError('integrity')
   count=check.execute('SELECT count(*) FROM reports').fetchone()[0]
  finally:check.close()
  digest=hashlib.sha256(temp.read_bytes()).hexdigest();os.replace(temp,final)
  info=dict(ok=True,day=stamp,ts=now(),file=final.name,sha256=digest,reports=count)
  if export_folder:return info
  final.with_suffix('.sha256').write_text(digest+'  '+final.name+'\n',encoding='ascii')
  for obsolete in sorted(folder.glob('didban-????-??-??.sqlite3'),reverse=True)[7:]:
   if re.fullmatch(r'didban-\d{4}-\d{2}-\d{2}\.sqlite3',obsolete.name) and not obsolete.is_symlink():
    obsolete.unlink();obsolete.with_suffix('.sha256').unlink(missing_ok=True)
  save('snapshot',info);log('*','backup','نسخهٔ روزانهٔ پنل ذخیره و کنترل شد. کلید و مجوز انتشار در آن نیست.');return info
 except Exception as e:
  if export_folder:raise RuntimeError('تهیهٔ نسخهٔ انتقال ممکن نشد.') from None
  info=dict(ok=False,day=stamp,ts=now(),reason=type(e).__name__);save('snapshot',info)
  if old.get('day')!=stamp or old.get('ok'):log('*','backup','ذخیره یا کنترل نسخهٔ پنل ناموفق بود. فضای دیسک را بررسی کنید.')
  return info
 finally:
  if temp.exists():temp.unlink()
def tick(seed=None):
 init()
 if os.name=='nt':
  import msvcrt
  lock=(DATA/'worker.lock').open('a+b');lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
 infra=infra_status();up=infra=='ready';save('tick',dict(start=now(),up=up,infra=infra))
 active=[i for i in directory()if i['active']]
 if not active:
  save('tick',dict(start=read('tick')['start'],finished=now(),up=up,infra=infra));return
 lib=read('library',{})
 if now()>=lib.get('next_check',lib.get('at',0)+86400):
  try:knowledge_job(seed)
  except Exception as ex:log('*','knowledge','خواندن منابع کامل نشد. ادامهٔ پایش مستقل است. '+type(ex).__name__)
 for row in active:
  d=row['d']
  try:
   heartbeat(d,up)
   if row['due']<=now():update_site(d,up,seed)
   r=project(d);pl=json.loads(r['payload'])
   if r['active'] and pl:
    try:social(d,pl,True)
    except Exception as e:log(d,'error','توقف انتشار • '+type(e).__name__)
   report(d)
  except Exception as e:log(d,'error','در اجرای نوبت خطا ثبت شد • '+type(e).__name__)
 previous=read('workflow',{})
 if now()-previous.get('at',0)>(86400 if previous.get('ok') else 21600):
  counters=[]
  for row in active:
   r=project(row['d']);p=json.loads(r['payload']);g=p.get('gsc') or {}
   counters.append(dict(error=r['error'] or not p,urgent=sum(x['priority']==1 for x in p.get('items',[])),changed=sum(x.get('changed')is True for x in p.get('competitors',[])),fresh=bool(g.get('end') and (dt.date.today()-dt.date.fromisoformat(g['end'])).days<=5)))
  aggregate=n8n_local.aggregate(counters)
  if up:
   result=n8n_local.execute(aggregate)
   if not result.get('ok'):
    failure=result.get('error','unavailable')
    result=n8n_local.local_decision(aggregate);result['fallbackReason']=failure
  else:
   result=n8n_local.local_decision(aggregate);result['fallbackReason']='WSL unavailable'
  result['at']=now();save('workflow',result)
  log('*','workflow',('n8n' if result.get('engine')=='n8n' else 'تصمیم محلی')+' • '+({'restore':'بررسی دسترسی','review':'بازبینی فوری','verify':'تغییر رقبا','measure':'نیاز به داده','monitor':'ادامه پایش'}.get(result.get('decision'),'در دسترس نبود. پایش مستقل ادامه دارد.')))
  for s in active:report(s['d'])
 last_copy=read('snapshot',{})
 if snapshot()!=last_copy:
  for s in active:report(s['d'])
 try:
  import growth30
  growth30.run()
 except Exception as e:log('*','error','گزارش محلی رشد • '+type(e).__name__)
 save('tick',dict(start=read('tick')['start'],finished=now(),up=up,infra=infra))
def launch():
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):return
 subprocess.Popen([sys.executable,'-B',str(HOME/'daily.py'),'--tick'],cwd=HOME,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
if __name__=='__main__' and '--tick' in sys.argv:tick()

