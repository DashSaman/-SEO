from sources import *
from collections import Counter
import concurrent.futures as cf
def fetch_comp(item):
 r=dict(item,at=int(time.time()),ok=False)
 try:
  p=Reader().page(item['url'])
  if p['status']!=200: r.update(error='HTTP '+str(p['status']));return r
  if not p['title'] or re.search('attention required|just a moment|captcha|access denied|challenge-platform',p['title'],re.I):raise ValueError('challenge')
  r.update(ok=True,final=p['url'],title=p['title'][:140],h1=p['h1'][:140],terms=terms(p)[:38],headings=len(p['headings']),fingerprint=hashlib.sha256(json.dumps([p['title'],p['h1'],p['headings']],ensure_ascii=False).encode()).hexdigest()[:20])
 except Exception as e:r['error']=short_error(e)
 return r
def terms(p):
 return list(dict.fromkeys(tokens(' '.join([p.get('title',''),p.get('h1',''),*p.get('headings',[])]))))[:80]
def compare_all(items):
 with cf.ThreadPoolExecutor(3) as pool:return list(pool.map(fetch_comp,items))
def diffs(data,pages,previous):
 bypage={unquote(x['url']).rstrip('/'):x for x in pages};old={x['url']:x for x in previous if x.get('ok')}
 for r in data:
  if not r['ok']:continue
  p=bypage.get(unquote(r['target']).rstrip('/'));prior=old.get(r['url'])
  r['changed']=None if not prior else r['fingerprint']!=prior['fingerprint']
  r['previous']=prior['title'] if prior and r['changed'] else ''
  r['matched']=bool(p)
  if p:
   mine=set(terms(p));r['gap']=[x for x in r['terms'] if x not in mine and len(x)>2 and x not in norm(r['name']).split() and re.fullmatch(r'[\u0621-\u06FFa-z]+',x)][:7]
   r['ownTitle']=p['title']
   r['ownHeadings']=len(p['headings'])
 return data
def keywords(d,pages,gsc):
 bypage={unquote(p['url']).rstrip('/'):p for p in pages};seen=set();rows=[]
 def add(q,url,source,intent='',idea='',stats=None):
  k=norm(q)
  if len(k)<2 or k in seen or len(k)>120:return
  seen.add(k);stats=stats or {};p=bypage.get(unquote(url or '').rstrip('/'),{})
  pos=stats.get('pos');imp=stats.get('imp');clicks=stats.get('clicks')
  title=norm(p.get('title'));h1=norm(p.get('h1'))
  coverage='نامشخص' if not p else ('عنوان و H1' if k in title and k in h1 else 'در عنوان' if k in title else 'در H1' if k in h1 else 'نیاز به بررسی معنا')
  if imp and imp>=10 and pos and 4<=pos<=20:nextstep='بازبینی قصد جست‌وجو، عنوان و لینک داخلی'
  elif imp and imp>=10 and clicks==0:nextstep='پاسخ صفحه را با نیاز جست‌وجوگر مقایسه کنید'
  elif not url:nextstep='پیش از ساخت صفحه، مقصد مناسب را تأیید کنید'
  elif p and not p['h1']:nextstep='یک H1 دقیق و همسو با عنوان پیشنهاد دهید'
  else:nextstep=idea or 'پوشش موضوع را با متن واقعی صفحه بسنجید'
  rows.append(dict(q=q,url=url,source=source,intent=intent,coverage=coverage,pos=pos,imp=imp,clicks=clicks,action=nextstep,detail=idea))
 stats={norm(r['q']):r for r in (gsc or {}).get('queries',[]) if r.get('q') and r.get('imp',0)>0}
 for q,u,intent,*rest in BASE.get(d,{}).get('kws',[]):
  r=stats.get(norm(q));add(q,(r or {}).get('url') or u,'گوگل و نقشه' if r else 'نقشهٔ موضوعی',intent,rest[-2],r)
 for r in sorted(stats.values(),key=lambda x:-x['imp'])[:100]:
  q=r['q'];uq=norm(q);url=r.get('url')
  if not url:
   hits=[x['url']for x in pages if len(uq)>=4 and (uq in norm(x['title']) or uq in norm(x['h1']))]
   if len(hits)==1:url=hits[0]
  add(q,url,'گوگل' if r.get('url') else 'گوگل • مقصد تخمینی',stats=r)
 for p in pages:
  if len(rows)>=max(35,len(stats)+13):break
  q=re.split(r'[|•؟!،:–—]|\s-\s',p.get('h1') or p.get('title') or '')[0].strip()
  if 2<=len(q.split())<=8 and len(q)<=70:add(q,p['url'],'پیشنهاد از صفحه')
 return sorted(rows,key=lambda a:(a['imp'] is None,-(a['imp'] or 0)))
def proposals(d,pages,broken,kw,comps):
 items=[];byurl={p['url']:p for p in pages}
 def put(u,kind,reason,do,level=2,proposal=''):
  i=hashlib.sha256((u+'|'+kind+'|'+reason).encode()).hexdigest()[:16]
  if any(t['id']==i for t in items):return
  items.append(dict(id=i,url=u,kind=kind,evidence=reason,action=do,priority=level,draft=proposal))
 for b in broken[:10]:
  put(b['from'],'لینک نامعتبر','پاسخ ۴۰۴ برای '+b['url'],'ابتدا محل لینک را در صفحه پیدا کنید. مقصد معادل را پیش از اصلاح تأیید کنید.',1)
 for p in pages:
  u=p['url']
  for issue in p.get('issues',[]):
   if 'H1' in issue:
    proposal=clean(re.split(r'\s[|–—]\s',p['title'])[0],110)
    put(u,'تیتر اصلی',issue,'تیتر اصلی را با محتوای قابل مشاهده تطبیق دهید و ظاهر موبایل را بررسی کنید.',1 if u.endswith('/products/') else 2,proposal)
   elif issue in ('عنوان ندارد','توضیح متا ندارد'):
    put(u,'نمایش در جست‌وجو',issue,'از خدمت و خروجی واقعی همین صفحه استفاده کنید. نرخ و نتیجه تأییدنشده اضافه نشود.',2,clean(' • '.join(x for x in [p['h1'],*p['headings'][:2]] if x),145))
   elif issue in ('noindex','canonical متفاوت','canonical ندارد') or issue.startswith(('HTTP','مسدود')):
    put(u,'دسترسی و ایندکس',issue,'عمدی بودن محدودیت و مقصد اصلی صفحه را با مالک بررسی کنید.',1 if u.rstrip('/')=='https://'+d else 2)
 groups={}
 for p in pages:
  if p['title']:groups.setdefault(norm(p['title']),[]).append(p['url'])
 for same in groups.values():
  if len(same)>1:put(same[0],'عنوان مشترک','عنوان مشابه در '+str(len(same))+' نشانی، از جمله '+same[1],'قصد صفحه و جایگاه آن در آرشیو را بررسی کنید. ادغام خودکار انجام نشود.',3)
 for k in kw:
  if k['url'] and (k['imp'] or 0)>=10 and (k['clicks']==0 or 4<=(k['pos'] or 0)<=20):
   put(k['url'],'فرصت عبارت جست‌وجو',k['q']+' • '+str(k['imp'])+' نمایش و '+str(k['clicks'])+' کلیک',k['action'],1,k['detail'])
 for r in comps:
  if r.get('matched') and r.get('gap'):
   put(r['target'],'تفاوت موضوعی','عنوان‌های '+r['name']+' • '+'، '.join(r['gap'][:4]),'فقط اگر مرتبط است، نبود پاسخ را در متن کامل سایت خودتان بررسی کنید. وجود واژه در تیتر رقیب دلیل کافی برای تغییر نیست.',3)
 return sorted(items,key=lambda i:i['priority'])[:200]

