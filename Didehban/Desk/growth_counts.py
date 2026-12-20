"""Read aggregate TN request states using the existing manager's fixed verified connection."""
import os,time,re,json,subprocess
from pathlib import Path
import daily as a
KEY='growth30:tn-handling'
FIELDS=('service','open','answered','closed','older_24h_open','product_only','other_inquiries','quotes')
SQL="""SET SESSION max_statement_time=5; START TRANSACTION READ ONLY;
SELECT COALESCE(SUM(service=1),0),
COALESCE(SUM(service=1 AND state='open'),0),
COALESCE(SUM(service=1 AND state='answered'),0),
COALESCE(SUM(service=1 AND state='closed'),0),
COALESCE(SUM(service=1 AND state='open' AND posted<UTC_TIMESTAMP()-INTERVAL 1 DAY),0),
COALESCE(SUM(service=0 AND product=1),0)
FROM (SELECT p.post_date_gmt posted,
EXISTS(SELECT 1 FROM tn_postmeta m WHERE m.post_id=p.ID AND m.meta_key='_tn_request_kind' AND m.meta_value='service') service,
EXISTS(SELECT 1 FROM tn_postmeta m WHERE m.post_id=p.ID AND m.meta_key='_tn_inquiry_product') product,
(SELECT CASE WHEN m.meta_value IN ('open','answered','closed') THEN m.meta_value ELSE 'other' END FROM tn_postmeta m WHERE m.post_id=p.ID AND m.meta_key='_tn_ticket_state' ORDER BY meta_id DESC LIMIT 1) state
FROM tn_posts p WHERE post_type='tn_ticket' AND post_status='private' AND post_date_gmt>=UTC_TIMESTAMP()-INTERVAL 30 DAY) t;
SELECT COUNT(*) FROM tn_posts WHERE post_type='tn_inquiry' AND post_status NOT IN ('trash','auto-draft') AND post_date_gmt>=UTC_TIMESTAMP()-INTERVAL 30 DAY;
SELECT COUNT(*) FROM tn_posts WHERE post_type='tn_quote' AND post_status='private' AND post_date_gmt>=UTC_TIMESTAMP()-INTERVAL 30 DAY;
ROLLBACK;"""
SCRIPT=r'''import subprocess as sp,json
r=sp.run(['docker','exec','-i','tehnet-db','sh','-c','export MYSQL_PWD="$MARIADB_PASSWORD"; exec mariadb -N -B -u"$MARIADB_USER" "$MARIADB_DATABASE"'],input=SQL,text=True,capture_output=True,timeout=12,check=True)
v=list(map(int,r.stdout.split()));assert len(v)==8
print(json.dumps(v))
'''
def validated(x):
 if type(x)is not list or len(x)!=8 or any(type(i)is not int or not 0<=i<=10000000 for i in x):raise ValueError('counts')
 if sum(x[1:4])>x[0]or x[4]>x[1]:raise ValueError('counts')
 return dict(zip(FIELDS,x))
def probe():
 if os.environ.get('PERSIAN_DESK_TEST_DATA')or os.name!='nt':raise ValueError('isolated')
 alias=a.read('private:storage-alias','')
 if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{0,47}',alias):raise ValueError('offline')
 ssh=Path(os.environ['SystemRoot'])/'System32/OpenSSH/ssh.exe'
 command=[str(ssh),'-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ClearAllForwardings=yes','-o','ConnectTimeout=6',alias,'python3 -B -']
 r=subprocess.run(command,input=('SQL='+repr(SQL)+'\n'+SCRIPT).encode('ascii'),timeout=24,check=True,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
 if len(r.stdout)>256:raise ValueError('size')
 return validated(json.loads(r.stdout))
def refresh():
 if os.environ.get('PERSIAN_DESK_TEST_DATA')or not a.read('private:growth-tn-counts-enabled',False):return
 now=int(time.time());prior=a.read(KEY,{})
 if now<prior.get('due',0):return
 try:info=dict(at=now,ok=True,counts=probe(),due=now+86400)
 except Exception as e:
  tries=prior.get('retries',0)+1
  info=dict(at=now,ok=False,error=type(e).__name__,due=now+(86400 if tries>=3 else 3600),retries=0 if tries>=3 else tries)
 a.save(KEY,info)
 return info

# CF7 accepted-mail counts, from the scoped aggregate-only MU plugin.
MYTEL_KEY='growth30:mytel-accepted'
MYTEL_START='2026-12-20'
MYTEL_SQL="""SET SESSION max_statement_time=5; START TRANSACTION READ ONLY;
SELECT SUBSTRING(option_name,LENGTH('didban_cf7_accepted_')+1),option_value
FROM wp_options WHERE option_name REGEXP '^didban_cf7_accepted_[0-9]{8}$'
AND option_value REGEXP '^[0-9]{1,8}$' ORDER BY option_name DESC LIMIT 90;
ROLLBACK;"""
MYTEL_SCRIPT=r'''import subprocess as sp,json
r=sp.run(['docker','exec','-i','mytel-wp-db','sh','-c','export MYSQL_PWD="$MARIADB_PASSWORD"; exec mariadb -N -B -u"$MARIADB_USER" "$MARIADB_DATABASE"'],input=SQL,text=True,capture_output=True,timeout=12,check=True)
rows=[line.split() for line in r.stdout.splitlines() if line.strip()]
assert all(len(row)==2 for row in rows)
print(json.dumps([[day,int(count)] for day,count in rows]))
'''
def validate_mytel(rows):
 import datetime as dt
 if type(rows)is not list or len(rows)>90:raise ValueError('accepted count rows')
 today=dt.datetime.now(dt.timezone(dt.timedelta(hours=3,minutes=30))).date()
 seen=set();out=[]
 for row in rows:
  if type(row)is not list or len(row)!=2 or type(row[0])is not str or not re.fullmatch('[0-9]{8}',row[0]) or type(row[1])is not int or not 0<=row[1]<=99999999:raise ValueError('accepted count row')
  day=dt.datetime.strptime(row[0],'%Y%m%d').date()
  if not dt.date.fromisoformat(MYTEL_START)<=day<=today or day in seen:raise ValueError('accepted count date')
  seen.add(day);out.append(dict(day=day.isoformat(),accepted_mail=row[1]))
 return sorted(out,key=lambda a:a['day'])
def probe_mytel():
 if os.environ.get('PERSIAN_DESK_TEST_DATA')or os.name!='nt':raise ValueError('isolated')
 alias=a.read('private:storage-alias','')
 if not re.fullmatch('[a-zA-Z0-9][a-zA-Z0-9-]{0,47}',alias):raise ValueError('offline')
 ssh=Path(os.environ['SystemRoot'])/'System32/OpenSSH/ssh.exe'
 command=[str(ssh),'-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ClearAllForwardings=yes','-o','ConnectTimeout=6',alias,'python3 -B -']
 r=subprocess.run(command,input=('SQL='+repr(MYTEL_SQL)+'\n'+MYTEL_SCRIPT).encode('ascii'),timeout=24,check=True,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
 if len(r.stdout)>8192:raise ValueError('size')
 return validate_mytel(json.loads(r.stdout))
def refresh_mytel():
 if os.environ.get('PERSIAN_DESK_TEST_DATA') or not a.read('private:growth-mytel-cf7-enabled',False):return
 now=int(time.time());prior=a.read(MYTEL_KEY,{})
 if now<prior.get('due',0):return prior
 try:info=dict(at=now,ok=True,rows=probe_mytel(),start=MYTEL_START,due=now+3600)
 except Exception as e:info=dict(at=now,ok=False,error=type(e).__name__,start=MYTEL_START,due=now+3600)
 a.save(MYTEL_KEY,info);return info
