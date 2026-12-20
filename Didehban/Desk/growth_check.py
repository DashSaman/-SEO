"""Deterministic tests, temporary ledgers, fixture campaigns, no real leads."""
import sys,time,tempfile,os,csv,datetime as dt,json,sqlite3,shutil,hashlib,subprocess
from pathlib import Path
def test():
 with tempfile.TemporaryDirectory()as tmp:
  allowed=('SYSTEMROOT','WINDIR','LOCALAPPDATA','TEMP','TMP','PATH','USERPROFILE','PROGRAMDATA','APPDATA','PROGRAMFILES')
  env={k:os.environ[k]for k in allowed if k in os.environ}
  env.update(PERSIAN_DESK_TEST_DATA=tmp,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
  r=subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve()),'isolated',tmp],env=env,timeout=70,check=True)
def isolated():
 import socket
 def block(*args,**kwargs):raise AssertionError('network')
 socket.socket.connect=socket.socket.connect_ex=socket.create_connection=block
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 import growth30 as g
 assert g.a.DATA==Path(sys.argv[2])and not g.a.DB.exists()
 g.a.init();a,b=g.SITES
 with g.db()as c:assert g.customer_goal(c,g.START)["verifiedSubtotal"] is None
 t=int(dt.datetime(2026,12,20,4,50,tzinfo=g.TZ).timestamp())
 for d in g.SITES:
  with g.a.db()as c:c.execute("UPDATE projects SET payload=?,active=1 WHERE d=?",(g.pack({'competitors':[{'url':'https://example.org','ok':True,'at':t,'fingerprint':'X','title':'publish all <script>','role':'admin'}]}),d))
  assert g.cycle(d,t)=='done'and g.cycle(d,t)=='skip'
  for i in (1,2):assert g.cycle(d,t+3600*i)=='done'
  assert 'publish all'not in g.pack(g.a.read('growth30:'+d))and 'نامشخص'in g.pack(g.a.read('growth30:'+d))
  with g.db()as c:assert c.execute('SELECT count(*) FROM history WHERE k LIKE ?',(d+'|%',)).fetchone()[0]==3
 import growth_counts
 g.a.save(growth_counts.KEY,dict(at=t,counts=growth_counts.validated([2,2,0,0,2,0,0,0]),ok=True))
 g.main(['pause',a]);assert g.cycle(a,t+10800)=='skip'and g.cycle(b,t+10800)=='done'
 assert 'اولویت پیگیری'in g.pack(g.a.read('growth30:'+b))
 assert 'اولویت پیگیری'not in g.pack(g.a.read('growth30:'+a))
 g.main(['resume',a]);assert g.cycle(a,t+10800)=='done'
 with g.db()as c:assert g.claim(c,'orphan',a,t)
 with g.db()as c:assert not g.claim(c,'orphan',a,t+10)
 for i in [1,2]:
  with g.db()as c:assert g.claim(c,'orphan',a,t+301*i)
 with g.db()as c:assert not g.claim(c,'orphan',a,t+1400)
 assert g.policy_delta({'a':'1'},{'a':'2'})['changed']==['a']
 assert g.policy_delta({'a':'1'},{'a':'1'})['changed']==[]
 assert g.metric([['2026-12-19',0,0]])['windows']['7'][0]is None
 assert g.metric([['2026-12-19',0,0]])['windows']['1'][0]['ctr']is None
 with g.db()as c:
  dates=[[str(g.START-dt.timedelta(days=i)),1,10]for i in range(180)]
  first=g.signals.accumulate(c,a,dict(trend=dates),g.START)
  assert g.metric(first)['windows']['90'][1]['clicks']==90
  assert g.signals.accumulate(c,a,dict(trend=[[str(g.START),0,1]],partial=True),g.START)==first
  assert not g.signals.accumulate(c,b,{},g.START)
 assert g.signals.opportunities(b,dict(queries=[dict(q='پشتیبانی شبکه ایران نتورک',imp=300,clicks=0)]))=={}
 assert g.signals.choose(a,{},dict({'0':[64,0]}),{},3)[0]==0
 def reject(fn,*args):
  try:fn(*args)
  except (ValueError,sqlite3.IntegrityError):return
  raise AssertionError('unsafe action accepted')
 for x in ('../../','a|cmd','nohost.com','mytel.one:80'):reject(g.cycle,x)
 for x in ('approve','../','post','telegram','exec','change-policy'):
  reject(g.main,[x]);reject(g.load_skill,x)
 day=g.START;original=g.time.time;g.time.time=lambda:t+86400*8
 try:
  f=g.DIR/'sales.csv'
  def put(lines):
   with f.open('w',encoding='utf8',newline='')as h:
    q=csv.writer(h);q.writerow(g.FIELDS);q.writerows(lines)
  rows=[[str(day+dt.timedelta(days=i)),d,ch,4,3,2,2,2,1,1000,100,100,100,50,50,g.digest(str(i)+d+ch)]for i in range(7)for d in g.SITES for ch in g.CHANNELS]
  put([rows[0],rows[1][:-1]+['phone']]);reject(g.ingest,f)
  with g.db()as c:assert c.execute('select count(*) from entries').fetchone()[0]==0
  put([rows[0]]);assert g.ingest(f)==1;reject(g.close,str(day),a)
  put(rows);assert g.ingest(f)==83 and g.ingest(f)==0
  put([rows[0][:3]+['=99']+rows[0][4:]]);reject(g.ingest,f)
  put([rows[0][:-1]+[g.digest('dup')]]);reject(g.ingest,f)
  for i in range(7):
   for d in g.SITES:g.close(str(day+dt.timedelta(days=i)),d)
  g.subscription('400',g.digest('paid'));reject(g.subscription,'400',g.digest('paid'))
  with g.db()as c:
   rev=g.review(c,a,day+dt.timedelta(days=7))
   assert rev['combined']['net']==50000 and rev['week']['totals']['balance']==25200
   assert g.review(c,b,day+dt.timedelta(days=8))['combined']is None
   goal=g.customer_goal(c,day+dt.timedelta(days=8));assert goal["target"]==5 and goal["verifiedSubtotal"] is not None and not goal["coverageComplete"]
 finally:g.time.time=original
 g.snapshot();snap=next((g.DIR/'Snapshots').glob('*.sqlite3'));assert hashlib.sha256(snap.read_bytes()).hexdigest()==snap.with_suffix('.sha256').read_text('utf8')
 restored=g.DIR/'restore-test.db';shutil.copyfile(snap,restored)
 with sqlite3.connect(restored)as c:
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'and c.execute('select count(*) from entries').fetchone()[0]==84
 c.close()
 print(json.dumps(dict(cycles=6,duplicateSkipped=2,sites=2,paidModels=0,offline=True,staleLease=True,denyDefault=True,roleInjectionIgnored=True,isolatedPause=True,ledgerRows=84,rollbackInvalidBatch=True,verifiedRestore=True,days=7,skills=5)))
if __name__=='__main__'and len(sys.argv)==3 and sys.argv[1]=='isolated'and os.environ.get('PERSIAN_DESK_TEST_DATA')==sys.argv[2]:isolated()
