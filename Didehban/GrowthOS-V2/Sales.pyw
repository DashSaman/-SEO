"""Private local ledger entry. Does not transmit, retain or display source files."""
from pathlib import Path
import os,sys,datetime as dt,hashlib,tempfile,csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Desk'))
import growth30 as g
labels=['درخواست اولیه','واجد شرایط','مشاوره انجام‌شده','پیشنهاد ارسال‌شده','قرارداد جدید','مشتری جدید','مبلغ وصولی','بازپرداخت','هزینه اجرای کار','هزینه جذب','سربار تخصیص‌یافته','مالیات']
channels=['گوگل و جست‌وجوی طبیعی','ارجاع از سایت دیگر','بازگشت مشتری قبلی','شبکه‌های اجتماعی','تماس یا ورود مستقیم','سایر و نامشخص']
def proof(p):
 if not p.is_file()or p.stat().st_size==0 or p.stat().st_size>64000000:raise ValueError('file')
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def num(s):
 t=s.strip().translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩','01234567890123456789'))
 return str(g.count(t))
def entry(day,site,ch,values,doc):
 g.check(site);g.daycheck(day)
 if day>=g.stamp(g.time.time()).date().isoformat()or ch not in g.CHANNELS or len(values)!=12:raise ValueError('date')
 row=[day,site,ch,*map(num,values),proof(doc)]
 with tempfile.TemporaryDirectory(dir=g.a.DATA)as tmp:
  p=Path(tmp)/'approved.csv'
  with p.open('w',encoding='utf8',newline='')as f:
   writer=csv.writer(f);writer.writerow(g.FIELDS);writer.writerow(row)
  return g.ingest(p)
def show():
 import tkinter as tk
 from tkinter import ttk,filedialog,messagebox
 root=tk.Tk();root.title('دیدبان | ثبت تجمیعی فروش');root.geometry('740x670');root.minsize(630,600)
 root.option_add('*Font',('Tahoma',10));style=ttk.Style();style.configure('TButton',padding=6)
 frame=ttk.Frame(root,padding=18);frame.pack(expand=True,fill='both')
 for j in range(4):frame.columnconfigure(j,weight=1)
 def title(txt,r):
  ttk.Label(frame,text=txt,anchor='e',justify='right',wraplength=665).grid(row=r,column=0,columnspan=4,sticky='ew',pady=6)
 title('ثبت روز مالی پایان‌یافته   |   مبالغ به تومان، بدون جداکننده',0)
 title('فقط آمار تجمیعی روز قبل یا قدیمی‌تر را بنویسید. هر کانال برای هر روز یک سند مستقل می‌خواهد. عدد صفر را فقط وقتی وارد کنید که از نبود رویداد مطمئن هستید.',1)
 date=ttk.Entry(frame,width=14);date.insert(0,str(g.stamp(g.time.time()).date()-dt.timedelta(days=1)));date.grid(row=2,column=0,sticky='ew')
 site=ttk.Combobox(frame,values=g.SITES,state='readonly',width=14);site.current(0);site.grid(row=2,column=1,sticky='ew')
 ch=ttk.Combobox(frame,values=channels,state='readonly',justify='right');ch.current(0);ch.grid(row=2,column=2,columnspan=2,sticky='ew')
 fields=[]
 for i,s in enumerate(labels):
  col=2 if i<6 else 0;row=i%6+3
  field=ttk.Entry(frame,width=14);field.grid(row=row,column=col,pady=5,sticky='ew')
  ttk.Label(frame,text=s,anchor='e').grid(row=row,column=col+1,padx=6,sticky='ew');fields.append(field)
 title('نام، شماره، رمز یا فایل گفت‌وگو وارد نکنید. فقط اثر انگشت سند تجمیعی در دستگاه ثبت می‌شود. از کسر تکراری هزینهٔ اشتراک در سربار خودداری کنید.',10)
 status=tk.StringVar()
 def refresh(*args):
  with g.db()as c:
   a=[r[0]for r in c.execute('SELECT channel FROM entries WHERE day=? AND site=?',(date.get(),site.get()))]
   closed=c.execute('SELECT 1 FROM closed WHERE day=? AND site=?',(date.get(),site.get())).fetchone()
  pending=[channels[i]for i,v in enumerate(g.CHANNELS)if v not in a]
  status.set('روز بسته است.'if closed else 'کانال‌های باقی‌مانده  •  '+('، '.join(pending)or'هیچ‌کدام'))
 def act(fn):
  try:fn();refresh()
  except Exception:messagebox.showerror('ثبت انجام نشد','تاریخ میلادی، سند مستقل، اعداد صحیح نامنفی و رکوردهای قبلی را بررسی کنید. روز جاری قابل بستن نیست. مبلغ اشتراک یک بار برای هر دو برند ثبت می‌شود.')
 def choose():return filedialog.askopenfilename(title='سند تجمیعی بدون اطلاعات مشتری')
 def commit():
  d=date.get();s=site.get();c=ch.current();vals=[num(x.get())for x in fields];path=choose()
  if not path:return
  summary='\n'.join(f'{name}    {int(v):,}'for name,v in zip(labels,vals))
  if messagebox.askyesno('تأیید آمار مستند',s+'   '+d+'   '+channels[c]+'\n'+summary+'\nثبت این ردیف قابل بازنویسی نیست. مقادیر تأیید شده‌اند؟'):
   n=entry(d,s,g.CHANNELS[c],vals,Path(path));messagebox.showinfo('نتیجه','ثبت شد.'if n else'قبلاً ثبت شده بود.')
   for e in fields:e.delete(0,tk.END)
 def close():
  if messagebox.askyesno('بستن روز',date.get()+'   '+site.get()+'\nهر شش کانال بازبینی شده‌اند؟'):g.close(date.get(),site.get())
 for i,(label,fn)in enumerate([('به‌روزرسانی',refresh),('بستن روز',close),('انتخاب سند و ثبت کانال',commit)]):
  ttk.Button(frame,text=label,command=lambda fn=fn:act(fn)).grid(row=11,column=i,columnspan=2 if i==2 else 1,sticky='ew')
 ttk.Label(frame,textvariable=status,anchor='e',justify='right',wraplength=655).grid(row=12,column=0,columnspan=4,sticky='ew',pady=9)
 title('هزینهٔ واقعی اشتراک  •  یک بار برای هر دو برند، طبق رسید پرداخت به تومان',13)
 paid=ttk.Entry(frame);paid.grid(row=14,column=0,columnspan=2,sticky='ew')
 def expense():
  v=num(paid.get());path=choose()
  if path and messagebox.askyesno('ثبت یک‌باره',format(int(v),',')+' تومان برای کل دوره ثبت شود؟'):g.subscription(v,proof(Path(path)));messagebox.showinfo('اشتراک','ثبت شد.')
 ttk.Button(frame,text='انتخاب رسید اشتراک',command=lambda:act(expense)).grid(row=14,column=2,columnspan=2,sticky='ew')
 site.bind('<<ComboboxSelected>>',refresh);date.bind('<FocusOut>',refresh);refresh()
 root.mainloop()
if __name__=='__main__':show()
