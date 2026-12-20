"""Upload-Post adapter. Separate DPAPI-protected bindings, a fixed origin and one outbox per website."""
from daily import db,project,log,read,save,enc,now,DATA,HOME,day,ORIG
from public_web import Reader,clean,canonical
import json,os,ctypes as ct,subprocess,hashlib,time,base64,html,tempfile,re,threading,datetime as dt
from pathlib import Path
from urllib.parse import urlsplit,quote
from xml.etree import ElementTree as ET
from email.utils import parsedate_to_datetime
NETS=('x','facebook','instagram')
PROFILES={'mytel.one':'default','tehnet.ir':'tehnet'}
LESSONS={
'mytel.one':[
('/voip-crm/','قبل از اتصال تلفن به CRM','اگر یک مشتری با دو شماره تماس بگیرد، کدام پرونده باید باز شود؟ پیش از اتصال تلفن و CRM، رفتار سیستم را برای شماره تکراری، مشتری ناشناس و تماس ازدست‌رفته مشخص کنید.'),
('/ivr/','منوی تلفنی را مثل یک مشتری امتحان کنید','یک بار بدون انتخاب هیچ کلیدی تماس بگیرید. بار دوم گزینه نامعتبر بزنید. آیا هر دو مسیر به راهنمای روشن یا اپراتور می‌رسند؟ همین دو آزمون را در خارج از ساعت کاری هم انجام دهید.'),
('/call-center/','زمان انتظار را از کجا می‌سنجید؟','برای بررسی انتظار مشتری، زمان پخش منوی صوتی، ماندن در صف و انتقال بین واحدها را جدا ثبت کنید. کوتاه بودن یکی از این سه زمان به‌تنهایی تجربه مشتری را نشان نمی‌دهد.'),
('/issabel-extension-not-registering/','وقتی داخلی ثبت نمی‌شود','ابتدا دامنه اختلال را مشخص کنید. یک داخلی درگیر است، همه تلفن‌های یک شعبه یا کل سازمان؟ ساعت شروع مشکل و آخرین تغییر را همراه گزارش فنی ثبت کنید.'),
('/mytelphone/','پیش از استفاده روزمره از تلفن نرم‌افزاری','یک تماس آزمایشی ورودی و یک تماس خروجی بگیرید. صدای دوطرفه، دستگاه صوتی انتخاب‌شده و رفتار برنامه هنگام اتصال هدست را جداگانه بررسی کنید.'),
('/after-hours-phone-call-routing/','پایان ساعت کاری را آزمایش کنید','دو تماس، یکی پیش از پایان ساعت کاری و دیگری پس از آن، ثبت کنید. مسیر تماس در روز تعطیل و پیام راهنمای تماس‌گیرنده را هم در برنامه آزمون بگذارید.')],
'tehnet.ir':[
('/network-support-contract-guide/','در قرارداد پشتیبانی شبکه چه بنویسیم؟','زمان پاسخ اولیه، زمان شروع رسیدگی و زمان بازگردانی خدمت را جدا تعریف کنید. برای هرکدام مشخص کنید زمان از چه رویدادی آغاز می‌شود و چه کسی آن را ثبت می‌کند.'),
('/lab/subnet-calculator/','پیش از تقسیم شبکه','تعداد دستگاه‌های هر بخش، فضای رشد، درگاه‌ها و نشانی‌های رزروشده را بنویسید. بعد از انتخاب زیرشبکه‌ها، هم‌پوشانی محدوده‌ها را بررسی کنید.'),
('/services/network-support-tehran/','یک گزارش اختلال مفید','زمان شروع، محدوده اثر، سرویس‌های درگیر و آخرین تغییر را ثبت کنید. اگر اینترنت یک اتاق قطع شده، وضعیت اتاق‌های دیگر هم برای تشخیص دامنه اختلال مهم است.'),
('/services/server-virtualization/','پیش از انتقال ماشین مجازی','برای هر سرویس، وابستگی به ذخیره‌ساز، شبکه و ترتیب روشن شدن ماشین‌ها را ثبت کنید. یک برنامه بازگشت قابل آزمون هم برای روز انتقال داشته باشید.'),
('/services/network-monitoring/','هشدار شبکه باید به یک اقدام برسد','برای هر هشدار، مسئول رسیدگی، سطح فوریت و اولین اقدام بررسی را تعیین کنید. فهرست هشدارهایی را که هیچ اقدامی به دنبال ندارند جداگانه مرور کنید.'),
('/services/network-setup-tehran/','روز تحویل شبکه','نقشه اتصال‌ها، برچسب پورت‌ها، فهرست تجهیزات و نتیجه آزمون تحویل را کنار هم نگه دارید. مشخص کنید چه کسی پس از تغییر بعدی مسئول به‌روزرسانی مستندات است.')]
}
class Blob(ct.Structure):_fields_=[('size',ct.c_uint32),('data',ct.POINTER(ct.c_ubyte))]
def protect(raw,encrypt=True):
 arr=(ct.c_ubyte*len(raw)).from_buffer_copy(raw);a=Blob(len(raw),arr);b=Blob()
 fn=ct.windll.crypt32.CryptProtectData if encrypt else ct.windll.crypt32.CryptUnprotectData
 if not fn(ct.byref(a),None,None,None,None,1,ct.byref(b)):raise RuntimeError('ذخیرهٔ امن کلید ممکن نشد.')
 try:return ct.string_at(b.data,b.size)
 finally:ct.windll.kernel32.LocalFree(b.data)
def api(key,path,fields=None,photo=None):
 import requests
 if not key or len(key)>550 or any(c.isspace() for c in key):raise RuntimeError('کلید محلی معتبر نیست.')
 with requests.Session() as ss:
  ss.trust_env=False
  try:
   r=ss.request('POST' if fields else 'GET','https://api.upload-post.com/api/'+path,headers={'Authorization':'Apikey '+key},data=fields,files={'photos[]':('didban.png',photo,'image/png')} if photo else None,timeout=(8,65),allow_redirects=False)
   if r.status_code not in (200,201,202):raise RuntimeError('Upload-Post • HTTP '+str(r.status_code))
   out=r.json()
   if not isinstance(out,dict):raise ValueError()
   return out
  except (requests.RequestException,ValueError):raise RuntimeError('پاسخ قطعی انتشار دریافت نشد.')
def key_for(d):
 b=read('private:'+d)
 if not b:raise RuntimeError('کلید محلی این سایت ثبت نشده است.')
 return protect(base64.b64decode(b),False).decode()
def profile(key,name):
 a=api(key,'uploadposts/users')
 return next((v for v in a.get('profiles',[]) if v.get('username')==name),None)
def mapping(p):
 if not p or p.get('blocked'):raise RuntimeError('پروفایل انتخاب‌شده قابل استفاده نیست.')
 out={}
 for n in NETS:
  acct=p.get('social_accounts',{}).get(n)
  if not isinstance(acct,dict) or acct.get('reauth_required'):continue
  if n=='facebook':
   if p.get('facebook_page_id') and p.get('facebook_page_name'):out[n]=dict(label=clean(p['facebook_page_name'],90),ref=str(p['facebook_page_id']))
  elif acct.get('handle'):out[n]=dict(label=clean(acct['handle'],90),ref=str(acct['handle']).lower().lstrip('@'))
 if not out:raise RuntimeError('حساب متصل یا صفحهٔ فیسبوک ثابت پیدا نشد.')
 return out
def validate_binding(d,p,targets):
 if (d in PROFILES and p.get('username')!=PROFILES[d]) or (d not in PROFILES and p.get('username','').casefold() in PROFILES.values()):
  raise RuntimeError('این پروفایل متعلق به سایت انتخاب‌شده نیست.')
 if d=='mytel.one':
  expected={'instagram':'mytel.one','x':'mytelone','facebook':'mytel.one'}
  if any(v['label'].lower().lstrip('@')!=expected[k] for k,v in targets.items()):raise RuntimeError('حساب با هویت مایتل هم‌خوان نیست.')
 elif any('mytel' in v['label'].lower() for v in targets.values()):raise RuntimeError('حساب مایتل برای سایت دیگر قابل استفاده نیست.')
 from daily import directory
 for r in directory():
  if r['d']==d:continue
  existing=read('bind:'+r['d'],{}).get('targets',{})
  if any(existing.get(n,{}).get('ref')==x['ref']for n,x in targets.items()):raise RuntimeError('این مقصد به برند دیگری متصل است.')
def connect(d,key,name):
 if not key:key=key_for(d)
 account=api(key,'uploadposts/me');p=profile(key,name);tar=mapping(p);validate_binding(d,p,tar)
 cfg=dict(profile=name,targets=tar,enabled=False,checked=now(),remaining=account.get('api_usage',{}).get('remaining'),reset=account.get('api_usage',{}).get('resets_at'),note='حساب‌ها را بررسی کنید و انتشار خودکار را جداگانه فعال کنید.')
 with db() as c:
  c.executemany('INSERT OR REPLACE INTO kv VALUES(?,?)',[('private:'+d,enc(base64.b64encode(protect(key.encode())).decode())),('bind:'+d,enc(cfg))])
 log(d,'social','اتصال محلی تأیید شد. انتشار تا فعال‌سازی متوقف است.')
def setting(d):
 cfg=read('bind:'+d,{})
 if not cfg:
  snap=read('discovery:'+d,{})
  return dict(connected=False,enabled=False,profile=snap.get('profile') or PROFILES.get(d),labels=snap.get('labels',{}),remaining=snap.get('remaining'),reset=snap.get('reset'),checked=snap.get('checked'),note=snap.get('note') or ('برای اجرای مستقل، اتصال محلی لازم است.' if snap else 'پروفایل این سایت متصل نیست.'))
 return dict(connected=True,labels={n:x['label'] for n,x in cfg['targets'].items()},**{k:cfg.get(k)for k in ('profile','enabled','checked','remaining','reset','note','nets','feedSince')})
def toggle(d,enabled,nets,news=False):
 cfg=read('bind:'+d,{})
 if not cfg or (enabled and (not nets or not all(n in cfg['targets'] for n in nets))):raise RuntimeError('ابتدا پروفایل و مقصدها را بررسی کنید.')
 cfg.update(enabled=bool(enabled),nets=list(dict.fromkeys(nets)),feedSince=(cfg.get('feedSince') or now()) if enabled and news else None,note='هر ۷۲ ساعت حداکثر یک موضوع در شبکه‌های انتخابی' if enabled else 'انتشار متوقف است')
 save('bind:'+d,cfg);log(d,'social',cfg['note'])
def image_bytes(d,p):
 # A typographic card rendered by the installed browser, without desktop input.
 import html
 exe=next((Path(os.getenv(v,''))/f for v,f in [('ProgramFiles','Google/Chrome/Application/chrome.exe'),('ProgramFiles(x86)','Microsoft/Edge/Application/msedge.exe')]if (Path(os.getenv(v,''))/f).is_file()),None)
 if not exe:raise RuntimeError('مرورگر برای کارت اینستاگرام نصب نیست.')
 brand=project(d)['label'];color='#12336a' if d=='mytel.one' else '#0e4654'
 font=base64.b64encode((HOME/'vazirmatn.woff2').read_bytes()).decode()
 with tempfile.TemporaryDirectory(prefix='didban-card-') as fol:
  dest=Path(fol);file=dest/'index.html';img=dest/'card.png'
  file.write_text('''<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none';font-src data:;style-src 'unsafe-inline'"><style>@font-face{font-family:V;src:url(data:font/woff2;base64,'''+font+''')}*{box-sizing:border-box}body{margin:0;width:1080px;height:1350px;direction:rtl;border-top:24px solid #33ccb4;background:'''+color+''';color:white;padding:90px;font:42px/1.82 V;display:flex;flex-direction:column;justify-content:space-between}b{color:#a7f3e5}h1{font-size:66px;line-height:1.55;margin:0 0 42px}p{margin:0}footer{direction:ltr;letter-spacing:1px;color:#a7f3e5}</style><body><b>'''+html.escape(brand[:40])+'''</b><div><h1>'''+html.escape(p['title'])+'''</h1><p>'''+html.escape(p['body'])+'''</p></div><footer>'''+html.escape(d)+'''</footer></body>''',encoding='utf8')
  subprocess.run([str(exe),'--headless=new','--disable-gpu','--disable-sync','--disable-background-networking','--no-default-browser-check','--no-first-run','--hide-scrollbars','--force-device-scale-factor=1','--window-size=1080,1350','--user-data-dir='+str(dest/'user'),'--screenshot='+str(img),file.as_uri()],capture_output=True,timeout=45,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
  result=img.read_bytes()
  if result[16:24]!=bytes.fromhex('0000043800000546'):raise ValueError('photo size')
  return result
def read_feed(d,fetch=None):
 from public_web import allowed_host
 url,code,_,text=(fetch or Reader().get)('https://'+d+'/feed/',3000000)
 if code!=200 or re.search('<!DOCTYPE|<!ENTITY',text,re.I):raise ValueError('rss')
 feed=ET.fromstring(text);out=[]
 for x in feed.findall('./channel/item')[:25]:
  try:
   u=canonical(x.findtext('link') or '');title=clean(x.findtext('title'),120)
   when=int(parsedate_to_datetime(x.findtext('pubDate') or '').timestamp())
   if not allowed_host(urlsplit(u).hostname,d) or not 8<=len(title)<=85 or when>now() or not re.search('[آ-ی]',title):continue
   if re.search(r'[<>@#{}]|https?://|www\.|رمز عبور|قیمت|تومان|تخفیف|تضمین|درصد|اولین|بهترین|[۰-۹0-9]+٪',title,re.I):continue
   out.append(dict(id=hashlib.sha256(u.encode()).hexdigest()[:20],url=u,title=title,source='RSS',body='در وبلاگ ما بخوانید • «'+title+'»',publishedAt=when))
  except (ValueError,TypeError,OverflowError,UnicodeError):continue
 return sorted(out,key=lambda a:-a['publishedAt'])
def sync_feed(d):
 last=read('feed:'+d,{})
 if now()-last.get('ts',0)<86400:return
 try:
  items=read_feed(d)
  save('feed:'+d,dict(ts=now(),ok=True,items=items))
  log(d,'feed','خوراک عمومی بررسی شد • '+str(len(items))+' عنوان قابل بررسی. نوشته‌های پیش از فعال‌سازی منتشر نمی‌شوند.')
 except Exception:
  save('feed:'+d,dict(ts=now(),ok=False,items=last.get('items',[])))
  log(d,'feed','خوراک RSS امروز در دسترس نبود. ارسال خودکار از خوراک متوقف است.')
def drafts(d,pl):
 by={x['url']:x for x in pl.get('pages',[]) if x.get('status')==200 and 'noindex' not in x['issues']}
 out=[]
 cfg=read('bind:'+d,{});feed=read('feed:'+d,{})
 if cfg.get('enabled') and cfg.get('feedSince') and feed.get('ok') and now()-feed.get('ts',0)<36*3600:
  for post in feed['items']:
   if post['publishedAt']>cfg['feedSince'] and now()-post['publishedAt']<30*86400 and post['url'] in by and post.get('url','').startswith('https://'+d+'/'):
    out.append(post)
 for path,title,body in LESSONS.get(d,[]):
  url='https://'+d+path
  if url not in by:continue
  i=hashlib.sha256(url.encode()).hexdigest()[:20]
  out.append(dict(id=i,title=title,body=body,url=url,source=by[url]['title']))
 for x in read('campaigns:'+d,[]):
  if x['url'] in by:out.append(x)
 unique={}
 for x in out:unique.setdefault(x['id'],x)
 return list(unique.values())
def add_campaign(d,x):
 u=canonical(x['url']);title=clean(x.get('title'),65);body=clean(x.get('body'),210)
 if not u.startswith('https://'+d+'/') or len(title)<4 or len(body)<20 or re.search(r'https?://|www\.|[\w.-]+@',title+' '+body,re.I):raise RuntimeError('نشانی همین سایت و متن معتبر بدون لینک یا ایمیل وارد کنید.')
 if not any(p['url']==u and p['status']==200 for p in json.loads(project(d)['payload']).get('pages',[])):raise RuntimeError('نشانی باید در آخرین خزش تأیید شده باشد.')
 a=read('campaigns:'+d,[]);i=hashlib.sha256((u+title+body).encode()).hexdigest()[:20]
 if any(b['id']==i for b in a):raise RuntimeError('این متن قبلاً ثبت شده است.')
 a.append(dict(id=i,title=title,body=body,url=u,source='متن ثبت‌شده توسط مدیر'));save('campaigns:'+d,a)
 log(d,'draft','متن جدید به صف اجتماعی اضافه شد.')
def state(d):
 with db() as c:a=[dict(x)for x in c.execute('SELECT * FROM posts WHERE d=? ORDER BY created DESC',(d,))]
 for r in a:r.update(json.loads(r.pop('details')))
 return a
def write(d,i,n,status,details):
 with db() as c:c.execute('UPDATE posts SET state=?,details=? WHERE d=? AND id=? AND network=?',(status,enc(details),d,i,n))
 log(d,'social',n+' • '+status+' • '+details['title'])
def check_post(d,row,key):
 details={k:row[k]for k in ('title','request','url')};n=row['network']
 r=api(key,'uploadposts/status?request_id='+quote(row['request'],safe=''))
 entry=next((x for x in r.get('results',[]) if x.get('platform')==n),{})
 if r.get('status')=='completed' and entry.get('success') is True and (entry.get('post_url') or entry.get('post_id') or str(entry.get('message','')).lower()=='published'):
  details['published']=now()
  if str(entry.get('post_url','')).startswith('https://'):details['permalink']=entry['post_url']
  write(d,row['id'],n,'published',details)
 elif r.get('status') in ('failed','cancelled') or entry.get('success') is False:write(d,row['id'],n,'failed',details)
 elif now()-row['created']>86400:write(d,row['id'],n,'unknown',details)
def amend(d,cfg,**change):
 # Never overwrite a simultaneous pause, account switch or scope reduction.
 new=dict(cfg,**change)
 with db() as c:
  if not c.execute('UPDATE kv SET v=? WHERE k=? AND v=?',(enc(new),'bind:'+d,enc(cfg))).rowcount:return False
 cfg.update(change);return True
def prepare(d,pl,send=False):
 posts=drafts(d,pl);cfg=read('bind:'+d,{})
 if not send or not cfg or not cfg.get('enabled') or not project(d)['active']:return posts
 key=key_for(d);rows=state(d)
 for row in rows:
  if row['state']=='pending':check_post(d,row,key)
 if any(row['state'] in ('pending','unknown','sending') for row in state(d)):return posts
 if cfg.get('retryAfter',0)>now():return posts
 if rows and now()-max(r['created']for r in rows)<72*3600:return posts
 p=next((entry for entry in posts if entry['id'] not in {r['id']for r in rows}),None)
 if not p or now()-pl.get('epoch',0)>36*3600:return posts
 import editorial
 reasons=editorial.review(p.get('title','')+'\n'+p.get('body',''),True)
 if reasons:
  if amend(d,cfg,note='بازبینی نگارش پیش از ارسال • '+reasons[0],retryAfter=now()+21600):log(d,'social','توقف متن برای بازبینی نگارش • '+reasons[0])
  return posts
 if not amend(d,cfg,retryAfter=now()+21600):return posts
 profile_now=profile(key,cfg['profile']);tar=mapping(profile_now)
 if tar!=cfg['targets']:
  if amend(d,cfg,enabled=False,note='مقصدها تغییر کرده‌اند. انتشار متوقف شد.'):log(d,'social',cfg['note'])
  return posts
 validate_binding(d,profile_now,tar)
 account=api(key,'uploadposts/me');usage=account.get('api_usage') or {}
 if not amend(d,cfg,remaining=usage.get('remaining'),reset=usage.get('resets_at'),checked=now()):return posts
 if not usage.get('unlimited') and int(usage.get('remaining') or 0)<len(cfg['nets']):
  if amend(d,cfg,note='سهمیه برای همهٔ مقصدهای انتخابی کافی نیست.'):log(d,'social',cfg['note'])
  return posts
 if not amend(d,cfg,note='سهمیه بررسی شد. هر ۷۲ ساعت حداکثر یک موضوع ارسال می‌شود.'):return posts
 page=Reader().page(p['url'])
 if page['status']!=200 or page['url'].rstrip('/')!=p['url'].rstrip('/') or 'noindex' in page['issues']:return posts
 if p['source']=='RSS':
  from public_web import norm
  if norm(p['title']) not in norm(page['title']+' '+page['h1']) or 'canonical متفاوت' in page['issues']:return posts
 photo=image_bytes(d,p) if 'instagram'in cfg['nets'] else None
 for n in cfg['nets']:
  current=read('bind:'+d,{})
  if p['source']=='RSS' and current.get('feedSince')!=cfg.get('feedSince'):break
  if not project(d)['active'] or not current.get('enabled') or current['targets']!=tar or current['profile']!=cfg['profile'] or n not in current['nets']:break
  rid='didban-'+p['id']+'-'+n;desc=dict(request=rid,title=p['title'],url=p['url'])
  with db() as c:
   if not c.execute('INSERT OR IGNORE INTO posts VALUES(?,?,?,?,?,?)',(d,p['id'],n,'sending',now(),enc(desc))).rowcount:continue
  try:
   txt=p['body'] if n=='x' else p['title']+'\n\n'+p['body']+'\n\n'+p['url']
   fields={'user':cfg['profile'],'platform[]':n,'title':txt,'request_id':rid,'async_upload':'true'}
   if n=='facebook':fields['facebook_page_id']=tar[n]['ref']
   reply=api(key,'upload_photos' if n=='instagram' else 'upload_text',fields,photo if n=='instagram' else None)
   if reply.get('request_id'):desc['request']=str(reply['request_id']);write(d,p['id'],n,'pending',desc)
   else:write(d,p['id'],n,'unknown',desc);break
  except Exception:write(d,p['id'],n,'unknown',desc);break
 return posts

