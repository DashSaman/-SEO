from pathlib import Path
import datetime as dt, json,csv,io,zipfile,os,re,hashlib,subprocess
from public_web import *
BASE=json.loads((HOME/'baseline.json').read_text(encoding='utf8'))
ORIG={'mytel.one':'mytel','tehnet.ir':'tehnet'}
ROOT=Path(r'\\wsl.localhost\Ubuntu-24.04\opt\growth-os\state')
MORE={'mytel.one':[('الوویپ','https://alovoip.ir/price/','/pricing/'),('آریا نت اسپادانا','https://arianetespadana.com/voip-calc.html','/pricing/'),('ای کالر','https://icaller.ir/خدمات-اتصال-crm-به-voip/','/voip-crm/')],
 'tehnet.ir':[('عصر ارتباط','https://iranhelpdesk.com/قرارداد-پشتیبانی-شبکه/','/network-support-contract-guide/'),('رایان پشتیبان','https://rayanposhtiban.com/خدمات-شبکه/','/services/network-tehran/'),('نت پایش','https://netpayesh.com/category/آموزش-شبکه/','/learn/mikrotik/')]}
def competitors(d):
 if d not in BASE:return []
 roster=HOME/'rivals-fa.json'
 if roster.is_file():return json.loads(roster.read_text('utf8'))[d]
 paths=['/voip-crm/','/business-pbx/','/issabel-call-center-panel/','/issabel-call-center-panel/'] if d=='mytel.one' else ['/services/network-support-tehran/']*4
 return [dict(name=name,url=url,target='https://'+d+path)for name,url,path in [(x[1],x[2],paths[i])for i,x in enumerate(BASE[d]['compet'])]+MORE[d]]
def infra_status():
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):return 'isolated'
 try:
  opts=dict(timeout=6,creationflags=subprocess.CREATE_NO_WINDOW,stderr=subprocess.DEVNULL)
  running=subprocess.check_output(['wsl.exe','--list','--running','--quiet'],**opts).decode('utf-16le',errors='ignore').split()
  if 'Ubuntu-24.04' not in running:return 'offline'
  mounts=subprocess.check_output(['wsl.exe','-d','Ubuntu-24.04','--exec','/bin/cat','/proc/mounts'],**opts).decode('utf8',errors='replace')
  flags=[line.split()[3].split(',') for line in mounts.splitlines() if len(line.split())>=4 and line.split()[1]=='/']
  if not flags:return 'unknown'
  # ext4 can retain the rw mount flag after an emergency read-only transition.
  return 'ready' if 'rw' in flags[-1] and not {'ro','emergency_ro'}.intersection(flags[-1]) else 'read-only'
 except (OSError,subprocess.SubprocessError):return 'unknown'
def infra_up():return infra_status()=='ready'
def small(p,limit=8000000):
 with p.open('rb') as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError('oversize')
 return json.loads(b)
def growth(d,public_root=None):
 p=(public_root or ROOT)/'sites'/ORIG[d];op=small(p/'opportunities/current.json')
 if op['site']!=ORIG[d] or not re.fullmatch(r'\d{8}T\d{6}Z',op['run_id']):raise ValueError('scope')
 report=small(p/'crawls'/op['run_id']/'report.json',26000000)
 tables=report['tables']
 def rows(k):return (tables.get(k) or {}).get('rows') or []
 hs={r.get('urlPathAndQuery'):r.get('headings') or '' for r in rows('seo-headings')}
 statuses={unquote(x['url']):str(x['status']) for x in report['results']}
 pages=[]
 for x in rows('seo'):
  path=x.get('urlPathAndQuery') or ''
  if not path.startswith('/') or '?' in path:continue
  u=internal('https://'+d+'/',path)
  if not u:continue
  h1=clean(x.get('h1'),250);title=clean(x.get('title'));desc=clean(x.get('description'),330)
  head=hs.get(path,'');n=len(re.findall(r'<h1>',head,re.I));issues=[]
  if not title:issues.append('عنوان ندارد')
  if not h1:issues.append('تعداد H1 برابر 0')
  elif n>1:issues.append('چند تیتر H1')
  if not desc:issues.append('توضیح متا ندارد')
  if str(x.get('robotsIndex'))=='0':issues.append('noindex')
  if x.get('deniedByRobotsTxt')=='true':issues.append('مسدود در robots.txt')
  status=statuses.get(unquote(u))
  pages.append(dict(url=u,title=title,h1=h1,desc=desc,status=int(status) if status and status.isdigit() else None,headings=[clean(s) for s in re.split(r'<h[1-6]>',head) if clean(s)][:30],issues=issues))
 if not pages:raise ValueError('empty crawl')
 broken=[{'url':clean(r.get('url'),400),'from':clean(r.get('sourceUqId'),400)} for r in rows('404') if str(r.get('url','')).startswith('https://'+d+'/')][:100]
 return dict(pages=pages,source='SiteOne',stamp=op['run_id'],epoch=int(dt.datetime.strptime(op['run_id'],'%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc).timestamp()),found=len(report['results']),broken=broken)
def first_gsc(d):
 if d not in BASE:return None
 b=BASE[d]
 if not b.get('trend'):return None
 return dict(start='2026-11-20',end='2026-12-17',source='خروجی مستقیم گوگل',clicks=b['totals'][0],impressions=b['totals'][1],position=b['totals'][3],trend=[[r[0],int(r[1]),int(r[2])] for r in b['trend']],queries=[dict(q=r[0],clicks=int(r[1]),imp=int(r[3]),pos=float(r[7] or 0))for r in b['queries'] if r[0] and int(r[3])],partial=False)
def from_zip(d,file):
 with zipfile.ZipFile(file) as z:
  def table(k):
   f=z.getinfo(k+'.csv')
   if f.file_size>4000000 or f.compress_size>4000000:raise ValueError('size')
   return list(csv.reader(io.StringIO(z.read(f).decode('utf-8-sig'))))
  filters=table('Filters');trend=table('Chart');queries=table('Queries');pages=table('Pages')
  if len(filters)>3 or not any('web' in str(x).lower() for x in filters) or queries[0][:3]!=['Top queries','Clicks','Impressions'] or trend[0][:3]!=['Date','Clicks','Impressions']:raise ValueError('shape')
  if len(pages)<2 or not all(allowed_host(urlsplit(row[0]).hostname or '',d) for row in pages[1:]):raise ValueError('site')
  days=sorted([[dt.date.fromisoformat(x[0]).isoformat(),int(x[1]),int(x[2]),float(x[4] or 0)]for x in trend[1:]])
  if len(days)!=28 or (dt.date.fromisoformat(days[-1][0])-dt.date.fromisoformat(days[0][0])).days!=27 or len({a[0]for a in days})!=28 or days[-1][0]>dt.date.today().isoformat():raise ValueError('period')
  if any(c<0 or i<c or p<0 for _,c,i,p in days):raise ValueError('range')
  imp=sum(i[2]for i in days)
  return dict(start=days[0][0],end=days[-1][0],source='خروجی ۲۸ روزه گوگل',clicks=sum(i[1]for i in days),impressions=imp,position=round(sum(i[2]*i[3]for i in days)/imp,2) if imp else None,trend=[x[:3]for x in days],queries=[dict(q=clean(r[0],110),clicks=int(r[1]),imp=int(r[2]),pos=float(r[4] or 0))for r in queries[1:1001] if r[0] and int(r[2])>0],partial=False)
def from_api(d):
 raw=small(ROOT/'sites'/ORIG[d]/'google/latest.json',35000000);g=raw['gsc']
 if g.get('status')!='OK' or g.get('site_id')!=ORIG[d] or g.get('property','').rstrip('/') not in ('sc-domain:'+d,'https://'+d,'https://www.'+d) or not g['rows']:return None
 end=dt.datetime.fromisoformat(raw['generated_at']).date()-dt.timedelta(days=2)
 start=end-dt.timedelta(days=27)
 a={};days={};maps={}
 for r in g['rows']:
  kw,u,day,*_=r['keys']
  if not start.isoformat()<=day<=end.isoformat() or not allowed_host(urlsplit(u).hostname or '',d) or not kw:continue
  v=a.setdefault(kw,[0,0,0]);v[0]+=int(r['clicks']);v[1]+=int(r['impressions']);v[2]+=float(r['position'])*int(r['impressions'])
  b=days.setdefault(day,[0,0]);b[0]+=int(r['clicks']);b[1]+=int(r['impressions'])
  if '?' not in u:
   m=maps.setdefault(kw,{});m[u]=m.get(u,0)+int(r['impressions'])
 imp=sum(v[1]for v in a.values())
 if not imp:return None
 return dict(start=start.isoformat(),end=end.isoformat(),source='GSC API • ردیف‌های قابل مشاهده',partial=True,clicks=sum(v[0]for v in a.values()),impressions=imp,position=round(sum(v[2]for v in a.values())/imp,2),trend=[[k,*v]for k,v in sorted(days.items())],queries=[dict(q=clean(k,110),clicks=v[0],imp=v[1],pos=round(v[2]/v[1],2),url=max(maps[k],key=maps[k].get) if maps.get(k) else None)for k,v in sorted(a.items(),key=lambda x:-x[1][1])[:1000] if v[1]])
def latest_gsc(d,prev,up):
 data=prev or first_gsc(d)
 choices=[]
 if d in ORIG and up:
  try:choices.append(from_api(d))
  except Exception:pass
 for p in sorted((Path.home()/'Downloads').glob(d+'-Performance-on-Search-20*.zip'),reverse=True)[:6]:
  try:
   if not p.is_symlink() and p.stat().st_size<=6000000:choices.append(from_zip(d,p))
  except (OSError,ValueError,KeyError,IndexError,zipfile.BadZipFile,csv.Error,RuntimeError):continue
 for new in choices:
  if new and (not data or (new['end'],not new['partial'])>(data['end'],not data['partial'])):data=new
 return data
DOCS=[('Google Search Central','https://developers.google.com/search/blog'),('راهنمای جست‌وجوی گوگل','https://developers.google.com/search/docs/fundamentals/ai-optimization-guide'),('خزنده‌های OpenAI','https://developers.openai.com/api/docs/bots/')]
DOCS.extend([('تغییرات مستندات گوگل','https://developers.google.com/search/updates'),('سیاست‌های گوگل دربارهٔ هرزنامه','https://developers.google.com/search/docs/essentials/spam-policies'),('تجربهٔ کاربر در جست‌وجو','https://developers.google.com/search/docs/appearance/page-experience')])
from html.parser import HTMLParser
class MainContent(HTMLParser):
 def __init__(self):
  super().__init__();self.skip=[];self.scope=[];self.data=[]
 def handle_starttag(self,k,attrs):
  if k in ('script','style','nav','aside','footer','time','noscript','svg','template','button'):self.skip.append(k)
  if not self.skip and k in ('article','main'):self.scope.append(k)
 def handle_endtag(self,k):
  if self.skip:
   if k==self.skip[-1]:self.skip.pop()
  elif self.scope and self.scope[-1]==k:self.scope.pop()
 def handle_data(self,t):
  if self.scope and not self.skip:self.data.append(t)
def body_signature(body):
 t=MainContent();t.feed(body);t.close()
 text=' '.join(' '.join(t.data).split())
 if len(text)<160:raise ValueError('missing body')
 return text
def knowledge(urls=None):
 out=[]
 for label,url in DOCS:
  if urls is not None and url not in urls:continue
  rec=dict(name=label,url=url,ok=False,scheme=2)
  try:
   final,code,heads,body=Reader().get(url,3000000)
   if code!=200:raise ValueError('source')
   if url.endswith('/blog'):
    posts=re.findall(r'<a\s+href="(/search/blog/20\d\d/\d\d/[a-zA-Z0-9-]+)"[^>]*>\s*<span[^>]*>([^<]+)',body)
    if not posts:raise ValueError('missing posts')
    link,title=posts[0];sig=str(posts[:5])
    rec.update(item=clean(title),published=link[13:20],link='https://developers.google.com'+link)
   else:
    t=Meta();t.feed(body);sig=' '.join(s for _,s in t.tags)
    if len(sig)<12:raise ValueError('content')
    rec.update(item=clean(sig,120),link=final)
    sig=body_signature(body)
   rec.update(ok=True,signature=hashlib.sha256(sig.encode()).hexdigest()[:20])
  except Exception as e:rec['error']=short_error(e)
  out.append(rec)
 return out

