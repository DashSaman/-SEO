"""Read-only, same-origin content inventory. One polite stream per brand."""
from pathlib import Path
import sys,json,time,hashlib,re,os,concurrent.futures as cf
import daily as a
import editorial
from public_web import Reader,internal,canonical,split,allowed_host,short_error
WHEEL='persiantools-6.3.0-py3-none-any.whl'
sys.path.insert(0,str(a.HOME/WHEEL))
from persiantools import digits,characters
import lxml.html as lh
from urllib.parse import urlsplit,urljoin
def targets(url,root):
 # Record only fragment names and numeric WordPress page IDs. Never fetch query URLs.
 found=set();host=urlsplit(url).netloc
 for href in root.xpath('.//a[@href]/@href'):
  try:
   dest=urlsplit(urljoin(url,href))
   if dest.scheme!='https' or dest.netloc!=host:continue
   if re.fullmatch('page_id=[0-9]{1,9}',dest.query) and dest.path=='/':
    found.add('/?'+dest.query)
   elif not dest.query and re.fullmatch('[a-zA-Z0-9_-]{1,100}',dest.fragment) and re.fullmatch('/[a-zA-Z0-9/_-]*',dest.path):
    found.add(dest.path+'#'+dest.fragment)
  except ValueError:continue
 return sorted(found)

def link_review(rows):
 known={urlsplit(x['url']).path:set(x['ids']) for x in rows if x.get('ok') and 'ids' in x}
 hits={};unresolved=0
 for x in rows:
  flags=[]
  for v in x.get('references',[]):
   if v.startswith('/?page_id='):flags.append('بررسی مقصد پارامتردار • '+v)
   elif '#' in v:
    path,k=v.split('#',1)
    if path not in known:unresolved+=1
    elif k not in known[path]:flags.append('مقصد پرش در HTML پیدا نشد • '+v)
  if flags:hits[x['url']]=flags
 return hits,unresolved
def normalize(s):
 return ' '.join(characters.ar_to_fa(digits.ar_to_fa(str(s))).replace('\u200c',' ').replace('\u200f',' ').split())
def role(u):
 path=split(u)[1]
 if path.startswith('/product/'):return 'کالا'
 if path in ['/products/','/issabel-call-center-panel/','/mytel-panel-tour/','/call-center/','/voip-crm/','/business-pbx/','/software/','/mytelphone/','/mytelsbc/','/pricing/']:return 'راهکار'
 if path.startswith('/services/') or path in ['/voip-support/','/solutions/','/support/']:return 'خدمت'
 if re.search(r'^/(category|tag|page|product-category|blog/page|author)/',path):return 'بایگانی'
 return 'صفحه و مقاله'
def content(url,body):
 doc=lh.fromstring(body,parser=lh.HTMLParser(no_network=True,recover=True))
 # Related-link navigation is useful evidence even though it is not article prose.
 refs=targets(url,(doc.xpath('//main') or doc.xpath('//body') or [doc])[0])
 ids=sorted({v for v in doc.xpath('//*[@id]/@id|//a[@name]/@name') if re.fullmatch('[a-zA-Z0-9_-]{1,100}',v)})
 for e in doc.xpath('//script|//style|//nav|//footer|//noscript|//form|//aside|//template|//*[@id="comments" or @id="reviews" or @hidden or @aria-hidden="true" or contains(concat(" ", normalize-space(@class), " ")," related ") or contains(@class,"tn-related") or contains(@class,"comment-list")]'):
  if e.getparent()is not None:e.drop_tree()
 # Some landing pages use one article for each step, with the heading outside.
 root=(doc.xpath('//main')or doc.xpath('//body')or [doc])[0]
 def txt(el):return normalize(' '.join(el.itertext()))
 text=txt(root)
 heading=next((txt(x) for x in root.xpath('.//h1')if txt(x)), '')
 title=next((txt(x)for x in doc.xpath('//title')if txt(x)),'')
 cards=[txt(x)[:520] for x in root.xpath('.//article[contains(@class,"mt-product-card")]')][:10]
 links=[(txt(x)[:60],internal(url,x.get('href'))) for x in root.xpath('.//a[@href]') if txt(x)]
 links=[(t,u)for t,u in links if u]
 if not text or re.search('attention required|just a moment|captcha|access denied',title,re.I):raise ValueError('empty')
 return dict(title=title[:205],heading=heading[:205],body=text[:60000],words=len(text.split()),digest=hashlib.sha256(text.encode()).hexdigest(),cards=cards,links=links,ids=ids,references=refs)
def collect(d,root,reuse=False):
 root=Path(root)/d;root.mkdir(exist_ok=True,parents=True)
 r=Reader();base='https://'+d+'/';v=json.loads(a.project(d)['payload'])
 known={canonical(p['url'])for p in v.get('pages',[]) if allowed_host(split(p['url'])[0],d)}
 if not r.permission(base):raise PermissionError('robots')
 sm=set(r.sitemap(base));urls=list(known|sm|{base})
 urls=sorted(u for u in urls if allowed_host(split(u)[0],d)and '?'not in u and not re.search(r'\.(jpg|jpeg|png|pdf|css|js|mp4|zip|xml|json|webp|svg|ico|xlsx|docx?)/?$|/(?:cart|checkout|my-account|wp-admin|wp-json|wp-content|logout|feed|wp-login\.php)(/|$)',u,re.I))
 urls.sort(key=lambda u:role(u)in ('صفحه و مقاله','بایگانی'))
 if len(urls)>900:raise ValueError('review large crawl first')
 print(d,'crawl',len(urls),'known',len(known),'sitemap',len(sm),flush=True)
 result=[];bad=0;consecutive=0
 for i,url in enumerate(urls):
  if i%20==0 and not a.project(d)['active']:break
  path=root/(hashlib.sha256(url.encode()).hexdigest()+'.json');row=dict(url=url,kind=role(url),sitemap=url in sm,at=a.now(),ok=False)
  if reuse and path.is_file()and a.now()-path.stat().st_mtime<86400:
   cache=json.loads(path.read_text('utf8'))
   if cache.get('ok'):result.append(cache);continue
  try:
   final,code,headers,body=r.get(url)
   row.update(status=code,final=final)
   if code==429:row['error']='HTTP 429';consecutive=6
   if code!=200 or 'html' not in headers.get('Content-Type','').lower():raise ValueError('response')
   row.update(content(final,body),ok=True);consecutive=0
  except Exception as e:
   row['error']='HTTP '+str(row['status'])if row.get('status')and row['status']!=200 else short_error(e);bad+=1;consecutive+=1
  temp=path.with_suffix('.tmp');temp.write_text(a.enc(row),'utf8');temp.replace(path);result.append(row)
  if (i+1)%40==0:print(d,i+1,'unreadable',bad,flush=True)
  if consecutive>=6:break
 state=dict(domain=d,expected=len(urls),sitemap=len(sm),known=len(known),urls=[x['url']for x in result],time=a.now(),good=sum(x['ok']for x in result))
 (root/'manifest.json').write_text(a.enc(state),'utf8')
 print(d,'read',len(result),'ok',state['good'],flush=True)
 return state,result



COPY={
'mytel.one':{
 'products':('انتخاب محصول بر پایهٔ مسئله','اگر فقط می‌خواهید داخلی شرکت را روی گوشی یا رایانه پاسخ دهید، از MyTelPhone شروع کنید. برای راه‌اندازی مرکز تلفن، راهنمای نصب را ببینید. اگر تماس‌های بی‌پاسخ بین افراد گم می‌شوند، مسیر پیگیری در پنل را امتحان کنید. برای اتصال شعب و دورکاران، معماری فعلی شبکه را برای بررسی MyTelSBC آماده کنید.','مسیرهای انتخاب محصول را مقایسه کنید'),
 'issabel-call-center-panel':('پیگیری یک تماس بی‌پاسخ را از نزدیک ببینید','یک نمونه تماس بی‌پاسخ را انتخاب کنید. در تور پنل بررسی کنید مدیر از کجا وضعیت پیگیری و عملکرد کارشناس را می‌بیند. برای جلسهٔ معرفی، مشخص کنید تماس در کدام صف از دست می‌رود و چه کسی باید آن را پیگیری کند.','مشاهدهٔ تور پنل و تمرین پیگیری'),
 'issabel-download-install':('مرکز تلفن را پیش از استقرار آزمایش کنید','فایل ISO برای راه‌اندازی مرکز تلفن است. ابتدا مشخصات فایل و پیش‌نیازهای ماشین مجازی را با راهنمای همان نسخه تطبیق دهید. در محیط آزمایشی دو داخلی تعریف کنید و پاسخ‌گویی یک تماس داخلی را بررسی کنید. تغییر مسیر تماس‌های واقعی به طرح بازگشت نیاز دارد.','بررسی نسخه و راهنمای اولین تماس'),
 'mytelsbc':('ارتباط داخلی‌های دورکار و شعب','اگر کارشناس از بیرون دفتر به داخلی شرکت نیاز دارد، ابتدا محل مرکز تلفن، تعداد شعب و روش اتصال فعلی را مشخص کنید. در جلسهٔ فنی بررسی کنید MyTelSBC در کدام نقطه قرار می‌گیرد و چه دسترسی‌هایی باید محدود بمانند.','بررسی مسیر ارتباط شعب بدون ارسال رمز'),
 'mytelphone':('پاسخ به داخلی شرکت از گوشی یا رایانه','برای پاسخ‌گویی روی رایانهٔ ویندوزی یا گوشی اندرویدی، راهنمای دستگاه خود را انتخاب کنید. پیش از شروع، مجاز بودن اتصال داخلی را از مدیر مرکز تلفن بپرسید. اولین تماس را با یک همکار آزمایش کنید و صدای دوطرفه را بررسی کنید.','مشاهدهٔ راهنمای نصب و اولین تماس'),
 'voip-crm':('از تماس تا پروندهٔ مشتری','پیش از انتخاب اتصال، مشخص کنید از ثبت تماس چه می‌خواهید. نمایش پرونده با زنگ تلفن، شماره‌گیری از داخل CRM و ثبت نتیجه سه نیاز متفاوت‌اند. نام و نسخهٔ CRM و مرکز تلفن را برای بررسی سازگاری آماده کنید.','بررسی یک سناریو با دادهٔ آزمایشی'),
 'pricing':('برای برآورد هزینه چه آماده کنیم؟','تعداد داخلی‌ها، کاربران هم‌زمان، صف‌ها و نیاز به ضبط یا اتصال CRM را بنویسید. در استعلام بخواهید هزینهٔ راه‌اندازی، مجوز و پشتیبانی جداگانه توضیح داده شوند.','درخواست برآورد متناسب با نیاز')
},
'tehnet.ir':{
 'services/network-support-tehran':('برای عیب‌یابی از اثر مشکل شروع کنید','زمان شروع اختلال، تعداد افراد درگیر و آخرین تغییری را که پیش از آن رخ داده ثبت کنید. اگر فقط یک سیستم درگیر است، این نکته را همان ابتدا بگویید. این اطلاعات به انتخاب میان بررسی از راه دور و بازدید حضوری کمک می‌کند.','شرح اختلال بدون ارسال اطلاعات ورود'),
 'services/server-virtualization':('پیش از انتقال سرور چه باید مشخص شود؟','فهرست سرویس‌ها، منابع مصرفی، وابستگی‌ها و مدت توقف قابل‌قبول را جمع کنید. برای مقایسهٔ پیشنهادها، آزمون بازیابی، مسئول هر مرحله و مسیر بازگشت را جداگانه بخواهید.','بررسی دامنهٔ مهاجرت و معیار تحویل'),
 'services/network-security':('دامنهٔ بررسی امنیت را مشخص کنید','برای جلسهٔ اول، فهرست سرویس‌های حیاتی و مسئول تأیید تغییرات را آماده کنید. محدودهٔ مجاز بررسی، روش گزارش و راه بازگشت هر تغییر باید پیش از اجرا روشن باشد. رمز یا فایل پیکربندی را در فرم عمومی نفرستید.','تعریف دامنهٔ بررسی'),
 'services/mikrotik-tehran':('برای تنظیم روتر چه اطلاعاتی لازم است؟','مدل دستگاه، نسخهٔ RouterOS، تعداد مسیرهای اینترنت و نشانهٔ مشکل را بنویسید. پیش از تغییر تنظیمات، معیار موفقیت و روش بازگشت به وضعیت قبلی را مشخص کنید.','ثبت مدل و شرح نیاز بدون رمز'),
 'services/enterprise-wifi':('پوشش بی‌سیم را در ساعات شلوغ بسنجید','نقشهٔ فضای کاری، تعداد کاربران هم‌زمان و نقطه‌هایی را که ارتباط افت می‌کند مشخص کنید. برای تحویل، آزمون را در محل واقعی کار و با دستگاه‌های معمول تیم تعریف کنید.','درخواست بررسی پوشش')
}}
def product_text(x):
 name=x['heading']or x['title'];code=x['url'].rstrip('/').split('/')[-1].upper()
 model=re.split(r'\s*[—–|]\s*',name)[0]
 if 'کابل'in name:
  check='محل نصب، طول مسیر و نوع روکش را با نوشتهٔ روی حلقه تطبیق دهید. برای مقایسهٔ دو استعلام، متراژ بسته و نتیجهٔ آزمون مربوط به همان نمونه را جداگانه بخواهید.'
 elif 'کیستون'in name:
  check='پیش از سفارش، عرض جای نصب و نوع قاب را بررسی کنید. عکس پشت و روی ماژول و کد سازنده را برای تطبیق نوع پورت و نوع کابل بخواهید.'
 elif 'پریز'in name:
  check='رنگ به‌تنهایی مدل را مشخص نمی‌کند. کد مرجع، نوع قاب و مشخصات الکتریکی درج‌شده روی قطعه را با نیاز پروژه و نظر برق‌کار تطبیق دهید.'
 elif 'سوکت'in name:
  check='نوع رشته و قطر کابل را با مشخصات سوکت بسنجید. تعداد قطعات هر بسته و سازگاری ابزار مورد استفاده را پیش از سفارش کنترل کنید.'
 else:check='مدل، کد مرجع و واحد فروش را از روی تصویر برچسب و پیش‌فاکتور تطبیق دهید.'
 return ('پیش از سفارش '+model[:90],check+' برای پیگیری این ردیف کد '+code+' را ذکر کنید.'+(' برند یا مدل این ردیف هنوز قطعی نیست. پیش از خرید، تصویر برچسب و کد سازنده را بخواهید.' if 'نیازمند تأیید'in name else ''),'استعلام مشخصات و واحد فروش '+code)
def publish_scan(state,rows):
 d=state['domain'];prior=a.read('catalog:'+d,{})
 old={i['url']:i for i in prior.get('rows',[])}
 if not rows or len(rows)<state['expected']or state['good']<max(1,int(.9*len(rows)))or (prior and len(rows)<.85*prior['expected']):
  a.log(d,'error','پایش متن کامل ناقص است. دادهٔ سالم قبلی حفظ شد.');a.save('catalog-error:'+d,dict(at=a.now(),ok=state['good'],expected=state['expected']));return False
 index={};entries=[];duplicates={};link_flags,unknown_targets=link_review(rows)
 for x in rows:
  if x.get('ok')and x['kind']=='کالا':
   key=re.sub(r'\s*[—–-]\s*tn-sn-\d+.*','',x['heading'].lower());duplicates.setdefault(key,[]).append(x['url'])
 for x in rows:
  u=x['url'];path=split(u)[1].strip('/');previous=old.get(u,{});text=x.get('body','')
  entry={k:x.get(k)for k in ('url','kind','status','ok','at','title','heading','words','digest','sitemap','error')}
  gaps=list(link_flags.get(u,[]));draft=None;verify=[];evidence=[];peers=[]
  if not x['ok']:gaps.append('متن قابل خواندن نبود')
  else:
   if not x['heading']and x['kind']!='بایگانی':gaps.append('عنوان اصلی پیدا نشد')
   if not x['title']:gaps.append('عنوان مرورگر پیدا نشد')
   if x['kind']=='کالا':
    key=re.sub(r'\s*[—–-]\s*tn-sn-\d+.*','',x['heading'].lower());peers=[p for p in duplicates.get(key,[])if p!=u]
    if peers:gaps.append('نام مشابه با کد دیگری وجود دارد')
    if 'نیازمند تأیید'in x['heading']:gaps.append('برند، مدل یا پورت قطعی نیست')
    if 'واحد فروش: نیازمند تأیید'in text:gaps.append('واحد فروش تأیید نشده است')
    if 'هنوز آماده نیست'in text:gaps.append('جای‌نگهدار محتوای آماده‌نشده')
    verify=['عکس برچسب همان کالا','کد سازنده و واحد فروش','تطبیق ادعای فنی با سند سازنده']
    draft=product_text(x)
   elif path in COPY.get(d,{}):
    draft=COPY[d][path];entry['kind']='راهکار'if d=='mytel.one'else'خدمت'
    verify=['تطبیق با نسخهٔ فعلی و حدود خدمت','تأیید مسیر دکمه و مثال توسط مسئول محصول']
   if entry['kind'] in ('کالا','راهکار','خدمت'):
    if not re.search('استعلام|درخواست|تماس با|مشاوره|دانلود|ثبت مشکل|ثبت سفارش|دمو|نمایش تور|ثبت تیکت',text):gaps.append('گام بعدی مشتری پیدا نشد')
    if not re.search('پیش نیاز|محدودیت|نیازمند|شرایط|سازگار|نیاز دارد|استثنا|تطبیق|قبل از|پیش از',text):gaps.append('شرط انتخاب یا محدودیت روشن نیست')
   if x.get('words',0)<70 and x['kind']!='بایگانی':gaps.append('متن کوتاه است، پاسخ به نیاز کاربر بازبینی شود')
   if not x.get('links')and entry['kind']!='بایگانی':gaps.append('پیوند داخلی در متن پیدا نشد')
   evidence=[text[:215]]+[v[:135] for v in x.get('cards',[])]
  style=editorial.review(text)if text and entry['kind']!='بایگانی' else []
  if draft:style+=['پیش‌نویس • '+s for s in editorial.review(draft[1],True)]
  entry.update(style=style,changed=bool(previous.get('digest')and x.get('digest')and previous['digest']!=x['digest']),gaps=gaps,peers=peers,draft=draft,verify=verify,proof=evidence)
  if previous.get('digest')==x.get('digest')and previous.get('gaps')==gaps:entry['runs']=previous.get('runs',1)+1
  else:entry['runs']=1
  entry['priority']=(0 if not x['ok'] else 1 if any('قطعی نیست'in i or 'مشابه'in i for i in gaps)else 2 if gaps and entry['kind']in ('کالا','راهکار','خدمت') else 3 if gaps else 4)
  entries.append(entry)
 entries.sort(key=lambda i:(i['priority'],-i['runs'],i['url']))
 summary={k:v for k,v in state.items()if k!='urls'}
 summary['style']=sum(bool(x['style']) for x in entries)
 summary.update(linkReviewPages=len(link_flags),unverifiedFragments=unknown_targets,linkReviewFindings=sum(map(len,link_flags.values())))
 summary.update(drafts=sum(bool(v['draft'])for v in entries),flagged=sum(bool(v['gaps'])for v in entries),products=sum(v['kind']=='کالا' for v in entries),changed=sum(v['changed']for v in entries),similar=sum(bool(v['peers'])for v in entries),new=sum(v['url']not in old for v in entries)if old else None,missing=[u for u in old if u not in set(state['urls'])],uncertain=sum('برند، مدل یا پورت قطعی نیست'in v['gaps']for v in entries))
 if prior:a.save('private:catalog-backup:'+d,prior)
 a.save('catalog:'+d,dict(summary,rows=entries));a.save('catalog-error:'+d,{})
 a.log(d,'catalog',f"خواندن متن {state['good']} از {state['expected']} نشانی • {summary['changed']} تغییر • {summary['drafts']} پیش‌نویس بازبینی. انتشار صفر.")
 return summary
def daily_scan():
 import msvcrt,tempfile
 a.init()
 with (a.DATA/'catalog.lock').open('a+b')as lock:
  lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  def run(site):
   d=site['d']
   if not site['active']or a.now()-a.read('catalog:'+d,{}).get('time',0)<86400 or a.now()-a.read('catalog-error:'+d,{}).get('at',0)<10800:return
   try:
    with tempfile.TemporaryDirectory(dir=a.DATA)as tmp:
     state,rows=collect(d,tmp)
     if a.project(d)['active']:publish_scan(state,rows)
   except Exception as e:
    a.save('catalog-error:'+d,dict(at=a.now(),error=type(e).__name__));a.log(d,'error','بررسی متن کامل انجام نشد. نوبت تکرار سه ساعت دیگر است.')
  with cf.ThreadPoolExecutor(2)as pool:list(pool.map(run,a.directory()))
if __name__=='__main__'and sys.argv[1:]==['--scan']:
 daily_scan()
 from maintenance import maintain
 maintain()

