"""Read-only Windows display and memory inventory. Does not change the desktop."""
import ctypes as c,shutil,subprocess,os,json
from ctypes import wintypes as w
def displays():
 if os.name!='nt':return []
 u=c.windll.user32
 try:u.SetProcessDpiAwarenessContext(c.c_void_p(-4))
 except Exception:pass
 class MI(c.Structure):
  _fields_=[('size',w.DWORD),('r',w.RECT),('work',w.RECT),('flags',w.DWORD),('name',w.WCHAR*32)]
 class Src(c.Structure):
  _fields_=[('type',w.DWORD),('size',w.DWORD),('luid',c.c_byte*8),('id',w.DWORD),('name',w.WCHAR*32)]
 np=w.UINT();nm=w.UINT();types={}
 if not u.GetDisplayConfigBufferSizes(2,c.byref(np),c.byref(nm)):
  paths=c.create_string_buffer(72*np.value);modes=c.create_string_buffer(64*nm.value)
  if not u.QueryDisplayConfig(2,c.byref(np),paths,c.byref(nm),modes,None):
   for j in range(np.value):
    p=paths.raw[j*72:(j+1)*72];s=Src();s.type=1;s.size=c.sizeof(s);c.memmove(c.addressof(s)+8,p,12)
    if not u.DisplayConfigGetDeviceInfo(c.byref(s)):types[s.name]=int.from_bytes(p[36:40],'little')
 items=[]
 @c.WINFUNCTYPE(w.BOOL,w.HMONITOR,w.HDC,c.POINTER(w.RECT),w.LPARAM)
 def cb(h,dc,rect,param):
  mi=MI();mi.size=c.sizeof(mi);u.GetMonitorInfoW(h,c.byref(mi));r=mi.r
  x=w.UINT();y=w.UINT();c.windll.shcore.GetDpiForMonitor(w.HMONITOR(h),0,c.byref(x),c.byref(y))
  dm=c.create_string_buffer(220);c.c_ushort.from_buffer(dm,68).value=220
  ok=u.EnumDisplaySettingsW(mi.name,-1,c.byref(dm));rate=c.c_uint.from_buffer(dm,184).value if ok else 0
  typ=types.get(mi.name);kind={2147483648:'Internal',6:'LVDS',11:'eDP',5:'HDMI',10:'DisplayPort'}.get(typ,str(typ))
  items.append(dict(name=mi.name.split('\\')[-1],kind=kind,internal=typ in [2147483648,6,11,13],primary=bool(mi.flags&1),x=r.left,y=r.top,w=r.right-r.left,h=r.bottom-r.top,hz=rate,scale=round(x.value*100/96)))
  return True
 u.EnumDisplayMonitors(None,None,cb,0)
 return items
def health():
 mem=(c.c_ulonglong*8)();mem[0]=64;c.windll.kernel32.GlobalMemoryStatusEx(c.byref(mem))
 out=dict(total=round(mem[1]/2**30,1),free=round(mem[2]/2**30,1),disk=round(shutil.disk_usage(os.path.dirname(__file__)).free/2**30,1),cpu=os.cpu_count(),monitors=displays())
 try:
  s=subprocess.check_output(['nvidia-smi','--query-gpu=name,temperature.gpu,memory.used,memory.total,utilization.gpu','--format=csv,noheader,nounits'],timeout=3,creationflags=subprocess.CREATE_NO_WINDOW,stderr=subprocess.DEVNULL).decode().splitlines()[0]
  out['gpu']=[v.strip() for v in s.split(',')]
 except Exception:pass
 return out
if __name__=='__main__':print(json.dumps(health()))

