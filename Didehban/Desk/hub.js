'use strict';
const $=i=>document.getElementById(i),main=$('root'),rail=$('rail'),dlg=$('modal'),box=$('body');
const initialSection=new URLSearchParams(location.search).get('view');
let token=location.hash.slice(1)||sessionStorage.getItem('desk');if(token)sessionStorage.setItem('desk',token);history.replaceState(null,'','/'+location.search);
let site=sessionStorage.getItem('hubsite')||'mytel.one',S={},D={},P={},view='home',variable=2,serial=0,toastTimer;
const paths={home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',sites:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M3 12h18 M12 3q8 9 0 18-8-9 0-18',terms:'M15 8a6 6 0 1 1-12 0 6 6 0 1 1 12 0 M13 13l8 8 M17 17l3-3',rivals:'M5 19v-7 M12 19V5 M19 19V9 M3 21h18',work:'M4 5h16v16H4z M9 3h6v5H9z M8 14l3 3 5-6',posts:'M3 11l18-8-7 18-3-7z M11 14L21 3',book:'M12 6Q7 2 2 5v15q5-3 10 0 5-3 10 0V5q-5-3-10 1v14',report:'M5 3h9l5 5v13H5z M14 3v6h5 M9 13h6 M9 17h4',auto:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 6v6l4 2',help:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M9 9a3 3 0 1 1 4 3q-1 .4-1 2 M12 17v.1',theme:'M20 14A9 9 0 0 1 10 3a9 9 0 1 0 10 11',reload:'M20 11a8 8 0 1 0-2 7 M20 4v7h-7',click:'M4 3l15 8-7 2-3 7z M13 14l6 6',eye:'M2 12q10-15 20 0-10 15-20 0z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',arrow:'M19 12H5 M11 6l-6 6 6 6',tick:'M4 13l5 5L20 6',audit:'M3 4h18v16H3z M3 9h18 M7 14h5 M7 17h8',connect:'M9 15l6-6 M10 7l2-2a5 5 0 1 1 7 7l-2 2 M14 17l-2 2a5 5 0 1 1-7-7l2-2'};
paths.execution='M4 3h16v18H4z M8 8h8M8 12h8M8 16h5';
paths.progress='M3 3v18h18 M6 16l5-6 4 3 6-8';
const nav=[['home','نمای کلی'],['progress','پیشرفت روزانه'],['sites','سایت‌های من'],['audit','سلامت فنی'],['terms','کلمات کلیدی'],['rivals','مقایسه رقبا'],['work','اقدام‌ها و محتوا'],['execution','صف رشد و Marketing'],['posts','شبکه‌های اجتماعی'],['report','گزارش روزانه'],['auto','اتوماسیون و منابع'],['eye','جست‌وجوی هوش مصنوعی'],['help','راهنمای استفاده'],['agents','دستیار فارسی'],['catalog','محصولات و محتوا']];
paths.catalog='M4 3h16v18H4z M8 8h8M8 12h8M8 16h5';
paths.agents='M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10l-6 4v-4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z M7 9h10M7 13h6';
const fa=n=>n===null||n===undefined||n===''?'—':typeof n==='number'?n.toLocaleString('fa-IR',{maximumFractionDigits:2}):n;
const date=(t,full=true)=>t?new Date(typeof t==='number'?t*1000:t.length===10?t+'T12:00:00':t).toLocaleString('fa-IR',full?{year:'numeric',month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'}:{month:'short',day:'numeric'}):'—';
function el(p,k,t='',cl=''){let e=document.createElement(k);if(cl)e.className=cl;if(t!==''&&t!=null)e.textContent=fa(t);if(p)p.append(e);return e}
function icon(p,k,size=19){let e=document.createElementNS('http://www.w3.org/2000/svg','svg');for(let [n,v] of Object.entries({viewBox:'0 0 24 24',width:size,height:size,fill:'none',stroke:'currentColor','stroke-width':1.8,'stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':true}))e.setAttribute(n,v);let f=document.createElementNS(e.namespaceURI,'path');f.setAttribute('d',paths[k]);e.append(f);p.prepend(e)}
function btn(p,t,fn,cl='',key){let e=el(p,'button',t,cl);e.type='button';if(key)icon(e,key,17);e.onclick=async()=>{if(e.disabled)return;e.disabled=true;try{await fn()}catch(err){msg(err.message)}finally{e.disabled=false}};return e}
const row=(p,cl='row')=>el(p,'div','',cl),line=p=>row(p,'line'),small=(p,t)=>el(p,'small',t),tag=(p,t,cl='')=>el(p,'span',t,'badge '+cl),notice=(p,t,c='warn')=>el(p,'div',t,'notice '+c);
function link(p,t,url,cl=''){let a=el(p,'a',t,cl);if(typeof url==='string'&&url.startsWith('https://')){a.href=url;a.rel='noopener noreferrer';a.target='_blank'}else if(['/guide','/desk','/daily-guide'].includes(url)){a.href=url}return a}
function card(p,t){let c=el(p,'section','','card');if(t){let l=line(c);el(l,'h2',t);c.head=l}return c}
function tile(p,k,cl=''){let i=el(p,'span','','tile '+cl);icon(i,k);return i}
function metric(p,k,txt,v,note,color=''){let c=el(p,'section','','metric'),l=line(c);el(l,'span',txt,'label');tile(l,k,color);el(c,'div',fa(v),'num');small(c,note);return c}
function title(t,sub){let l=row(main,'line title'),b=row(l,'');el(b,'h1',t);el(b,'p',sub);return row(l,'buttons')}
function msg(t){let m=dlg.open?$('warn'):$('toast');if(!m)return;m.hidden=false;m.textContent=t;clearTimeout(toastTimer);toastTimer=setTimeout(()=>m.hidden=true,5500)}
function modal(t){$('modalTitle').textContent=t;box.replaceChildren();let w=notice(box,'','bad');w.id='warn';w.hidden=true;if(!dlg.open)dlg.showModal();return box}
function field(p,t,type='text',ph='',val=''){let l=el(p,'label',t);let m=el(p,type==='textarea'?'textarea':'input');if(type!=='textarea')m.type=type;m.placeholder=ph;m.value=val;m.autocomplete='off';m.id='f'+Math.random().toString(36).slice(2);l.htmlFor=m.id;return m}
function select(p,list,cb,v){let a=el(p,'select');list.forEach(([val,t])=>a.add(new Option(t,val)));if(v!==undefined)a.value=v;a.onchange=()=>cb(a.value);return a}
function path(u){if(!u)return 'بدون مقصد';try{return decodeURIComponent(new URL(u).pathname+new URL(u).search)}catch{return u}}
function urlCell(c,u){if(!u){small(c,'تعیین نشده');return}link(c,path(u),u,'mono')}
function table(p,headers,rows,fn){let wrap=row(p,'tablebox');if(!rows.length){el(wrap,'div','داده‌ای برای این انتخاب ثبت نشده است.','empty');return wrap}let t=el(wrap,'table'),tr=el(el(t,'thead'),'tr');headers.forEach(h=>el(tr,'th',h));let tb=el(t,'tbody');for(let a of rows){let r=el(tb,'tr');fn(a,headers.map(()=>el(r,'td')))}return wrap}
async function request(op,x={}){let r=await fetch('/rpc',{method:'POST',headers:{'Content-Type':'application/json','X-Desk':token},body:JSON.stringify({op:'hub:'+op,site,...x})});let a=await r.json();if(!r.ok)throw Error(a.error||'پنل را با میان‌بر اصلی دوباره باز کنید.');return a}
async function refresh(){let seq=++serial;let a=await request('get');if(seq!==serial)return;S=a;P=S.stats;D=S.sites.find(i=>i.d===site);$('site').replaceChildren();S.sites.forEach(i=>$('site').add(new Option(i.label,i.d)));$('site').value=site;render()}
async function mutate(op,p,t){let a=await request(op,p);if(dlg.open)dlg.close();if(a.site){site=a.site;sessionStorage.setItem('hubsite',site);view='home'}await refresh();msg(t||'ذخیره شد')}
function go(id){view=id;history.replaceState(null,'',id==='home'?'/':'/?view='+id);rail.classList.remove('open');render();window.scrollTo(0,0)}
async function choose(d){site=d;sessionStorage.setItem('hubsite',d);focusAll=false;if(view!=='progress'){view='home';history.replaceState(null,'','/')}rail.classList.remove('open');await refresh();window.scrollTo(0,0)}
async function agents(){
 const scope=site,b=title('دستیار فارسی','به زبان خودتان بنویسید. تحلیل و تولید متن روی همین رایانه انجام می‌شود.');
 if(S.telegram?.paired&&S.telegram.bot)link(b,'گفت‌وگو در تلگرام ↗','https://t.me/'+S.telegram.bot,'soft');
 let c=card(main,'درخواست تازه'),intro=line(c);tag(c.head,D.label,'ok');
 small(intro,'سایت پیش‌فرض '+D.label+' است. می‌توانید نام سایت دیگر یا «هر دو سایت» را هم در متن بیاورید.');
 const input=field(c,'درخواست شما','textarea','مثلاً سه عبارت بدون کلیک رو پیدا کن و براشون عنوان بنویس.');
 input.maxLength=2600;input.rows=3;input.className='agentPrompt';
 const examples=row(c,'buttons examples');for (const [label,sample] of [
 ['🔎 فرصت‌های گوگل','سه عبارت با بیشترین نمایش و بدون کلیک را پیدا کن و برای هر کدام یک عنوان بنویس.'],
 ['📊 رقبا','دو رقیب رو مقایسه کن و از تفاوت صفحه‌ها دو ایده برای محتوا بده.'],
 ['🛠 سلامت فنی','کدوم صفحه‌ها لینک خراب دارند؟ مبدأ و مقصد رو بهم بده.']])btn(examples,label,()=>{input.value=sample;input.focus()},'soft');
 const actions=line(c);btn(actions,'ارسال به دستیار',async()=>{
 const text=input.value.trim();if(!text){input.focus();return msg('درخواست خود را بنویسید.')}
 const r=await request('agentJob',{text});input.value='';msg('درخواست '+r.id+' در صف ثبت شد.');await update()
 },'primary','agents');
 small(actions,'کد ورود و رمز نفرستید. خروجی محتوایی پیش‌نویس است.');
 const list=card(main,'درخواست‌ها و نتیجه‌ها'),area=el(list,'div');
 btn(list.head,'تازه‌سازی',()=>update(),'action','reload');let generation=0,timer;
 const live=el(list,'small');live.setAttribute('aria-live','polite');
 async function update(){
 const turn=++generation;clearTimeout(timer);const res=await request('agentList');
 if(turn!==generation||!area.isConnected||view!=='agents'||scope!==site)return;
 area.replaceChildren();let pending=0;
 if(res.game)notice(area,'حالت بازی فعال است. کارهای جدید تا خروج از این حالت در صف می‌مانند.');
 if(!res.items.length)el(area,'div','هنوز درخواستی برای این سایت ندارید. یک نمونه را انتخاب کنید یا با جملهٔ خودتان شروع کنید.','empty');
 for(const item of res.items){
 let job=el(area,'article','','agentJob'),h=line(job);
 let open=['queued','running'].includes(item.stage);if(open)pending++;
 let state={queued:'در صف',running:'در حال پردازش',done:'پاسخ آماده است',partial:'نیاز به بررسی'}[item.stage];
 tag(h,state,item.stage==='done'?'ok':open?'':'warn');
 small(h,(item.demo?'آزمایش • ':'')+({telegram:'تلگرام',voice:'ویس',panel:'پنل'}[item.source])+'  •  '+date(item.created)+'  •  '+item.id);
 el(job,'h3',item.request);if(item.agents.length)small(job,item.agents.join('  ·  ')+(item.engine?'  •  '+item.engine:''));
 if(item.result){let output=el(job,'div',item.result,'agentResult');output.dir='auto'}
 if(item.delivery==='sent')small(job,'✓ تحویل به تلگرام تأیید شد.');
 if(item.delivery==='unknown')small(job,'رسید تلگرام تأیید نشد. نتیجه را اینجا بخوانید.');
 }
 live.textContent=(pending?fa(pending)+' درخواست در حال پیگیری • ':'')+'۱۵ درخواست اخیر از ۷ روز گذشته • پیام تکمیلی تا ۲۰ دقیقه در همان گفت‌وگو';
 timer=setTimeout(()=>{if(area.isConnected&&view==='agents'&&scope===site)update().catch(()=>{live.textContent='ارتباط با پنل قطع شد. تازه‌سازی را بزنید.'})},pending?3500:15000)
 }
 await update();
}
async function catalog(){
 const current=site,h=title('محصولات و محتوا','متن صفحه‌های عمومی، نشانه‌های ابهام و پیش‌نویس‌های هر برند');
 const {audit:a,failure,maintenance:m,manager:r,roadmap:plan,system:sys}=await request('catalog');if(current!==site||view!=='catalog')return;
 if(failure?.at)notice(main,'خواندن متن کامل در آخرین نوبت ناکامل بود. آخرین نتیجهٔ معتبر حفظ شده است.');
 if(!a?.rows){notice(main,'برای این دامنه هنوز پایش متن کامل ثبت نشده است.','neutral');return}
 btn(h,'دریافت گزارش',()=>download(a,'catalog-'+site+'.json'),'soft');
 const g=row(main,'metrics');metric(g,'catalog','متن خوانده‌شده',a.good,'از '+fa(a.expected)+' نشانی • '+date(a.time));metric(g,'audit','نیازمند بازبینی',a.flagged,fa(a.uncertain)+' عنوان با مشخصات نامطمئن');metric(g,'work','پیش‌نویس',a.drafts,'هیچ‌کدام منتشر نشده‌اند');metric(g,'rivals','نام کالای مشابه',a.similar,'در '+fa(a.products)+' صفحهٔ کالای فروشگاه');
 if(sys?.storage?.critical)notice(main,'فضای سرور مشترک کم است • مصرف '+fa(sys.storage.usedPct)+'٪ • فضای آزاد '+fa(sys.storage.freeMiB)+' مگابایت. قبل از تغییر سنگین، ظرفیت را افزایش دهید.');if(r?.at){let box=card(main,'پایش دوساعته');tag(box.head,date(r.at),'neutral');small(box,fa(r.pages.length)+' مسیر بررسی شد • '+fa(r.issues.length)+' هشدار • '+fa(a.style)+' صفحه برای بازبینی لحن');for(let i of r.issues.slice(0,5))notice(box,i);if(plan?.items?.length){let list=el(box,'details');el(list,'summary','اولویت‌های پیشنهادی برای '+fa(plan.items.length)+' صفحه');for(let x of plan.items){let div=el(list,'p');link(div,x.why,x.url);small(div,x.action)}}}
 let s=card(main,'فهرست صفحه‌ها'),head=row(s,'buttons'),term=el(head,'input');term.type='search';term.placeholder='جست‌وجوی عنوان، نشانی یا کد کالا';term.setAttribute('aria-label','جست‌وجوی محصول');term.dir='auto';
 let group=select(head,[['all','تمام صفحه‌ها'],['draft','دارای پیش‌نویس'],['attention','نیازمند بازبینی'],['products','کالا و راهکار'],['style','بازبینی نگارش'],['duplicate','نام‌های مشابه'],['change','تغییر متن']],()=>draw(),'all');
 let result=el(s,'div');function draw(){result.replaceChildren();let v=group.value,q=term.value.trim().toLowerCase(),rows=a.rows.filter(i=>[i.title,i.url,i.heading,...i.gaps].join(' ').toLowerCase().includes(q)&&({all:true,draft:!!i.draft,attention:i.gaps.length,products:['کالا','راهکار','خدمت'].includes(i.kind),style:i.style?.length,duplicate:i.peers.length,change:i.changed})[v]);small(result,fa(rows.length)+' مورد');
 table(result,['صفحه','نوع','کلمه','موارد بررسی','جزئیات'],rows,(x,[a,b,c,d,e])=>{link(a,x.heading||x.title||x.url,x.url);small(a,path(x.url));b.textContent=x.kind;c.textContent=fa(x.words);d.textContent=[...x.gaps,...(x.style||[])].join(' • ')||'—';btn(e,x.draft?'مشاهدهٔ پیش‌نویس':'مشاهدهٔ شواهد',()=>{let box=modal(x.heading||x.title||'شواهد');link(box,x.url,x.url,'mono');el(box,'h3','شواهد صفحه');for(let t of x.proof)el(box,'p',t);for(let t of [...x.gaps,...(x.style||[])])notice(box,t);for(let u of x.peers)link(box,'مقایسه با '+path(u),u,'mono');if(x.draft){el(box,'h3','پیشنهاد برای بازبینی');el(box,'h3',x.draft[0]);el(box,'p',x.draft[1],'agentResult');el(box,'p','دکمهٔ پیشنهادی • '+x.draft[2]);small(box,'پیش از انتشار • '+x.verify.join('، '))}},'soft')})}
 term.oninput=draw;draw();
 let k=card(main,'کنترل کیفیت و نسخه‌ها');small(k,'تغییر متن نسبت به پایش قبل • '+fa(a.changed)+' صفحه. عنوان مشابه به‌تنهایی دلیل حذف یا ادغام نیست.');
 if(m?.at){small(k,'کنترل نسخهٔ ابزارها • '+date(m.at));for(let r of m.packages||[])el(k,'p',r.name+' • نصب '+r.local+' • آخرین نسخهٔ مشاهده‌شده '+(r.latest||'نامشخص'));small(k,'نصب خودکار کد جدید غیرفعال است.')}
}
function addSite(){let p=modal('افزودن سایت');el(p,'p','دامنه را وارد کنید. دیدبان با بررسی صفحهٔ اصلی، نقشهٔ سایت و پیوندها شروع می‌کند.');let d=field(p,'دامنهٔ عمومی','text','example.com');d.dir='ltr';let n=field(p,'نام نمایشی، اختیاری','text','نام برند');small(p,'بدون دسترسی مدیریت هم می‌توانید سایت را پایش کنید. آمار گوگل و انتشار شبکه‌ها اتصال جداگانه دارند.');let b=btn(p,'ثبت و شروع پایش',()=>mutate('add',{domain:d.value.trim(),name:n.value.trim()},'سایت در صف پایش قرار گرفت.'),'primary');d.onkeydown=e=>{if(e.key==='Enter')b.click()};d.focus()}
function stateTag(p,i){if(!i.active)return tag(p,'مکث','neutral');if(i.lease>S.now)return tag(p,'در حال تحلیل');if(i.error)return tag(p,'نیاز به بررسی','bad');if(!i.last)return tag(p,'در صف','warn');if(!i.health.observed||S.now-i.health.observed>2400)return tag(p,'پایش نامشخص','warn');return tag(p,'HTTP '+i.health.http,i.health.http===200?'ok':'bad')}
function jobControls(p){if(D.active)btn(p,'بررسی تازه',()=>mutate('refresh',{},'درخواست در صف ثبت شد.'),'action','reload');btn(p,D.active?'مکث تحلیل':'ادامهٔ تحلیل',()=>mutate('pause',{active:!D.active}),'action')}
function render(){if(!D)return;$('brand').textContent=D.label;$('section').textContent=nav.find(x=>x[0]===view)[1];$('nav').replaceChildren();for(let [id,name] of nav){if(['audit','report'].includes(id))el($('nav'),'div',id==='audit'?'تحلیل و بهبود':'مدیریت','group');btn($('nav'),name,()=>go(id),view===id?'active':'',id)}
 let fresh=S.tick.start&&S.now-S.tick.start<2400;$('agent').textContent=fresh?'اجرای محلی فعال':'اجرای محلی نامشخص';$('beat').className='dot'+(fresh?'':' off');$('seen').textContent=date(S.tick.start);main.replaceChildren();let job=({home,progress,sites,audit,terms,rivals,work,posts,report,auto,eye:aiSearch,help,agents,catalog,execution})[view]();if(job?.catch)job.catch(e=>msg(e.message))}
function graph(c,g){let seg=row(c.head,'seg'),area=el(c,'div');function draw(y){variable=y;seg.replaceChildren();area.replaceChildren();for(let [id,n] of [[2,'نمایش'],[1,'کلیک']])btn(seg,n,()=>draw(id),y===id?'chosen':'')
 let values=g.trend.map(x=>+x[y]);if(!values.length)return;let max=Math.max(4,Math.ceil(Math.max(...values)/4)*4),X=i=>36+i*516/Math.max(1,values.length-1),Y=v=>185-157*v/max;
 let plot=el(area,'div','','chart'),svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 568 222');svg.setAttribute('role','img');svg.setAttribute('aria-label',(y===1?'کلیک':'نمایش')+' روزانهٔ گوگل');plot.append(svg);
 let node=(k,attrs,parent=svg)=>{let o=document.createElementNS(svg.namespaceURI,k);Object.entries(attrs).forEach(([a,b])=>o.setAttribute(a,b));parent.append(o);return o};
 let gr=node('linearGradient',{id:'shade',x1:'0%',x2:'0%',y1:'0%',y2:'100%'},node('defs',{}));node('stop',{offset:'0%','stop-color':'#7463ef','stop-opacity':.25},gr);node('stop',{offset:'100%','stop-color':'#7463ef','stop-opacity':.015},gr);
 for(let i=0;i<5;i++){let q=i*max/4;node('line',{x1:35,x2:552,y1:Y(q),y2:Y(q),class:'gridline'});node('text',{x:25,y:Y(q)+4,'text-anchor':'end'}).textContent=fa(q)}
 let d=values.map((v,i)=>(i?'L':'M')+X(i)+' '+Y(v)).join(' ');node('path',{d:d+' L'+X(values.length-1)+' 185 L36 185Z',fill:'url(#shade)'});node('path',{d,fill:'none',stroke:'#7361e7','stroke-linejoin':'round','stroke-width':3});
 for(let [i,v] of values.entries()){let dot=node('circle',{cx:X(i),cy:Y(v),r:3.3,fill:'#7463ed',stroke:'var(--paper)','stroke-width':1.4});node('title',{},dot).textContent=date(g.trend[i][0],false)+' • '+fa(v);if(i===0||i===values.length-1||i%Math.ceil(values.length/5)===0&&i<values.length-4)node('text',{x:X(i),y:212,'text-anchor':i===0?'start':i===values.length-1?'end':'middle'}).textContent=date(g.trend[i][0],false)}
 let sum=line(area);small(sum,g.source);small(sum,date(g.start,false)+' تا '+date(g.end,false))}
 draw(variable)}
function summaryQueue(p){let c=card(p,'اولویت‌های امروز');btn(c.head,'همهٔ اقدام‌ها',()=>go('work'),'plain','arrow');let list=(P.items||[]).filter(i=>i.stage!=='later');if(!list.length){el(c,'div','مورد باز ثبت نشده است.','empty');return}
 for(let i of list.slice(0,3)){let r=row(c,'item check');tile(r,i.kind.includes('عبارت')?'terms':'work',i.priority===1?'sand':'mint');let body=row(r,'');let l=line(body);el(l,'b',i.kind);btn(l,'جزئیات',()=>taskModal(i),'plain');small(body,i.evidence.slice(0,85));urlCell(body,i.url)}}
function home(){let b=title('نمای کلی '+D.label,'آخرین تحلیل '+date(D.last)+'  •  '+site);stateTag(b,D);btn(b,'پیشرفت روزانه',()=>go('progress'),'action','progress');btn(b,'محصولات و محتوا',()=>go('catalog'),'action','catalog');btn(b,'دستیار فارسی',()=>go('agents'),'primary','agents');btn(b,'گزارش روزانه',()=>go('report'),'primary','report');
 if(!D.active)notice(main,'تحلیل و انتشار این پنل متوقف است. برای ادامه به سایت‌های من بروید.');
 if(D.error)notice(main,D.error+' • اطلاعات سالم قبلی حفظ شده است.','bad');
 if(P.notice)notice(main,P.notice);
 if(!D.last){let c=card(main,'شروع پایش');el(c,'p','دامنه ثبت شده است. در اولین اجرا صفحهٔ اصلی و نمونه‌ای از مسیرها بررسی می‌شوند.');jobControls(c);return}
 let g=P.gsc,n=row(main,'cards');metric(n,'click','کلیک گوگل',g?.clicks,g?'بازهٔ منتهی به '+date(g.end,false):'دادهٔ گوگل متصل نیست');metric(n,'eye','نمایش در گوگل',g?.impressions,g?.impressions?'نرخ کلیک '+fa(g.clicks/g.impressions*100)+'٪':'بدون برآورد','mint');metric(n,'audit','صفحات تحلیل‌شده',P.pages?.length,P.source+' • '+fa(P.found)+' نشانی کشف شد','sand');metric(n,'rivals','صفحات رقیب',(P.competitors||[]).filter(r=>r.ok).length,'از '+fa(S.rivals.length)+' نشانی زیر نظر','rose')
 let a=row(main,'cols'),c=card(a,'روند جست‌وجوی گوگل');if(g)graph(c,g);else{el(c,'p','گزارش کنسول جست‌وجو هنوز دریافت نشده است. داده‌های فنی مستقل از اتصال گوگل هستند.');btn(c,'وارد کردن گزارش گوگل',()=>go('terms'),'soft')}
 if(g&&((Date.now()-Date.parse(g.end))/864e5>5||g.partial))notice(c,g.partial?'آمار محدود به ردیف‌های قابل مشاهده است.':'این بازه قدیمی است. برای به‌روزرسانی، خروجی تازهٔ گوگل را وارد کنید.')
 if(g){let q=line(c);tag(q,'جایگاه میانگین  '+fa(g.position),'neutral');btn(q,'مشاهدهٔ عبارت‌ها',()=>go('terms'),'plain','arrow')}
 summaryQueue(a);let z=row(main,'pair'),l=card(z,'آخرین فعالیت‌ها');btn(l.head,'گزارش کامل',()=>go('report'),'plain');timeline(l,S.logs.slice(0,4));let h=card(z,'وضعیت اتصال‌ها');for(let [k,v,ok] of [['پایش وب',D.health.observed?date(D.health.observed):'بدون نمونه',D.health.http===200&&S.now-D.health.observed<2400],['Google Search Console',g?date(g.end,false)+' • آخرین داده':'ورودی لازم',!!g&&(Date.now()-Date.parse(g.end))/864e5<6],['n8n',S.workflow.ok?'اجرای موفق':'نیازمند بررسی',S.workflow.ok],['انتشار خودکار',S.social.enabled?'فعال':'متوقف',S.social.enabled]]){let r=row(h,'line item');el(r,'b',k);tag(r,v,ok?'ok':'warn')}btn(h,'مدیریت اتوماسیون',()=>go('auto'),'plain','arrow')}
function timeline(p,rows){if(!rows.length)small(p,'رویدادی ثبت نشده است.');for(let x of rows){let r=row(p,'item check');tile(r,x.kind==='error'?'help':'tick',x.kind==='error'?'rose':'mint');let b=row(r,'');el(b,'div',x.msg,'bodytext');small(b,date(x.ts))}}
function sites(){let b=title('سایت‌های من','هر سایت صف، سوابق، رقبا و مقصدهای انتشار جداگانه دارد.');btn(b,'افزودن سایت',addSite,'primary');let c=row(main,'pair');for(let i of S.sites){let a=card(c,i.label);stateTag(a.head,i);link(a,i.d,'https://'+i.d+'/','brandUrl');el(a,'p',i.core?'متصل به خزش Growth OS':'نمونه‌گیری چرخشی از صفحات عمومی');small(a,'آخرین تحلیل  '+date(i.last));small(a,'آخرین پایش  '+date(i.health.observed));small(a,'تحلیل بعدی  '+(i.active?(i.due?date(i.due):'در صف'):'متوقف'));if(i.error)notice(a,i.error);let q=row(a,'buttons item');btn(q,'باز کردن سایت در پنل',()=>choose(i.d),'soft');if(i.d===site)jobControls(q)}
 notice(main,'مکث، تحلیل و انتشار این پنل را متوقف می‌کند. کار فعال می‌تواند پایان یابد. دو زمان‌بند قدیمی Growth OS برای مایتل و تهران نتورک مستقل‌اند.','neutral')}
function searchable(title,placeholder,items,options,match,fn){let c=card(main,title);let q=el(c.head,'input');q.type='search';q.placeholder=placeholder;q.setAttribute('aria-label',placeholder);let a=select(c.head,options,paint);a.setAttribute('aria-label','فیلتر');let body=row(c,'');function paint(){let list=items.filter(x=>match(x,a.value,q.value.toLowerCase().trim()));body.replaceChildren();small(body,fa(list.length)+' ردیف');fn(body,list)}q.oninput=paint;paint()}
function audit(){title('سلامت فنی',P.source?P.source+' • '+date(P.epoch):'در انتظار خزش');let a=P.pages||[],c=row(main,'cards');metric(c,'audit','صفحه‌های بررسی‌شده',a.length,'همین نمونه');metric(c,'work','دارای هشدار',a.filter(x=>x.issues.length).length,'نیاز به بازبینی','sand');metric(c,'connect','لینک‌های ۴۰۴',P.broken?.length,'آخرین خزش','rose');metric(c,'book','تغییرهای مشاهده‌شده',P.changes?.length,'در مسیرهای مشترک','mint')
 if(P.broken?.length){let b=card(main,'لینک‌های خراب');for(let x of P.broken){let l=row(b,'line item');link(l,'مبدأ • '+path(x.from),x.from);link(l,'مقصد • '+path(x.url),x.url)}}
 searchable('صفحه‌ها','عنوان یا مسیر صفحه',a,[['all','تمام صفحه‌ها'],['bad','دارای هشدار'],['h1','تیتر اصلی'],['no','noindex']],(x,v,q)=>(x.title+' '+path(x.url)).toLowerCase().includes(q)&&(v==='all'||v==='bad'&&x.issues.length||v==='h1'&&x.issues.some(i=>i.includes('H1'))||v==='no'&&x.issues.includes('noindex')),(p,ls)=>table(p,['صفحه','HTTP','تیتر اصلی','نتیجه'],ls,(x,[u,h,t,i])=>{urlCell(u,x.url);small(u,x.title);tag(h,fa(x.status),x.status===200?'ok':'warn');t.textContent=x.h1||'—';tag(i,x.issues.join(' • ')||'بدون هشدار نمونه',x.issues.length?'warn':'ok')}))}
function terms(){let b=title('کلمات کلیدی','آمار واقعی و پیشنهادهای محتوایی از هم جدا شده‌اند.');btn(b,'ورود ZIP گوگل',importGSC,'primary');if(P.gsc)notice(main,P.gsc.source+' • '+date(P.gsc.start,false)+' تا '+date(P.gsc.end,false)+' • اعداد خالی به معنی نبود داده‌اند. تطبیق تخمینی صفحه، رتبهٔ قطعی آن نشانی نیست.','neutral');else notice(main,'هنوز دادهٔ سرچ کنسول وارد نشده است. عبارت‌های پیشنهادی از عنوان صفحات استخراج می‌شوند.')
 searchable('نقشهٔ عبارت‌ها','جست‌وجوی عبارت یا صفحه',P.kw||[],[['all','همهٔ عبارت‌ها'],['g','دارای دادهٔ گوگل'],['p','پیشنهادها'],['o','جایگاه ۴ تا ۲۰']],(x,v,q)=>(x.q+' '+x.url).toLowerCase().includes(q)&&(v==='all'||v==='g'&&x.imp!=null||v==='p'&&x.imp==null||v==='o'&&x.pos>=4&&x.pos<=20),(p,ls)=>table(p,['عبارت','مقصد','نمایش','کلیک','جایگاه','پوشش و اقدام'],ls,(x,[a,u,i,c,r,m])=>{el(a,'b',x.q);small(a,x.source);urlCell(u,x.url);i.textContent=fa(x.imp);c.textContent=fa(x.clicks);r.textContent=fa(x.pos);tag(m,x.coverage,'neutral');small(m,x.action)}))
 if(P.moves?.length){let m=card(main,'مقایسهٔ دو بازهٔ ثبت‌شده');table(m,['عبارت','تغییر کلیک','بهبود جایگاه','پایان دو بازه'],P.moves,(x,[a,b,c,d])=>{a.textContent=x.q;b.textContent=fa(x.clicks);c.textContent=fa(x.position);d.textContent=x.before+' / '+x.after})}}
function importGSC(){let p=modal('ورود گزارش جست‌وجوی گوگل');el(p,'p','در Search Console همین سایت، گزارش Performance را روی Web و ۲۸ روز گذشته تنظیم کنید. زبان گزارش انگلیسی باشد. خروجی CSV را به شکل فایل ZIP و بدون تغییر نام جدول‌ها وارد کنید.');let file=field(p,'گزارش '+site,'file');file.accept='.zip';btn(p,'بررسی و وارد کردن',async()=>{let f=file.files[0];if(!f||f.size>5500000)throw Error('فایل ZIP تا ۵٫۵ مگابایت انتخاب کنید.');let a=new Uint8Array(await f.arrayBuffer()),s='';for(let i=0;i<a.length;i+=32000)s+=String.fromCharCode(...a.subarray(i,i+32000));await mutate('gsc',{file:btoa(s)},'اطلاعات گوگل و نگاشت عبارت‌ها به‌روز شد.')},'primary')}


function rivals(){let h=title('مقایسهٔ رقبا','مقایسهٔ تیترهای عمومی، بدون حدس دربارهٔ ترافیک یا رتبهٔ رقیب.');btn(h,'افزودن صفحهٔ رقیب',addRival,'primary');let list=P.competitors||[];tag(h,fa(S.rivals.length)+' صفحهٔ منتخب • '+fa(list.filter(x=>x.ok&&S.rivals.some(r=>r.url===x.url)).length)+' خوانده شد','ok');let by=new Map(list.map(x=>[x.url,x]));let wrap=row(main,'pair');
 for(let seed of S.rivals){let x=by.get(seed.url)||seed;let c=card(wrap,x.name);if(x.topic)small(c,x.topic);tag(c.head,x.ok?(x.changed?'تیترها تغییر کرده‌اند':'خوانده شد'):x.error||'در صف',x.ok?'ok':'warn');link(c,x.title||x.url,x.url,'bodytext');let r=row(c,'item');small(r,'مقصد خودتان');urlCell(r,x.target);small(c,x.ownTitle||'');if(x.ok&&x.matched){let l=row(c,'line item');tag(l,'تیترهای فرعی رقیب  '+fa(x.headings),'neutral');tag(l,'تیترهای فرعی شما  '+fa(x.ownHeadings),'neutral');small(c,'واژه‌های متفاوت برای بررسی دستی');let g=row(c,'tags');(x.gap||[]).forEach(i=>tag(g,i));if(!x.gap?.length)small(c,'تفاوت برجسته‌ای دیده نشد.')}else if(x.ok)small(c,'صفحهٔ مقصد در نمونهٔ فعلی نیست. مقایسه انجام نشد.');if(x.previous&&x.previous!==x.title)small(c,'عنوان قبلی • '+x.previous);let t=row(c,'line item');small(t,date(x.at));btn(t,'خروج از پایش',()=>{let m=modal('توقف بررسی این رقیب');el(m,'p',x.name+' از بررسی‌های بعدی کنار گذاشته می‌شود. گزارش‌های قبلی نگهداری می‌شوند.');btn(m,'توقف پایش رقیب',()=>mutate('removeRival',{url:x.url}),'primary')},'plain')}
 if(!S.rivals.length)notice(main,'نشانی صفحه‌ای از یک رقیب واقعی را به صفحهٔ متناظر خودتان وصل کنید. برای سایت تازه، رقیب ساختگی در نظر گرفته نمی‌شود.','neutral')}
function addRival(){let p=modal('افزودن رقیب');let a=field(p,'نشانی صفحهٔ رقیب','text','https://example.com/service/'),b=field(p,'صفحهٔ متناظر شما','text','','https://'+site+'/');a.dir=b.dir='ltr';small(p,'هر روز عنوان و تیترهای این دو نشانی با هم مقایسه می‌شوند.');btn(p,'ثبت و مقایسه',()=>mutate('rival',{url:a.value.trim(),target:b.value.trim()},'نشانی برای مقایسه ثبت شد.'),'primary')}
function taskModal(i){let p=modal(i.kind);urlCell(p,i.url);el(p,'p',i.evidence);el(p,'h3','اقدام پیشنهادی');el(p,'p',i.action);if(i.draft){el(p,'h3','پیش‌نویس برای بررسی');el(p,'div',i.draft,'bubble')}small(p,'انتخاب وضعیت در این قسمت فقط فهرست محلی را به‌روز می‌کند.');let l=row(p,'buttons item');for(let [s,t]of [['review','در حال بررسی'],['later','بعداً'],['open','بازگشت به فهرست']])btn(l,t,()=>mutate('stage',{id:i.id,stage:s}),s===i.stage?'soft':'action')}
function work(){title('اقدام‌ها و محتوا','شواهد، پیش‌نویس و تصمیم هر صفحه جدا ثبت می‌شوند.');briefs();searchable('فهرست بررسی','نوع مشکل یا مسیر',P.items||[],[['all','همهٔ موارد'],['high','اولویت بالا'],['draft','دارای پیش‌نویس'],['review','در حال بررسی'],['later','بعداً']],(x,v,q)=>(x.kind+' '+x.evidence+' '+x.url).toLowerCase().includes(q)&&(v==='all'||v==='high'&&x.priority===1||v==='draft'&&x.draft||v===x.stage),(p,ls)=>table(p,['موضوع','نشانی','شاهد','وضعیت','اقدام'],ls,(x,[k,u,e,s,a])=>{el(k,'b',x.kind);tag(k,['','زیاد','متوسط','تکمیلی'][x.priority],['','bad','warn','neutral'][x.priority]);urlCell(u,x.url);e.textContent=x.evidence;tag(s,({review:'در بررسی',later:'بعداً',open:'باز'})[x.stage],'neutral');btn(a,'بررسی',()=>taskModal(x),'action')}))
 if(S.core){let c=card(main,'ابزارهای تکمیلی');el(c,'p','برنامهٔ اصلی ممیزی، ابزارهای محاسبه و یادداشت‌های فروش در میز تخصصی در دسترس است.');link(c,'باز کردن میز تخصصی','/desk','button')}}
function pubStatus(r){return ({sending:'ارسال شروع شد',pending:'در انتظار پاسخ',unknown:'نامشخص، تکرار ممنوع',published:'منتشر شد',failed:'ناموفق'})[r]||'پیش‌نویس'}
function posts(){let b=title('شبکه‌های اجتماعی','صف مستقل '+D.label+' برای X، اینستاگرام و صفحهٔ فیسبوک');btn(b,'متن جدید',campaign,'soft');btn(b,'اتصال و تنظیمات',connections,'primary')
 let a=S.social,c=card(main,'وضعیت انتشار');tag(c.head,a.enabled?'خودکار':'انتشار متوقف',a.enabled?'ok':'warn');let l=row(c,'tags');for(let n of ['x','instagram','facebook'])tag(l,n+' • '+(a.labels?.[n]||'متصل نیست'),a.labels?.[n]?'ok':'neutral');
 el(c,'p',a.note||'');if(S.feed?.ts)el(c,'p',S.feed.ok?'خوراک سایت • '+fa(S.feed.count)+' عنوان بررسی‌پذیر در '+date(S.feed.ts)+(a.feedSince?' • معرفی خودکار از '+date(a.feedSince):' • معرفی خودکار غیرفعال'):'خوراک سایت در دسترس نبود. اعلام نوشته‌های تازه متوقف است.');if(!a.connected&&Object.keys(a.labels||{}).length)small(c,'این اطلاعات از بررسی اتصال بیرونی در '+date(a.checked)+' است. کلید اجرای محلی هنوز ثبت نشده است.')
 if(a.remaining!=null)notice(c,'سهمیهٔ باقی‌مانده در آخرین بررسی • '+fa(a.remaining)+(a.reset?'  |  بازنشانی اعلام‌شده '+date(a.reset):''),a.remaining?'neutral':'warn')
 if(a.connected&&a.enabled)btn(c,'توقف انتشار',()=>mutate('switch',{enabled:false,networks:[]}),'action')
 if(S.posts.length){let log=card(main,'رسیدهای انتشار');table(log,['شبکه','عنوان','نتیجه','تاریخ'],S.posts,(p,[n,t,s,d])=>{n.textContent=p.network;t.textContent=p.title;tag(s,pubStatus(p.state),p.state==='published'?'ok':'warn');if(p.permalink)link(s,'مشاهدهٔ پست',p.permalink);d.textContent=date(p.published||p.created)})}
 let pair=row(main,'pair');for(let x of S.drafts){let c=card(pair,x.title);let n=S.posts.filter(p=>p.id===x.id);tag(c.head,n.length?fa(n.length)+' رسید':'پیش‌نویس',n.length?'neutral':'');el(c,'p',x.body);urlCell(c,x.url);let r=row(c,'line item');btn(r,'پیش‌نمایش اینستاگرام',async()=>{let p=modal('کارت اینستاگرام');let wait=el(p,'p','در حال آماده‌سازی…');let a=await request('preview',{id:x.id});if(!wait.isConnected)return;wait.remove();let pic=el(p,'img');pic.alt=x.title;pic.src='data:image/png;base64,'+a.image},'action');btn(r,'متن شبکه‌ها',()=>{let p=modal('نسخهٔ هر شبکه');el(p,'h3','X');el(p,'p',x.body,'bubble');el(p,'h3','اینستاگرام و فیسبوک');el(p,'div',x.title+'\n\n'+x.body+'\n\n'+x.url,'bubble')},'plain')}
 if(!S.drafts.length)notice(main,'برای این سایت هنوز متن قابل انتشار وجود ندارد. یک متن اختصاصی برای صفحهٔ تأییدشدهٔ خودتان ثبت کنید.','neutral')}
function connections(){let p=modal('اتصال مستقل Upload-Post'),a=S.social;el(p,'p','برای این برند یک پروفایل اختصاصی متصل کنید. کلید در ویندوز برای همین کاربر رمزگذاری می‌شود. آن را در گفت‌وگو نفرستید.');link(p,'مدیریت پروفایل و کلید','https://app.upload-post.com/');let pf=field(p,'نام دقیق پروفایل','text','',a.profile||(site==='mytel.one'?'default':'')),key=field(p,'کلید API این حساب','password',a.connected?'برای حفظ کلید قبلی خالی بگذارید':'فقط در همین پنل وارد کنید');pf.dir=key.dir='ltr';btn(p,'بررسی حساب‌ها و ذخیره',()=>mutate('connect',{profile:pf.value,key:key.value},'مقصدها تأیید شدند. انتشار هنوز متوقف است.'),'soft')
 if(a.connected){let r=el(p,'div','','item');el(r,'h3','انتشار خودکار برای '+site);let selected=[];for(let [n,v]of Object.entries(a.labels)){let l=row(r,'row');let i=el(l,'input');i.type='checkbox';i.checked=!!a.nets?.includes(n);i.value=n;i.id='net'+n;let e=el(l,'label',n+' • '+v);e.htmlFor=i.id;selected.push(i)}
 let feedBox=row(r,'row');let feed=el(feedBox,'input');feed.type='checkbox';feed.id='feed';feed.checked=!!a.feedSince;el(feedBox,'label','اعلام خودکار نوشته‌های تازه RSS همین سایت').htmlFor='feed';notice(r,'فعال‌سازی، انتشار بدون تأیید مجدد متن‌های صف روی شبکه‌های علامت‌خورده را مجاز می‌کند. حداکثر یک موضوع در هر ۷۲ ساعت. در نبود سهمیه، انتشار متوقف می‌ماند.');btn(r,'فعال‌کردن انتشار خودکار',()=>mutate('switch',{enabled:true,news:feed.checked,networks:selected.filter(i=>i.checked).map(i=>i.value)}),'primary')}}
function campaign(){let p=modal('افزودن متن به صف '+D.label);let t=field(p,'تیتر کوتاه'),u=field(p,'نشانی کامل صفحهٔ بررسی‌شده','text','','https://'+site+'/'),b=field(p,'متن اختصاصی ۲۰ تا ۲۱۰ نویسه، بدون لینک','textarea');u.dir='ltr';t.maxLength=65;b.maxLength=210;if(S.social.enabled)notice(p,'انتشار خودکار فعال است. این متن در نوبت خود منتشر می‌شود.');btn(p,'ثبت در صف',()=>mutate('campaign',{title:t.value,url:u.value,body:b.value}),'primary')}
function download(v,name){let blob=new Blob([JSON.stringify(v,null,2)],{type:'application/json'}),u=URL.createObjectURL(blob);let a=el(document.body,'a');a.href=u;a.download=name;a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),3500)}
async function report(){let b=title('گزارش روزانه','سوابق هر سایت روی همین رایانه نگهداری می‌شود.');if(!S.dates.length){notice(main,'گزارش بعد از پایان اولین نوبت ثبت می‌شود.','neutral');return}let day=select(b,S.dates.map(d=>[d,date(d,false)+' • '+d]),draw),sheet=row(main,'');day.setAttribute('aria-label','روز گزارش');let a;btn(b,'خروجی JSON',()=>download(a,site+'-'+a.day+'.json'),'soft');btn(b,'چاپ یا PDF',()=>window.print(),'primary')
 async function draw(){let key=day.value;let res=await request('report',{day:key});if(!sheet.isConnected||key!==day.value)return;a=res;sheet.replaceChildren();let c=card(sheet,'خلاصهٔ '+a.domain);tag(c.head,date(a.generated),'neutral');el(c,'p',fa(a.pages)+' صفحهٔ تحلیل‌شده، '+fa(a.keywords)+' عبارت، '+fa(a.competitors.filter(x=>x.ok).length)+' مقایسهٔ موفق.');el(c,'p','تغییر خودکار سایت زنده • '+fa(a.production_edits)+'   |   تغییر مشاهده‌شده در خزش • '+fa(a.changes.length));if(a.managed_edits?.length)el(c,'p','اصلاحات مدیریت‌شده • '+fa(a.managed_edits.length));if(a.catalog?.good)small(c,'پایش متن کامل • '+fa(a.catalog.good)+' صفحه، بازبینی لحن • '+fa(a.catalog.style));small(c,'زمان تحلیل مبنا • '+date(a.analysis));if(a.error)notice(c,a.error);let pair=row(sheet,'pair');let e=card(pair,'کارهای ثبت‌شده');timeline(e,a.events.slice().reverse());let q=card(pair,'پیشنهادها و پیش‌نویس‌ها');for(let t of a.items.slice(0,8)){let r=row(q,'item');el(r,'b',t.kind);urlCell(r,t.url);small(r,t.evidence);if(t.draft)el(r,'p',t.draft,'bubble')}if(!a.items.length)small(q,'پیشنهادی ثبت نشده است.')
 let m=card(sheet,'رقبا و موضوع‌ها');table(m,['رقیب','نتیجه','تفاوت تیترها'],a.competitors,(x,[n,s,g])=>{link(n,x.name,x.url);s.textContent=x.ok?(x.changed?'تغییر کرده':'خوانده شد'):x.error;g.textContent=x.gap?.join(' • ')||'—'})
 let brief=card(sheet,'کار محتوایی');for(let q of a.briefs||[]){let part=row(brief,'item');el(part,'b',q.title);el(part,'p',q.body);small(part,q.verify);urlCell(part,q.url)}let waiting=card(sheet,'آمادهٔ انتشار در زمان گزارش');small(waiting,a.delivery?.enabled?'خودکار • تابع سهمیه و اعتبار صفحه':'انتشار خودکار متوقف است');for(let x of a.queued||[]){let l=row(waiting,'item');el(l,'b',x.title);urlCell(l,x.url)}let z=card(sheet,'ارسال‌های ثبت‌شدهٔ روز');if(!a.posts.length)small(z,'انتشاری در این گزارش تأیید نشده است.');for(let entry of a.posts){let l=row(z,'line item');el(l,'span',entry.network+' • '+entry.title);tag(l,pubStatus(entry.state),'neutral')}}
 await draw()}
function transfer(){let p=modal('انتقال به رایانهٔ دیگر');el(p,'p','این فایل خصوصی شامل سورس پنل، گزارش‌ها، یادداشت‌ها، تنظیمات، صف، تاریخچه و گردش کار محلی است. کلید انتشار، دسترسی سایت، سرویس‌های WSL و مدل‌های محلی همراه آن نیستند.');notice(p,'بسته را در پوشه‌ای تازه استخراج کنید. فایل راهنمای انتقال را بخوانید. همهٔ سایت‌ها در مقصد متوقف هستند. برای جلوگیری از اجرای دوباره، فقط یک نصب فعال نگه دارید.');let b=btn(p,'دریافت بستهٔ ZIP',async()=>{b.disabled=true;try{let x=await request('portable');let bytes=Uint8Array.from(atob(x.archive),c=>c.charCodeAt(0)),u=URL.createObjectURL(new Blob([bytes],{type:'application/zip'})),a=el(document.body,'a');a.href=u;a.download='Didban-'+x.day+'.zip';a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),30000);msg('نسخهٔ انتقال آماده شد.')}finally{b.disabled=false}},'primary')}
function botPanel(){let p=modal('ربات خصوصی تلگرام');let tg=S.telegram||{};el(p,'p','فقط در گفت‌وگوی خصوصی مالک، متن آزاد یا ویس فارسی تا ۳۰ ثانیه بفرستید. دستیار محلی پیام را به کارهای تخصصی تقسیم می‌کند. نتیجه در ربات و بخش دستیار فارسی دیده می‌شود.');if(tg.bot){link(p,'@'+tg.bot,'https://t.me/'+tg.bot);el(p,'p',tg.note);if(tg.code){notice(p,'برای اتصال، این فرمان یک‌بارمصرف را فقط در چت خصوصی همین ربات ارسال کنید. اعتبار ۳۰ دقیقه است.');el(p,'p','/start '+tg.code,'bubble ltr')}if(tg.paired){el(p,'p','مثال • برای تهران نتورک رقبا رو مقایسه کن و دو عنوان برای صفحهٔ پشتیبانی شبکه بنویس.');small(p,'زمان آخرین بررسی '+date(tg.last)+' • آخرین گزارش روزانه '+date(tg.sent))}btn(p,'قطع اتصال محلی',()=>{let q=modal('قطع اتصال ربات');el(q,'p','ارسال گزارش و اجرای درخواست‌های بعدی متوقف می‌شود. برای اتصال دوباره توکن ربات و پیام جفت‌سازی تازه نیاز است.');btn(q,'قطع ارتباط در این رایانه',()=>mutate('botDisconnect',{}),'action')},'action');return}link(p,'ساخت ربات اختصاصی در BotFather','https://t.me/BotFather');notice(p,'توکن ربات شخصی دیگری را وارد نکنید. این پنل پیام‌های ربات اختصاصی را بررسی می‌کند.');let key=field(p,'توکن ربات اختصاصی','password');key.dir='ltr';btn(p,'بررسی و شروع جفت‌سازی',()=>mutate('botConnect',{token:key.value},'تنظیمات تلگرام را دوباره باز کنید و فرمان اتصال را بخوانید.'),'primary')}
function auto(){let b=title('اتوماسیون و منابع','ساعت‌ها بر اساس زمان همین رایانه هستند.');jobControls(b);btn(b,'انتقال پنل',transfer,'soft')
 let r=row(main,'pair'),k=card(r,'وظایف مستقل از Codex');for(let [name,v]of [['بررسی صف و سلامت','هر ۱۵ دقیقه'],['تحلیل سایت و مقایسه','هر ۲۴ ساعت'],['بررسی منابع رسمی','روزانه'],['نسخهٔ محلی پنل',S.snapshot?.ok?'کنترل شد • '+date(S.snapshot.ts):'نسخهٔ تأییدشدهٔ امروز موجود نیست'],['صف انتشار اجتماعی',S.social.enabled?'حداکثر یک موضوع هر ۷۲ ساعت':'متوقف'],['آخرین اجرای سیستم',date(S.tick.finished||S.tick.start)],['تحلیل بعدی',D.active?(D.due?date(D.due):'در صف'):'مکث']]){let l=row(k,'line item');el(l,'b',name);small(l,v)}
 let n=card(r,'جریان کار n8n');tag(n.head,S.workflow.ok?'اجرای موفق':'نیازمند بررسی',S.workflow.ok?'ok':'warn');el(n,'p','ورودی این جریان تعداد هشدارهای تمام سایت‌هاست. n8n در محیط محلی بدون دسترسی به شبکه نتیجه را اولویت‌بندی می‌کند.');el(n,'h3',({review:'اولویت امروز • بازبینی هشدارهای مهم',restore:'اولویت امروز • بازگرداندن پایش',verify:'اولویت امروز • بررسی تغییر رقبا',measure:'اولویت امروز • داده‌های اندازه‌گیری',monitor:'ادامهٔ پایش'})[S.workflow.decision]||'نتیجه‌ای ثبت نشده است.');small(n,date(S.workflow.at));if(S.workflow.counters){let v=S.workflow.counters;el(n,'p',fa(v.sites)+' سایت • '+fa(v.urgent)+' اولویت بالا • '+fa(v.changed)+' تغییر رقیب')}notice(n,'خزش و تحلیل محلی در صورت توقف n8n همچنان ادامه دارد.','neutral')
 let tg=S.telegram||{},bot=card(main,'تلگرام خصوصی دیدبان');tag(bot.head,tg.paired&&tg.active?'متصل':'اتصال لازم',tg.paired&&tg.active?'ok':'warn');if(tg.bot)link(bot,'@'+tg.bot,'https://t.me/'+tg.bot);el(bot,'p',tg.note||'');if(tg.paired)small(bot,'آخرین پایش '+date(tg.last)+' • رسید گزارش روزانه '+date(tg.sent));btn(bot,tg.code?'نمایش کد اتصال':'تنظیمات تلگرام',botPanel,'soft');let lib=card(main,'دانش روزانه و تغییرات منابع');small(lib,'آخرین بررسی • '+date(S.library.at));for(let x of S.library.items||[]){let a=row(lib,'item'),l=line(a);link(l,x.name,x.link||x.url);tag(l,x.ok?(x.changed?'تغییر مشاهده شد':x.changed===false?'بدون تغییر':'مبنای اولیه'):'ناموفق',x.ok?'ok':'warn');el(a,'p',x.item||x.error,'ltr');if(x.was)small(a,'قبلی • '+x.was)}
 notice(main,'سامانه تغییر تیترها و داده‌های قابل اندازه‌گیری را ثبت می‌کند. دانلود و اجرای خودسرانهٔ کد، تغییر قیمت و ویرایش محتوای سایت فعال نیست.','neutral')}
function help(){title('راهنمای استفاده','از ثبت دامنه تا خواندن نتیجهٔ واقعی انتشار');let tips=[
 ['محصولات و محتوا','صفحه‌های خوانده شده، عنوان‌های مشابه، مشخصات مبهم و بازبینی نگارش را اینجا ببینید. پیش‌نویس و شاهد هر صفحه جدا ثبت می‌شوند. هشدارهای پایش دوساعته و اولویت‌های تحریریه بالای همین فهرست قرار دارند.'],
 ['دستیار فارسی','از نمای کلی، دستیار فارسی را باز کنید. درخواست خود را با زبان معمولی بنویسید یا به ربات خصوصی ویس ۳۰ ثانیه‌ای بدهید. نتیجهٔ پیام‌های آزاد با شماره درخواست نمایش داده می‌شود. در گفتگو تا ۲۰ دقیقه می‌توانید بگویید «همین را کوتاه‌تر کن». میان‌برهای قبلی همچنان در ربات کار می‌کنند.'],
 ['ورود دوباره در همین ویندوز','در مرورگر روی همین دستگاه به http://127.0.0.1:17861/ بروید یا Didban SEO - Local را در Start باز کنید. فهرست را در عرض کم با ☰ باز کنید. برای تغییر برند، نام سایت را از بالای صفحه انتخاب کنید.'],
 ['۱. افزودن سایت','از «افزودن سایت» دامنهٔ عمومی را وارد کنید. HTTPS معتبر لازم است. مسیر مدیریت، آدرس شبکهٔ داخلی، پورت سفارشی و رمز پذیرفته نمی‌شود. هر سایت جدید ابتدا صفحهٔ اصلی، robots.txt و نقشه را می‌خواند و در هر نوبت تا ۱۸ مسیر دیگر را به صورت چرخشی بررسی می‌کند. این نمونه خزش کامل کل اینترنت نیست.'],
 ['۲. کار روزانهٔ مستقل','وظیفهٔ Didban-Daily-SEO در زمان ورود ویندوز و هر ۱۵ دقیقه صف را بررسی می‌کند. مایتل و تهران نتورک از خزش SiteOne در WSL استفاده می‌کنند. با نبود خزش تازه، بررسی نمونه‌ای جای آن را می‌گیرد. بسته بودن این پنل مشکلی ندارد. برای کار آنلاین، ویندوز باید بیدار، حساب واردشده و اینترنت وصل باشد.'],
 ['۳. داده‌های گوگل','قسمت کلمات کلیدی خروجی ZIP گزارش Web با ۲۸ روز داده را وارد می‌کند. پوشهٔ Downloads در اجرای روزانه فقط برای نام‌های استاندارد دامنه‌های ثبت‌شده بررسی می‌شود. در صورت اتصال مجاز Growth OS، داده‌های API نیز خوانده می‌شوند. به تاریخ و محدودیت هر منبع توجه کنید. این سامانه با ثبت سادهٔ دامنه امکان خواندن آمار خصوصی را ندارد.'],
 ['۴. انتخاب رقیب','صفحهٔ رقیب را به صفحه‌ای با همان موضوع در سایت خودتان وصل کنید. نمونهٔ مناسب، دو صفحهٔ خدمات پشتیبانی است. مقایسهٔ روزانه به تیترها و تغییرات قابل مشاهده مربوط است. شباهت واژه دلیل کپی متن یا اضافه‌کردن کلمات غیرضروری نیست.'],
 ['۵. بهینه‌سازی و یادگیری','در «اقدام‌ها و محتوا» شاهد، نشانی و پیشنهاد را باز کنید. «بعداً» فقط در پنل اولویت را تغییر می‌دهد. در نوبت‌های بعد عنوان، H1، توضیح، وضعیت صفحه و تیتر رقیب با آخرین دادهٔ موجود مقایسه می‌شوند. اختلاف دو بازه اثبات رابطهٔ علت و معلول نیست. رتبهٔ نخست و توصیهٔ دستیارها تضمینی نیست.'],
 ['۶. اتصال شبکه‌های اجتماعی','در Upload-Post برای هر سایت پروفایل جدا بسازید، X، حساب حرفه‌ای اینستاگرام و صفحهٔ ثابت فیسبوک را در همان سرویس وصل کنید. نام و کلید را در اتصال محلی ثبت کنید. کلید با DPAPI به کاربر ویندوز وابسته است. پس از بررسی نام مقصد، شبکه‌ها را علامت بزنید و انتشار را روشن کنید. در تغییر مقصد، نبود سهمیه یا پاسخ مبهم، ارسال متوقف می‌شود.'],
 ['۷. صف و توقف انتشار','فقط متن‌های ثبت‌شدهٔ همان برند و صفحات سالم وارد صف می‌شوند. X متن کوتاه، فیسبوک متن و لینک و اینستاگرام کارت تصویری می‌گیرد. حداکثر یک موضوع در هر ۷۲ ساعت و تا پایان صف. با انتخاب گزینهٔ RSS فقط نوشته‌های بعد از فعال‌سازی، حداکثر ۳۰ روزه و با صفحهٔ سالم و عنوان منطبق وارد مسیر اعلام می‌شوند. وضعیت نامشخص را با سابقهٔ سرویس مقایسه کنید. ارسال دوباره خودکار نیست. توقف جلوی کار بعدی را می‌گیرد و پست منتشرشده را حذف نمی‌کند.'],
 ['۸. گزارش‌ها و نسخهٔ ایمن','گزارش روز را انتخاب و JSON دریافت کنید یا با چاپ به PDF تبدیل کنید. فایل‌ها در Desk/Data/Reports به تفکیک دامنه و تاریخ محلی ذخیره می‌شوند. هفت نسخهٔ روزانهٔ خودِ پنل در Desk/Data/Snapshots نگهداری می‌شود. بازیابی این نسخه‌ها نیازمند اتصال دوبارهٔ حساب‌هاست. این‌ها پشتیبان سایت زنده نیستند. برای جابه‌جایی، کارهای زمان‌بندی را متوقف و از پوشهٔ Data نسخه بگیرید. کلیدها روی رایانهٔ جدید باید دوباره وارد شوند.'],
 ['۹. مکث، عیب‌یابی و بازگشت','زمان آخرین پایش، وضعیت شبکه و تاریخ خزش را کنترل کنید. توقف این پنل بر دو پایشگر قدیمی Growth OS اثر ندارد. برای توقف کامل بخش جدید، وظیفه Didban-Daily-SEO را در Task Scheduler غیرفعال کنید و از «سایت‌های من» مکث را بزنید. جزئیات بازگردانی در راهنمای کنار برنامه است.'],
 ['۱۰. تلگرام خصوصی','از اتوماسیون و منابع، تنظیمات تلگرام را باز کنید. مالک پس از اتصال خصوصی می‌تواند «گزارش هر دو سایت»، «کلمات کلیدی مایتل»، «رقبا تهران نتورک» یا «بررسی مجدد مایتل» را تایپ کند یا به صورت ویس کوتاه بفرستد. بررسی پیام‌ها در حالت فعال هر دقیقه و گزارش روزانه در اولین فرصت بعد از ساعت ۲۱ است.'],
 ['۱۱. فرمان‌های فارسی','در OpenClaw Companion برای دو سایت اصلی بگویید «گزارش مایتل»، «وضعیت تهران نتورک» یا «گزارش هر دو سایت». برای اجرای مجدد درخواست «بررسی مجدد مایتل» را در دستیار فارسی بدهید. این فرمان‌ها پیامی در شبکه‌های اجتماعی منتشر نمی‌کنند.']]
 for(let [i,[t,txt]]of tips.entries()){let d=el(main,'details');d.open=i===0;el(d,'summary',t);el(d,'p',txt)}
 let b=row(main,'buttons');link(b,'راهنمای تصویری دیدبان','/daily-guide','button');link(b,'میز تخصصی دو برند اصلی','/desk','button');link(b,'راهنمای تصویری میز تخصصی','/guide','button');link(b,'Google Search Console','https://search.google.com/search-console','button');link(b,'Upload-Post','https://app.upload-post.com/','button')}
$('new').onclick=addSite;$('site').onchange=e=>choose(e.target.value).catch(x=>msg(x.message));$('close').onclick=()=>dlg.close();$('manual').onclick=()=>go('help');$('menu').onclick=()=>rail.classList.toggle('open');$('reload').onclick=()=>refresh().catch(e=>msg(e.message));document.addEventListener('pointerdown',e=>{if(rail.classList.contains('open')&&!rail.contains(e.target)&&!$('menu').contains(e.target))rail.classList.remove('open')});
icon($('theme'),'theme');icon($('reload'),'reload');document.body.classList.toggle('dark',localStorage.getItem('didban-theme')==='dark');$('theme').onclick=()=>{document.body.classList.toggle('dark');localStorage.setItem('didban-theme',document.body.classList.contains('dark')?'dark':'light')};
async function boot(){try{if(location.port==='17861'){let r=await fetch('/session',{method:'POST',headers:{'X-Didban-Enter':'1'}});if(!r.ok)throw Error('این مرورگر با حساب ویندوز صاحب پنل تطبیق داده نشد. از منوی Start میان‌بر Didban SEO - Local را باز کنید.');token=await r.text();sessionStorage.setItem('desk',token)}
 if(nav.some(x=>x[0]===initialSection))view=initialSection;
 try{await refresh()}catch(e){if(site==='mytel.one')throw e;site='mytel.one';await refresh()}}catch(e){main.replaceChildren();let c=card(main,'ورود به دیدبان');notice(c,e.message);btn(c,'تلاش دوباره',()=>location.reload(),'primary')}}
let focusAll=false,chartDays=28,qualityMode='all';
function qaDay(offset,base){
 let t=new Date(base+'T12:00:00Z');t.setUTCDate(t.getUTCDate()+offset);return t.toISOString().slice(0,10)
}
function qaRate(a,n){return n?fa(a)+' از '+fa(n)+' • '+fa(Math.round(a*1000/n)/10)+'٪':'قابل محاسبه نیست'}
function qaFile(q,d,htmlMode,section){
 let body,kind=htmlMode?'html':'csv';
 if(htmlMode){
  let copy=section.cloneNode(true);copy.querySelectorAll('button:not(.qaBar),select,.qaBtns,.qaTools').forEach(e=>e.remove());copy.querySelectorAll('details').forEach(i=>i.open=true);
  let inventory=el(copy,'section');el(inventory,'h2','شواهد ثبت‌شده در زمان گزارش');table(inventory,['شناسه','عنوان','نتیجه','تاریخ','مدرک'],q.checks,(x,cs)=>[x.id,x.name,x.label,date(x.at),x.proof].forEach((v,i)=>el(cs[i],'span',v)));
  body='<!doctype html><html dir="rtl" lang="fa"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>دیدبان</title><style>body{font:15px/1.9 Tahoma;color:#243452;margin:4%}section{margin:18px 0}table{width:100%;border-collapse:collapse}th,td{border-bottom:1px solid #ccc;padding:6px;overflow-wrap:anywhere}small,p{display:block}.qaTrack{display:flex;direction:ltr;overflow:auto}.qaBar{padding:1px;font-size:10px}h2{font-size:18px}tr{break-inside:avoid}</style>'+copy.outerHTML+'</html>'
 }else{
  let lines=[['دامنه','شناسه','ابزار','وضعیت','زمان','مدرک','بررسی بعدی'],...q.checks.map(x=>[d,x.id,x.name,x.label,date(x.at),x.proof,date(x.next)]),[],['فهرست مبنا','شناسه','مسئله','وضعیت','وزن','مقصد','بازگشت'],...q.actions.map(x=>[d,x.id,x.name,x.status,x.weight,x.target,x.undo]),[],['دامنه','تاریخ سرچ کنسول','کلیک','نمایش'],...Object.entries(q.series).map(([k,v])=>[d,k,...v])];
  body='\ufeff'+lines.map(xs=>xs.map(t=>{let s=String(t??'');return '"'+(/^[\s]*[=@+\-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"'}).join(',')).join('\r\n')
 }
 let u=URL.createObjectURL(new Blob([body],{type:htmlMode?'text/html;charset=utf-8':'text/csv;charset=utf-8'})),a=el(document.body,'a');a.href=u;a.download=d+'-'+q.day+'.'+kind;a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000)
}
async function progress(){
 const anchor=site,b=title('امروز چه چیزی بهتر شد؟','پیشرفت روزانه • زمان تهران • روزهای بدون اندازه‌گیری خالی می‌مانند.');
 let domains=S.sites.filter(x=>['mytel.one','tehnet.ir'].includes(x.d));
 let sel=select(b,[...S.sites.map(r=>[r.d,r.label]),...(domains.length===2?[['*','هر دو برند']]:[])],v=>{focusAll=v==='*';if(!focusAll&&v!==site){choose(v).catch(e=>msg(e.message));return}render()},focusAll?'*':site);sel.setAttribute('aria-label','دامنهٔ گزارش');
 btn(b,'چاپ یا PDF',()=>window.print(),'primary','report');
 const pane=row(main,'qaPane'),today=new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Tehran'}).format(new Date());
 let actions=(focusAll?domains:[D]).map(async r=>{
  let section=el(pane,'article','','qaBrand'),loader=notice(section,'دریافت گزارش '+r.label+'…','neutral');
  try{
   let days=r.d===anchor?S.dates:(await request('get',{site:r.d})).dates;
   if(!days.length){loader.textContent='گزارشی برای '+r.label+' موجود نیست.';return}
   let z=await request('report',{site:r.d,day:days[0]});if(!pane.isConnected||z.domain!==r.d||view!=='progress'||site!==anchor)return;
   loader.remove();if(!z.progress){notice(section,r.label+' • گزارش این روز پیش از راه‌اندازی نما ثبت شده است.');return}
   qaBrand(section,z,r,today)
  }catch(e){if(section.isConnected)notice(section,'دریافت گزارش '+r.label+' ممکن نشد. از بازخوانی پنل استفاده کنید.','bad');loader.remove()}
 });await Promise.all(actions)
}
function qaBrand(section,z,r,today){
 let q=z.progress,ts=Math.floor(Date.now()/1000),d=z.domain,old=q.day!==today,age=Math.max(0,Math.floor((ts-q.at)/60)),n=q.plan['Didban-Daily-SEO']?.next;
 section.dataset.domain=d;let hdr=card(section,r.label+' • '+d);tag(hdr.head,old?'گزارش آرشیوی':age>=40?'قدیمی':fa(age)+' دقیقه پیش',old||age>=40?'warn':'ok');
 let tt=row(hdr,'qaBtns buttons');btn(tt,'دانلود CSV',()=>qaFile(q,d,false,section),'soft');btn(tt,'دانلود HTML',()=>qaFile(q,d,true,section),'soft');
 small(hdr,'آخرین پایش موفق • '+date(q.success)+'   |   نوبت زمان‌بند • '+(n>ts?date(n):'منتظر به‌روزرسانی زمان‌بند')+'   |   ثبت گزارش • '+date(q.at));
 if(old||age>=40)notice(hdr,'این گزارش وضعیت زمان ثبت را نشان می‌دهد. برای امروز اندازه‌گیری تازه لازم است.');
 if(q.error)notice(hdr,q.error,'bad');
 if(q.missed?.length)notice(hdr,'وقفهٔ ثبت گزارش • '+q.missed.join('، ')+' • دادهٔ این روزها در دسترس نیست.');
 if(q.preview?.length===2){
  btn(tt,'قبل و بعدِ آزمایشی',()=>{let m=modal('عنوان راهنمای MicroSIP • تغییر منتشر نشده است');let rail=row(m,'qaPair');q.preview.forEach((v,i)=>{if(!/^[a-zA-Z0-9+/=]+$/.test(v))return;let a=el(rail,'figure');el(a,'figcaption',i?'نمای آزمایشی':'صفحهٔ فعلی');let img=el(a,'img');img.alt=i?'عنوان مقاله بالای مقدمه دیده می‌شود':'عنوان مقاله دیده نمی‌شود';img.src='data:image/png;base64,'+v})},'soft')
 }
 let checks=q.checks.map(x=>x.expires&&x.expires<ts&&['ok','partial','fail'].includes(x.state)?{...x,state:'expired',label:'شاهد منقضی'}:x);
 let valid=checks.filter(i=>!['off','na'].includes(i.state)),s=q.counts;
 let grid=row(section,'qaStats');
 for(let [label,num,den,note] of [['پوشش آزمون',valid.filter(i=>['ok','fail','partial'].includes(i.state)).length,valid.length,'موفق، ناموفق و ناقص با شاهد معتبر'],['سلامت تأییدشده',valid.filter(i=>i.state==='ok').length,valid.length,'فقط آزمون موفقِ معتبر'],['پیشرفت فهرست',s.closed,s.weight,'وزن پذیرفته • '+q.version]]){
  let a=card(grid,label);el(a,'strong',qaRate(num,den),'qaNumber');if(den){let bar=el(a,'progress');bar.max=den;bar.value=num;bar.setAttribute('aria-label',label)}small(a,note)
 }
 let c=card(grid,'نتیجهٔ تجاری');el(c,'strong','داده موجود نیست','qaNumber');small(c,'تأیید سرنخ، سفارش و مبلغ فروش به اتصال مقصد نیاز دارد.');
 if(q.impact?.text){
  let box=card(section,'ورودی و مسیر تماس در ۴۸ ساعت'),m=q.impact.metrics;
  box.classList.add('traffic48');
  if(m?.at)tag(box.head,ts-m.at>10800?'نیاز به به‌روزرسانی':'به‌روزرسانی '+date(m.at),ts-m.at>10800?'warn':'ok');
  el(box,'p',q.impact.text);
  if(m?.matched&&m.before&&m.after){
   let stats=row(box,'qaStats');
   for(let [key,label] of [['google','ارجاع گوگل'],['target','صفحات تجاری'],['tools','ابزارهای فروش'],['fromtools','از ابزار به تماس یا خدمات']]){
    let tile=card(stats,label);
    el(tile,'strong',fa(m.after[key]),'qaNumber');small(tile,'۴۸ ساعت قبل • '+fa(m.before[key]))
   }
  }
  small(box,'فقط درخواست‌های ثبت‌شده در سرور شمارش می‌شوند. بازدیدهای پاسخ‌گرفته از کش ممکن است ثبت نشوند. آمار قطعی جست‌وجو در بخش سرچ کنسول است.');
 }
 if(q.business?.day && Array.isArray(q.business.lines)){
  let sales=card(section,'رشد و فروش • '+q.business.day);sales.classList.add('growth30');
  if(q.business.day!==q.day)el(sales,'p','این گزارش مربوط به روز دیگری است.');
  q.business.lines.forEach((s,i)=>el(sales,i===0?'strong':'p',s));
  small(sales,'آخرین ثبت محلی • '+q.business.at+' • انتشار و ارسال خودکار این بخش خاموش است.');
 }
 let changes=card(section,'تغییرات ثبت‌شده • '+q.day);
 const failed=valid.filter(i=>i.state==='fail'),partial=valid.filter(i=>i.state==='partial');
 small(changes,'در زمان بررسی • '+fa(failed.length)+' خراب، '+fa(partial.length)+' ناقص، '+fa(valid.filter(i=>['unknown','blocked','expired'].includes(i.state)).length)+' مورد بدون آزمون معتبر');
 if(failed.length){let more=el(changes,'details');el(more,'summary','مشکلات باز و روش پیگیری');for(let x of failed){el(more,'b',x.name);el(more,'p',x.proof);small(more,'زمان شاهد • '+date(x.at)+' | '+(x.fix||'معیار رفع را در فهرست مبنا بررسی کنید.'))}}
 if(!q.changes.length)small(changes,'در این روز تغییری با شاهد ثبت نشده است.');
 for(let x of q.changes){let u=el(changes,'details');el(u,'summary',x.id+' • '+x.text);el(u,'p',x.file+' • '+x.by+' • '+date(x.at));small(u,'بازگشت • '+x.undo)}
 el(changes,'p','گام بعدی • '+q.nextStep);
 let trend=card(section,'روند جست‌وجو'),controls=row(trend.head,'buttons qaBtns'),drawing=row(trend,'qaDrawing');
 function plot(k){
  chartDays=k;drawing.replaceChildren();let days=Array.from({length:k},(_,i)=>qaDay(1-k+i,q.day)),mx=Math.max(1,...days.map(m=>q.series[m]?.[1]||0));
  let track=row(drawing,'qaTrack');track.dir='ltr';track.setAttribute('aria-label','نمایش در جست‌وجو به ترتیب تاریخ');
  let detail=el(drawing,'p','','qaDetail');detail.setAttribute('aria-live','polite');
  function selectDay(t){
   let v=q.series[t];detail.textContent=t+' • '+(v?fa(v[1])+' نمایش و '+fa(v[0])+' کلیک • '+d+' • Google Search Console':'داده موجود نیست • برای این روز ردیف کامل در منبع نداریم.')
  }
  for(let t of days){
   let v=q.series[t],b=btn(track,'',()=>selectDay(t),'qaBar'+(!v?' gap':''));b.title=t+' • '+(v?fa(v[1])+' نمایش':'داده موجود نیست');b.setAttribute('aria-label',b.title);let svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 10 100');svg.setAttribute('preserveAspectRatio','none');b.append(svg);let rect=document.createElementNS(svg.namespaceURI,'rect'),h=v?Math.max(1,Math.round(98*v[1]/mx)):0;Object.entries({x:1,y:100-h,width:8,height:h,rx:1,fill:'currentColor'}).forEach(([key,val])=>rect.setAttribute(key,val));svg.append(rect)
  }
  let label=line(drawing);small(label,'از '+days[0]+' تا '+days[k-1]+' • '+fa(days.filter(t=>q.series[t]).length)+' روز با داده');small(label,'بیشترین نمایش • '+(days.some(t=>q.series[t])?fa(Math.max(...days.map(t=>q.series[t]?.[1]||0))):'نامعلوم'));
  selectDay(days.filter(t=>q.series[t]).at(-1)||q.day);
  for(let a of controls.children)a.setAttribute('aria-pressed',String(Number(a.dataset.k)===k))
 }
 for(let k of [7,28,90])btn(controls,fa(k)+' روز',()=>plot(k),'soft').dataset.k=k;plot(chartDays);
 if(q.periods.length===2)for(let [f,t,click,imp]of q.periods)small(trend,f+' تا '+t+' • '+fa(click)+' کلیک از '+fa(imp)+' نمایش');
 else small(trend,'دو هفتهٔ کامل برای مقایسه در دسترس نیست.');
 let metrics=card(section,'شاخص‌ها در تاریخ واقعی منبع'),m=q.history,l=Object.keys(q.series).sort().at(-1),v=q.series[l];
 small(metrics,'ستون امروز تا پایان روز موقت است. برای مقایسهٔ بازه‌ها از هفته‌های کامل بالا استفاده کنید.');
 let rows=[['کلیک',t=>q.series[t]?.[0],l,'سرچ کنسول'],['نمایش',t=>q.series[t]?.[1],l,'سرچ کنسول'],['نرخ کلیک ٪',t=>q.series[t]?.[1]?q.series[t][0]*100/q.series[t][1]:null,l,'سرچ کنسول'],['صفحات خوانده‌شده',t=>m[t]?.catalog,date(m[q.day]?.catalogAt),'دیدبان'],['نیازمند بازبینی متن',t=>m[t]?.flagged,date(m[q.day]?.catalogAt),'دیدبان'],['رقبای در دسترس',t=>m[t]?.rivals,date(m[q.day]?.rivalsAt),'مدیر'],['عبارت‌های ثبت‌شده',t=>m[t]?.keywords,date(m[q.day]?.analysis),'تحلیل محلی'],...['ورودی ارگانیک','جایگاه روزانه','سرنخ معتبر','نرخ تبدیل','قرارداد و فروش'].map(a=>[a,()=>null,null,'بدون دادهٔ روزانه'])];
 table(metrics,['شاخص','دیروز','امروز','تغییر','۷ روز اخیر','آخرین داده','منبع'],rows,([name,get,latest,src],cs)=>{let a=get(qaDay(-1,q.day)),b=get(q.day);[name,fa(a),fa(b),a!=null&&b!=null&&old?fa(b-a):'—',Array.from({length:7},(_,i)=>fa(get(qaDay(i-6,q.day)))).join(' / '),latest||'—',src].forEach((value,i)=>el(cs[i],'span',value))});
 small(metrics,'— یعنی داده موجود نیست یا مقایسهٔ روزها معتبر نیست. '+(z.gsc?.position!=null?'میانگین جایگاه در بازهٔ '+z.gsc.start+' تا '+z.gsc.end+' برابر '+fa(z.gsc.position)+' بوده است.':''));
 let funnel=card(section,'مسیر مشتری');el(funnel,'p',d==='mytel.one'?'انتخاب محصول ← درخواست دمو ← دریافت درخواست ← سرنخ معتبر ← فروش':'خدمات یا کالا ← تماس یا استعلام ← دریافت درخواست ← قرارداد');small(funnel,'دادهٔ تفکیک‌شدهٔ کانال‌ها، تماس واقعی و ثبت در مقصد در دسترس نیست. آزمون رابط تا پیش از ارسال انجام می‌شود.');
 let qa=card(section,'سلامت ابزارها'),tools=row(qa,'buttons qaBtns'),list=row(qa,'qaTools');let options=[['all','همه'],['fail','خراب'],['partial','ناقص'],['missing','آزمون‌نشده یا قدیمی'],['blocked','دسترسی لازم'],['ok','سالم']];let f=select(tools,options,draw,qualityMode);f.setAttribute('aria-label','وضعیت آزمون');let search=field(tools,'جست‌وجو','search','نام یا شناسه');search.oninput=draw;
 let count=small(qa,'');
 function draw(){
  qualityMode=f.value;list.replaceChildren();let a=checks.filter(i=>(f.value==='all'||i.state===f.value||(f.value==='missing'&&['unknown','expired'].includes(i.state)))&&[i.id,i.name,i.proof].join(' ').toLowerCase().includes(search.value.trim().toLowerCase()));count.textContent=fa(a.length)+' مورد از '+fa(checks.length)+' • تاریخ انقضا با زمان اجرای بعدی فرق دارد.';
  table(list,['قابلیت','وضعیت','آخرین شاهد','نوبت بعدی','جزئیات'],a,(i,[name,status,t,n,ev])=>{el(name,'b',i.name);small(name,i.id);tag(status,i.label,i.state==='ok'?'ok':i.state==='fail'?'bad':'warn');el(t,'span',date(i.at));small(n,i.next>ts?date(i.next):'ثبت نشده');btn(ev,'شاهد',()=>{let m=modal(i.name);tag(m,i.label);el(m,'p',i.proof);small(m,'زمان ثبت • '+date(i.at)+' | معتبر تا • '+date(i.expires));if(i.url)link(m,'صفحهٔ بررسی‌شده ↗',i.url);small(m,'زمان سپری‌شده از بررسی • '+(i.at?fa(Math.floor((ts-i.at)/60))+' دقیقه':'نامعلوم'));if(i.state!=='ok')el(m,'p',i.fix||'پیش از پذیرش، آزمون مربوط را تکرار و شاهد تازه ثبت کنید.')},'soft')})
 }draw();
 let backlog=card(section,'فهرست مبنا و راه بازگشت');small(backlog,'هر ردیف را برای دیدن نشانی، شاهد، معیار پذیرش و راه بازگشت باز کنید. وزن ۳ برای موارد فوری، ۲ برای مهم و ۱ برای بهبود است.');
 for(let i of q.actions){let a=el(backlog,'details');el(a,'summary',i.id+' • '+i.name+' • '+i.status+' • وزن '+fa(i.weight));for(let v of [i.target,i.proof,i.fix,i.test,i.risk,'بازگشت • '+i.undo])el(a,'p',v)}
}


boot();setInterval(()=>{if(D&&view==='home'&&!dlg.open&&!document.hidden)refresh().catch(()=>{})},25000);


function briefs(){let a=P.briefs||[];if(!a.length)return;let k=card(main,'طرح‌های محتوای سایت • برای بازبینی');tag(k.head,fa(a.length)+' طرح','ok');for(let x of a){let l=row(k,'line item');let b=row(l,'');el(b,'b',x.title);urlCell(b,x.url);btn(l,'مشاهدهٔ طرح',()=>{let p=modal(x.title);small(p,'عنوان فعلی • '+x.current);el(p,'div',x.body,'bubble');el(p,'h3','کنترل پیش از انتشار');el(p,'p',x.verify);small(p,'اقدام پیشنهادی برای خواننده • '+x.cta);let g=row(p,'tags');x.terms.forEach(q=>tag(g,q));if(x.competitors.length)el(p,'h3','منابع مقایسه');for(let u of x.competitors){let t=row(p,'item');link(t,new URL(u).hostname,u)}btn(p,'دریافت طرح',()=>download(x,site+'-brief.json'),'soft')},'action')}}
function aiSearch(){title('جست‌وجوی هوش مصنوعی','دسترسی ربات، نمایش در گوگل و پیشنهاد برند سه شاخص جدا هستند.');let a=P.ai,s=D.health.sample,grid=row(main,'cards'),b=s?.pages||[];metric(grid,'eye','نمایش در قابلیت‌های گوگل',a?.impressions,a?'تا '+date(a.end,false):'دادهٔ معتبر نداریم');metric(grid,'click','کلیک ثبت‌شده',a?.clicks,'خروجی ویژگی‌های مولد','mint');metric(grid,'sites','دسترسی OAI-SearchBot',b.length?fa(b.filter(x=>x.bots['OAI-SearchBot']===true).length)+' از '+fa(b.length):'—','فقط نمونهٔ بررسی‌شده','sand');metric(grid,'rivals','اولین پیشنهاد',null,'پاسخ واقعی کافی نداریم','rose');
 let c=card(main,'اجازهٔ خزش در robots.txt');if(s)small(c,'زمان نمونه • '+date(s.epoch));table(c,['صفحه','HTTP','Googlebot','OAI-SearchBot'],b,(x,[p,h,g,o])=>{urlCell(p,'https://'+site+x.path);h.textContent=fa(x.status);for(let [n,e] of [['Googlebot',g],['OAI-SearchBot',o]])tag(e,x.bots[n]===true?'مجاز':x.bots[n]===false?'مسدود':'نامعلوم',x.bots[n]===true?'ok':'warn')})
 let t=card(main,'صفحات دیده‌شده در قابلیت‌های مولد گوگل');if(a)small(t,date(a.start,false)+' تا '+date(a.end,false));table(t,['نشانی','نمایش','کلیک'],a?.pages||[],(x,[u,i,k])=>{urlCell(u,x.url);i.textContent=fa(x.imp);k.textContent=fa(x.clicks)})
 notice(main,'این بخش از خروجی مستقل Generative AI Features سرچ کنسول استفاده می‌کند. فایل جدیدِ انگلیسی با نام استاندارد در پوشهٔ Downloads در نوبت تحلیل روزانه خوانده می‌شود. بدون دادهٔ واقعی، نرخ پیشنهاد ChatGPT و سایر موتورهای پاسخ‌گو گزارش نمی‌شود.','neutral')}


async function execution(){
 const chosen=site,container=main;
 title('صف رشد و Marketing','نتیجه آزمون‌ها، مانع‌ها و کارهای مستقل این سایت');
 const data=await request('execution');
 if(view!=='execution'||chosen!==site)return;
 const meta=card(container,'وضعیت صف');
 const labels={DONE:'تأییدشده',READY:'آماده',WAITING:'در انتظار',BLOCKED:'متوقف',PARTIAL:'ناقص',BROKEN:'خطا',UNKNOWN:'نامعلوم'};
 let group=row(meta,'cards queue-metrics');
 for(const k of ['DONE','READY','WAITING','BLOCKED','PARTIAL','BROKEN'])metric(group,'work',labels[k],data.counts[k]||0,'کار در این فضای کاری');
 small(meta,'آخرین گزارش '+date(data.at)+' • اتصال خارجی Marketing احراز نشده است.');
 const local=card(container,'بررسی‌های خودکار محلی');
 const auto=data.localActions||{counts:{},recent:[]};
 let autoStats=row(local,'cards queue-metrics');
 for(const [key,label] of [['done','بررسی ثبت‌شده'],['retry','در نوبت تکرار'],['dead','متوقف پس از خطا']])metric(autoStats,'work',label,auto.counts[key]||0,'فقط شواهد محلی');
 for(const entry of auto.recent){let r=row(local,'item');el(r,'b',entry.task);el(r,'p',entry.reason);small(r,entry.next);urlCell(r,entry.url);}
 const tasks=card(container,'اقدامات');
 const filter=el(tasks,'select');filter.setAttribute('aria-label','وضعیت کار');
 for(const [key,label] of [['all','تمام وضعیت‌ها'],...Object.entries(labels)])filter.add(new Option(label,key));
 let wrap=el(tasks,'div');
 function redraw(){
  wrap.replaceChildren();
  table(wrap,['شناسه','سایت','اولویت','کار','وضعیت','شاهد'],data.tasks.filter(x=>filter.value==='all'||x.state===filter.value),(x,td)=>{
   [x.id,x.site,'P'+x.priority,x.title,labels[x.state]||x.state,x.evidence].forEach((value,i)=>td[i].textContent=value);
  });
 }
 filter.onchange=redraw;redraw();
}
