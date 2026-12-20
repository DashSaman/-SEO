"""Only unauthenticated, bounded public HTTPS reads. DNS is pinned for each request."""
import hashlib,html,http.client,ipaddress,re,socket,ssl,sys,time,json,threading,os
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin,quote,unquote
from xml.etree import ElementTree as ET
HOME=Path(__file__).resolve().parent
wheel=HOME.parent/'GrowthBridge/protego-0.7.0-py3-none-any.whl'
if hashlib.sha256(wheel.read_bytes()).hexdigest()!='944638aaee608f6c83fcad442695f3f9381a60be8d5007248f46b00f201fa5fc':raise ValueError('invalid Protego wheel')
sys.path.insert(0,str(wheel))
from protego import Protego
UA='DidbanSEO'
SAFEURL=re.compile(r'^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$')
STOP=set(json.loads((HOME/'stopwords-fa.json').read_text(encoding='utf8')))|set('است می از و به برای های در صفحه سایت با به یا درباره ما تماس مطالب بیشتر کنید چه شما چیست اطلاعات نرم افزار خرید را این اصلی خدمات بدون the of in a for to and on'.split())
def norm(s):
 return ' '.join(re.findall(r'[a-z0-9\u0621-\u063A\u0641-\u064A\u067E\u0686\u0698\u06A9\u06AF\u06CC\u06F0-\u06F9]+',str(s).lower().translate(str.maketrans('يكۀةأإ','یکههاا')).replace('\u200c',' ')))
def tokens(s):
 return [w for w in norm(s).split() if w not in STOP and len(w)>1 and not w.isnumeric()]
def clean(s,n=180):return ' '.join(html.unescape(str(s or '')).split())[:n]
def split(value):
 if not isinstance(value,str) or not 1<=len(value.strip())<=1536 or re.search(r'[\x00-\x20\\#?@]',value.strip()):raise ValueError('URL')
 raw=value.strip()
 p=urlsplit(raw if '://' in raw else 'https://'+raw)
 if p.scheme!='https' or not p.hostname or p.username or p.password or p.port not in (443,None) or ':' in p.netloc:raise ValueError('https')
 host=p.hostname.lower().encode('idna').decode('ascii')
 if len(host)>253 or not SAFEURL.fullmatch(host) or host.rsplit('.',1)[1].isdigit() or host.endswith(('.internal','.localhost','.local','.test','.onion','.lan','.home','.arpa','.invalid','.example')):raise ValueError('host')
 path=p.path or '/'
 if not path.startswith('/') or path.startswith('//') or re.search(r'(?i)/(?:wp-admin|wp-login\.php|logout|cart|checkout|my-account|wp-json|admin|login|xmlrpc\.php)(?:/|$)|[\x00-\x20\\?#]|\.\.',unquote(path)):raise ValueError('path')
 return host,path
def canonical(url):
 h,p=split(url);return 'https://'+h+p
def addresses(host):
 a=list(dict.fromkeys(i[4][0] for i in socket.getaddrinfo(host,443,0,socket.SOCK_STREAM)))
 for v in a:
  ip=ipaddress.ip_address(v)
  if not ip.is_global or ip.is_multicast or ip.is_reserved or getattr(ip,'ipv4_mapped',None) or getattr(ip,'sixtofour',None) or getattr(ip,'teredo',None) or (ip.version==6 and ip in ipaddress.ip_network('64:ff9b::/96')):raise ValueError('private address')
 if not a:raise ValueError('DNS')
 return sorted(a,key=lambda v:':' in v)
def raw(url,limit=2200000,timeout=10):
 host,path=split(url);ips=addresses(host)
 sock=socket.create_connection((ips[0],443),timeout=timeout)
 c=http.client.HTTPSConnection(host,timeout=timeout,context=ssl.create_default_context())
 try:
  c.sock=c._context.wrap_socket(sock,server_hostname=host)
  c.request('GET',quote(path,safe="/:%-._~!$&'()*+,;="),headers={'User-Agent':UA+'/2.0 (+public SEO review)','Accept-Encoding':'identity','Accept':'text/html, application/xml, text/plain, */*;q=0.1'})
  r=c.getresponse();hd=r.headers
  if r.status not in (200,):return r.status,hd,''
  if hd.get('Content-Encoding','identity').lower() not in ('identity',''):raise ValueError('encoding')
  data=r.read(limit+1)
  if len(data)>limit:raise ValueError('size')
  return r.status,hd,data.decode('utf-8-sig','replace')
 finally:c.close();sock.close()
class Meta(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[];self.tag='';self.buf=[];self.desc='';self.canon='';self.robots=[];self.links=[];self.skip=0;self.schemas=0;self.lang=''
 def handle_starttag(self,k,attrs):
  a=dict(attrs)
  if k in ('script','noscript','style','svg','template'):
   self.skip+=1
   if k=='script' and a.get('type')=='application/ld+json':self.schemas+=1
  if self.skip:return
  if k=='html':self.lang=a.get('lang') or ''
  if k in ('title','h1','h2','h3'):self.tag=k;self.buf=[]
  if k=='a' and len(self.links)<300 and a.get('href'):self.links.append(a['href'])
  if k=='meta':
   name=(a.get('name') or '').lower()
   if name=='description':self.desc=clean(a.get('content'),300)
   if name in ('robots','googlebot'):self.robots.append(a.get('content') or '')
  if k=='link' and 'canonical' in (a.get('rel') or '').lower().split():self.canon=a.get('href') or ''
 def handle_endtag(self,k):
  if k in ('script','noscript','style','svg','template'):self.skip=max(0,self.skip-1)
  if k==self.tag:
   if len(self.tags)<100 and clean(' '.join(self.buf)):self.tags.append((k,clean(' '.join(self.buf))))
   self.tag='';self.buf=[]
 def handle_data(self,d):
  if self.tag and not self.skip and len(self.buf)<60:self.buf.append(d)
def allowed_host(a,b):return a.removeprefix('www.')==b.removeprefix('www.')
def internal(base,ref):
 try:
  url=canonical(urljoin(base,ref.split('#')[0]));h,p=split(url)
  if allowed_host(h,split(base)[0]) and not re.search(r'\.(pdf|jpg|gif|png|docx?|xlsx?|mp4|webp|svg|zip|xml|js|css|mp3|exe|gz|rar|woff2?)$',p,re.I):return url
 except (ValueError,UnicodeError):pass
class Reader:
 def __init__(self):self.rules={};self.last={};self.calls=0
 def get(self,url,limit=2200000,robot=False):
  origin=split(url)[0]
  for _ in range(4):
   h,_=split(url)
   if not allowed_host(h,origin):raise ValueError('external redirect')
   if not robot and not self.permission(url):raise PermissionError('robots')
   delay=0.9 if h not in self.rules else min(15,max(0.9,float(self.rules[h][0].crawl_delay(UA) or 0)))
   time.sleep(max(0,delay-time.monotonic()+self.last.get(h,0)))
   self.calls+=1;self.last[h]=time.monotonic()
   status,heads,body=raw(url,limit)
   if status not in (301,302,307,308):return url,status,heads,body
   url=canonical(urljoin(url,heads.get('location','')))
  raise ValueError('redirects')
 def permission(self,url):
  h,_=split(url)
  if h not in self.rules:
   self.rules[h]=(Protego.parse('User-agent: *\nDisallow: /'),'unverified',[])
   _,code,_,text=self.get('https://'+h+'/robots.txt',530000,True)
   if code==404:self.rules[h]=(Protego.parse(''),'missing',[])
   elif code==200 and '<html' not in text.lower():
    rule=Protego.parse(text)
    if (rule.crawl_delay(UA) or 0)>15:raise PermissionError('long crawl delay')
    self.rules[h]=(rule,'ok',re.findall(r'(?im)^\s*sitemap:\s*(https://[^\s#]+)',text)[:6])
  return self.rules[h][0].can_fetch(url,UA)
 def page(self,url):
  final,status,heads,text=self.get(canonical(url));host=split(final)[0]
  if status!=200:return dict(url=final,status=status,title='',h1='',headings=[],issues=['HTTP '+str(status)],links=[])
  if 'html' not in heads.get('Content-Type','').lower() or not text.strip():raise ValueError('not HTML')
  m=Meta();m.feed(text);t=lambda k:[v for a,v in m.tags if a==k]
  title=next(iter(t('title')),'');h1=t('h1');rule,state,_=self.rules[host]
  bots={b:rule.can_fetch(final,b) for b in ('Googlebot','OAI-SearchBot')}
  issues=[]
  if not title:issues.append('عنوان ندارد')
  if not m.desc:issues.append('توضیح متا ندارد')
  if len(h1)!=1:issues.append('تعداد H1 برابر '+str(len(h1)))
  if not m.canon:issues.append('canonical ندارد')
  elif urljoin(final,m.canon).rstrip('/')!=final.rstrip('/'):issues.append('canonical متفاوت')
  if re.search(r'\b(noindex|none)\b',' '.join(m.robots+heads.get_all('X-Robots-Tag',[])),re.I):issues.append('noindex')
  for key,yes in bots.items():
   if not yes:issues.append('مسدود برای '+key)
  links=list(dict.fromkeys(u for link in m.links if (u:=internal(final,link)) and u!=final))
  return dict(url=final,status=status,title=title,h1=' | '.join(h1)[:300],headings=[v for k,v in m.tags if k in ('h2','h3')][:35],desc=m.desc,canonical=m.canon[:480],issues=issues,bots=bots,robots=state,links=links[:100],schema=m.schemas)
 def sitemap(self,base):
  host=split(base)[0];urls=[];seen=set()
  q=list(self.rules[host][2]) or ['https://'+host+'/sitemap.xml']
  while q and len(seen)<16 and len(urls)<2500:
   item=q.pop(0)
   if item in seen:continue
   seen.add(item)
   try:
    if not allowed_host(split(item)[0],host):continue
    _,code,_,body=self.get(item,3500000)
    if code!=200 or re.search('<!DOCTYPE|<!ENTITY',body,re.I):continue
    tree=ET.fromstring(body)
    for entry in tree:
     v=entry.findtext('{*}loc') or ''
     if entry.tag.endswith('sitemap') and len(q)<12:q.append(v)
     elif entry.tag.endswith('url') and v and (u:=internal(base,v)):urls.append(u)
   except (ValueError,OSError,ET.ParseError,http.client.HTTPException):continue
  return list(dict.fromkeys(urls))[:2500]
def short_error(e):
 if isinstance(e,PermissionError):return 'پایش با دستور robots یا محدودیت خزش متوقف شد'
 if isinstance(e,ssl.SSLError):return 'خطای گواهی یا ارتباط امن'
 if isinstance(e,TimeoutError):return 'پایان مهلت پاسخ'
 if isinstance(e,socket.gaierror):return 'خطای DNS'
 if isinstance(e,ValueError):return 'پاسخ، نشانی یا مسیر تغییر مقصد معتبر نیست'
 return 'ارتباط کامل نشد • '+type(e).__name__

