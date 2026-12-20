"""Local read model for the dashboard. No publishing or host credentials."""
import csv,datetime as dt,html,io,json,os,re,subprocess,tempfile,time
from pathlib import Path
from functools import lru_cache

LABEL={'ok':'سالم و آزموده','partial':'ناقص','fail':'خراب','unknown':'آزمون‌نشده','blocked':'مسدود به علت دسترسی','off':'غیرفعال عمدی','na':'نامرتبط','expired':'شاهد منقضی'}
@lru_cache(maxsize=2)
def schedule(bucket):
 if os.name!='nt' or os.environ.get('PERSIAN_DESK_TEST_DATA'):return {}
 cmd=r"""$ErrorActionPreference='Stop'; $s=New-Object -ComObject Schedule.Service; $s.Connect(); foreach($i in $s.GetFolder('\').GetTasks(0)){if($i.Name -like 'Didban-*' -and $i.Enabled){ $i.Name+'|'+([DateTimeOffset]$i.NextRunTime).ToUnixTimeSeconds()+'|'+([DateTimeOffset]$i.LastRunTime).ToUnixTimeSeconds()+'|'+$i.LastTaskResult+'|'+$i.State }}"""
 try:
  s=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',cmd],capture_output=True,timeout=8,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
  return {n:dict(next=int(nxt) if int(nxt)>0 else None,last=int(t),code=int(k),running=state=='4') for n,nxt,t,k,state in (r.split('|') for r in s.stdout.decode('ascii').splitlines() if r.count('|')==4)}
 except (ValueError,OSError,subprocess.SubprocessError):return {}

def evaluate(q,at):
 rows=[]
 for i in q:
  x=i.copy();t=x.get('at') or 0
  x['expires']=int(t+x.get('ttl',86400)) if t else None
  if x['state'] in ('ok','fail','partial') and (not t or t>at+5 or x['expires']<=at):x['state']='expired'
  x['label']=LABEL[x['state']];rows.append(x)
 ids=[x['id'] for x in rows]
 if len(set(ids))!=len(ids):raise ValueError('duplicate ids')
 valid=[r for r in rows if r['state'] not in ('na','off')]
 return rows,dict(total=len(valid),tested=sum(x['state'] in ('ok','fail','partial') for x in valid),ok=sum(x['state']=='ok' for x in valid))
def business(data):
 cat=data.get('catalog') or {};review=data.get('manager') or {}
 return dict(keywords=data.get('keywords'),catalog=cat.get('good'),flagged=cat.get('flagged'),rivals=review.get('rivals'),actions=len(data.get('managed_edits') or []),catalogAt=cat.get('time'),rivalsAt=review.get('at'),analysis=data.get('analysis'))
def compose(d,data,pl,c):
 import daily as a
 now=data['generated'];day=data['day'];info=a.read('quality:'+d,{})
 timeplan=schedule(now//60);tick=a.read('tick',{});health=data['health'];cat=data['catalog'];rv=data['manager']
 infra=a.infra_status();checks=[dict(x) for x in info.get('checks',[])]
 storage=a.read('review-status',{});sample=a.read('quality-ops',{})
 if sample.get('at',0)>storage.get('at',0):storage=sample
 st=storage.get('storage') or {};bk=(st.get('backups') or {}).get(d,{})
 ops=st.get('operations') or {};states=ops.get('units',[])
 if len(states)==4:
  for x in checks:
   if x['id'] not in ('M01-1','M01-2','M01-3','T02'):continue
   slot=('M01-1','M01-2','M01-3','T02').index(x['id']);v=states[slot]
   if slot==3:
    note='حافظهٔ قابل استفاده '+str(ops['availableMiB'])+' MiB • حد لازم برای آزمون ۱۲۰۰ MiB'
   elif slot==2:
    note='تعداد مجموعه‌ها '+str(ops['ranges'])+' • سقف نسخهٔ بررسی‌شده ۶۴'
   else:
    note=str(ops['dayFiles'])+' فایل روزانه • فایل ادامهٔ کار '+('موجود' if ops['checkpoint'] else 'مفقود')
   x.update(state='fail' if v=='failed' else 'unknown' if v=='unavailable' else 'partial',at=storage['at'],ttl=10800,proof=v+' • '+note,next=timeplan.get('Didban-Manager',{}).get('next'),fix='پس از رفع مانع در محیط جدا، نتیجهٔ واقعی چرخه و حفظ تاریخچه را بررسی کنید.')
 def add(k,name,value,stamp,ttl,proof,nextname=None):
  item=timeplan.get(nextname,{})
  checks.append(dict(id=k,name=name,state=('ok' if value else 'fail') if stamp and value is not None else 'unknown',at=stamp,ttl=ttl,proof=proof,next=item.get('next')))
 # Unavailable Task Scheduler data must not silently reduce the denominator.
 expected={'Didban-'+v for v in ['Agents','Catalog','Daily-SEO','Local-Supervisor','Manager','OpenClaw-Loopback','Panel','Telegram']} if d in a.ORIG else set()
 for task in sorted(expected|set(timeplan)):
  x=timeplan.get(task)
  if not x:
   add('job-'+task,'زمان‌بند ویندوز • '+task,None,None,2400,'زمان‌بند در دسترس نبود یا وظیفه ثبت نشده است.',task);continue
  value=None if x['running'] or x['code']==267009 else x['code']==0
  ttl=max(2400,min(172800,((x['next'] or now)-x['last'])*2))
  add('job-'+task,'زمان‌بند ویندوز • '+task,value,x['last'],ttl,('در حال اجرا، نتیجهٔ نهایی نامعلوم • ' if x['running'] else '')+'کد ثبت‌شده '+str(x['code'])+' • اجرای وظیفه، مستقل از نتیجهٔ داخلی',task)
 add('http','پاسخ صفحهٔ اصلی',health.get('http')==200,health.get('ts'),2400,str(health.get('method'))+' • '+str(health.get('http') or 'بی‌پاسخ'),'Didban-Daily-SEO')
 add('wsl','دسترسی فایل‌سیستم اوبونتو',True if infra=='ready' else False if infra in ('read-only','offline') else None,now,2400,'وضعیت mount در WSL • '+infra,'Didban-Daily-SEO')
 add('storage','فضای سرور',not st.get('critical') if st.get('freeMiB')!=None else None,storage.get('at'),10800,str(st.get('freeMiB','—'))+' MiB آزاد','Didban-Manager')
 add('backup','تازگی نسخهٔ سرور',not bk.get('failed') and not bk.get('stale') if bk else None,storage.get('at'),10800,'سن در زمان بررسی، ساعت • '+str(bk.get('ageHours','—')),'Didban-Manager')
 add('catalog','دریافت متن صفحات شناخته‌شده',cat.get('good')==cat.get('expected') and bool(cat.get('expected')),cat.get('time'),129600,str(cat.get('good','—'))+' / '+str(cat.get('expected','—'))+' • کامل بودن ادعاها جداست')
 rivals=data.get('competitors') or []
 stamps=[x.get('at') for x in rivals if x.get('at')]
 add('rivals','دریافت نشانی رقبا',all(x.get('ok') for x in rivals),min(stamps) if len(stamps)==len(rivals) and stamps else None,129600,str(sum(bool(x.get('ok')) for x in rivals))+' / '+str(len(rivals))+' • دریافت در تحلیل روزانه، رتبهٔ بازار سنجیده نشده')
 wf=data.get('workflow') or {}
 add('n8n','آخرین تصمیم آزمایشی n8n',wf.get('ok'),wf.get('at'),86400,'آخرین اجرا • '+str(wf.get('decision','—'))+' • وضعیت جاری WSL جداگانه است')
 snap=data.get('snapshot') or {}
 add('snapshot','نسخهٔ محلی دیدبان',snap.get('ok'),snap.get('at') or snap.get('ts'),129600,'نسخهٔ محلی • '+str(snap.get('day','—')))
 library=data.get('library')or {}
 docs=library.get('items')or []
 if docs:
  good=sum(bool(x.get('ok')and x.get('checked')and now-x['checked']<=90000)for x in docs)
  add('knowledge','تازگی منابع رسمی',good==len(docs),library.get('at'),90000,str(good)+' از '+str(len(docs))+' منبع • بررسی تغییرات متن با تصمیم انسانی','Didban-Daily-SEO')
 if d in a.ORIG:
  traffic=a.read('request-window-v1',{});problem=a.read('request-window-v1-error',{})
  latest=traffic.get('through',0)-3600;hits=traffic.get('sites',{}).get(d,{});present=str(latest)in hits.get('rows',{})
  add('traffic48','پایش ورودی و مسیر تماس',present and not problem and not hits.get('limited'),problem.get('at')or traffic.get('at'),9000,'شمارش تجمیعی در سرور • '+('خطای دریافت' if problem else ('نمونه محدود' if hits.get('limited') else 'آخرین ساعت موجود' if present else 'ساعت اخیر بدون شاهد')),'Didban-Manager')
 checks,counts=evaluate(checks,now)
 actions=[dict(x) for x in info.get('actions',[])]
 for x in actions:
  if x['id'] in ('S01','S02','S03') and (bk.get('failed') or bk.get('stale') or st.get('critical')):x.update(done=False,status='بازگشت خطا • نیاز به بررسی')
 counts.update(weight=sum(x['weight'] for x in actions),closed=sum(x['weight'] for x in actions if x['done']))
 hist={}
 for day0,s in c.execute('SELECT day,content FROM reports WHERE d=? AND day<? ORDER BY day DESC LIMIT 89',(d,day)):
  try:
   prev=json.loads(s)
   if prev.get('domain')==d and not prev.get('missing'):hist[day0]=business(prev)
  except (ValueError,TypeError,AttributeError):continue
 hist[day]=business(data)
 g=pl.get('gsc') or {};series={};dupes=set()
 for r in g.get('trend') or []:
  if isinstance(r,list) and len(r)>=3 and re.fullmatch(r'\d{4}-\d\d-\d\d',str(r[0])) and all(type(t) in (float,int) and t>=0 for t in r[1:3]) and r[0]<=day:
   if r[0] in series:dupes.add(r[0])
   series[r[0]]=r[1:3]
 for t in dupes:series.pop(t,None)
 if g.get('partial'):series.pop(g.get('end'),None)
 periods=[]
 if series:
  last=dt.date.fromisoformat(max(series))
  for offset in (0,7):
   days=[(last-dt.timedelta(days=i)).isoformat() for i in range(offset,offset+7)]
   if all(i in series for i in days):periods.append([days[-1],days[0],sum(series[i][0] for i in days),sum(series[i][1] for i in days)])
 impact=None
 if d in ('mytel.one','tehnet.ir'):
  try:
   import impact48
   impact={'text':impact48.brief(d),'metrics':impact48.compare(d)}
  except Exception:impact={'text':'خواندن روند درخواست‌ها ممکن نشد.'}
 return dict(business=a.read('growth30:'+d,{}),impact=impact,version=info.get('version','بدون فهرست مبنا'),checks=checks,counts=counts,actions=actions,changes=[x for x in info.get('changes',[]) if x.get('day')==day],preview=a.read('preview:'+d+':'+day,[]),nextStep=info.get('nextStep','آخرین وضعیت دسترسی و محتوای سایت را بررسی کنید.'),infra=infra,history=hist,series=series,periods=periods,plan=timeplan,day=day,at=now,success=health.get('observed') if health.get('http')==200 else rv.get('last_good'),error='اوبونتو فقط‌خواندنی است. پایش ویندوز مستقل است.' if infra=='read-only' else ('خطای آخرین تحلیل' if data.get('error') else ''),gap=(dt.date.fromisoformat(day)-dt.timedelta(days=1)).isoformat() not in hist)
def safe_cell(t):
 s='' if t is None else str(t)
 return "'"+s if s.strip().startswith(('=','+','-','@')) else s
def atomic(p,b):
 f=tempfile.NamedTemporaryFile(dir=p.parent,prefix='.'+p.name,suffix='.tmp',delete=False)
 try:
  with f:f.write(b)
  os.replace(f.name,p)
 finally:
  if os.path.isfile(f.name):os.unlink(f.name)
def stamp(t):
 return dt.datetime.fromtimestamp(t).strftime('%Y-%m-%d %H:%M') if t else 'ثبت نشده'
def export(data,root):
 d=data['domain'];q=data['progress'];day=data['day']
 if not re.fullmatch('[a-z0-9][a-z0-9.-]{0,251}[a-z0-9]',d):raise ValueError('domain')
 folder=Path(root)/dt.date.fromisoformat(day).isoformat();folder.mkdir(parents=True,exist_ok=True)
 rows=[['آزمون','وضعیت','زمان تهران','مدرک','اعتبار تا / بررسی بعدی']]
 for x in q['checks']:rows.append([x['id']+' • '+x['name'],x['label'],stamp(x.get('at')),x.get('proof'),stamp(x.get('expires'))+' / '+stamp(x.get('next'))])
 actions=[['شناسه','وضعیت','وزن','مشکل و مقصد','گام بعدی و بازگشت']]
 for x in q['actions']:actions.append([x['id'],x['status'],x['weight'],x['name']+' • '+x['target'],x['fix']+' • '+x['undo']])
 changes=[['شناسه','نتیجه','تاریخ','تغییر و آزمون','بازگشت']]+[[x['id'],'محلی',x['day'],x['text'],x['undo']] for x in q['changes']]
 series=[['تاریخ سرچ کنسول','کلیک','نمایش','نرخ کلیک','منبع']]+[[k,v[0],v[1],str(round(v[0]*100/v[1],2))+'٪' if v[1] else 'نامشخص','Search Console'] for k,v in sorted(q['series'].items(),reverse=True)]
 cnt=q['counts'];title='پیشرفت روزانه • '+d+' • '+day
 def ratio(k,j):return (str(cnt[k])+' از '+str(cnt[j])+' ('+str(round(100*cnt[k]/cnt[j],1))+'٪)') if cnt[j] else 'قابل محاسبه نیست'
 summary='پوشش '+ratio('tested','total')+' | سلامت '+ratio('ok','total')+' | وزن پذیرفته '+ratio('closed','weight')
 if q.get('impact'):summary+=' • مقایسهٔ ۴۸ ساعته • '+q['impact']['text']
 txt=io.StringIO();writer=csv.writer(txt)
 out='<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(title)+'</title><style>body{max-width:1160px;margin:3% auto;padding:0 12px;font:15px/1.9 Tahoma,Arial;color:#193049}td,th{padding:9px;border-bottom:1px solid #dfe5ec;text-align:right;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;font-size:13px}th,h2{background:#edf5fa}h2{padding:10px;font-size:18px}tr{break-inside:avoid}h1{font-size:23px}strong{color:#943909}@media print{body,table{font-size:10px}h2{break-after:avoid}}</style><h1>'+html.escape(title)+'</h1>'
 for s in [summary,'نسخهٔ مبنا '+q['version']+' • ثبت '+stamp(q['at'])+' • آخرین پایش موفق '+stamp(q['success']),'نوبت برنامه‌ریزی‌شدهٔ دیدبان هنگام ثبت • '+stamp(q['plan'].get('Didban-Daily-SEO',{}).get('next')),q['error'],q['nextStep'],*q.get('business',{}).get('lines',['سرنخ معتبر، سفارش، قرارداد و مبلغ فروش • دادهٔ تأییدشده موجود نیست.']),'تاریخ‌های غایب در سرچ کنسول به معنای صفر نیستند.']:
  if s:out+='<p>'+html.escape(s)+'</p>';writer.writerow([safe_cell(s)])
 for label,lines in [('تغییرات ثبت‌شده امروز',changes),('سلامت ابزارها',rows),('فهرست مبنا',actions),('روزهای دارای دادهٔ جست‌وجو',series)]:
  out+='<h2>'+label+'</h2><table>';writer.writerow([]);writer.writerow([label])
  for n,line in enumerate(lines):
   tag='td' if n else 'th';writer.writerow([safe_cell(t) for t in line]);out+='<tr>'+''.join('<'+tag+'>'+html.escape(str(t or '') if t!=0 else '0')+'</'+tag+'>' for t in line)+'</tr>'
  out+='</table>' if len(lines)>1 else '</table><p>رکوردی ثبت نشده است.</p>'
 atomic(folder/(d+'.csv'),txt.getvalue().encode('utf-8-sig'));atomic(folder/(d+'.html'),(out+'</html>').encode('utf8'))


def delayed(root,d,dates,today,now):
 """Emit one dated absence notice per missing day since the previous report."""
 if not dates or not re.fullmatch('[a-z0-9][a-z0-9.-]{0,251}[a-z0-9]',d):return []
 last=dt.date.fromisoformat(max(dates));stop=dt.date.fromisoformat(today);created=[]
 for offset in range(1,min(91,(stop-last).days)):
  day=(last+dt.timedelta(days=offset)).isoformat()
  folder=Path(root)/day;path=folder/(d+'.html')
  if path.exists():continue
  folder.mkdir(parents=True,exist_ok=True)
  note='ثبت با تأخیر • '+day+' • '+d+' • زمان تشخیص '+stamp(now)+' • گزارش این روز در دسترس نیست. علت وقفه معلوم نیست. داده‌ای جایگزین نشده است.'
  atomic(folder/(d+'.csv'),(note+'\r\n').encode('utf-8-sig'))
  atomic(path,('<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>'+day+'</title><p>'+html.escape(note)+'</p></html>').encode('utf8'))
  created.append(day)
 return created
