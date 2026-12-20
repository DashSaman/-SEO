"""Loopback-only Windows portal. Grant a session only to the same user's local browser."""
import ctypes as c,ctypes.wintypes as w,http.server,os,socket,sys,threading,subprocess,tempfile,time,shutil
from pathlib import Path
import desk,daily
PORT=17861
HOST='127.0.0.1';BASE='http://'+HOST+':'+str(PORT)
def owner_matches(client,server):
 if os.name!='nt' or client[0]!=HOST or server[0]!=HOST:return False
 from ctypes import byref as ref
 size=w.DWORD();tcp=c.WinDLL('iphlpapi').GetExtendedTcpTable
 if tcp(None,ref(size),False,2,5,0)!=122 or not 4<=size.value<=32000000:return False
 buf=c.create_string_buffer(size.value+4096);size.value=len(buf)
 if tcp(buf,ref(size),False,2,5,0)!=0:return False
 n=w.DWORD.from_buffer(buf).value
 if 4+n*24>len(buf):return False
 lo=int.from_bytes(socket.inet_aton(HOST),'little');pid=None
 for i in range(n):
  state,local,port,remote,peer,p=(w.DWORD*6).from_buffer(buf,4+i*24)
  if state==5 and local==remote==lo and socket.ntohs(port&65535)==client[1] and socket.ntohs(peer&65535)==server[1]:
   pid=p;break
 if not pid:return False
 k=c.WinDLL('kernel32');ad=c.WinDLL('advapi32')
 k.OpenProcess.restype=w.HANDLE;k.CloseHandle.argtypes=[w.HANDLE]
 ad.OpenProcessToken.argtypes=[w.HANDLE,w.DWORD,c.POINTER(w.HANDLE)]
 ad.GetTokenInformation.argtypes=[w.HANDLE,c.c_int,w.LPVOID,w.DWORD,c.POINTER(w.DWORD)]
 ad.EqualSid.argtypes=[w.LPVOID,w.LPVOID]
 def user(proc):
  h=k.OpenProcess(0x1000,False,proc)
  if not h:return
  try:
   token=w.HANDLE()
   if not ad.OpenProcessToken(h,8,ref(token)):return
   try:
    data=c.create_string_buffer(1024);need=w.DWORD()
    if not ad.GetTokenInformation(token,1,data,len(data),ref(need)):return
    return data
   finally:k.CloseHandle(token)
  finally:k.CloseHandle(h)
 left=user(pid);right=user(os.getpid())
 return bool(left and right and ad.EqualSid(c.c_void_p.from_buffer(left),c.c_void_p.from_buffer(right)))
class Local(desk.Handler):
 def do_GET(self):
  if self.headers.get('Host')!=self.server.addr:return self.reply(b'','text/plain',403)
  if self.path=='/ready':return self.reply(b'Didban Local 3','text/plain')
  if self.path.startswith('/?'):self.path='/'
  return super().do_GET()
 def do_POST(self):
  if self.path=='/session':
   allowed=(self.headers.get('Host')==self.server.addr and self.headers.get('Origin')=='http://'+self.server.addr and self.headers.get('X-Didban-Enter')=='1' and self.headers.get('Sec-Fetch-Site','same-origin')=='same-origin')
   try:allowed=allowed and owner_matches(self.client_address,self.connection.getsockname())
   except Exception:allowed=False
   return self.reply(desk.KEY.encode() if allowed else b'','text/plain',200 if allowed else 403)
  return super().do_POST()
class Server(http.server.ThreadingHTTPServer):
 allow_reuse_address=False
 def server_bind(self):
  self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  super().server_bind()
def serve():
 try:srv=Server((HOST,PORT),Local)
 except OSError:
  if ready():return
  raise
 with srv:
  srv.addr=HOST+':'+str(PORT);desk.server=srv
  daily.init()
  threading.Thread(target=desk.scheduler,daemon=True).start()
  srv.serve_forever()
def ready():
 import http.client
 c1=http.client.HTTPConnection(HOST,PORT,timeout=1)
 try:
  c1.request('GET','/ready');r=c1.getresponse();return r.status==200 and r.read(64)==b'Didban Local 3'
 except (OSError,http.client.HTTPException):return False
 finally:c1.close()
def open_panel():
 if not ready():
  subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'--serve'],cwd=desk.HOME,creationflags=subprocess.CREATE_NO_WINDOW)
  for _ in range(40):
   if ready():break
   time.sleep(.15)
  else:raise RuntimeError('سرویس پنل بالا نیامد. وضعیت وظیفه Didban-Panel را بررسی کنید.')
 mon=next((x for x in desk.displays()if x['internal']),None)
 if not mon:raise RuntimeError('نمایشگر داخلی شناسایی نشد. در مرورگر خود آدرس '+BASE+' را باز کنید.')
 exe=next((Path(os.getenv(v,''))/p for v,p in [('ProgramFiles','Google/Chrome/Application/chrome.exe'),('ProgramFiles(x86)','Microsoft/Edge/Application/msedge.exe'),('ProgramFiles','Microsoft/Edge/Application/msedge.exe')]if(Path(os.getenv(v,''))/p).is_file()),None)
 if not exe:raise RuntimeError('مرورگر را باز کنید و به '+BASE+' بروید.')
 profile=tempfile.mkdtemp(prefix='Didban-Panel-')
 try:
  scale=max(1,mon['scale']/100)
  width=max(760,min(1280,int(mon['w']/scale)-62));height=max(510,min(825,int(mon['h']/scale)-66))
  process=subprocess.Popen([str(exe),'--user-data-dir='+profile,'--no-first-run','--disable-sync','--disable-background-networking','--no-default-browser-check','--window-position='+str(mon['x']+16)+','+str(mon['y']+12),'--window-size='+str(width)+','+str(height),'--app='+BASE+'/'])
  process.wait()
 finally:shutil.rmtree(profile,ignore_errors=True)
if __name__=='__main__' and '--serve' in sys.argv:serve()

