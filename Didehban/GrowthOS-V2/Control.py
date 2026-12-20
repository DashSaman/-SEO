"""Fixed local controls. No network service, remote publication or shell commands."""
from pathlib import Path
import sys,hashlib,os,sqlite3,subprocess,datetime as dt,json,time
HERE=Path(__file__).resolve().parent
desk=HERE.parent/'Desk'
data=desk/'Data'/'Growth30'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text('utf8'))
def status():
 if not(data/'ledger.sqlite3').exists():raise RuntimeError('ledger unavailable')
 c=sqlite3.connect((data/'ledger.sqlite3').as_uri()+'?mode=ro',uri=True)
 try:
  for d in ('mytel.one','tehnet.ir'):
   row=c.execute('SELECT day,data FROM reports WHERE site=? ORDER BY day DESC LIMIT 1',(d,)).fetchone()
   hold=c.execute('SELECT 1 FROM pause WHERE site=?',(d,)).fetchone()
   print(d,' • ','مکث'if hold else'بدون مکث محلی')
   if row:
    r=json.loads(row[1]);print(r['at']);print('\n'.join(r['lines']));print()
  print('کنترل یکپارچگی',c.execute('pragma quick_check').fetchone()[0])
  print('تعداد ردیف‌های مالی ثبت‌شده',c.execute('select count(*) from entries').fetchone()[0])
 finally:c.close()
def restore_check():
 f=max((data/'Snapshots').glob('*.sqlite3'),key=lambda p:p.stat().st_mtime)
 if sha(f)!=f.with_suffix('.sha256').read_text('utf8').strip():raise ValueError('snapshot checksum')
 folder=data/'RestoreChecks';folder.mkdir(exist_ok=True)
 target=folder/(str(time.time_ns())+'.sqlite3')
 with target.open('xb')as w:w.write(f.read_bytes())
 r=sqlite3.connect(target.as_uri()+'?mode=ro',uri=True)
 try:
  if r.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('integrity')
  print('نسخهٔ بازیابی‌شده سالم است. تعداد رسیدها',r.execute('select count(*) from history').fetchone()[0])
 finally:r.close()
def verify():
 v=read(HERE/'ops/agent-control/install.json')
 for key,h in v['after'].items():
  p=(desk/key).resolve()
  if desk.resolve()not in p.parents or sha(p)!=h:raise RuntimeError('local code drift')
 print('تطبیق نسخهٔ نصب‌شده با فهرست فایل‌ها',len(v['after']))
def revert():
 verify()
 meta=read(HERE/'ops/agent-control/install.json')
 if set(meta['before'])!={'daily.py','progress.py','hub.js','portable.py'}:raise ValueError('scope')
 before=HERE/'ops/agent-control/rollback'
 for n,h in meta['before'].items():
  if sha(before/n)!=h:raise ValueError('backup')
 if os.name!='nt':raise RuntimeError('Windows only')
 import msvcrt
 with (desk/'Data/worker.lock').open('a+b')as lock:
  lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
  verify()
  for n in ('daily.py','progress.py','hub.js','portable.py'):
   p=desk/n;t=desk/(n+'.rollback-'+str(time.time_ns()))
   with t.open('xb')as w:w.write((before/n).read_bytes());w.flush();os.fsync(w.fileno())
   os.replace(t,p)
   if sha(p)!=meta['before'][n]:raise ValueError('restore')
 print('اتصال گزارش تجاری به دیدبان برداشته شد. دفتر مالی و گزارش‌ها حفظ شدند.')
def main(args):
 if args==['status']:verify();status();return
 if args==['restore-check']:return restore_check()
 if args==['rollback-local-integration']:return revert()
 if args==['verify']:return verify()
 if args in (['run'],['self-test'])or (len(args)==2 and args[0]in ('pause','resume')and args[1]in ('mytel.one','tehnet.ir')):
  verify();subprocess.run([sys.executable,'-X','utf8','-B',str(desk/'growth30.py'),*args],check=True,timeout=110);return
 raise ValueError('command outside local controls')
if __name__=='__main__':main(sys.argv[1:]or['status'])
