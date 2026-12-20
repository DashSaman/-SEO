"""Private, durable local assistant. Text and audio transcripts never enter exports."""
import hashlib,hmac,html,json,os,secrets,sys,subprocess
import daily as a
import specialists as sp
from publishing import protect
def init():
 with a.db()as c:
  c.execute("""CREATE TABLE IF NOT EXISTS agent_jobs(
   id TEXT PRIMARY KEY,channel TEXT,owner TEXT,created INTEGER,updated INTEGER,
   status TEXT,sites TEXT,kinds TEXT,payload BLOB,delivery TEXT)""")
  c.execute('DELETE FROM agent_jobs WHERE created<?',(a.now()-604800,))
def key(c):
 if not c.get('owner')or not c.get('enabled'):raise ValueError('owner')
 return hmac.new(c['token'].encode(),str(c['owner']).encode(),'sha256').hexdigest()
def pack(j):return protect(a.enc(j).encode())
def unpack(r):return json.loads(protect(r['payload'],False))
def game():
 import desk
 return desk.state()['mode']=='game'
def submit(text,site=None,c=None,update=None,voice=False,launch=True,demonstration=False):
 init()
 if type(text)!=str or not text.strip():raise ValueError('درخواست خالی است.')
 text=text.strip();err=sp.check_request(text)
 if err:raise ValueError(err)
 if site:a.project(site)
 owner=key(c)if c else 'panel:'+str(site);channel='voice' if c and voice else ('telegram' if c else 'panel')
 identity=hashlib.sha256((owner+':'+str(update)).encode()).hexdigest()[:16] if c and update is not None else secrets.token_hex(8)
 body=pack(dict(text=text,site=site,demo=demonstration))
 with a.db()as z:
  z.execute('BEGIN IMMEDIATE')
  if c and update is not None and z.execute("SELECT 1 FROM agent_jobs WHERE id=? AND owner=?",(identity,owner)).fetchone():return identity
  if z.execute('SELECT count(*) FROM agent_jobs WHERE status IN ("queued","running")').fetchone()[0]>=18:raise ValueError('صف پر است. کمی بعد دوباره بفرستید.')
  z.execute('INSERT OR IGNORE INTO agent_jobs VALUES(?,?,?,?,?,?,?,?,?,?)',(identity,channel,owner,a.now(),a.now(),'queued',a.enc([site] if site else []),'[]',body,'pending' if c else 'local'))
 if launch:kick()
 return identity
def kick():
 if os.environ.get('PERSIAN_DESK_TEST_DATA'):return
 subprocess.Popen([sys.executable,'-B',str(a.HOME/'agent_jobs.py'),'--drain'],cwd=a.HOME,creationflags=subprocess.CREATE_NO_WINDOW,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def previous(r):
 with a.db()as z:t=z.execute("SELECT * FROM agent_jobs WHERE owner=? AND status='done' AND updated>=? AND id<>? ORDER BY updated DESC,rowid DESC LIMIT 1",(r['owner'],a.now()-1200,r['id'])).fetchone()
 if not t:return {}
 try:
  prev=unpack(t)
  if not isinstance(prev,dict):return {}
 except (ValueError,OSError,RuntimeError,TypeError,KeyError):return {}
 return {} if prev.get('demo') else dict(sites=json.loads(t['sites']),kinds=json.loads(t['kinds']),answer=prev.get('answer',''))
def listing(site):
 init()
 with a.db()as z:rows=z.execute("SELECT * FROM agent_jobs ORDER BY created DESC,rowid DESC LIMIT 100").fetchall()
 result=[]
 for r in rows:
  sites=json.loads(r['sites'])
  if (sites and site not in sites)or (not sites and r['channel']=='panel' and r['owner']!='panel:'+site):continue
  if r['channel']!='panel':
   import messenger as m
   try:
    if key(m.obtain()[0])!=r['owner']:continue
   except Exception:continue
  try:b=unpack(r)
  except Exception:continue
  result.append(dict(id=r['id'][:6],source=r['channel'],created=r['created'],stage=r['status'],delivery=r['delivery'],sites=sites,agents=[sp.LABELS[i]for i in json.loads(r['kinds'])if i in sp.LABELS],engine=b.get('engine',''),request=b['text'],result=b.get('answer',''),demo=b.get('demo',False)))
  if len(result)>=15:break
 return dict(items=result,game=game(),model=sp.MODEL)
def chunks(text):
 buf=''
 for line in text.splitlines(keepends=True):
  for ch in line:
   s=html.escape(ch,quote=False)
   if len(buf)+len(s)>2900:yield buf;buf=''
   buf+=s
 if buf:yield buf
def deliver(r,b,kinds,failed):
 import messenger as m
 if r['channel']=='panel':return
 label='🧪 آزمایش دستیار' if b.get('demo') else ('⚠️ نیاز به بررسی' if failed else '📬 نتیجهٔ درخواست')
 lead='<b>'+label+' • '+r['id'][:6]+'</b>\n'
 if kinds:lead+='👥 '+ ' · '.join(sp.LABELS[k]for k in kinds)+'\n'
 if r['channel']=='voice' or b.get('demo'):lead+='💬 '+html.escape(sp.one(b['text'],155))+'\n'
 parts=list(chunks(b['answer']))
 status='unknown'
 try:
  for i,s in enumerate(parts):
   c,_=m.obtain()
   if key(c)!=r['owner']:raise ValueError('binding')
   header=lead if not i else '<b>ادامهٔ '+r['id'][:6]+' • '+str(i+1)+'/'+str(len(parts))+'</b>\n'
   ans=m.call(c['token'],'sendMessage',dict(chat_id=c['owner'],text=header+'\n'+s,parse_mode='HTML',reply_markup=m.KEYS,protect_content=True,link_preview_options={'is_disabled':True}))
   if ans.get('chat',{}).get('id')!=c['owner'] or not ans.get('message_id'):raise ValueError('receipt')
  status='sent'
 except Exception:pass
 with a.db()as z:z.execute('UPDATE agent_jobs SET delivery=? WHERE id=?',(status,r['id']))
 a.log('*','telegram','تحویل پاسخ دستیار به مالک تأیید شد.'if status=='sent'else'تحویل پاسخ دستیار تأیید نشد. نتیجه در پنل نگهداری می‌شود.')
def process(r):
 b=unpack(r);kinds=[];sites=json.loads(r['sites']);failed=False
 try:
  if r['channel']!='panel':
   import messenger as m
   if key(m.obtain()[0])!=r['owner']:raise ValueError('binding')
  prev={}if b.get('demo')else previous(r)
  p=sp.plan(b['text'],prev,b.get('site'));sites=p['sites'];kinds=p['kinds'];b['engine']=p['engine']
  with a.db()as z:z.execute("UPDATE agent_jobs SET sites=?,kinds=?,updated=? WHERE id=?",(a.enc(sites),a.enc(kinds),a.now(),r['id']))
  failures=[]
  b['answer']=sp.execute(b['text'],p,prev,failures)
  failed=bool(failures)
  if failed:b['failures']=failures
 except Exception as e:
  b['answer']='⚠️ پردازش این درخواست کامل نشد. اتصال مدل محلی و وضعیت سایت را در پنل بررسی کنید.';failed=True;b['error']=type(e).__name__
 with a.db()as z:z.execute('UPDATE agent_jobs SET status=?,payload=?,updated=?,delivery=? WHERE id=?',('partial' if failed else 'done',pack(b),a.now(),'local' if r['channel']=='panel' else 'unknown',r['id']))
 for d in sites or ['*']:a.log(d,'agent','درخواست محلی '+r['id'][:6]+(' نیازمند بررسی است.' if failed else ' پاسخ گرفت.')+' • '+'، '.join(sp.LABELS[x]for x in kinds))
 deliver(r,b,kinds,failed)
def drain():
 import msvcrt
 a.init();init()
 with (a.DATA/'agent-jobs.lock').open('a+b')as lock:
  lock.seek(0)
  try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  with a.db()as z:z.execute("UPDATE agent_jobs SET status='queued' WHERE status='running'")
  for _ in range(18):
   with a.db()as z:
    r=z.execute("SELECT * FROM agent_jobs WHERE status='queued' ORDER BY created,rowid LIMIT 1").fetchone()
    if not r or game():break
    z.execute("UPDATE agent_jobs SET status='running',updated=? WHERE id=?",(a.now(),r['id']))
   try:process(r)
   except Exception:
    with a.db()as z:z.execute("UPDATE agent_jobs SET status='partial',delivery='unknown',updated=? WHERE id=? AND status='running'",(a.now(),r['id']))
if __name__=='__main__' and sys.argv[1:]==['--drain']:drain()

