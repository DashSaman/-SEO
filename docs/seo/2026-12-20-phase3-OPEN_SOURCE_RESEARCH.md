# بررسی پروژه‌های متن‌باز برای رشد مایتل و تهران‌نتورک

۵۰ مخزن رسمی GitHub با API عمومی و مسیر انتشار خود مخزن بررسی شد. نتیجهٔ چینی BayiHY/site-analyzer در GitCode و Gitee با HTTP 200 و هویت GitHub MIT تأیید شد. SEO-Doctor در GitCode مشاهده شد اما GitHub canonical پاسخ 404 داد و در وضعیت BLOCKED باقی ماند. جست‌وجو انگلیسی، فارسی، چینی و روسی انجام شده است. نتیجهٔ release رسمی مؤلفه، beta یا نبود release در ماتریس جدا مشخص است. منابع در ستون‌های official_url، release_url و readme_source هستند.

## تصمیم عملی

- **حفظ ابزارهای موجود**: SiteOne، Playwright، Lighthouse (آزمایش lab)، FFmpeg، Pillow، Ollama. با توجه به وضعیت WSL، نصب نسخه دوم یا خزش تکراری انجام نمی‌شود. گزارش GSC موجود منبع رتبه و کلیک خود سایت‌هاست.
- **ادغام کم‌هزینه**: axe-core در مرورگر موجود، نسخه 4.14.1 با هش رسمی NPM، قواعد WCAG روی صفحات تجاری. IndexGap نسخه 3.2.0 از wheel معتبر در ابزار اختیاری بسته افزوده شد؛ تست مصنوعی ۲ صفحه ۱۶ هشدار قابل تکرار نشان داد و wrapper آفلاین نیز ۶ کد یافته نمونه را ثبت کرد.
- **فارسی**: Hazm و Parsivar برای نرمال‌سازی/جست‌وجو، DadmaTools و BM25 برای زبان طبیعی بررسی شدند. PersianTools و قواعد ویرایش فارسی قبلی حفظ می‌شوند؛ نصب مدل سنگین صرفاً برای یک کار قابل انجام با الگوریتم سبک پذیرفته نیست.
- **چینی/روسی**: qz-browser-agent، Qwen-Agent و پلتفرم‌های Dify، RAGFlow، FastGPT، DB-GPT، MaxKB بیشتر یک سامانه کامل‌اند. IndexGap گزینه روسی/انگلیسی کم‌حجم است. Natasha و DeepPavlov برای متون روسی در این بازار ضرورتی ندارند.
- **CRM، بازاریابی و تحلیل**: WP ticket، صف محلی، CSV و دادهٔ واقعی فروش فعلاً کافی‌اند. اتصال Mautic/listmonk/Matomo/Umami/Chatwoot/Twenty زمانی مطرح است که حجم کار و داده واقعی سود آن را اثبات کند. PostHog برای نصب hobby طبق README حداقل 8 GB حافظه می‌خواهد.

## سخت‌افزار و هزینه

۱۶ پردازنده منطقی، 31.25 GiB RAM کل، نمونه 7.78 GiB آزاد؛ NVIDIA RTX 3070 Laptop با 8192 MiB VRAM، نمونه 6578 MiB آزاد. دیسک E هشدار سلامت دارد. برآوردهای منابع ماتریس، سطح معماری هستند و مصرف اندازه‌گیری‌شده برای محصولات نصب‌نشده معرفی نشده است. هیچ خرید اشتراک یا API پولی انجام نشده است. هزینه‌های احتمالی ارسال ایمیل، SERP، خدمات بیرونی و مدل از مجوز متن‌باز جدا هستند.

## همه گزینه‌ها

| مخزن | نسخه مشاهده‌شده | مجوز | تصمیم | بخش مفید |
|---|---|---|---|---|
| [crawlseo/crawlseo](https://github.com/crawlseo/crawlseo) | v0.4.0 | MIT | مرجع | تبادل URL Inspection، CWV، گزارش GSC؛ دیدبان فعلی همین نقش را دارد |
| [Autometiq/seo-audit-tool](https://github.com/Autometiq/seo-audit-tool) | نامشخص | MIT | مرجع | قواعد ممیزی و خروجی؛ نسخه پایدار منتشرشده پیدا نشد |
| [janreges/siteone-crawler](https://github.com/janreges/siteone-crawler) | v2.5.1 | MIT | حفظ موجود | گزارش خزش و شواهد URL؛ سیستم پیشین از آن استفاده کرده |
| [towfiqi/serpbear](https://github.com/towfiqi/serpbear) | v3.1.2 | MIT | مرجع | الگوی ثبت روزانه رتبه؛ داده GSC موجود اولویت دارد |
| [seopanel/Seo-Panel](https://github.com/seopanel/Seo-Panel) | 7.1.0 | GPL-2.0 | رد نصب | تکرار پنل کامل |
| [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | v0.9.6 | Apache-2.0 | اختیاری | استخراج رندرشده؛ Playwright موجود کافی است |
| [scrapy/scrapy](https://github.com/scrapy/scrapy) | 2.20.0 | BSD-3-Clause | مرجع | الگوی rate limit و pipeline؛ crawler فعلی حفظ شود |
| [adbar/trafilatura](https://github.com/adbar/trafilatura) | v2.4.0 | Apache-2.0 | آزمایش در آینده | استخراج متن محتوا؛ lxml فعلی کار می‌کند |
| [dgtlmoon/changedetection.io](https://github.com/dgtlmoon/changedetection.io) | 0.71.4 | Apache-2.0 | مرجع | اثر انگشت و تغییر تیتر؛ دیدبان فعلی دارد |
| [borisowlexa2010-star/IndexGap](https://github.com/borisowlexa2010-star/IndexGap) | v3.2.0 | MIT | ادغام اختیاری و آزمون | مرور کیفیت پیش از انتشار و اعداد بی‌منبع؛ ابزار روسی/انگلیسی |
| [QwenLM/Qwen-Agent](https://github.com/QwenLM/Qwen-Agent) | v0.0.26 | Apache-2.0 | رد نصب | طرح ابزار و برنامه‌ریزی؛ متخصص دیدبان موجود |
| [alibaba/qz-browser-agent](https://github.com/alibaba/qz-browser-agent) | 0.1.10 | Apache-2.0 | مرجع | پژوهش مرورگری با درخواست واضح |
| [langgenius/dify](https://github.com/langgenius/dify) | 1.21.0 | Dify Open Source License؛ Apache-derived با شروط اضافه؛ بررسی تجاری لازم | رد نصب | workflow/RAG کامل؛ تکرار زیرساخت |
| [eosphoros-ai/DB-GPT](https://github.com/eosphoros-ai/DB-GPT) | v0.8.3 | MIT | رد نصب | عامل پایگاه داده و گزارش؛ SQLite موجود |
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) | v1.1.0 | Apache-2.0 | رد نصب | RAG اسناد؛ نیاز فعلی محدود |
| [opendatalab/MinerU](https://github.com/opendatalab/MinerU) | mineru-4.4.6-released | MinerU Open Source License اختصاصی؛ بررسی تجاری لازم | اختیاری | اگر PDF پیچیده لازم شد |
| [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | v3.8.0 | Apache-2.0 | اختیاری | OCR تصویر/سند؛ HTML به OCR نیاز ندارد |
| [labring/FastGPT](https://github.com/labring/FastGPT) | v4.18.3 | FastGPT Open Source License اختصاصی؛ بررسی تجاری لازم | رد نصب | RAG و workflow تکراری |
| [1Panel-dev/MaxKB](https://github.com/1Panel-dev/MaxKB) | v3.0.0 | GPL-3.0 | رد نصب | دانش و چت؛ SQLite/مدل موجود کافی |
| [roshan-research/hazm](https://github.com/roshan-research/hazm) | v0.12.1 | MIT | مرجع، نصب نشد | نرمال‌سازی نیم‌فاصله و واژه‌سازی؛ پایه Hazm شش وابستگی از جمله nltk و huggingface-hub دارد، PersianTools موجود کافی است |
| [ICTRC/Parsivar](https://github.com/ICTRC/Parsivar) | نامشخص | MIT | مرجع | اصلاح نیم‌فاصله، جایگزین Hazm |
| [Dadmatech/DadmaTools](https://github.com/Dadmatech/DadmaTools) | 2.3.6 | Apache-2.0 | رد نصب | NLP فارسی گسترده؛ فعلاً ساده‌سازی و شواهد کافی |
| [Moein-Bagheri/persian-information-retrieval](https://github.com/Moein-Bagheri/persian-information-retrieval) | نامشخص | MIT | مرجع | BM25/TF-IDF و جست‌وجوی فارسی؛ نمونه پژوهشی |
| [natasha/natasha](https://github.com/natasha/natasha) | نامشخص | MIT | رد نصب | پردازش روسی؛ محتوای اصلی فارسی است |
| [deeppavlov/DeepPavlov](https://github.com/deeppavlov/DeepPavlov) | 1.7.0 | Apache-2.0 | رد نصب | NLP روسی/چندزبانه؛ نیاز فعلی ندارد |
| [mautic/mautic](https://github.com/mautic/mautic) | 7.3.0 | GPL-3.0-or-later طبق LICENSE شاخه upstream؛ افزونه‌ها جدا | مرجع | مسیر nurture پس از رضایت و مقاصد مجاز |
| [knadh/listmonk](https://github.com/knadh/listmonk) | v7.0.0-beta.3 | AGPL-3.0 | مرجع | خبرنامه opt-in پس از رضایت |
| [matomo-org/matomo](https://github.com/matomo-org/matomo) | 6.0.1 | GPL-3.0 | مرجع | آنالیتیکس مستقل پس از رضایت/تنظیم privacy |
| [umami-software/umami](https://github.com/umami-software/umami) | v3.5.1 | MIT | مرجع | تحلیل سبک session/referrer؛ فعلاً GSC و شمارش موجود |
| [PostHog/posthog](https://github.com/PostHog/posthog) | desktop-v0.61.1180 | MIT Expat خارج از ee؛ مجوز ee جدا | رد نصب | آزمایش و قیف؛ ظرفیت فعلی محدود |
| [twentyhq/twenty](https://github.com/twentyhq/twenty) | sdk/v2.74.0 | AGPL-3.0 برای بخش اصلی؛ فایل Enterprise مجوز تجاری جدا؛ بخش‌های مشخص MIT | مرجع | CRM کامل وقتی حجم سرنخ نیاز دارد؛ فعلاً WP ticket/ledger |
| [chatwoot/chatwoot](https://github.com/chatwoot/chatwoot) | v4.21.0 | MIT Expat خارج از enterprise؛ enterprise مجوز جدا | مرجع | صندوق مشترک در صورت نیاز تجاری |
| [activepieces/activepieces](https://github.com/activepieces/activepieces) | 0.95.0 | MIT Expat خارج از مسیرهای ee؛ مجوز ee جدا | رد نصب | workflow؛ n8n و زمان‌بند فعلی موجود |
| [node-red/node-red](https://github.com/node-red/node-red) | 5.0.12 | Apache-2.0 | مرجع | workflow کم‌مصرف، تکرار ابزار موجود |
| [microsoft/playwright](https://github.com/microsoft/playwright) | v1.66.1 | Apache-2.0 | حفظ موجود | آزمون واقعی پنل و صفحات در headless |
| [GoogleChrome/lighthouse](https://github.com/GoogleChrome/lighthouse) | v13.9.1 | Apache-2.0 | حفظ موجود | آزمون lab و عملکرد؛ field CWV جدا |
| [dequelabs/axe-core](https://github.com/dequelabs/axe-core) | v4.14.1 | MPL-2.0 | ادغام و آزمون | قواعد WCAG برای حالت تاریک/روشن و مسیر خرید؛ نسخه ثابت |
| [garris/BackstopJS](https://github.com/garris/BackstopJS) | v3.8.8 | MIT | مرجع | مقایسه اسکرین‌شات؛ Playwright فعلی دارد |
| [pa11y/pa11y](https://github.com/pa11y/pa11y) | 10.0.0 | LGPL-3.0 | رد نصب | همپوشانی با axe-core |
| [zaproxy/zaproxy](https://github.com/zaproxy/zaproxy) | v2.17.1 | Apache-2.0 | اختیاری محیط تست | امنیت HTTP در staging، نه حمله فعال تولید |
| [louislam/uptime-kuma](https://github.com/louislam/uptime-kuma) | 2.5.13 | MIT | مرجع | پایش uptime؛ دیدبان فعلی دارد |
| [grafana/k6](https://github.com/grafana/k6) | v2.4.0 | AGPL-3.0 | اختیاری staging | تست بار بعد از محیط مجزا |
| [comfyanonymous/ComfyUI](https://github.com/Comfy-Org/ComfyUI) | v0.49.0 | GPL-3.0 | رد نصب فعلی | تصویر تبلیغاتی؛ ابزار سبک/دارایی موجود کافی |
| [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg) | 9.1 | LGPL عمده، GPL در اجزای اختیاری؛ build و codec باید مجزا بررسی شود | حفظ موجود | تدوین ویدئوی کمپین قبلی؛ خروجی محلی |
| [python-pillow/Pillow](https://github.com/python-pillow/Pillow) | 13.0.0 | MIT-CMU/HPND مطابق فایل LICENSE upstream؛ notice حفظ شود | حفظ موجود | تصویر و تبدیل رسانه؛ دارایی‌های نمونه قبلی |
| [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) | v1.9.6 | MIT | مرجع | رونویسی صوت؛ faster-whisper موجود |
| [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl) | v1.9.2 | GPL-3.0 | اختیاری | پاسخ صوتی؛ فارسی مناسب باید جدا تأیید شود |
| [ollama/ollama](https://github.com/ollama/ollama) | v0.40.25 | MIT | حفظ موجود | Qwen نصب و آزمون API محلی؛ مصرف محدود |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | v1.2.0 | MIT | رد نصب فعلی | جایگزین runtime در صورت نیاز؛ Ollama سالم |
| [octopusOn/seo-crawler](https://github.com/octopusOn/seo-crawler) | نامشخص | Apache-2.0 | مرجع | نمونه تازه بررسی شد؛ SiteOne و Reader موجود |
| [BayiHY/site-analyzer](https://gitcode.com/BayiHY/site-analyzer) | نامشخص | MIT | مرجع | تحلیل SEO/JSON-LD و SSL؛ مخزن GitCode، Gitee و GitHub تأیید شد؛ ابزار موجود همپوشانی دارد |
| [hamids-ai-automations/seo-doctor](https://gitcode.com/hamids-ai-automations/seo-doctor) | نامشخص | احراز نشده | BLOCKED | پروژه در جست‌وجوی چینی پیدا شد؛ منبع اصلی و مجوز مستقل احراز نشده |

## منابع اصلی

- [مستندات axe-core](https://github.com/dequelabs/axe-core/blob/develop/doc/API.md)
- [IndexGap PyPI](https://pypi.org/project/indexgap/) و [مخزن اصلی](https://github.com/borisowlexa2010-star/IndexGap)
- [Hazm](https://github.com/roshan-research/hazm) و [Parsivar](https://github.com/ICTRC/Parsivar)
- [CrawlSEO](https://github.com/crawlseo/crawlseo) و [SiteOne](https://github.com/janreges/siteone-crawler)
- [پروژه GitCode بررسی اولیه](https://gitcode.com/BayiHY/site-analyzer) و [نتیجه دوم](https://gitcode.com/hamids-ai-automations/seo-doctor)
