"""Short Telegram HTML reports, escaped field by field. Only aggregate search metrics in scheduled delivery."""
import html,json,datetime as dt
import daily as a
from urllib.parse import urlsplit,unquote
from public_web import norm
DOMAINS=('mytel.one','tehnet.ir')
def safe(v,n=110):return html.escape(str(v if v is not None else '—').replace('\n',' ')[:n],quote=True)
def fa(x):return safe(x).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
def stamp(t):return fa(dt.datetime.fromtimestamp(t).strftime('%Y/%m/%d • %H:%M')) if t else '—'
HELP="""<b>👋 دستیار فارسی دیدبان</b>

🎙 ویس تا ۳۰ ثانیه یا متن آزاد بفرستید. نمونه‌ها
• سه عبارت مایتل که نمایش داشتن ولی کلیک نگرفتن رو پیدا کن.
• برای خدمات شبکهٔ تهران نتورک دو عنوان و یک کپشن بنویس.
• همون رو کوتاه‌تر و رسمی‌تر کن.

🤝 پیام‌های چندبخشی بین دستیارهای محلی تقسیم می‌شوند. شمارهٔ درخواست و نتیجه در همین چت می‌آید.

<b>میان‌برهای سریع</b>

📊 /report  گزارش هر دو سایت
🔹 /mytel  مایتل
🔸 /tehnet  تهران نتورک
🔎 /rivals  مقایسهٔ رقبا
🎯 /keywords  کلمات کلیدی
✍️ /content  طرح محتوا
📣 /social  وضعیت انتشار
🧰 /tasks  کارهای اولویت‌دار

<b>⚙️ فرمان‌های اجرایی</b>
/audit_mytel  بررسی مجدد مایتل
/audit_tehnet  بررسی مجدد تهران نتورک
/audit_all  بررسی هر دو سایت
/backup  نسخهٔ محلی پنل

🛡 فقط مالک ربات دسترسی دارد. رمز نفرستید. این گفت‌وگو مجوز اجرای فرمان ویندوز یا انتشار عمومی نمی‌دهد."""
KEYS={'keyboard':[[{'text':v}for v in row]for row in [['📊 گزارش','🧰 کارها'],['🎯 کلمات کلیدی','🔍 رقبا','✍️ محتوا'],['🔄 بررسی مجدد مایتل','🔄 بررسی مجدد تهران نتورک'],['📣 وضعیت انتشار','💬 راهنما']]],'resize_keyboard':True,'is_persistent':True,'input_field_placeholder':'یک فرمان فارسی بنویسید یا ویس بفرستید'}
def getdata(d):
 r=a.project(d);p=json.loads(r['payload']);h=a.read('monitor:'+d,{})
 with a.db() as z:v=z.execute('SELECT content FROM reports WHERE d=? AND day=?',(d,a.day())).fetchone()
 return r,p,h,json.loads(v[0]) if v else {}
def priority(p):
 return sorted(p.get('items',[]),key=lambda x:x['priority'])
def short_task(t):
 path=unquote(urlsplit(t['url']).path)
 return '• <b>'+safe(t['kind'],35)+'</b>  <code>'+safe(path,47)+'</code>\n  '+safe(t.get('evidence'),88)
def overview(sites=DOMAINS,daily=False):
 title='📅 گزارش روزانهٔ دیدبان' if daily else '📊 گزارش وضعیت سایت‌ها'
 lines=['<b>'+title+'</b>','🕘 '+stamp(a.now())+'  |  زمان سیستم','']
 table=['Site     HTTP  URL  KW  P1','──────────────────────────'];blocks=[]
 for d in sites:
  r,p,h,day=getdata(d);items=priority(p);urgent=sum(t['priority']==1 for t in items)
  comp=p.get('competitors',[]);g=p.get('gsc') or {}
  pages=len(p.get('pages',[]));terms=len(p.get('kw',[]));code=h.get('http') or '—'
  fresh=a.now()-h.get('observed',0)<2400 if h.get('observed') else False
  tag='⏸' if not r['active'] else '🟠' if not fresh or r['error'] or not r['last'] else '🟢' if code==200 else '🔴'
  ident='MYTEL' if d==DOMAINS[0] else 'TEHNET'
  table.append(f"{ident:<7} {str(code) if fresh and r['active'] else '-':>4} {pages:>4} {terms:>3} {urgent:>3}")
  v=[tag+' <b>'+safe(r['label'])+'</b>  ·  <code>'+safe(d)+'</code>']
  if not r['active']:v+=['پایش این سایت متوقف است.'];blocks.append('\n'.join(v));continue
  if r['error']:v+=['⚠️ نوبت آخر ناموفق بود. آخرین دادهٔ سالم را می‌بینید.']
  if not fresh:v+=['⚠️ دادهٔ پایش زنده قدیمی یا ناموجود است.']
  v+=['🕓 تحلیل '+stamp(r['last'])]
  if daily and day.get('progress'):
   q=day['progress'];cnt=q['counts']
   if 0<=a.now()-q['at']<2400:
    v+=['🧪 پوشش '+fa(cnt['tested'])+' از '+fa(cnt['total'])+' • سالم '+fa(cnt['ok'])+' • وزن پذیرفته '+fa(cnt['closed'])+' از '+fa(cnt['weight'])]
    if q.get('error'):v+=['⚠️ '+safe(q['error'])]
  audit=a.read('catalog:'+d,{})
  if audit:
   v+=['📚 متن کامل '+fa(audit['good'])+' از '+fa(audit['expected'])+' · برای بازبینی '+fa(audit['flagged'])+' · پیش‌نویس '+fa(audit['drafts'])]
   if audit.get('uncertain'):v+=['⚠️ مشخصات نامطمئن در عنوان '+fa(audit['uncertain'])+' کالا']
  if a.read('catalog-error:'+d,{}):v+=['⚠️ آخرین پایش محتوا ناقص است. دادهٔ سالم قبلی نمایش داده می‌شود.']
  if g.get('end'):
   v+=['📈 گوگل تا '+fa(g['end'])+' در بازهٔ ۲۸ روزه','کلیک <b>'+fa(g['clicks'])+'</b>   ·   نمایش <b>'+fa(g['impressions'])+'</b>   ·   میانگین جایگاه <b>'+fa(g.get('position'))+'</b>']
  else:v+=['📈 دادهٔ معتبر جست‌وجو در دسترس نیست.']
  v+=['🔎 مقایسهٔ موفق '+fa(sum(bool(x['ok'])for x in comp))+' از '+fa(len(comp))+'   ·   تغییر تیتر '+fa(sum(x.get('changed') is True for x in comp))]
  v+=['📝 '+fa(len(p.get('briefs',[])))+' طرح محتوا   ·   '+fa(len(day.get('queued',[])))+' متن آماده']
  published=sum(bool(x.get('published')) and a.day(x['published'])==a.day() for x in day.get('posts',[]))
  v+=['📣 ارسال تأییدشدهٔ امروز '+fa(published)+'   ·   ویرایش خودکار '+fa(day.get('production_edits',0))]
  if day.get('managed_edits'):v+=['🧰 اصلاحات مدیریت‌شده و آزموده • '+fa(len(day['managed_edits']))]
  if audit.get('style'):v+=['✏️ بازبینی نگارش • '+fa(audit['style'])+' صفحه']
  if items:v+=['<b>اولویت بعدی</b>',short_task(items[0])]
  blocks.append('\n'.join(v))
 lines+=['<pre>'+safe('\n'.join(table).replace('\n','|'),350).replace('|','\n')+'</pre>','URL صفحات تحلیل‌شده  ·  KW عبارت‌ها','P1 موارد با اولویت بالا','',('\n\n'+'─'*16+'\n\n').join(blocks),'','<i>برای جزئیات «کارها» و برای اجرای تحلیل «بررسی مجدد» را انتخاب کنید.</i>']
 return '\n'.join(lines)
def details(sites,topic):
 from publishing import setting
 title={'content':'✍️ طرح‌های محتوا','keywords':'🎯 عبارت‌های جست‌وجو','rivals':'🔍 مقایسهٔ رقبا','tasks':'🧰 اولویت‌های بررسی','social':'📣 صف انتشار'}[topic]
 lines=['<b>'+title+'</b>']
 for d in sites:
  r,p,h,day=getdata(d);lines+=['','<b>'+safe(r['label'])+'</b>   ·   '+stamp(r['last'])]
  if not r['active']:lines+=['⏸ پایش متوقف است.'];continue
  if topic=='content':
   lines+=['• '+safe(x['title'],85)+'\n  <code>'+safe(unquote(urlsplit(x['url']).path),55)+'</code>' for x in p.get('briefs',[])[:3]]
  if topic=='keywords':
   kw=[i for i in p.get('kw',[]) if i.get('imp') is not None]
   for x in sorted(kw,key=lambda q:-q['imp'])[:5]:lines+=['• <b>'+safe(x['q'],65)+'</b>   ·   '+fa(x['imp'])+' نمایش   ·   '+fa(x.get('clicks'))+' کلیک']
   if not kw:lines+=['آمار معتبر عبارت در دسترس نیست.']
  if topic=='rivals':
   for x in p.get('competitors',[])[:8]:
    mode='⚠️ '+safe(x.get('error'),35) if not x.get('ok') else '🔄 تغییر تیتر' if x.get('changed') else '✅ ثابت' if x.get('changed') is False else '🔹 مبنای اولیه'
    lines+=[mode+'  ·  '+safe(x['name'],35)]
    if x.get('ok') and x.get('gap'):lines+=['  واژگان متفاوت‌ • '+safe('، '.join(x['gap'][:3]),48)]
  if topic=='tasks':
   for x in priority(p)[:4]:lines+=[short_task(x)]
  if topic=='social':
   s=setting(d);lines+=['🟢 فعال' if s['enabled'] else '⏸ متوقف','متن آماده '+fa(len(day.get('queued',[])))+'   ·   ماندهٔ مشترک '+fa(s.get('remaining')),safe(s.get('note'))]
 return '\n'.join(lines)
def route(t):
 k=norm(t)
 for d,names in zip(DOMAINS,[['مایتل','مای تل','mytel','mytel one'],['تهران نتورک','تهران شبکه','تهران نت ورک','tehnet','tehnet ir']]):
  for name in names:
   if k in (name,'گزارش '+name,'وضعیت '+name,'گزارش سایت '+name):return 'report',[d]
   if k in ('بررسی مجدد '+name,'بررسی '+name,'تحلیل '+name,'پایش '+name,'audit '+name):return 'audit',[d]
   for prefix,kind in [('رقبا','rivals'),('بررسی رقبا','rivals'),('کلمات کلیدی','keywords'),('محتوا','content'),('گزارش رقبا','rivals'),('کارها','tasks'),('وضعیت انتشار','social')]:
    if k==prefix+' '+name:return kind,[d]
 for kind,words in {
 'report':('گزارش هر دو سایت','گزارش','گزارش سایت ها','report','status','گزارش امروز','گزارش روزانه','وضعیت سایت ها','گزارش هردو سایت'),
 'content':('محتوا','content'),'rivals':('rivals','رقبا','مقایسه رقبا','گزارش رقبا'),'keywords':('کلمات کلیدی','keywords'),
 'tasks':('کارها','tasks','اولویت ها'),'social':('social','وضعیت انتشار'),'audit':('audit all','بررسی مجدد هر دو سایت','بررسی هر دو سایت','تحلیل هر دو سایت'),
 'backup':('backup','پشتیبان گیری','نسخه پشتیبان')}.items():
  if k in words:return kind,list(DOMAINS)
 return 'help',[]

