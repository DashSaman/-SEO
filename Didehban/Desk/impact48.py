"""Fixed-host, non-identifying, hour-by-hour page requests. No user payload leaves the origin."""
import os,subprocess,re,json,time,datetime as dt
from pathlib import Path
import daily as a
SITES=('mytel.one','tehnet.ir')
START=int(dt.datetime.fromisoformat('2026-12-20T02:30:00+03:30').timestamp())
KEY='request-window-v1'
METRICS=('pages','google','target','forms','tools','fromtools')
PROGRAM=r'''
import subprocess as sp,re,sys,datetime as dt,json,time
from urllib.parse import urlsplit
APPS=[('mytel.one','mytel-wp-app',{'/pricing/','/voip-crm/','/products/','/call-center/'},'/contact/',{'/missed-call-cost/','/mytel-voip-toolkit/'}),('tehnet.ir','tehnet-wordpress',{'/services/network-setup-tehran/','/services/network-support-tehran/','/shop/'},'/services/',{'/lab/switch-sizing-calculator/','/lab/poe-budget-calculator/'})]
PAT=re.compile(rb'\[([^\]]+)\]\s+"GET ([^ "]+) HTTP/[\d.]+"\s+200\s+(?:\d+|-)\s+"([^"]*)"\s+"([^"]*)"')
BOT=re.compile(rb'bot\b|spider|slurp|crawler|audit|monitor|didban|headless|curl/|python|pagespeed|lighthouse|synthetic|scanner|preview|wp rocket|ahrefs|facebookexternalhit|validator|[Ss]ite[Oo]ne',re.I)
def parse(line,site,commercial,form,tools):
 x=PAT.search(line)
 if not x or BOT.search(x[4]) or not x[4].startswith(b'Mozilla/'):return
 raw=x[2].decode('ascii','ignore')
 if not raw.startswith('/')or raw.startswith(('//','/wp-','/feed/','/xmlrpc','/robots','/sitemap','/admin/','/favicon','/cart','/tn-account','/tn-checkout')):return
 if re.search(r'[?&](?:didban_check|preview|rest_route|wc-ajax|add-to-cart|s|_wpnonce)=',raw,re.I):return
 path=raw.split('?')[0]
 if not path.endswith('/')or '/feed/'in path:return
 try:
  ref=urlsplit(x[3].decode('ascii','ignore'));host=ref.hostname or ''
  if ref.scheme not in ('http','https'):host=''
  date=int(dt.datetime.strptime(x[1].decode('ascii'),'%d/%b/%Y:%H:%M:%S %z').timestamp())
 except (ValueError,UnicodeError):return
 google=bool(re.fullmatch(r'(?:www\.)?google\.(?:com|ir|de|ae|fr|co\.uk|com\.tr|ca|nl|it|co\.in|com\.au)',host))and not re.search(r'[?&](?:gclid|gbraid|wbraid|utm_medium=(?:paid|cpc))',raw,re.I)
 return date,(1,int(google),int(path in commercial or site=='tehnet.ir'and path.startswith('/product/')),int(path==form),int(path in tools),int(path==form and host in (site,'www.'+site)and ref.path in tools))
def collect(start,end):
 result={}
 for site,app,commercial,form,tools in APPS:
  buckets={h:[0]*6 for h in range(start,end,3600)};low=None;high=None;cap=50000
  cmd=['docker','logs','--timestamps','--tail',str(cap+1),'--since',str(start-3600),'--until',str(end+180),app]
  n=0
  with sp.Popen(cmd,stdout=sp.PIPE,stderr=sp.STDOUT)as proc:
   for raw in proc.stdout:
    n+=1
    try:ts=int(dt.datetime.fromisoformat(raw[:19].decode('ascii')+'+00:00').timestamp())
    except (ValueError,UnicodeError):continue
    low=ts if low is None else min(low,ts);high=ts if high is None else max(high,ts)
    q=parse(raw,site,commercial,form,tools)
    if q is None:continue
    date,vals=q;h=date//3600*3600
    if h in buckets:buckets[h]=[a+b for a,b in zip(buckets[h],vals)]
   if proc.wait()!=0:raise ValueError('incomplete')
  result[site]=dict(rows={str(h):v for h,v in buckets.items()if low is not None and low<=h and high>=h},limited=n>cap,first=low,last=high)
 return result
'''
def probe(start,end):
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):raise ValueError('isolated')
 alias=a.read('private:storage-alias','')
 if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{0,47}',alias):raise ValueError('alias missing')
 if not 0<end-start<=98*3600 or start%3600 or end%3600:raise ValueError('interval')
 ssh=Path(os.environ['SystemRoot'])/'System32/OpenSSH/ssh.exe'
 cmd=[str(ssh),'-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ClearAllForwardings=yes','-o','ConnectTimeout=8',alias,'python3 -B -']
 script=PROGRAM+'\nprint(json.dumps(collect('+str(int(start))+','+str(int(end))+')))\n'
 r=subprocess.run(cmd,input=script.encode('ascii'),timeout=40,capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 if len(r.stdout)>65536:raise ValueError('size')
 v=json.loads(r.stdout)
 if set(v)!=set(SITES):raise ValueError('host')
 for name,data in v.items():
  if not isinstance(data['rows'],dict)or len(data['rows'])>98:raise ValueError('hours')
  for key,vals in data['rows'].items():
   if not(start<=int(key)<end and int(key)%3600==0 and isinstance(vals,list)and len(vals)==6 and all(type(n)is int and 0<=n<=50000 for n in vals)):raise ValueError('counts')
 return v
def sample(now=None):
 now=int(now or time.time());old=a.read(KEY,{})
 if old.get('at',0)>now-300:return old
 end=((now-180)//3600)*3600
 start=max(end-96*3600,min(end-2*3600,old.get('through',end-96*3600)-3600))
 try:raw=probe(start,end)
 except Exception as ex:
  a.save(KEY+'-error',dict(at=now,reason=type(ex).__name__))
  return old
 new=dict(at=now,through=end,sites={})
 for d in SITES:
  rows={k:v for k,v in old.get('sites',{}).get(d,{}).get('rows',{}).items()if end-168*3600<=int(k)<end}
  rows.update(raw[d]['rows'])
  new['sites'][d]=dict(rows=rows,limited=raw[d]['limited'])
 if START+48*3600<=end<START+120*3600:
  frozen=dict(new,through=START+48*3600)
  for d in SITES:
   proof=compare(d,frozen);key=KEY+'-initial:'+d
   if proof and proof['matched']>a.read(key,{}).get('matched',-1):a.save(key,proof)
 a.save(KEY,new);a.save(KEY+'-error',{})
 return new
def compare(d,snap=None):
 raw=a.read(KEY,{})if snap is None else snap
 item=raw.get('sites',{}).get(d,{});rows=item.get('rows',{})
 if not rows:return None
 end=raw['through'];start=max(START,end-48*3600)
 hours=list(range(start,end,3600))
 same=[h for h in hours if str(h)in rows and str(h-48*3600)in rows]
 def total(keys):
  return {k:sum(rows[str(h)][i]for h in keys)for i,k in enumerate(METRICS)}if keys else {}
 baseline=[h for h in range(start-48*3600,min(start,end),3600)if str(h)in rows]
 return dict(at=raw['at'],through=end,start=start,matched=len(same),elapsed=len(hours),before=total([h-48*3600 for h in same]),after=total(same),available=len(baseline),initial=total(baseline),limited=item['limited'])
def brief(d):
 v=compare(d)
 if not v:return 'هنوز شمارش قابل مقایسه ثبت نشده است.'
 if a.now()-v['at']>10800:return 'نمونهٔ ترافیک قدیمی است. زمان‌بند و دسترسی خواندن سرور را بررسی کنید.'
 stamp=dt.datetime.fromtimestamp(v['through'],dt.timezone(dt.timedelta(hours=3,minutes=30))).strftime('%Y-%m-%d %H:%M')
 if v.get('limited'):stamp+=' (بخشی از لاگ در دسترس نبود)'
 def row(x):return 'ارجاع گوگل '+str(x['google'])+'، صفحهٔ تماس یا خدمات '+str(x['forms'])+'، از ابزار به آن صفحه '+str(x['fromtools'])
 if v['matched']:
  return 'تا '+stamp+' • '+str(v['matched'])+' از '+str(v['elapsed'])+' ساعت قابل مقایسه با ۴۸ ساعت قبل. اکنون '+row(v['after'])+'. پیش‌تر '+row(v['before'])+'. شمار درخواست‌هاست، فروش و ثبت فرم تأیید نشده است.'
 return 'تا '+stamp+' • '+str(v['available'])+' ساعت از مبنا در دسترس است. '+(row(v['initial'])if v['initial']else'')+'. برای مقایسه منتظر ساعت کامل پس از تغییر هستیم. این اعداد شمار درخواست‌های ثبت‌شده در مبدأ هستند.'
