"""Read-only release watch and evidence-driven editorial priorities. Never executes remote content."""
import os,sys,hashlib,importlib.metadata,re,json,concurrent.futures as cf
import daily as a
def release(name):
 import requests
 try:local=importlib.metadata.version(name)
 except importlib.metadata.PackageNotFoundError:local='—'
 r=dict(name=name,local=local,latest=None)
 try:
  with requests.Session()as client:
   client.trust_env=False
   with client.get('https://pypi.org/pypi/'+name+'/json',timeout=(5,12),allow_redirects=False,stream=True)as response:
    if response.status_code!=200:raise ValueError()
    body=bytearray()
    for part in response.iter_content(16384):
     body.extend(part)
     if len(body)>12000000:raise ValueError()
    pkg=json.loads(body)['info']
    if pkg['name'].lower().replace('_','-')!=name.lower()or not re.fullmatch(r'[\w.+-]{1,48}',pkg['version']):raise ValueError()
    r['latest']=pkg['version'];r['different']=local!=r['latest']
 except Exception:pass
 return r
def refresh():
 import catalog
 if a.now()-a.read('maintenance',{}).get('at',0)<86400:return
 with cf.ThreadPoolExecutor(2)as pool:packages=list(pool.map(release,['persiantools','lxml','faster-whisper','requests']))
 check=hashlib.sha256((a.HOME/catalog.WHEEL).read_bytes()).hexdigest()=='558c87f7001dff55d291f14c586ef12b64b2b35d10906ea9a891738817ec248d'
 a.save('maintenance',dict(at=a.now(),packages=packages,wheel_ok=check,auto_install=False))
 a.log('*','maintenance','نسخهٔ ابزارها بررسی شد. دریافت فراداده از '+str(sum(bool(x['latest'])for x in packages))+' منبع. کدی نصب نشد.')
def suggest(d):
 v=json.loads(a.project(d)['payload']);c=a.read('catalog:'+d,{})
 by={i['url']:i for i in c.get('rows',[])}
 out=[];seen=set()
 def add(url,why,action,score):
  if not url or url in seen or not a.allowed_host(a.split(url)[0],d):return
  out.append(dict(url=url,why=why,action=action,priority=score));seen.add(url)
 for i in v.get('items',[]):
  if i.get('priority')==1:add(i['url'],i['evidence'],i['action'],1)
 for x in c.get('rows',[]):
  if x['priority']<=1:add(x['url'],'، '.join(x['gaps']),'شناسه‌ها و منبع مشخصات را مقایسه کنید. قبل از تطبیق، هیچ کالا یا نشانی ادغام نشود.',2)
 for k in sorted(v.get('kw',[]),key=lambda q:q.get('imp')or 0,reverse=True):
  if k.get('imp') and k.get('clicks')==0 and k.get('url'):
   add(k['url'],k['q']+' • '+str(k['imp'])+' نمایش و صفر کلیک در نمونهٔ گوگل','این عبارت را با عنوان و پاسخ ابتدای صفحه مقایسه کنید. ارتباط صفحه با عبارت پیشنهادی است.',3)
 for r in v.get('competitors',[]):
  if r.get('matched')and r.get('changed')and r.get('ok'):
   add(r['target'],'تیترهای '+r['name']+' تغییر کرد.','مقایسه با '+r['url']+' و بازبینی نیاز بی‌پاسخ مشتری',4)
 for x in c.get('rows',[]):
  if x.get('gaps')and x['kind']in ('کالا','خدمت','راهکار'):add(x['url'],'، '.join(x['gaps']),'راهنمای انتخاب و گام بعدی مشتری را بازبینی کنید.',5)
 before=a.read('roadmap:'+d,{})
 now={r['url']:r for r in out}
 if any(not x['why']or not x['action']for x in out):raise ValueError()
 if before.get('items')==out:return before
 if before:a.save('private:prev-roadmap:'+d,before)
 result=dict(at=a.now(),items=out,previous_count=len(before.get('items',[])),absent=[i['url']for i in before.get('items',[])if i['url']not in now])
 a.save('roadmap:'+d,result);a.log(d,'learning','صف پیشنهادهای تحریریه بر پایهٔ پایش و نتایج معتبر به‌روز شد • '+str(len(out))+' صفحه.');return result
def maintain():
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):return
 for site in a.directory():
  if site['active']:
   try:suggest(site['d'])
   except Exception:a.log(site['d'],'error','فهرست قبلی اولویت‌ها حفظ شد.')
 if any(s['active']for s in a.directory()):refresh()
if __name__=='__main__':maintain()
