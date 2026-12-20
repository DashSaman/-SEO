"""Independent, low-cost two-hour review. No shell, browser control, publishing or paid APIs."""
from pathlib import Path
import os,json,sys,time,hashlib,html,concurrent.futures as cf,subprocess
import daily as a,maintenance,agent_jobs,messenger
from public_web import Reader,Meta
STORAGE_PROBE="""set -e
df -Pm /opt | tail -1
date +%s
systemctl show mytel-backup-export.service -p Result --value
stat -c %Y /var/lib/mytel-backup-export/latest.json
systemctl show tehnet-store-backup.service -p Result --value
find /var/backups/wordpress-origins/tehnet -mindepth 2 -maxdepth 2 -type f -name SHA256SUMS -printf '%T@\\n' | sort -nr | head -1
"""
OPERATIONS_PROBE="""printf '%s\\n' 'QA_OPERATIONS_V1'
awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo
find /var/lib/mytel-crawler-aggregate -maxdepth 1 -type f -name 'day-*.json' -printf '.' | wc -c
if test -f /var/lib/mytel-crawler-aggregate/latest.json; then echo yes; else echo no; fi
find /var/lib/mytel-crawler-ranges -maxdepth 1 -type f -name 'ranges-*.json' -printf '.' | wc -c
for unit in mytel-crawler-aggregate.service mytel-crawler-aggregate.socket mytel-crawler-ranges.service tehnet-software-offline-refresh.service; do
 systemctl show "$unit" -p ActiveState --value || echo unavailable
done
"""
def parse_operations(lines):
 if len(lines)!=8 or lines[2] not in ('yes','no'):raise ValueError('incomplete service sample')
 available,days,bundles=[int(lines[i]) for i in [0,1,3]]
 if min(available,days,bundles)<0:raise ValueError('negative counts')
 units=lines[4:]
 if any(v not in ('active','inactive','activating','deactivating','failed','reloading','unavailable') for v in units):raise ValueError('unit state')
 return dict(availableMiB=available,dayFiles=days,checkpoint=lines[2]=='yes',ranges=bundles,units=units)
def parse_storage(output):
 part,sep,more=output.partition('QA_OPERATIONS_V1')
 output=part
 lines=output.strip().splitlines()
 if len(lines)!=6:raise ValueError('incomplete storage probe')
 fields=lines[0].split();space=int(fields[3]);used=int(fields[4].strip('%'));now=int(lines[1])
 if not 0<=used<=100 or space<0:raise ValueError('invalid storage probe')
 backups={}
 for host,i in (('mytel.one',2),('tehnet.ir',4)):
  age=now-int(float(lines[i+1]))
  if age < -60:raise ValueError('invalid backup time')
  backups[host]=dict(ageHours=round(max(0,age)/3600,1),failed=lines[i]!='success',stale=age>36*3600)
 result=dict(ok=True,freeMiB=space,usedPct=used,critical=(used>=95 or space<3072),warning=(used>=85 or space<4096),backups=backups)
 if sep:
  try:result['operations']=parse_operations(more.strip().splitlines())
  except ValueError:result['operations']={}
 return result
def storage_alerts(storage):
 if not storage:return []
 if not storage.get('ok'):return ['دریافت وضعیت دیسک یا بکاپ میزبان ناموفق بود.']
 alerts=[]
 if storage.get('critical'):alerts.append('فضای دیسک بحرانی است. بکاپ تهران نتورک حداقل ۳ گیگابایت فضای آزاد می‌خواهد.')
 elif storage.get('warning'):alerts.append('هشدار دیسک • مصرف به ۸۵٪ رسیده یا کمتر از ۴ گیگابایت آزاد است.')
 for host,item in storage.get('backups',{}).items():
  if item['failed']:alerts.append(host+' • آخرین اجرای بکاپ سرور ناموفق بود.')
  elif item['stale']:alerts.append(host+' • بیش از ۳۶ ساعت از آخرین خروجی بکاپ سرور می‌گذرد.')
 return alerts
def disk_health():
 # The alias is local-only, fixed at setup, and is never read from a request or a website.
 import re
 alias=a.read('private:storage-alias','')
 if not alias or os.getenv('PERSIAN_DESK_TEST_DATA'):return {}
 if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{0,47}',alias):return dict(ok=False)
 try:
  ssh=Path(os.environ['SystemRoot'])/'System32/OpenSSH/ssh.exe'
  result=subprocess.run([str(ssh),'-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ClearAllForwardings=yes','-o','ConnectTimeout=10',alias,'sh -s'],input=(STORAGE_PROBE+OPERATIONS_PROBE).encode('ascii'),timeout=24,capture_output=True,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  return parse_storage(result.stdout.decode('utf8'))
 except (OSError,ValueError,OverflowError,IndexError,subprocess.SubprocessError):return dict(ok=False)
PATHS={'mytel.one':['/products/','/mytelsbc/','/sip-trunk-guide/','/pricing/','/contact/','/voip-call-quality-monitoring/'],'tehnet.ir':['/services/network-support-tehran/','/product/tn-sn-16584/','/product/tn-sn-17935/','/contact/','/services/mikrotik-tehran/','/services/server-virtualization/']}
def check(d):
 prev=a.read('review:'+d,{});pages=PATHS.get(d,['/'])
 reader=Reader();out=[];issues=[]
 for path in pages:
  u='https://'+d+path;row=dict(path=path)
  try:
   final,status,heads,body=reader.get(u)
   meta=Meta();meta.feed(body)
   h1=sum(1 for k,v in meta.tags if k=='h1'and v.strip())
   row.update(status=status,h1=h1,canonical=bool(meta.canon),tel=bool('tel:'in body),form=bool('<form'in body),indexable='noindex'not in (' '.join(meta.robots)+' '+str(heads.get('X-Robots-Tag',''))).lower())
   if status!=200:issues.append(path+' HTTP '+str(status))
   if status==200 and (not row['indexable']or not row['canonical']):issues.append(path+' • وضعیت ایندکس یا canonical')
   if h1!=1:issues.append(path+' • تعداد عنوان اصلی '+str(h1))
   if path=='/sip-trunk-guide/'and ('?page_id=291'in body or 'voip-call-quality-monitoring/'not in body):issues.append(path+' • پیوند پیشنهادی بررسی شود')
   if path.startswith('/product/')and 'نمای ۳۶۰ این مدل هنوز آماده نیست'in body:issues.append(path+' • راهنمای سفارش قدیمی است')
   if path=='/contact/' and not(row['tel']or row['form']):issues.append(path+' • راه تماس مشخص نیست')
  except Exception as e:row['error']=type(e).__name__;issues.append(path+' • دریافت ناموفق')
  out.append(row)
 project=a.project(d);payload=json.loads(project['payload'])
 fresh=a.read('catalog:'+d,{});g=payload.get('gsc')or {}
 if a.now()-project['last']>36*3600:issues.append('پایش فنی قدیمی است')
 if not fresh or a.now()-fresh['time']>31*3600:issues.append('پایش متن کامل قدیمی است')
 if a.read('catalog-error:'+d,{}):issues.append('پایش محتوای تازه ناقص است')
 if project['error']:issues.append('اجرای تحلیل روزانه ناموفق بود')
 if g.get('end')and (a.dt.date.today()-a.dt.date.fromisoformat(g['end'])).days>5:issues.append('بازهٔ سرچ کنسول قدیمی است')
 rivals=payload.get('competitors',[]);ok=sum(x['ok']for x in rivals)
 if ok<len(rivals)*.8:issues.append('کمتر از ۸۰ درصد رقبا خوانده شدند')
 items=maintenance.suggest(d).get('items',[])
 result=dict(at=a.now(),domain=d,pages=out,issues=sorted(issues),rivals=ok,total=len(rivals),opportunities=len(items),next_actions=items[:3],style=fresh.get('style'),catalog=fresh.get('good'),last_good=prev.get('last_good'))
 if not issues:result['last_good']=a.now()
 result['changed']=result['issues']!=prev.get('issues',[])
 a.save('review:'+d,result)
 if result['changed']or not prev or a.day(prev['at'])!=a.day():a.log(d,'review','کنترل دوساعته • '+str(len(out))+' صفحه • '+str(len(issues))+' هشدار • '+str(len(items))+' اقدام پیشنهادی')
 return result
def supervisor():
 import msvcrt
 a.init();agent_jobs.init()
 with (a.DATA/'manager.lock').open('a+b') as f:
  f.seek(0)
  try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  old=a.read('review-status',{})
  active=[i['d'] for i in a.directory() if i['active']]
  if not active:return
  storage=disk_health();system=storage_alerts(storage)
  if a.now()-a.read('tick',{}).get('start',0)>2400:system.append('پایش سلامت بیش از ۴۰ دقیقه به‌روز نشده است')
  if a.now()-messenger.status().get('last',0)>420:system.append('دریافت پیام ربات برقرار نیست')
  with a.db()as db:q=db.execute("SELECT COUNT(*) FROM agent_jobs WHERE status IN ('queued','running') AND created<?",(a.now()-1200,)).fetchone()[0]
  if q and not agent_jobs.game():system.append('صف دستیار بیش از ۲۰ دقیقه معطل شده است');agent_jobs.kick()
  if not a.read('snapshot',{}).get('ok'):system.append('نسخهٔ محلی پنل تأیید نشده است')
  with cf.ThreadPoolExecutor(2)as pool:checks=list(pool.map(check,active))
  alerts=system+[x['domain']+' • '+t for x in checks for t in x['issues']]
  result=dict(at=a.now(),alerts=alerts,reviewed=len(checks),changed=alerts!=old.get('alerts',[]),runs=old.get('runs',0)+1,cost='local')
  result['storage']=storage
  if storage.get('ok')and not os.getenv('PERSIAN_DESK_TEST_DATA')and all(x in active for x in ('mytel.one','tehnet.ir')):
   try:
    import impact48
    snap=impact48.sample()
    result['traffic']={'at':snap.get('at'), 'through':snap.get('through'),'error':bool(a.read(impact48.KEY+'-error',{}))}
   except Exception as e:result['traffic']={'error':True,'reason':type(e).__name__}
  try:
   import execution
   result['execution']=execution.review_cycle()
  except Exception as e:
   result['execution']={'error':type(e).__name__}
  a.save('review-status',result)
  root=a.DATA/'Management';root.mkdir(exist_ok=True)
  full=dict(result,sites=checks)
  tmp=root/'latest.tmp';tmp.write_text(a.enc(full),'utf8');tmp.replace(root/'latest.json')
  with (root/(a.dt.date.today().strftime('%Y-%m')+'.jsonl')).open('a',encoding='utf8')as history:history.write(a.enc(result)+'\n')
  for d in active:a.report(d)
  if old and result['changed'] and not os.getenv('PERSIAN_DESK_TEST_DATA'):
   c,_=messenger.obtain()
   if c.get('owner')and c.get('enabled'):
    note='🔔 <b>تغییر در پایش دوساعته</b>\n'+('\n'.join('• '+html.escape(x)for x in alerts[:9]) if alerts else '✅ هشدارهای قبلی در بررسی تازه دیده نشدند.')
    try:
     ans=messenger.call(c['token'],'sendMessage',dict(chat_id=c['owner'],text=note,parse_mode='HTML',protect_content=True,link_preview_options={'is_disabled':True}))
     if ans.get('chat',{}).get('id')!=c['owner']or not ans.get('message_id'):raise ValueError()
     a.log('*','review','رسید تغییر وضعیت دوساعته از تلگرام دریافت شد.')
    except Exception:a.log('*','error','تحویل هشدار مدیریت تأیید نشد.')
if __name__=='__main__'and sys.argv[1:]==['--review']:supervisor()

