"""Local changes and intent mapping. No model or hidden ranking estimates."""
from sources import *
from collections import Counter
import zipfile,csv,io
def ai_export(d,prev=None):
 saved=prev
 if d in BASE and not saved:
  rows=BASE[d]['ai'];saved=dict(start='2026-11-20',end='2026-12-17',clicks=sum(int(x[1]) for x in rows),impressions=BASE[d]['totals'][6],pages=[dict(url=x[0],clicks=int(x[1]),imp=int(x[2]))for x in rows])
 for path in sorted((Path.home()/'Downloads').glob(d+'-Performance-on-Search-Generative-AI-Features-20*.zip'),reverse=True)[:4]:
  try:
   if path.is_symlink() or path.stat().st_size>5000000:continue
   with zipfile.ZipFile(path) as z:
    if any(z.getinfo(x).file_size>2000000 for x in ['Pages.csv','Chart.csv']):continue
    def load(f):return list(csv.reader(io.StringIO(z.read(f+'.csv').decode('utf-8-sig'))))
    raw=load('Chart');rows=load('Pages')
    if raw[0]!=['Date','Clicks','Impressions','CTR'] or len(raw)!=29 or len(rows)<2 or not all(allowed_host(urlsplit(x[0]).hostname or '',d) for x in rows[1:]):continue
    days=sorted((dt.date.fromisoformat(x[0]),int(x[1]),int(x[2])) for x in raw[1:])
    if days[-1][0]>dt.date.today() or (days[-1][0]-days[0][0]).days!=27:continue
    if saved and saved['end']>=days[-1][0].isoformat():continue
    saved=dict(start=days[0][0].isoformat(),end=days[-1][0].isoformat(),clicks=sum(i[1] for i in days),impressions=sum(i[2] for i in days),pages=[dict(url=x[0],clicks=int(x[1]),imp=int(x[2]))for x in rows[1:200]])
  except Exception:continue
 return saved
def discover(d,pl,prev):
 # Use frequency across independent competitor hosts, never array length, for corroboration.
 hosts={}
 for comp in pl['competitors']:
  if not comp.get('matched'):continue
  for term in comp.get('gap',[]):
   if term not in ('تهران','خدمات','قیمت','داشتن','ایران','مناسب','بهترین','شرکت','حرفه','تخصصی','ارائه','پشتیبانی','بیشتر','خرید'):
    hosts.setdefault((comp['target'],term),set()).add(urlsplit(comp['url']).hostname)
 topics=[dict(url=u,word=w,sources=len(h))for (u,w),h in hosts.items() if len(h)>1]
 pl['topics']=sorted(topics,key=lambda x:-x['sources'])[:12]
 pl['ai']=ai_export(d,prev.get('ai'))
 # Match the same issue only on distinct observation dates. Manual reruns never increase its weight.
 before={x['id']:x for x in prev.get('items',[])}
 distinct=bool(prev.get('epoch')) and dt.date.fromtimestamp(prev['epoch'])!=dt.date.fromtimestamp(pl['epoch'])
 for x in pl['items']:
  old=before.get(x['id']);x['consecutive']=old.get('consecutive',1)+int(distinct) if old else 1
  x['first']=old.get('first',prev.get('epoch')) if old else pl['epoch']
  if x['consecutive']>=3 and x['priority']==2 and x['kind'] in ('تیتر اصلی','لینک نامعتبر'):x['priority']=1
  if x['kind']=='تیتر اصلی' and x['url']=='https://mytel.one/products/':x['draft']='محصولات مایتل برای مدیریت تماس و تلفن سازمانی'
  if x['kind']=='نمایش در جست‌وجو':
   # Do not present scraped headings as original copy.
   x['draft']=''
 pl['items'].sort(key=lambda x:(x['priority'],-x['consecutive']))
 pl['briefs']=briefs(d,pl)
def briefs(d,pl):
 by={x['url']:x for x in pl.get('pages',[]) if x.get('status')==200 and 'noindex' not in x['issues']}
 choices={
 'mytel.one':[('/pricing/','پیش از استعلام هزینهٔ ویپ چه اطلاعاتی آماده کنیم؟','برای مقایسهٔ دو پیشنهاد، تعداد داخلی‌ها، تماس‌های هم‌زمان، شعب و ساعات پشتیبانی را یکسان در نظر بگیرید. از ارائه‌دهنده بخواهید هزینهٔ اولیه را از هزینهٔ دوره‌ای جدا کند.','یک نمونهٔ بدون قیمت از فرم نیازسنجی تهیه کنید. هزینهٔ تجهیزات، راه‌اندازی، آموزش و خدمات دوره‌ای فقط بر اساس اقلام مصوب تکمیل شود.','درخواست برآورد متناسب با تعداد داخلی‌ها'),
 ('/voip-crm/','هنگام تماس مشتری، کدام پرونده در CRM باز می‌شود؟','یک شمارهٔ شناخته‌شده، یک شمارهٔ ناشناس و یک شمارهٔ مشترک بین دو مشتری را آزمایش کنید. ثبت زمان، مسئول تماس و نتیجهٔ پیگیری را برای هر حالت جدا بسنجید.','با دادهٔ آزمایشی، تصویر مراحل و فهرست سازگاری تأییدشده را تهیه کنید.','درخواست نمایش سناریوی تماس'),
 ('/products/','محصولات مایتل برای مدیریت تماس و تلفن سازمانی','برای انتخاب راهکار، ابتدا نیاز اصلی را مشخص کنید. پاسخ‌گویی از رایانه، مدیریت تماس‌های صف و اتصال اطلاعات تماس به CRM سه مسئلهٔ متفاوت هستند.','فقط برای محصولاتی که واقعاً ارائه می‌شوند، پیش‌نیاز، محدودیت، راهنما و مسیر آزمایش را نشان دهید.','مشاهدهٔ راهنمای هر محصول')],
 'tehnet.ir':[('/services/network-support-tehran/','هنگام درخواست پشتیبانی شبکه در تهران چه بنویسیم؟','از ساعت شروع و محدودهٔ اثر اختلال شروع کنید. آیا همهٔ کاربران به مشکل خورده‌اند یا فقط یک واحد؟ وضعیت دسترسی به شبکهٔ داخلی و اینترنت را جداگانه توضیح دهید.','یک نمونهٔ گزارش بدون مشخصات مشتری شامل اثر، زمان، اقدام و نتیجهٔ بررسی اضافه کنید. محدوده و زمان پاسخ فقط طبق تعهد واقعی نوشته شود.','ثبت درخواست بررسی شبکه'),
 ('/network-support-contract-guide/','زمان پاسخ و زمان رفع اختلال چه تفاوتی دارند؟','وقتی گزارشی ثبت می‌شود، زمان پذیرش، شروع بررسی و بازگشت سرویس لزوماً یکی نیست. نحوهٔ ثبت و مسئول هر مرحله را در قرارداد مشخص کنید.','جدول خالی شدت، مبدأ زمان، روش اطلاع‌رسانی و مسیر ارجاع بسازید. هیچ زمان تضمینی جدید درج نشود.','دریافت چک‌لیست بررسی قرارداد'),
 ('/services/mikrotik-tehran/','پیش از تغییر تنظیمات میکروتیک چه چیزهایی ثبت شود؟','مدل دستگاه، نسخهٔ فعلی، مسیر دسترسی مدیریتی و سرویس‌های حساس را فهرست کنید. پیش از تغییر، امکان بازگردانی تنظیمات را در محیط جداگانه بررسی کنید.','نسخهٔ محصول و مراحل بازگشت را با کارشناس شبکه بررسی کنید. مشخصات شبکهٔ واقعی را در تصویر نشان ندهید.','درخواست بررسی تنظیمات')]}
 out=[]
 for path,title,body,verify,cta in choices.get(d,[]):
  u='https://'+d+path
  if u in by:out.append(dict(url=u,title=title,body=body,verify=verify,cta=cta))
 if not out:
  for p in list(by.values())[:3]:
   if p['title']:out.append(dict(url=p['url'],title=p['title'],body='هدف صفحه را از دید مراجعه‌کننده مشخص کنید. پرسش اصلی، پاسخ مستند و قدم بعدی را به ترتیب بنویسید.',verify='برای ادعای فنی، نمونهٔ واقعی یا منبع اولیه لازم است.',cta='تعیین گام بعدی بر اساس کاربرد همین صفحه'))
 for x in out:
  x['terms']=[k['q']for k in pl['kw'] if k['url']==x['url']][:4]
  x['competitors']=[r['url']for r in pl['competitors'] if r.get('ok') and r.get('target')==x['url']][:4]
  x['current']=by[x['url']]['title']
  x['issues']=by[x['url']]['issues']
 return out

