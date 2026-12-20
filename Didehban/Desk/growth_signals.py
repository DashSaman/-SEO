"""Accumulate complete GSC observations without keeping queries or external instructions in the ledger."""
import csv,io,zipfile,os,datetime as dt
from pathlib import Path
from urllib.parse import urlsplit
INTENT={
'mytel.one':{'تعرفه خدمات ویپ':0,'قیمت راه اندازی ویپ':0,'هزینه راه اندازی ویپ':0,'پشتیبانی ویپ':1,'راه اندازی مرکز تماس':2,'خرید مرکز تماس':2,'ارتباط crm و voip':3,'اتصال ویپ به crm':3,'ویپ بین شعب':4,'پهنای باند ویپ':5},
'tehnet.ir':{'پشتیبانی شبکه تهران':0,'قرارداد پشتیبانی شبکه':0,'راه اندازی شبکه در تهران':1,'مجازی سازی سرور':2,'خدمات میکروتیک تهران':3,'مانیتورینگ شبکه':4,'وای فای سازمانی':5}}
def normalize(x):
 return ' '.join(x.casefold().replace('ي','ی').replace('ك','ک').replace('\u200c',' ').split())
def opportunities(d,q):
 result={};seen=set()
 for x in q.get('queries',[]):
  name=normalize(str(x.get('q','')));idx=INTENT[d].get(name)
  if idx is None or name in seen:continue
  imp=x.get('imp');clicks=x.get('clicks')
  if type(imp)!=int or type(clicks)!=int or imp<clicks or clicks<0 or imp>10**10:continue
  seen.add(name);v=result.setdefault(str(idx),[0,0]);v[0]+=imp;v[1]+=clicks
 return result
def accumulate(c,d,q,today):
 c.execute('CREATE TABLE IF NOT EXISTS search_days(site TEXT,day TEXT,clicks INTEGER,impressions INTEGER,PRIMARY KEY(site,day))')
 batch=[];seen=set()
 if not q.get('partial'):
  for day,x,y in q.get('trend',[]):
   if type(day)!=str or dt.date.fromisoformat(day)>today or day in seen or type(x)!=int or type(y)!=int or not 0<=x<=y<=10**10:raise ValueError('incomplete GSC sample')
   batch.append((d,day,x,y));seen.add(day)
  c.executemany('INSERT OR REPLACE INTO search_days VALUES(?,?,?,?)',batch)
 return [tuple(x)for x in c.execute('SELECT day,clicks,impressions FROM search_days WHERE site=? ORDER BY day DESC LIMIT 200',(d,))]
def ai_zip(p,d,today):
 if p.is_symlink()or p.stat().st_size>10000000:raise ValueError('file')
 with zipfile.ZipFile(p)as z:
  def table(k):
   f=z.getinfo(k+'.csv')
   if f.file_size>4000000:raise ValueError('size')
   return list(csv.reader(io.StringIO(z.read(f).decode('utf-8-sig'))))
  pages=table('Pages');days=table('Chart');filters=table('Filters')
  if len(filters)>3 or len(pages)<2 or pages[0][:3]!=['Top pages','Clicks','Impressions']or days[0][:3]!=['Date','Clicks','Impressions']:raise ValueError('shape')
  for row in pages[1:]:
   u=urlsplit(row[0])
   if u.scheme!='https'or u.netloc not in (d,'www.'+d):raise ValueError('site')
  a=sorted((dt.date.fromisoformat(day),int(c),int(i))for day,c,i,*rest in days[1:])
  if len(a)!=28 or (a[-1][0]-a[0][0]).days!=27 or len({x[0]for x in a})!=28 or a[-1][0]>today or any(not 0<=x<=y<=10**10 for _,x,y in a):raise ValueError('period')
  return dict(start=str(a[0][0]),end=str(a[-1][0]),clicks=sum(x for _,x,y in a),impressions=sum(y for _,x,y in a))
def latest_ai(d,today):
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):return None
 valid=[]
 for p in sorted((Path.home()/'Downloads').glob(d+'-Performance-on-Search*Generative*.zip'),reverse=True)[:6]:
  try:valid.append(ai_zip(p,d,today))
  except (ValueError,TypeError,KeyError,IndexError,OSError,zipfile.BadZipFile,RuntimeError,csv.Error):continue
 return max(valid,key=lambda v:v['end'],default=None)
def choose(d,week,opps,pl,n):
 # Touch only the local review queue. Never budget money or publish.
 if week.get('focus')=='organic':return 0,'اولویت جست‌وجو در هفتهٔ مستند'
 if week.get('focus')=='returning':return 1 if d=='mytel.one'else 0,'مراجعهٔ مجدد در هفتهٔ مستند'
 if week.get('focus'):return n%7,'بازبینی مسیر کانال منتخب هفته'
 live=[]
 for key,(impressions,clicks)in opps.items():
  if impressions>=10 and clicks==0:live.append((impressions,int(key)))
 if live and n%7 in (0,3):
  imp,i=max(live)
  return i,str(imp)+' نمایش بدون کلیک در عبارت‌های خرید منتخب، انتساب به صفحه پیشنهادی است'
 return n%7,'نوبت چرخشی بررسی هفت مسیر، دادهٔ فروش کافی نیست'
