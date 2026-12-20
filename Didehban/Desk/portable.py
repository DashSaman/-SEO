"""One private application copy with a schema-checked local database, no network bindings."""
from pathlib import Path
import tempfile,hashlib,sqlite3,json,io,zipfile,sys,re
from contextlib import closing
import daily,desk
from readable import render
FILES='autopilot.py execution.py growth30.py growth_check.py growth_counts.py growth_signals.py growth-plan.json growth-skills.lock growth-os/skills/conversion-review/SKILL.md growth-os/skills/search-evidence/SKILL.md growth-os/skills/policy-review/SKILL.md growth-os/skills/competitor-diff/SKILL.md growth-os/skills/weekly-allocation/SKILL.md impact48.py progress.py supervisor.py Enable-Manager.ps1 editorial.py catalog.py maintenance.py Enable-Catalog.ps1 persiantools-6.3.0-py3-none-any.whl rivals-fa.json portal.py Enable-Panel.ps1 agent_jobs.py specialists.py Enable-Agents.ps1 Start.pyw Install.pyw Enable-Daily.ps1 Enable-Telegram.ps1 messenger.py telegram_text.py dashboard.py compare.py daily.py desk.py learning.py machine.py n8n_local.py publishing.py public_web.py readable.py sources.py portable.py index.html hub.html Guide.html hub.css desk.css hub.js desk.js daily-workflow.json baseline.json stopwords-fa.json third-party.json vazirmatn.woff2 OFL-Vazirmatn.txt LICENSE-stopwords.txt requirements.txt'.split()
def bundle():
 buf=io.BytesIO();hashes={};total=0
 with tempfile.TemporaryDirectory() as root:
  scratch=Path(root);snap=daily.snapshot(scratch);source=scratch/snap['file']
  old=desk.restore(desk.dump(desk.state()))
  local=scratch/'local.sqlite3';db=sqlite3.connect(local)
  try:
   db.execute('CREATE TABLE state (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
   db.execute('INSERT INTO state VALUES (?,?)',('main',daily.enc(old)));db.commit()
  finally:db.close()
  with zipfile.ZipFile(buf,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
   def put(name,b):
    nonlocal total
    if isinstance(b,str):b=b.encode('utf8')
    total+=len(b)
    if total>128000000:raise RuntimeError('حجم نسخه بیش از حد انتقال از مرورگر است. از مسیر پشتیبان‌گیری محلی استفاده کنید.')
    if '..' in name or name.startswith('/') or ':' in name or '\\' in name or name in hashes:raise ValueError('path')
    hashes[name]=hashlib.sha256(b).hexdigest();z.writestr(name,b)
   for name in FILES:put('Desk/'+name,(daily.HOME/name).read_bytes())
   for name in ['README-FA.md','README-EN.md','GrowthBridge/protego-0.7.0-py3-none-any.whl']:
    put(name,(daily.HOME.parent/name).read_bytes())
   import execution
   if (execution.DATA/'queue.sqlite3').is_file():
    queue=scratch/'execution.sqlite3';execution.snapshot(queue)
    with closing(sqlite3.connect(queue)) as cp:
     with cp:
      if cp.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='local_action'").fetchone():
       cp.execute("UPDATE local_action SET state='retry',owner='',due=0 WHERE state='working'")
     assert cp.execute("PRAGMA integrity_check").fetchone()[0]=='ok'
    put('Desk/Data/Execution/queue.sqlite3',queue.read_bytes())
   import growth30
   ledger_source=growth30.DIR/'ledger.sqlite3'
   if ledger_source.is_file():
    ledger=scratch/'growth30-ledger.sqlite3'
    with growth30.db() as live:
     with closing(sqlite3.connect(ledger)) as cp:
      live.backup(cp)
      with cp:
       cp.execute("UPDATE jobs SET state='error',error='PausedForTransfer' WHERE state='working'")
       cp.execute("UPDATE jobs SET owner=''")
       cp.executemany("INSERT OR IGNORE INTO pause VALUES(?)",[(d,) for d in growth30.SITES])
      assert cp.execute("PRAGMA integrity_check").fetchone()[0]=='ok'
      cp.execute("PRAGMA journal_mode=DELETE")
    put('Desk/Data/Growth30/ledger.sqlite3',ledger.read_bytes())
   put('Desk/Data/daily.sqlite3',source.read_bytes());put('Desk/Data/local.sqlite3',local.read_bytes())
   db=sqlite3.connect(source.as_uri()+'?mode=ro',uri=True)
   try:
    for d,day,record,label in db.execute('SELECT r.d,r.day,r.content,p.label FROM reports r JOIN projects p ON r.d=p.d'):
     if daily.split('https://'+d+'/')[0]!=d or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day):raise ValueError('record')
     dest='Desk/Data/Reports/'+d+'/'+day;put(dest+'.json',record)
     v=json.loads(record)
     if 'queued' in v:put(dest+'.html',render(v,label))
   finally:db.close()
   put('SHA256.json',json.dumps(hashes,indent=2))
 with zipfile.ZipFile(buf) as z:
  if z.testzip() is not None:raise ValueError('corrupt')
  for name,h in json.loads(z.read('SHA256.json')).items():
   if hashlib.sha256(z.read(name)).hexdigest()!=h:raise ValueError('checksum')
 return buf.getvalue()

