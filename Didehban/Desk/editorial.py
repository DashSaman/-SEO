"""Small, offline copy checks. Findings are review prompts, never an authorship detector."""
import re
from public_web import norm
CLICHES=['در دنیای امروز','در دنیای پرشتاب','در این مقاله قصد داریم','در این مقاله به بررسی','تا انتهای این مقاله','با ما همراه باشید','از شواهد صفحه استخراج شده','این اطلاعات از شواهد','به عنوان یک مدل زبان','به عنوان یک هوش مصنوعی','در عصر دیجیتال','در این راستا','در نهایت می توان گفت','راهکاری بی نظیر','تجربه ای بی نظیر','تحولی شگرف','بهترین انتخاب شما','کافیست با ما تماس','در ادامه همراه ما باشید','همانطور که می دانید','در دنیای مدرن','گامی بلند در','بهره مند شوید']
CLAIMS=['رتبه یک گوگل','رتبه اول گوگل','تضمین رتبه','بدون هیچ قطعی','صد در صد تضمینی','صددرصد تضمینی','کاهش قطعی هزینه','تضمین صد درصد','بی رقیب','بهترین در ایران','ارزان ترین','تضمین فروش','بدون هیچ محدودیتی']
STYLE='از مسئلهٔ واقعی خواننده شروع کن. ساده و دقیق بنویس. جمله‌های کوتاه، فعل روشن و یک مثال کاربردی بده. به جای وصف‌های تبلیغاتی توضیح بده مشتری چه چیزی را با چه روشی بررسی کند. از عبارت‌های کلیشه‌ای، مقدمهٔ کلی، ادعای برتری، تضمین و دعوت مبهم پرهیز کن. اگر شاهد نداری، صریح بگو چه چیزی باید تأیید شود. نام مدل، قیمت و شرایط را حدس نزن.'
def clean_generated_draft(text):
 # Only generated customer copy: remove a standalone process-narration sentence.
 pattern=r'(?:^|(?<=[.!؟])\s+)این (?:اطلاعات|متن|پاسخ|مطالب) [^\n.!؟]{0,55}(?:از|بر اساس|براساس) شواهد[^\n.!؟]{0,60}(?:استخراج|تولید|تهیه) [^\n.!؟]{0,35}[.!؟]?'
 return re.sub(pattern,'',text).strip()
def review(text,short=False):
 s=norm(text);issues=[]
 if not s:return ['متن خالی است']
 if short and re.search(r'(?:از|بر اساس|براساس) شواهد(?: [^ ]+){0,6} (?:استخراج|تولید|تهیه)',s):issues.append('توضیح فرایند تولید متن در متن مشتری')
 for group,label in [(CLICHES,'عبارت کلیشه‌ای'),(CLAIMS,'ادعای نیازمند سند')]:
  for word in group:
   if norm(word) in s:issues.append(label+' • '+word);break
 if re.search(r'(?i)as an ai|as a language model|<think>|/no_think|here is your|lorem ipsum|\[نام (?:محصول|شرکت)\]|به عنوان یک ربات',text):issues.append('ردّ دستور یا متن آزمایشی')
 sentences=[norm(x)for x in re.split(r'[‌ ]*[؟!.؛\n]+',text)if len(norm(x).split())>6]
 if any(len(x.split())>(34 if short else 48)for x in sentences):issues.append('جملهٔ بلند را به دو گام بشکنید')
 if len(sentences)!=len(set(sentences)):issues.append('تکرار یک جمله')
 if any(s.count(t)>1 for t in ('می باشد','می گردد','اقدام نمایید')):issues.append('فعل اداری را ساده کنید')
 if short and len(s.split())>32 and not re.search(r'بررسی|مقایسه|ببین|بگو|بنویس|مشاهده|کنید|بگیرید|بفرست|بخوان|درخواست|دانلود|آزمایش|بپرس|انتخاب|ثبت|بخواه|مشخص|بدهید|بزنید|بسنج|آماده|تطبیق|گام',s):issues.append('گام عملی خواننده روشن نیست')
 return issues
def block(text):
 return [v for v in review(text,True) if not v.startswith('گام عملی')]

