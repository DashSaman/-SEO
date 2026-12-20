from daily import *
import publishing as pub
def lookup(d):
 import messenger
 r=project(d);v=json.loads(r['payload'])
 with db() as c:
  records=[dict(z)for z in c.execute("SELECT ts,kind,msg FROM events WHERE d in (?, '*') ORDER BY id DESC LIMIT 70",(d,))]
  dates=[x[0] for x in c.execute('SELECT day FROM reports WHERE d=? ORDER BY day DESC LIMIT 90',(d,))]
  status={x[0]:x[1] for x in c.execute('SELECT id,stage FROM decisions WHERE d=?',(d,))}
 for it in v.get('items',[]):it['stage']=status.get(it['id'],'open')
 feed=read('feed:'+d,{})
 return dict(telegram=messenger.status(),snapshot=read('snapshot',{}),feed=dict(ts=feed.get('ts'),ok=feed.get('ok'),count=len(feed.get('items',[]))),sites=[dict(x,health=read('monitor:'+x['d'],{}),core=x['d'] in ORIG) for x in directory()],d=d,stats=v,workflow=read('workflow',{}),library=read('library',{}),tick=read('tick',{}),logs=records,dates=dates,now=now(),social=pub.setting(d),drafts=pub.drafts(d,v),posts=pub.state(d),rivals=json.loads(r['rivals']),core=d in ORIG)
def rpc(x):
 op=x['op'][4:];d=x.get('site','mytel.one')
 if op=='add':
  site=add_site(x.get('domain',''),x.get('name',''));launch();return {'site':site}
 row=project(d)
 if op=='get':return lookup(d)
 if op=='execution':
  import execution,autopilot
  tasks=[t for t in execution.worklist() if t['site'] in (d,'shared')]
  counts={state:sum(t['state']==state for t in tasks) for state in execution.STATES}
  info=execution.summary()
  return dict(tasks=tasks,counts=counts,at=info['at'],integrity=info['integrity'],localActions=autopilot.status(d))
 if op=='catalog':return dict(system=read('review-status',{}) if d in ORIG else {},manager=read('review:'+d,{}),roadmap=read('roadmap:'+d,{}),audit=read('catalog:'+d,{}),failure=read('catalog-error:'+d,{}),maintenance=read('maintenance',{}))
 if op in ('agentJob','agentList'):
  import agent_jobs as jobs
  if op=='agentJob':
   try:return dict(id=jobs.submit(x.get('text'),site=d)[:6])
   except ValueError as e:raise RuntimeError(str(e))
  return jobs.listing(d)
 if op=='portable':
  import portable
  result=portable.bundle()
  log('*','backup','بستهٔ انتقال پنل با مجوزهای خاموش ساخته شد.')
  return dict(archive=base64.b64encode(result).decode('ascii'),day=day())
 if op=='report':
  date=dt.date.fromisoformat(x['day']).isoformat()
  with db() as c:r=c.execute('SELECT content FROM reports WHERE d=? AND day=?',(d,date)).fetchone()
  if not r:raise RuntimeError('این گزارش در دسترس نیست.')
  return json.loads(r[0])
 if op=='stage':
  if x['stage'] not in ('open','review','later') or x['id'] not in {a['id']for a in json.loads(row['payload']).get('items',[])}:raise ValueError()
  with db() as c:c.execute('INSERT OR REPLACE INTO decisions VALUES(?,?,?)',(d,x['id'],x['stage']))
  log(d,'task','تصمیم بررسی محلی ثبت شد • '+x['id'])
 elif op=='rival':
  add_rival(d,x.get('url',''),x.get('target',''));launch()
 elif op=='removeRival':
  old=json.loads(row['rivals']);new=[i for i in old if i['url']!=x.get('url')]
  if len(old)==len(new):raise ValueError()
  with db() as c:c.execute('UPDATE projects SET rivals=?,due=0 WHERE d=?',(enc(new),d))
  log(d,'compare','نشانی از پایش رقیب خارج شد. سابقه باقی ماند.');launch()
 elif op=='pause':
  active=int(x.get('active') is True)
  with db() as c:c.execute('UPDATE projects SET active=? WHERE d=?',(active,d))
  log(d,'project','ادامهٔ تحلیل' if active else 'مکث تحلیل و انتشار این پنل')
  if active:launch()
 elif op=='refresh':
  if not row['active']:raise RuntimeError('ابتدا پایش سایت را فعال کنید.')
  if row['lease']>=now():raise RuntimeError('در حال بررسی است.')
  when=read('requested:'+d,0)
  if now()-when<900:raise RuntimeError('بین دو درخواست دستی ۱۵ دقیقه فاصله لازم است.')
  save('requested:'+d,now())
  with db() as c:c.execute('UPDATE projects SET due=0 WHERE d=?',(d,))
  log(d,'queue','بازبینی دستی در صف قرار گرفت.');launch()
 elif op=='gsc':
  raw=base64.b64decode(x['file'],validate=True)
  if len(raw)>5500000:raise ValueError()
  try:stats=from_zip(d,io.BytesIO(raw))
  except Exception:raise RuntimeError('فایل باید ZIP خروجی وب ۲۸ روزهٔ همین سایت با جدول روزها، صفحات و عبارت‌ها به زبان انگلیسی باشد.')
  if row['lease']>=now():raise RuntimeError('پس از پایان تحلیل، فایل را وارد کنید.')
  p=json.loads(row['payload']);old=p.get('gsc')
  if old and old['end']>stats['end']:raise RuntimeError('فایل قدیمی‌تر از دادهٔ فعلی است.')
  p.update(gsc=stats,moves=reduce_topics(stats,old))
  p['kw']=keywords(d,p.get('pages',[]),stats);p['items']=proposals(d,p.get('pages',[]),p.get('broken',[]),p['kw'],p.get('competitors',[]))
  if p.get('epoch'):learning.discover(d,p,json.loads(row['payload']))
  with db() as c:c.execute('UPDATE projects SET payload=? WHERE d=?',(enc(p),d))
  log(d,'google','گزارش گوگل وارد شد • '+stats['end'])
 elif op=='connect':pub.connect(d,x.get('key','').strip(),clean(x.get('profile'),90))
 elif op=='botConnect':
  import messenger
  messenger.connect(x.get('token','').strip())
 elif op=='botDisconnect':
  import messenger
  messenger.disconnect()
 elif op=='switch':pub.toggle(d,x.get('enabled') is True,x.get('networks',[]),x.get('news') is True)
 elif op=='campaign':pub.add_campaign(d,x)
 elif op=='preview':
  p=next(y for y in pub.drafts(d,json.loads(row['payload'])) if y['id']==x['id'])
  return dict(image=base64.b64encode(pub.image_bytes(d,p)).decode())
 else:raise ValueError()
 if op not in ('refresh','rival','removeRival'):report(d)
 return dict(ok=True)

