"""Run a fixed n8n workflow on counters only, inside an ephemeral, offline container."""
from pathlib import Path
import json,subprocess,re,sys,time,os
FILE=Path(__file__).with_name('daily-workflow.json')
IMAGE='docker.n8n.io/n8nio/n8n@sha256:e58f2e66fe8f22ddc13445a3eb7bdbb9417e68fb24565fd680b1db87767ede04'
cmd=['wsl.exe','-d','Ubuntu-24.04','--exec','/usr/bin/docker','run','--rm','--name','didban-local-digest','-i','--pull=never','--network=none','--cpus=1','--memory=820m','--pids-limit=120','--security-opt=no-new-privileges','--cap-drop=ALL','-e','N8N_DIAGNOSTICS_ENABLED=false','-e','N8N_VERSION_NOTIFICATIONS_ENABLED=false','-e','N8N_TEMPLATES_ENABLED=false','-e','N8N_PERSONALIZATION_ENABLED=false','-e','N8N_COMMUNITY_PACKAGES_ENABLED=false','-e','N8N_LOG_LEVEL=info','-e','N8N_RUNNERS_ENABLED=false','--entrypoint','/bin/sh',IMAGE,'-c','umask 077; cat > /tmp/flow.json && n8n import:workflow --input=/tmp/flow.json >/tmp/import.log && n8n execute --id=DidbanDaily2026A --rawOutput']
def aggregate(rows):
 counts={'sites':len(rows),'unavailable':sum(bool(x.get('error')) for x in rows),'urgent':sum(x.get('urgent',0) for x in rows),'changed':sum(x.get('changed',0) for x in rows),'missing':sum(not x.get('fresh') for x in rows)}
 return counts
def local_decision(counts):
 # Mirrors the pinned, reviewed expression in daily-workflow.json.
 required={'sites','unavailable','urgent','changed','missing'}
 if set(counts)!=required or any(type(v) is not int or not 0<=v<=100000 for v in counts.values()):
  raise ValueError('invalid counters')
 decision='monitor'
 for key,value in [('unavailable','restore'),('urgent','review'),('changed','verify'),('missing','measure')]:
  if counts[key]>0:
   decision=value
   break
 return dict(ok=True,decision=decision,seconds=0,counters=dict(counts),engine='local')
def execute(counts,debug=False):
 data=json.loads(FILE.read_text(encoding='utf8'));assert set(counts)=={'sites','unavailable','urgent','changed','missing'}
 for x in data['nodes'][1]['parameters']['assignments']['assignments']:
  x['value']=int(counts[x['name']]);assert 0<=x['value']<=100000
 t=time.monotonic()
 try:
  r=subprocess.run(cmd,input=json.dumps(data,ensure_ascii=False).encode(),capture_output=True,timeout=260,creationflags=subprocess.CREATE_NO_WINDOW)
  raw=r.stdout.decode('utf8','replace')
  match=re.search(r'"decision"\s*:\s*"(restore|review|verify|measure|monitor)"',raw)
  if r.returncode or not match or not re.search(r'"finished"\s*:\s*true',raw):return {'ok':False,'error':'n8n exit '+str(r.returncode)}
  return dict(ok=True,decision=match[1],seconds=round(time.monotonic()-t,1),counters=counts,engine='n8n')
 except (OSError,subprocess.TimeoutExpired) as e:return {'ok':False,'error':type(e).__name__}
if __name__=='__main__':print(execute({'sites':2,'unavailable':0,'urgent':1,'changed':2,'missing':0},True))

