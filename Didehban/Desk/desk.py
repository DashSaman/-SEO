"""Local-only Persian SEO desk, Python 3.12. No external publication or desktop automation."""
import base64,datetime,hashlib,hmac,html,http.client,http.server,ipaddress,json,os,re,secrets,shutil,sqlite3,ssl,subprocess,sys,tempfile,threading,time
from pathlib import Path
from contextlib import contextmanager
from html.parser import HTMLParser
from urllib.parse import urlsplit
from machine import health,displays
HOME=Path(__file__).resolve().parent
DATA=Path(os.environ.get('PERSIAN_DESK_TEST_DATA',HOME/'Data'))
DATA.mkdir(exist_ok=True,parents=True)
BASE=json.loads((HOME/'baseline.json').read_text(encoding='utf8'))
LOCK=threading.RLock();BUSY=threading.Lock();STOP=threading.Event()
KEY=secrets.token_urlsafe(32)
DB=DATA/'local.sqlite3'
def now():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
@contextmanager
def db():
 con=sqlite3.connect(DB,timeout=10)
 try:
  con.execute('CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
  with con:yield con
 finally:con.close()
def initial():return dict(version=1,mode='paused',agents={'watch':True,'report':True,'draft':True},interval=6,records=[],done=[],roles={},last=0,logs=[],queue=[],projects=[],model='qwen3:0.6b')
def state():
 with LOCK,db() as c:
  r=c.execute('SELECT value FROM state WHERE key=?',('main',)).fetchone()
  return json.loads(r[0]) if r else initial()
def put(s):
 with LOCK,db() as c:
  c.execute('INSERT OR REPLACE INTO state VALUES (?,?)',('main',json.dumps(s,ensure_ascii=False)))
def log(s,msg):s['logs']=([dict(time=now(),text=msg)]+s['logs'])[:250]
def dump(s):
 body=json.dumps(s,ensure_ascii=False,sort_keys=True)
 return dict(payload=body,sha256=hashlib.sha256(body.encode()).hexdigest())
def restore(obj):
 body=obj['payload']
 if not hmac.compare_digest(hashlib.sha256(body.encode()).hexdigest(),obj['sha256']):raise ValueError('checksum')
 s=json.loads(body);validate(s)
 s['mode']='paused';s['last']=0
 return s
def validate(s):
 if set(s)!=set(initial()) or s['version']!=1:raise ValueError('version')
 for k,v in initial().items():
  if type(s[k])!=type(v):raise ValueError('type')
 if set(s['agents'])!={'watch','report','draft'} or not all(type(v)==bool for v in s['agents'].values()):raise ValueError('agents')
 if not 1<=s['interval']<=168:raise ValueError('interval')
 for k,fields in [('records',['id','site','kind','title','body','time']),('queue',['site','body']),('logs',['text','time']),('projects',['title','body'])]:
  if not all(isinstance(row,dict) and all(type(row.get(f))==str for f in fields) for row in s[k]):raise ValueError('record')
 if not all(isinstance(x,str) for x in s['done']) or not all(type(x)==str for x in s['roles'].values()):raise ValueError('field')
 if any(q['site'] not in BASE for q in s['queue']):raise ValueError('domain')
def backup(s):
 stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 dest=DATA/('Desk-'+stamp+'.json');dest.write_text(json.dumps(dump(s),ensure_ascii=False),encoding='utf8')
 restore(json.loads(dest.read_text(encoding='utf8')));return dest.name
def ollama(route,params=None):
 for port in [11435,11434]:
  conn=http.client.HTTPConnection('127.0.0.1',port,timeout=135 if params else 10)
  try:
   conn.request('POST' if params else 'GET',route,json.dumps(params).encode() if params else None,{'Content-Type':'application/json'})
   r=conn.getresponse()
   if r.status!=200:raise ValueError('مدل محلی آماده نیست')
   return json.loads(r.read(3000000))
  except OSError:
   if params and port==11435 and not isinstance(sys.exc_info()[1],ConnectionRefusedError):raise
   if port==11434:raise
  finally:conn.close()
def models():
 try:return [m['name'] for m in ollama('/api/tags')['models'] if not m.get('remote_host') and not m.get('remote_model') and 'cloud' not in m['name'].lower() and '/' not in m['name']]
 except Exception:return []
def rec(s,d,kind,title,body):
 row=dict(id=secrets.token_hex(8),time=now(),site=d,kind=kind,title=title,body=body)
 s['records'].insert(0,row);return row
class Tags(HTMLParser):
 def __init__(self):super().__init__();self.canon='';self.robots='';self.h1=0;self.title='';self.head=False
 def handle_starttag(self,k,attrs):
  a=dict(attrs)
  if k=='h1':self.h1+=1
  if k=='title':self.head=True
  if k=='link' and a.get('rel')=='canonical':self.canon=a.get('href','')
  if k=='meta' and a.get('name')=='robots':self.robots+=a.get('content','')
 def handle_endtag(self,k):
  if k=='title':self.head=False
 def handle_data(self,d):
  if self.head:self.title+=d
def check(u):
 p=urlsplit(u)
 if p.netloc not in BASE or p.scheme!='https' or p.query or p.fragment or u not in {x['url'] for x in BASE[p.netloc]['pages'] if x['sitemap']}:raise ValueError('URL')
 c=http.client.HTTPSConnection(p.netloc,timeout=15,context=ssl.create_default_context())
 try:
  start=time.monotonic();c.request('GET',p.path,headers={'User-Agent':'PersianSiteAudit/1.0 read-only'});r=c.getresponse()
  t=Tags();t.feed(r.read(1800000).decode('utf8','replace'));elapsed=round(1000*(time.monotonic()-start))
  health='نیازمند بررسی' if r.status!=200 or 'noindex' in (t.robots+(r.getheader('X-Robots-Tag') or '')).lower() or t.canon!=u or not t.title.strip() else 'قابل خواندن'
  return f'{health} • HTTP {r.status} • {elapsed} ms • H1 × {t.h1}\n{t.title[:160]}\n{u}\nCanonical = {t.canon[:300]}\nRobots = {t.robots} {r.getheader("X-Robots-Tag") or ""}'
 finally:c.close()
def job(kind,d,body='',scheduled=False):
 if kind not in ['watch','report','draft'] or d not in BASE:raise ValueError('job')
 if not BUSY.acquire(False):raise RuntimeError('یک وظیفه در حال اجراست')
 try:
  with LOCK:
   s=state()
   if s['mode']=='paused' or not s['agents'][kind]:raise RuntimeError('ابتدا اجرا را فعال کنید')
   if kind=='draft' and s['mode']=='game':
    s['queue'].append(dict(site=d,body=body));log(s,'پیش‌نویس در صف حالت بازی');put(s);return 'در صف'
   log(s,'شروع '+kind+' • '+d);put(s)
  a=BASE[d];stamp=time.monotonic()
  if kind=='watch':
   u=body or 'https://'+d+'/';title='پایش '+u
   try:result=check(u)
   except (OSError,http.client.HTTPException):
    with LOCK:
     s=state();log(s,'ارتباط با '+d+' برقرار نشد. در نوبت پایش بعدی دوباره بررسی می‌شود.');put(s)
    raise RuntimeError('خطای شبکه یا گواهی')
  elif kind=='report':
   z=a['totals'];title='گزارش محلی از خط مبنا'
   result=f"{d} | 2026-11-20 — 2026-12-17\n{z[0]} کلیک از {z[1]} نمایش • {z[2]}٪ نرخ کلیک • رتبه {z[3]}\nپوشش ۱۴ دسامبر • {z[4]} ایندکس و {z[5]} خارج از ایندکس\nموارد باز\n"+'\n'.join(x['id']+' • '+x['problem'] for x in a['tasks'] if x['id'] not in s['done'])
  else:
   if not body.strip():raise ValueError('empty')
   model=s['model']
   if model not in models():
    with LOCK:
     s=state();s['queue'].append(dict(site=d,body=body));log(s,'مدل در دسترس نبود. پیش‌نویس در صف ذخیره شد.');put(s)
    return 'در صف'
   prompt='یک متن فارسی کوتاه برای بازبینی انسانی بنویس. هیچ قیمت، سابقه، مشتری، قابلیت یا عدد ساختگی نده. اگر شواهد کافی نیست، سؤال‌های لازم برای بازبینی را ذکر کن. فقط متن پیشنهادی را بنویس. حوزه '+('مرکز تماس و ویپ مایتل' if d=='mytel.one' else 'زیرساخت و آموزش شبکه تهران نتورک')+'\nموضوع کاربر\n'+body[:1400]
   try:
    r=ollama('/api/generate',dict(model=model,prompt=prompt,think=False,stream=False,keep_alive=0,options=dict(num_ctx=1536,num_predict=160,temperature=0.25,num_thread=2,num_gpu=0)))
    if not r.get('response','').strip():raise ValueError('empty')
    result=r['response'].strip();title='پیش‌نویس • '+body[:70];kind='content'
    with LOCK:
     s=state();log(s,f"{model} • {r.get('eval_count',0)} توکن خروجی • {time.monotonic()-stamp:.1f} ثانیه");put(s)
   except Exception:
    with LOCK:
     s=state();s['queue'].append(dict(site=d,body=body));log(s,'تولید محلی متوقف شد. موضوع در صف است.');put(s)
    return 'در صف'
  with LOCK:
   s=state();rec(s,d,kind,title,result);log(s,'پایان '+title[:90]);put(s)
  return result
 finally:BUSY.release()
def scheduler():
 while not STOP.wait(5):
  with LOCK:
   s=state()
   if s['mode']=='paused' or BUSY.locked() or time.time()-s['last']<s['interval']*3600:continue
   s['last']=int(time.time());put(s)
  for d in BASE:
   for k in ['watch','report']:
    if STOP.is_set() or state()['mode']=='paused':break
    if not state()['agents'][k]:continue
    try:job(k,d,scheduled=True)
    except Exception:continue
def action(x):
 op=x.get('op');d=x.get('site','');body=str(x.get('body','')).strip()[:15000]
 if op.startswith('hub:'):
  import dashboard
  return dashboard.rpc(x)
 if op=='growth' and d in BASE:
  name={'mytel.one':'mytel','tehnet.ir':'tehnet'}[d]
  try:
   wsl=Path(os.environ['SystemRoot'])/'System32/wsl.exe'
   names=subprocess.check_output([str(wsl),'--list','--running','--quiet'],timeout=4,creationflags=subprocess.CREATE_NO_WINDOW).decode('utf-16le',errors='ignore').splitlines()
   if 'Ubuntu-24.04' not in [n.strip() for n in names]:return dict(offline=True)
   p=Path(r'\\wsl.localhost\Ubuntu-24.04\opt\growth-os\state\visibility\summary.json')
   with p.open('rb') as f:raw=f.read(64001)
   if len(raw)>64000:raise ValueError('size')
   info=json.loads(raw);v=info['sites'][name]
   if v.get('domain')!=d or 'error' in v:raise ValueError('site')
   age=time.time()-datetime.datetime.fromisoformat(info['time']).timestamp()
   return dict(time=info['time'],stale=age>2400 or age<0,report=v)
  except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError):return dict(offline=True)
 if op=='brief' and d in BASE:
  a=BASE[d];z=a['totals'];t=next(i for i in a['tasks'] if i['id']==body)
  title='یادداشت تحریریه • '+t['problem']
  draft=f"در بررسی {a['name']}، صفحه {t['url']} را برای بازبینی انتخاب کردیم.\n\n{t['evidence']}\n\nپیشنهاد ما این است که این اقدام را در محیط آزمایشی بررسی کنیم.\n{t['fix']}\n\nمعیار ارزیابی\n{t['test']}\n\nمنبع داخلی • ممیزی ۱۹ دسامبر ۲۰۲۶، ردیف {body}. این پیش‌نویس برای انتشار عمومی تأیید نشده است."
  with LOCK:
   s=state();rec(s,d,'content',title,draft);log(s,'یادداشت فارسی بدون مدل • '+body);put(s)
  return dict(result='یادداشت تحریریه در بخش محتوا ذخیره شد')
 if op=='state':return dict(state=state(),busy=BUSY.locked())
 if op=='base':return BASE
 if op=='health':return dict(**health(),models=models())
 if op=='export':return dump(state())
 if op=='run':return dict(result=job(x['kind'],d,body))
 if op=='retry':
  with LOCK:
   s=state()
   if not s['queue'] or s['mode']!='normal' or BUSY.locked():raise RuntimeError('برای ادامه صف، حالت عادی را فعال کنید')
   q=s['queue'][0]
  result=job('draft',q['site'],q['body'])
  with LOCK:
   s=state()
   if s['queue'] and s['queue'][0]==q:s['queue'].pop(0);put(s)
  return dict(result=result)
 with LOCK:
  s=state();msg='ذخیره شد'
  if op=='mode' and body in ('paused','normal','game'):
   s['mode']=body;msg={'normal':'اجرای عادی','paused':'توقف شروع کارهای جدید','game':'حالت بازی، تولید سنگین در صف'}[body]
  elif op=='agent' and body in s['agents']:s['agents'][body]=not s['agents'][body]
  elif op=='interval':s['interval']=max(1,min(168,int(body)))
  elif op=='model' and body in models():s['model']=body
  elif op=='role' and re.fullmatch('DISPLAY[0-9]+',x['id']):s['roles'][x['id']]=body[:60]
  elif op=='project' and body:s['projects'].append(dict(title=str(x['title'])[:100],body=body[:500]))
  elif op=='done' and body in {a['id'] for v in BASE.values() for a in v['tasks']}:
   if body in s['done']:s['done'].remove(body)
   elif str(x.get('proof','')).strip():
    s['done'].append(body);rec(s,d,'memo','شاهد ثبت دستی '+body,str(x['proof'])[:600])
   else:raise ValueError('evidence')
  elif op=='record' and d in BASE and body and x['kind'] in ['task','memo','content','lead','ai','social']:
   if x.get('id'):
    row=next(i for i in s['records'] if i['id']==x['id'] and i['site']==d and i['kind']==x['kind'])
    row.update(title=str(x['title'])[:180],body=body,time=now())
   else:rec(s,d,x['kind'],str(x['title'])[:180],body)
  elif op=='backup':msg='نسخه محلی بررسی شد • '+backup(s)
  elif op=='import' and not BUSY.locked():
   ns=restore(x['data']);backup(s);s=ns;msg='بازیابی شد. زمان‌بندی متوقف است.'
  elif op=='quit':s['mode']='paused';STOP.set();threading.Thread(target=server.shutdown,daemon=True).start();msg='برنامه بسته شد'
  else:raise ValueError('invalid')
  log(s,msg+' • '+op);put(s);return dict(result=msg)
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,b,typ,code=200):
  self.send_response(code)
  css="style-src 'self'; "
  if self.path=='/guide' and (tag:=re.search(rb'<style>(.+?)</style>',b,re.DOTALL)):
   css="style-src 'self' 'sha256-"+base64.b64encode(hashlib.sha256(tag.group(1)).digest()).decode()+"'; "
  for k,v in {'Content-Type':typ,'Cache-Control':'no-store','Content-Length':str(len(b)),'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','Content-Security-Policy':css+"default-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}.items():self.send_header(k,v)
  self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.headers.get('Host')!=self.server.addr:return self.reply(b'','text/plain',403)
  files={'/':('index.html','text/html'),'/desk.css':('desk.css','text/css'),'/desk.js':('desk.js','application/javascript'),'/guide':('Guide.html','text/html')}
  files.update({'/':('hub.html','text/html'),'/desk':('index.html','text/html'),'/hub.css':('hub.css','text/css'),'/hub.js':('hub.js','application/javascript'),'/vazirmatn.woff2':('vazirmatn.woff2','font/woff2')})
  if self.path=='/daily-guide':
   book=HOME.parent/'Guide-Daily-FA.pdf'
   if book.is_file():return self.reply(book.read_bytes(),'application/pdf')
  if self.path not in files:return self.reply(b'','text/plain',404)
  file,typ=files[self.path]
  if not (HOME/file).exists():return self.reply(b'','text/plain',404)
  self.reply((HOME/file).read_bytes(),typ+'; charset=utf-8')
 def do_POST(self):
  js='application/json; charset=utf-8'
  if self.path!='/rpc' or self.headers.get('Host')!=self.server.addr or self.headers.get('Origin')!='http://'+self.server.addr or not hmac.compare_digest(self.headers.get('X-Desk',''),KEY):return self.reply(b'{}',js,403)
  try:
   n=int(self.headers.get('Content-Length',0))
   if not 0<n<=8000000:raise ValueError('size')
   res=action(json.loads(self.rfile.read(n)))
  except Exception as e:
   msg=str(e) if isinstance(e,RuntimeError) else 'درخواست معتبر نیست یا سرویس آماده نیست. ورودی و راهنما را بررسی کنید.'
   return self.reply(json.dumps({'error':msg}).encode(),js,400)
  self.reply(json.dumps(res,ensure_ascii=False).encode(),js)
def start(test=False):
 global server
 import daily
 daily.init()
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
 server.addr='127.0.0.1:'+str(server.server_port)
 url='http://'+server.addr+'/#'+KEY
 if test:print(url,flush=True)
 else:
  mon=next((m for m in displays() if m['internal']),None)
  if not mon:raise RuntimeError('پنل داخلی شناسایی نشد. برای حفاظت از نمایشگرهای دیگر پنجره باز نشد.')
  exe=next((Path(os.getenv(v,''))/p for v,p in [('ProgramFiles','Google/Chrome/Application/chrome.exe'),('ProgramFiles(x86)','Microsoft/Edge/Application/msedge.exe'),('ProgramFiles','Microsoft/Edge/Application/msedge.exe')] if (Path(os.getenv(v,''))/p).exists()),None)
  if not exe:raise RuntimeError('Chrome یا Edge پیدا نشد')
  profile=tempfile.mkdtemp(prefix='PersianDesk-')
  browser=subprocess.Popen([str(exe),'--user-data-dir='+profile,'--no-first-run','--disable-sync','--disable-background-networking','--no-default-browser-check','--window-position='+str(mon['x']+16)+','+str(mon['y']+12),'--window-size=1240,805','--app='+url])
  def watch():
   browser.wait();STOP.set();server.shutdown();shutil.rmtree(profile,ignore_errors=True)
  threading.Thread(target=watch,daemon=True).start()
 threading.Thread(target=scheduler,daemon=True).start()
 server.serve_forever();server.server_close()
if __name__=='__main__':start('--test' in sys.argv)

