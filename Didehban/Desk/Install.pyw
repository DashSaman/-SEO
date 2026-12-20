"""Create a per-user Start Menu launcher without modifying any Windows policies."""
import ctypes as c,sys,uuid,os
from pathlib import Path
from ctypes import wintypes as w
root=Path(__file__).resolve().parent
def guid(s):return (c.c_byte*16).from_buffer_copy(uuid.UUID(s).bytes_le)
def checked(h):
 if h<0:raise OSError(hex(h&0xffffffff))
def invoke(ptr,n,*params):
 addr=c.cast(ptr,c.POINTER(c.POINTER(c.c_void_p))).contents[n]
 result=c.WINFUNCTYPE(c.c_long,c.c_void_p,*[i[0] for i in params])(addr)(ptr,*[i[1] for i in params])
 checked(result)
def install():
 py=Path(sys.executable).with_name('pythonw.exe');start=root/'Start.pyw'
 if not py.is_file() or not start.is_file():raise FileNotFoundError()
 folder=c.create_unicode_buffer(1024)
 checked(c.windll.shell32.SHGetFolderPathW(None,2,None,0,folder))
 dest=Path(folder.value)/'Didban SEO - Local.lnk'
 ole=c.windll.ole32;checked(ole.CoInitialize(None))
 ptr=c.c_void_p();persist=c.c_void_p();P=c.c_void_p;S=w.LPCWSTR
 def new():
  checked(ole.CoCreateInstance(guid('00021401-0000-0000-C000-000000000046'),None,1,guid('000214F9-0000-0000-C000-000000000046'),c.byref(ptr)))
  invoke(ptr,0,(P,guid('0000010b-0000-0000-C000-000000000046')),(P,c.byref(persist)))
 def close():invoke(persist,2);invoke(ptr,2)
 def verify():
  new();invoke(persist,5,(S,str(dest)),(w.DWORD,0));path=c.create_unicode_buffer(2048);arg=c.create_unicode_buffer(2048)
  invoke(ptr,3,(P,path),(c.c_int,2048),(P,None),(w.DWORD,0))
  invoke(ptr,10,(P,arg),(c.c_int,2048));close()
  if Path(path.value)!=py or arg.value!='-B "'+str(start)+'"':raise ValueError('Different shortcut already exists.')
 if not dest.exists():
  new();invoke(ptr,20,(S,str(py)));invoke(ptr,11,(S,'-B "'+str(start)+'"'));invoke(ptr,9,(S,str(root)));invoke(ptr,7,(S,'Didban SEO | Local Persian dashboard'));invoke(persist,6,(S,str(dest)),(w.BOOL,True));close()
 verify();ole.CoUninitialize()
 if sys.stdout:print('Start Menu shortcut target and arguments verified.')
if __name__=='__main__':install()

