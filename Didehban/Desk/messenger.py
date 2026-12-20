"""Private Telegram delivery. Only allow-listed actions, no shell and no inbound server."""
import base64,datetime as dt,io,json,os,re,secrets,sys,time,hmac
from pathlib import Path
import daily as a
from publishing import protect
from public_web import norm
K='private:didban-telegram'
def store(c,orig=None):
 data=a.enc(base64.b64encode(protect(a.enc(c).encode())).decode())
 with a.db() as z:
  if orig is not None:
   if not z.execute('UPDATE kv SET v=? WHERE k=? AND v=?',(data,K,orig)).rowcount:raise RuntimeError('تنظیمات ارتباط تغییر کرد.')
  else:z.execute('INSERT OR REPLACE INTO kv VALUES(?,?)',(K,data))
 return data
def obtain():
 with a.db() as z:r=z.execute('SELECT v FROM kv WHERE k=?',(K,)).fetchone()
 return (json.loads(protect(base64.b64decode(json.loads(r[0])),False)),r[0]) if r else ({},None)
def status():
 try:c,_=obtain()
 except Exception:return dict(note='کلید فقط روی حساب ویندوز ثبت‌کننده باز می‌شود.')
 return dict(bot=c.get('bot'),paired=bool(c.get('owner')),active=bool(c.get('enabled')),last=c.get('last'),sent=c.get('delivered'),note=c.get('note','متصل نیست'),code=c.get('pair') if c.get('expires',0)>a.now() and not c.get('owner') else None)
def call(token,method,payload=None,file=False):
 import requests
 try:
  with requests.Session() as s:
   s.trust_env=False
   url='https://api.telegram.org/'+('file/' if file else '')+'bot'+token+'/'+method
   with s.request('GET' if file else 'POST',url,json=payload if not file else None,timeout=(6,17),allow_redirects=False,stream=True) as resp:
    if resp.status_code!=200:raise ValueError()
    buf=bytearray()
    for chunk in resp.iter_content(65536):
     buf.extend(chunk)
     if len(buf)>2000000:raise ValueError()
    if file:return bytes(buf)
    out=json.loads(buf)
    if not out.get('ok'):raise ValueError()
    return out['result']
 except Exception:raise RuntimeError('پاسخ معتبر از تلگرام دریافت نشد. اینترنت، اعتبار توکن یا تداخل سرویس را بررسی کنید.') from None
def connect(token):
 if not re.fullmatch(r'[0-9]{6,14}:[A-Za-z0-9_-]{30,65}',token):raise RuntimeError('توکن ربات اختصاصی معتبر نیست.')
 me=call(token,'getMe',{})
 if not me.get('is_bot') or not re.fullmatch('[a-zA-Z0-9_]{5,32}',me['username']):raise RuntimeError('هویت ربات تأیید نشد.')
 if call(token,'getWebhookInfo',{}).get('url'):raise RuntimeError('این ربات سرویس فعال دیگری دارد. از ربات اختصاصی استفاده کنید.')
 c,old=obtain()
 if c.get('owner'):raise RuntimeError('قبل از تغییر ربات، اتصال فعلی را در پنل قطع کنید.')
 store(dict(bot=me['username'],token=token,enabled=True,pair=secrets.token_urlsafe(15),created=a.now(),expires=a.now()+1800,offset=0,note='در انتظار اتصال گفت‌وگوی خصوصی مالک'),old)
 a.log('*','telegram','هویت ربات اختصاصی بررسی شد. هنوز مجوز ارسال گزارش ندارد.')
def disconnect():
 with a.db() as z:z.execute("DELETE FROM kv WHERE k=? OR k LIKE 'private:await:%'",(K,))
 a.log('*','telegram','اتصال محلی ربات قطع شد. برای ابطال توکن از BotFather استفاده کنید.')
def model_path():
 path=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-medium/snapshots'
 return next((p.parent for p in path.glob('*/model.bin') if p.stat().st_size>50000000),None)
def transcribe(raw):
 if len(raw)>1500000 or raw[:4]!=b'OggS':raise ValueError('voice')
 os.environ['HF_HUB_OFFLINE']='1'
 from faster_whisper import WhisperModel
 from faster_whisper.audio import decode_audio
 model=model_path()
 if model is None:raise ValueError('no model')
 audio=decode_audio(io.BytesIO(raw),sampling_rate=16000)
 if not 1600<=len(audio)<=16000*31:raise ValueError('duration')
 wh=WhisperModel(str(model),device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
 lines,_=wh.transcribe(audio,language='fa',beam_size=4,initial_prompt='مایتل، تهران نتورک، گزارش سئو، گزارش هر دو سایت')
 text=' '.join(s.text for s in lines).strip()
 if not text or len(text)>2600:raise ValueError('transcript')
 return text
def voice(t,v):
 if not 0<v.get('duration',0)<=30 or v.get('file_size',0)>1500000:raise ValueError('size')
 f=call(t,'getFile',dict(file_id=v['file_id']))
 if not re.fullmatch(r'voice/[a-zA-Z0-9_-]+\.(oga|ogg)',f.get('file_path','')) or f.get('file_size',0)>1500000:raise ValueError('voice')
 return transcribe(call(t,f['file_path'],file=True))
from telegram_text import HELP,KEYS,route,overview,details,stamp,safe
def respond(t):
 kind,sites=route(t)
 if kind=='help':return HELP
 if kind=='report':return overview(sites)
 if kind=='backup':
  obj=a.snapshot()
  if obj.get('ok'):
   file=a.DATA/'Snapshots'/obj['file']
   if file.is_file() and a.hashlib.sha256(file.read_bytes()).hexdigest()==obj['sha256']:
    return '💾 <b>نسخهٔ کنترل‌شدهٔ امروز موجود است.</b>\n'+stamp(obj['ts'])+' • بدون توکن و کلید انتشار'
  return '⚠️ کنترل نسخهٔ پشتیبان پنل موفق نبود.'
 if kind!='audit':return details(sites,kind)
 lines=['<b>🔄 درخواست تحلیل</b>'];queued=False
 for d in sites:
  r=a.project(d)
  if not r['active']:lines.append('⏸ '+d+' متوقف است.');continue
  if a.now()-a.read('requested:'+d,0)<900 or r['lease']>=a.now():
   lines.append('⏱ '+d+' در حال اجراست یا در ۱۵ دقیقهٔ اخیر درخواست شده است.');continue
  with a.db() as z:
   if not z.execute('UPDATE projects SET due=0 WHERE d=? AND active=1 AND lease<?',(d,a.now())).rowcount:continue
   z.executemany('INSERT OR REPLACE INTO kv VALUES(?,?)',[('requested:'+d,a.enc(a.now())),('private:await:'+d,a.enc(dict(start=a.now(),last=r['last'])))])
  a.log(d,'telegram','بررسی دوباره به درخواست مالک وارد صف شد.')
  lines.append('🕓 '+d+' در صف بازبینی قرار گرفت.');queued=True
 if queued:
  a.launch();lines.append('پس از پایان تحلیل، نتیجهٔ جداگانه می‌فرستم.')
 return '\n'.join(lines)
def completions():
 complete=[]
 for d in a.ORIG:
  q=a.read('private:await:'+d)
  if not q:continue
  r=a.project(d)
  if r['last']>q['last']:msg='✅ <b>بازبینی انجام شد</b>\n'+overview([d])
  elif r['error'] and r['due']>q['start'] and r['lease']==0:msg='⚠️ تحلیل '+d+' کامل نشد. آخرین دادهٔ سالم حفظ شد.'
  elif a.now()-q['start']>3600:msg='⏱ نتیجهٔ تحلیل '+d+' در یک ساعت تأیید نشد. بخش اتوماسیون را بررسی کنید.'
  else:continue
  with a.db() as z:
   if z.execute('DELETE FROM kv WHERE k=? AND v=?',('private:await:'+d,a.enc(q))).rowcount:complete.append((d,msg))
 return complete
def acceptable(c,m):
 user=m.get('from',{});chat=m.get('chat',{})
 return bool(chat.get('type')=='private' and user.get('id') and user['id']==chat.get('id') and not user.get('is_bot') and not m.get('forward_origin') and m.get('date',0)>=max(c['created'],a.now()-3600) and (not c.get('owner') or user['id']==c['owner']))
def dispatch(text,c,update,spoken,send):
 # Fast paths remain available when the language model is asleep.
 if route(text)[0]!='help' or norm(text) in ('help','start','راهنما','راهنمای ربات','شروع'):
  send(respond(text));a.log('*','telegram','پاسخ فرمان مالک از طریق تلگرام تأیید شد.');return
 import agent_jobs as jobs
 try:ident=jobs.submit(text,c=c,update=update,voice=spoken,launch=False)
 except ValueError as e:send('⚠️ '+safe(str(e),230));return
 try:
  note='🎙 شنیدم «'+safe(text,155)+'»\n' if spoken else ''
  send(note+'⏳ <b>درخواست '+ident[:6]+' ثبت شد.</b>\n'+('حالت بازی فعال است. پس از خروج از آن، کار شروع می‌شود.' if jobs.game() else 'دستیارهای محلی نتیجه را در همین گفت‌وگو می‌فرستند.'))
 finally:jobs.kick()
def poll():
 c,prev=obtain()
 if not c.get('enabled'):return
 if not c.get('owner') and c['expires']<a.now():
  c.update(enabled=False,note='زمان اتصال تمام شد. توکن را دوباره در پنل ثبت کنید.');store(c,prev);return
 def persist():
  nonlocal prev
  prev=store(c,prev)
 def send(text):
  if obtain()[1]!=prev:raise RuntimeError('اتصال متوقف شد.')
  answer=call(c['token'],'sendMessage',dict(chat_id=c['owner'],text=text,parse_mode='HTML',reply_markup=KEYS,protect_content=True,link_preview_options={'is_disabled':True}))
  if answer.get('chat',{}).get('id')!=c['owner'] or not answer.get('message_id'):raise ValueError('receipt')
  c.update(sent=a.now(),note='ارتباط برقرار است.',formats=sorted({i['type'] for i in answer.get('entities',[]) if i.get('type')in ('code','bold','pre','italic')}));persist()
 try:
  updates=call(c['token'],'getUpdates',dict(offset=c.get('offset',0),timeout=0,limit=25,allowed_updates=['message']))
  c['last']=a.now()
  if c.get('owner'):c['note']='اتصال خصوصی فعال است.'
  persist()
  for update in updates:
   if update['update_id']<c.get('offset',0):continue
   c['offset']=update['update_id']+1;persist()
   m=update.get('message') or {}
   if not acceptable(c,m):continue
   text=m.get('text','').strip()
   if not c.get('owner'):
    if not hmac.compare_digest(text.encode(),('/start '+c['pair']).encode()) or a.now()>c['expires']:continue
    c.pop('pair');c.update(owner=m['from']['id'],note='مالک تأیید شد.');persist()
    a.log('*','telegram','گفت‌وگوی خصوصی مالک به ربات اختصاصی متصل شد.');send('اتصال خصوصی دیدبان تأیید شد.\n'+HELP);continue
   if 'voice'in m:
    try:text=voice(c['token'],m['voice'])
    except Exception:send('صدا خوانده نشد. دستور را کوتاه‌تر از ۳۰ ثانیه بفرستید یا تایپ کنید.');continue
   if text:
    dispatch(text,c,update['update_id'],'voice'in m,send)
  if c.get('owner'):
   for domain,message in completions():
    send(message);a.log(domain,'telegram','نتیجهٔ بازبینی به مالک تحویل شد.')
  if c.get('owner') and dt.datetime.now().hour>=21 and c.get('attempt')!=a.day() and any(a.project(d)['active'] for d in a.ORIG):
   c['attempt']=a.day();persist();send(overview(daily=True))
   c.update(delivered=a.now());persist();a.log('*','telegram','رسید گزارش روزانهٔ خصوصی تأیید شد.')
 except Exception:
  c['note']='اتصال یا دریافت رسید کامل نشد. پیام مشکوک دوباره فرستاده نمی‌شود.'
  try:persist()
  except Exception:pass
  raise
def main():
 import msvcrt
 a.init()
 with (a.DATA/'telegram.lock').open('a+b') as f:
  try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  except OSError:return
  try:poll()
  except Exception:
   if a.now()-a.read('bot-error',0)>3600:
    a.log('*','error','ارتباط با ربات خصوصی کامل نشد.');a.save('bot-error',a.now())
   sys.exit(1)
if __name__=='__main__':main()

