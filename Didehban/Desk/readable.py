"""Offline Persian companion for each dated JSON. No script, token, trackers or remote assets."""
import datetime,html
from urllib.parse import urlsplit,unquote
def esc(v):return html.escape('—' if v is None or v=='' else str(v),quote=True)
def n(v):return esc(v).translate(str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹'))
def clock(v):return n(datetime.datetime.fromtimestamp(v).strftime('%Y/%m/%d • %H:%M')) if v else '—'
def addr(u):
 try:
  if urlsplit(u).scheme=='https' and urlsplit(u).hostname and not urlsplit(u).username:return '<a dir="ltr" rel="noopener noreferrer" href="'+esc(u)+'">'+esc(unquote(u))+'</a>'
 except (ValueError,TypeError):pass
 return '—'
def render(r,label):
 parts=['''<!DOCTYPE html><html dir="rtl" lang="fa"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline';font-src 'self' file:;base-uri 'none';form-action 'none'"><title>گزارش روزانه • '''+esc(r['domain'])+' • '+esc(r['day'])+'''</title><style>
 @font-face{font-family:V;src:url(../../../vazirmatn.woff2)}*{box-sizing:border-box}body{margin:0 auto;background:#f2f5fc;color:#18284a;max-width:1100px;padding:26px;font:15px/1.94 V,Tahoma,sans-serif;overflow-wrap:anywhere}header{background:#152956;color:white;padding:28px 34px;border-radius:20px}header b{color:#91f5db}h1{font-size:30px;margin:6px 0}section,article{background:white;border:1px solid #dfe5f6;padding:20px 24px;margin-top:18px;border-radius:17px}h2{font-size:19px;color:#4339b0;margin:0 0 12px}h3{font-size:16px;margin:0 0 5px}p{margin:4px 0 8px}small,em{font-style:normal;color:#526383}header small{color:#dbe5fd}a{display:block;color:#4346ba;font:13px/1.7 V,Tahoma,sans-serif;text-align:right}div.line{padding:10px 0;border-top:1px solid #ecedf5}div.line:first-of-type{border:none}.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.grid strong{display:block;font-size:30px;color:#066857}ul{padding:0 20px;margin:0}time{color:#586782;display:inline-block;margin-left:12px;font-size:13px}footer{margin:20px;text-align:center;color:#556684}.tip{background:#faf9ff;border-right:4px solid #5649ce;padding:9px 16px}.line{break-inside:avoid}h2,h3{break-after:avoid}
 table{width:100%;border-collapse:collapse;table-layout:fixed;margin:14px 0;font-variant-numeric:tabular-nums}th,td{text-align:right;border-bottom:1px solid #dfe5f6;padding:10px 8px}th{background:#eeedff;color:#413591}td:not(:first-child),th:not(:first-child){text-align:center}th:first-child{width:43%}tbody tr:nth-child(even){background:#f8faff}tr{break-inside:avoid}
 @media(max-width:720px){body{padding:12px;font-size:14px}.grid{grid-template-columns:1fr 1fr;gap:8px}header,section,article{padding:16px}h1{font-size:24px}th,td{font-size:12px;padding:8px 3px}}
 @media print{@page{size:A4;margin:13mm}body{padding:0;background:white;font-size:11px}header,section,article{border-radius:0;padding:10px;margin-top:10px}header,header b,header small{background:white;color:#1b2756}section{border:0}h1{font-size:21px}h2{font-size:16px}a{font-size:10px}.grid strong{font-size:21px}div.line{padding:6px 0}header{border-bottom:3px solid #5649ce}}
 </style><body>''']
 add=parts.append
 def section(t):add('<section><h2>'+esc(t)+'</h2>')
 def line(t):add('<div class="line">'+t+'</div>')
 g=r['gsc'];ok=sum(bool(x['ok']) for x in r['competitors']);pub=r.get('delivery',{})
 add('<header><b>دیدبان　 /　 گزارش روزانه</b><h1>'+esc(label)+'　 <bdi>'+esc(r['domain'])+'</bdi></h1><small>ثبت گزارش　'+clock(r['generated'])+'　　 آخرین تحلیل　'+clock(r['analysis'])+'</small></header><div class="grid">')
 for t,v in [('صفحهٔ تحلیل‌شده',r['pages']),('عبارت در نقشه',r['keywords']),('مقایسهٔ موفق',str(ok)+' از '+str(len(r['competitors']))),('ارسال تأییدشدهٔ روز',sum(1 for x in r['posts'] if x.get('published') and datetime.date.fromtimestamp(x['published']).isoformat()==r['day']))]:
  add('<article><small>'+t+'</small><strong>'+n(v)+'</strong></article>')
 add('</div>');section('📊 وضعیت امروز')
 add('<p>پاسخ صفحهٔ اصلی　<bdi>HTTP '+n(r['health'].get('http'))+'</bdi>　 •　'+clock(r['health'].get('observed'))+'</p>')
 if r.get('error'):add('<p class="tip">'+esc(r['error'])+'</p>')
 if r.get('managed_edits'):add('<p>اصلاحات مدیریت‌شده با آزمون جداگانه • '+n(len(r['managed_edits']))+'</p>')
 if r.get('catalog'):add('<p>پایش متن کامل • '+n(r['catalog']['good'])+' / '+n(r['catalog']['expected'])+'　پیش‌نویس • '+n(r['catalog']['drafts'])+'　بازبینی نگارش • '+n(r['catalog'].get('style',0))+'</p>')
 add('<p>ویرایش سایت زنده توسط این سامانه　'+n(r['production_edits'])+'　 •　 تغییرات مشاهده‌شده در خزش　'+n(len(r['changes']))+'</p>')
 if g.get('end'):add('<p>جست‌وجوی گوگل از <bdi>'+n(g['start'])+'</bdi> تا <bdi>'+n(g['end'])+'</bdi>　 •　'+n(g['clicks'])+' کلیک، '+n(g['impressions'])+' نمایش و میانگین جایگاه '+n(g['position'])+'</p><small>'+esc(g.get('source'))+' • آمار بازه را با فعالیت یک روز اشتباه نگیرید.</small>')
 else:add('<p>آمار معتبر جست‌وجوی گوگل در دسترس نیست.</p>')
 add('</section>');section('🕘 رویدادهای همین روز')
 for x in r['events'][::-1]:line('<time>'+clock(x['ts']).split('•')[-1]+'</time>'+esc(x['msg']))
 if not r['events']:add('امروز هنوز رویدادی ثبت نشده است.')
 add('</section>');section('🧰 اقدام‌های پیشنهادی بر اساس آخرین تحلیل')
 add('<p class="tip">موارد زیر برای بررسی‌اند. اولویت ۱ زودتر بررسی شود. اجرای تغییرات سایت به انتشار و آزمون مستقل نیاز دارد.</p>')
 for x in r['items'][:8]:
  line('<h3>'+n(x['priority'])+'　 '+esc(x['kind'])+'</h3>'+addr(x['url'])+'<small>'+esc(x['evidence'])+'</small><p>'+esc(x['action'])+'</p>'+('<p class="tip">'+esc(x['draft'])+'</p>' if x.get('draft') else ''))
 add('</section>');section('🔎 مقایسهٔ صفحه‌های رقیب با سایت')
 for x in r['competitors']:
  status=x.get('error') or 'بی‌پاسخ' if not x.get('ok') else 'اولین نمونهٔ قابل استفاده' if x.get('changed') is None else 'تغییر تیتر مشاهده شد' if x['changed'] else 'بدون تغییر تیتر'
  line('<h3>'+esc(x['name'])+'　<small>'+esc(status)+'</small></h3>'+addr(x['url'])+'<small>صفحهٔ مرتبط در سایت</small>'+addr(x['target'])+('<p>تفاوت واژگان تیترها　'+esc('، '.join(x['gap']))+'</p>' if x.get('gap') else ''))
 add('<small>این داده‌ها رتبه و ترافیک رقیب را نشان نمی‌دهند.</small></section>');section('🎯 نمونهٔ نقشهٔ عبارات و مقصدها')
 measured=sorted([t for t in r['terms'] if t.get('imp') is not None],key=lambda t:-t['imp'])[:8]
 if measured:
  add('<table><thead><tr><th>عبارت جست‌وجو</th><th>نمایش</th><th>کلیک</th><th>جایگاه</th></tr></thead><tbody>')
  for t in measured:add('<tr><td>'+esc(t['q'])+'</td><td>'+n(t.get('imp'))+'</td><td>'+n(t.get('clicks'))+'</td><td>'+n(t.get('pos'))+'</td></tr>')
  add('</tbody></table><small>خروجی گوگل برای بازهٔ بالای گزارش • خط تیره یعنی دادهٔ ناموجود</small>')
 for x in r['terms'][:8]:line('<b>'+esc(x['q'])+'</b>　<small>'+esc(x.get('source'))+' • نمایش '+n(x.get('imp'))+' • کلیک '+n(x.get('clicks'))+'</small>'+addr(x.get('url'))+'<p>'+esc(x['action'])+'</p>')
 add('</section>');section('✍️ طرح‌های محتوایی برای بازبینی')
 for x in r['briefs']:line('<h3>'+esc(x['title'])+'</h3>'+addr(x['url'])+'<p>'+esc(x['body'])+'</p><small>'+esc(x['verify'])+'</small>')
 add('</section>');section('📣 انتشار در شبکه‌های اجتماعی')
 add('<p>'+('انتشار خودکار فعال است.' if pub.get('enabled') else 'انتشار خودکار متوقف است.')+'　'+esc(pub.get('note'))+'</p>')
 for x in r['posts']:line('<bdi>'+esc(x['network'])+'</bdi> • '+esc(x['title'])+' • '+esc({'pending':'در انتظار','sending':'در حال ارسال','unknown':'نامشخص','failed':'ناموفق','published':'تأییدشده'}.get(x['state'],'نامشخص'))+addr(x.get('url')))
 if not r['posts']:add('<p class="tip">برای این روز رسید ارسالی ثبت نشده است.</p>')
 add('<h3>متن‌های آماده در زمان تهیهٔ گزارش</h3><ul>')
 for x in r['queued']:add('<li>'+esc(x['title'])+'</li>')
 add('</ul></section>');section('منابع و نگهداری')
 for x in (r.get('library')or {}).get('items',[]):line(('دریافت شد' if x.get('ok') else 'در دسترس نبود')+'　'+addr(x.get('url')))
 snap=r.get('snapshot') or {}
 add('<p>آخرین نسخهٔ کنترل‌شدهٔ پنل　'+(clock(snap.get('ts')) if snap.get('ok') else 'تأیید نشده')+'</p></section><footer>دیدبان　 •　 نسخهٔ محلی گزارش　 •　 برای جزئیات کامل فایل JSON همین روز را بخوانید.</footer></body></html>')
 return ''.join(parts)

