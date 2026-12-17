import {flagVariants} from './flag-variants.js';
import {studyButton} from './progress.js';

export const names={native:'نام به خط کشور',language:'زبان رسمی یا اداری',sample:'نمونه نوشتار',capital:'پایتخت',currency:'واحد پول',cities:'شهرهای مهم',industry:'صنایع',exports:'صادرات',imports:'واردات'};
export const namesEn={native:'Native name',language:'Official or administrative language',sample:'Writing sample',capital:'Capital',currency:'Currency',cities:'Major cities',industry:'Industries',exports:'Exports',imports:'Imports'};
const regions={All:'همه قاره‌ها',Asia:'آسیا',Europe:'اروپا',Africa:'آفریقا','North America':'آمریکای شمالی','South America':'آمریکای جنوبی',Oceania:'اقیانوسیه'};
const paired=(fa,en)=>en?fa+' — '+en:fa;
const normalize=s=>String(s||'').normalize('NFKC').replace(/ي/g,'ی').replace(/ك/g,'ک').toLowerCase().trim();
const el=(tag,txt,cls)=>{let n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n};
const bilingual=(node,fa,en)=>{node.textContent='';node.classList.add('bilingual-name');let a=el('span',fa,'name-fa');a.lang='fa';a.dir='rtl';node.append(a);if(en){let b=el('bdi',en,'name-en');b.lang='en';b.dir='ltr';node.append(b)}return node};
const button=(txt,fn,cls='')=>{let b=el('button',txt,cls);b.type='button';b.onclick=fn;return b};
export const shuffle=(a)=>{a=[...a];for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
export function makeQuestion(pool,field='name',all=pool){let country=shuffle(pool)[0];if(!country)return null;return question(country,field,all)}
function question(country,field,all){const identity=c=>normalize(c[field+'_en']||c[field]);const seen=new Set([identity(country)]),values=[];for(const c of shuffle(all)){if(!c[field]||c[field]===country[field]||seen.has(identity(c)))continue;seen.add(identity(c));values.push(c[field]);if(values.length===3)break}return {country,field,options:shuffle([country[field],...values])}}
function pref(key,fallback){try{return localStorage.getItem('flags:'+key)||fallback}catch{return fallback}}
function save(key,value){try{localStorage.setItem('flags:'+key,value)}catch{}}
export class FlagsGame extends HTMLElement{
 async connectedCallback(){if(this.started)return;this.started=true;this.dir='rtl';this.textContent='در حال بارگذاری بازی…';try{this.base=new URL(this.getAttribute('base')||'./',import.meta.url);let [d,c]=await Promise.all(['api/countries','api/config'].map(async p=>{let r=await fetch(new URL(p,this.base));if(!r.ok)throw Error();return r.json()}));this.data=d;this.config=c;this.region='All';this.level='1';this.mode='learn';this.series=pref('series','premium')==='classic'?'classic':'premium';this.score=0;this.total=0;this.index=0;this.search='';this.quizLimit='all';this.render();document.dispatchEvent(new Event('flags-ready'))}catch{this.started=false;this.replaceChildren(el('p','داده‌ها بارگذاری نشدند.'),button('تلاش مجدد',()=>this.connectedCallback()))}}
 get pool(){return this.data.filter(c=>(this.region==='All'||c.continent===this.region)&&(this.mode==='learn'||(this.mode==='flag'?!!c.flag:!!c[this.mode]))&&(!this.search||this.mode!=='learn'||(this.data.some(x=>x.code.toLowerCase()===normalize(this.search))?c.code.toLowerCase()===normalize(this.search):[c.name,c.name_en,c.native,c.capital,c.capital_en,c.code].some(x=>normalize(x).includes(normalize(this.search))))))}
 select(label,values,current,fn){let l=el('label',label),s=el('select');for(let [k,v] of Object.entries(values)){let o=el('option',v);o.value=k;s.append(o)}s.value=current;s.onchange=()=>{fn(s.value);this.render()};l.append(s);return l}
 render(){this.replaceChildren();let top=el('section',undefined,'panel controls'),modes={learn:'فلش‌کارت',flag:'حدس کشور',...Object.fromEntries(this.config.levels[this.level].filter(f=>['capital','currency','language'].includes(f)).map(f=>[f,'حدس '+names[f]]))};if(!(this.mode in modes))this.mode='learn';top.append(this.select('قاره / Continent',Object.fromEntries(Object.entries(regions).map(([k,v])=>[k,paired(v,k==='All'?'All continents':k)])),this.region,v=>{this.region=v;this.index=0}),this.select('سطح / Level',{'1':'۱ | مقدماتی — Beginner','2':'۲ | متوسط — Intermediate','3':'۳ | پیشرفته — Advanced'},this.level,v=>this.level=v),this.select('حالت / Mode',Object.fromEntries(Object.entries(modes).map(([k,v])=>[k,paired(v,k==='learn'?'Flashcards':k==='flag'?'Guess country':'Guess '+namesEn[k])])),this.mode,v=>{this.mode=v;this.resetQuiz()}),this.select('طرح کارت / Card style',{premium:'مدرن — Modern',classic:'کلاسیک — Classic'},this.series,v=>{this.series=v;save('series',v)}));if(this.mode!=='learn'){let l=el('label','تعداد سؤال / Questions'),n=el('select');n.id='quiz-length';for(const [v,t] of [['all','همه / All'],['10','۱۰ / 10'],['20','۲۰ / 20']]){let o=el('option',t);o.value=v;n.append(o)}n.value=this.quizLimit||'all';n.onchange=()=>{if(this.total&&!confirm('آزمون جدید آغاز شود؟ / Start a new quiz?')){n.value=this.quizLimit||'all';return}this.quizLimit=n.value;this.resetQuiz();this.render()};l.append(n);top.append(l)}this.append(top);if(this.mode==='learn'){let filter=el('section',undefined,'panel country-search'),label=el('label','جستجوی کشور (فارسی یا انگلیسی)، نام بومی یا پایتخت'),input=el('input');input.type='search';input.value=this.search||'';input.placeholder='مثلاً ایران، Tokyo، GR';input.oninput=()=>{this.search=input.value;this.index=0;this.show()};label.append(input);filter.append(label);this.append(filter)}this.panel=el('section',undefined,'panel stage '+this.series);this.append(this.panel);this.show()}
 image(c,hidden=false){if(!c.flag){let empty=el('div','تصویر پرچم هنوز تأیید نشده است','flag-placeholder');return empty}let img=el('img');img.className='flag';img.src=new URL(c.flag,this.base);img.alt=hidden?'پرچم برای شناسایی':'پرچم '+c.name;img.decoding='async';return img}
 details(c){let p=el('section',undefined,'facts');p.append(bilingual(el('h2'),c.name,c.name_en));let table=el('table',undefined,'facts-table');let body=el('tbody');const rows=[['کشور','Country',c.name,c.name_en],['قاره','Continent',regions[c.continent],c.continent],...this.config.levels[this.level].map(f=>[names[f],namesEn[f],c[f],c[f+'_en']])];for(let [key,keyEn,value,valueEn] of rows){let tr=el('tr'),th=bilingual(el('th'),key,keyEn),td=bilingual(el('td'),value||'هنوز تکمیل نشده',value?(valueEn||'Translation pending'):'Not yet available');th.scope='row';td.dir='auto';tr.append(th,td);body.append(tr)}table.append(body);p.append(table,el('small','اطلاعات پایه از منابع ساختاریافته؛ بازبینی آموزشی و اطلاعات اقتصادی در حال تکمیل است.','muted'));if(c.cities_source&&this.config.levels[this.level].includes('cities')){let a=el('a','منبع شهرهای منتخب / Selected cities source');a.href=c.cities_source.replace('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/','https://github.com/nvkelso/natural-earth-vector/blob/');a.rel='noopener noreferrer';p.append(a)}const variants=flagVariants(c);if(variants)p.append(variants);if(c.flag_note)p.append(el('p',c.flag_note,'muted'));if(c.source){let a=el('a','منبع اطلاعات');a.href=c.source;a.target='_blank';a.rel='noopener noreferrer';p.append(el('div',undefined,'source-link'));p.lastChild.append(a)}return p}
 move(delta){this.index=(this.index+delta+this.pool.length)%this.pool.length;this.show()}
 resetQuiz(){this.quizDeck=null;this.quizKey=null;this.index=0;this.score=0;this.total=0}
 quizMove(delta,focus){const target=this.index+delta;if(target<0||target>=this.quizDeck.length)return;if(delta>0&&this.quizDeck[this.index].answer===null)return;this.index=target;this.show();const candidate=this.panel.querySelector('.quiz-side-arrow.'+focus);if(candidate&&!candidate.disabled)candidate.focus({preventScroll:true});else this.panel.querySelector('.options button:not(:disabled), .quiz-flip-button:not(:disabled)')?.focus({preventScroll:true})}
 show(){let p=this.panel;p.replaceChildren();let pool=this.pool;if(!pool.length){p.append(el('p','کشوری با این فیلتر یافت نشد.'));return}if(this.mode==='learn'){this.index%=pool.length;this.flash(pool[this.index]);return}
 const key=[this.mode,this.region,this.level,this.quizLimit||'all'].join('|');if(this.quizKey!==key||!this.quizDeck){this.resetQuiz();this.quizKey=key;const field=this.mode==='flag'?'name':this.mode;const source=this.mode==='flag'?this.data.filter(x=>x.flag):this.data;const chosen=this.quizLimit==='10'||this.quizLimit==='20'?shuffle(pool).slice(0,Number(this.quizLimit)):pool;this.quizDeck=chosen.map(c=>({q:question(c,field,source),answer:null}))}const state=this.quizDeck[this.index];this.quiz(state.q,state)}
 flash(c){let p=this.panel;const count=el('p',(this.index+1).toLocaleString('fa')+' از '+this.pool.length.toLocaleString('fa')+' کشور','counter');count.setAttribute('aria-live','polite');p.append(count);let rail=el('div',undefined,'card-rail'),shell=el('div',undefined,'flip-shell'),inner=el('div',undefined,'flip-inner'),front=el('div',undefined,'face front'),back=el('div',undefined,'face back');let flip=button('↻ نمایش اطلاعات',()=>toggle(),'flip-button primary');flip.setAttribute('aria-pressed','false');let picture=button('',()=>toggle(),'picture');picture.setAttribute('aria-label','نمایش اطلاعات کشور');picture.append(this.image(c,true));front.append(el('small','پرچم را شناسایی کن','eyebrow'),picture,el('p','برای مشاهده اطلاعات، کارت را برگردان.','muted'));back.append(this.details(c),studyButton(c.code));back.inert=true;back.setAttribute('aria-hidden','true');inner.append(front,back);shell.append(inner);
 let prev=button('',()=>this.move(-1),'side prev'),next=button('',()=>this.move(1),'side next');prev.append(el('span','›','arrow-icon'));next.append(el('span','‹','arrow-icon'));prev.setAttribute('aria-label','کارت قبلی');next.setAttribute('aria-label','کارت بعدی');prev.disabled=next.disabled=this.pool.length<2;rail.append(prev,shell,next);let nav=el('div',undefined,'card-nav');let pb=button('قبلی',()=>this.move(-1)),nb=button('بعدی',()=>this.move(1));pb.disabled=nb.disabled=this.pool.length<2;nav.append(pb,flip,nb);p.append(rail,nav);let revealed=false;
 function toggle(){revealed=!revealed;inner.classList.toggle('revealed',revealed);front.inert=revealed;back.inert=!revealed;front.setAttribute('aria-hidden',String(revealed));back.setAttribute('aria-hidden',String(!revealed));flip.setAttribute('aria-pressed',String(revealed));flip.textContent=revealed?'↻ نمایش پرچم':'↻ نمایش اطلاعات';if(revealed&&front.contains(document.activeElement))flip.focus()}
 back.onclick=e=>{if(!e.target.closest('button,a,input')&&!window.getSelection()?.toString())toggle()};this.preload()}
 preload(){if(this.pool.length>1){let next=this.pool[(this.index+1)%this.pool.length];if(next.flag){let img=new Image();img.src=new URL(next.flag,this.base)}}}
 quiz(q,state){
  const p=this.panel,c=q.country,count=this.quizDeck.length;
  const layout=el('div',undefined,'quiz-layout'),visual=el('section',undefined,'quiz-visual-col'),side=el('section',undefined,'quiz-options-col');
  visual.setAttribute('aria-label','کارت سؤال');side.setAttribute('aria-label','سؤال و پاسخ‌ها');
  const rail=el('div',undefined,'card-rail quiz-card-rail'),shell=el('div',undefined,'flip-shell quiz-shell'),inner=el('div',undefined,'flip-inner'),front=el('div',undefined,'face front'),back=el('div',undefined,'face back');
  const position=el('p','سؤال '+(this.index+1).toLocaleString('fa')+' از '+count.toLocaleString('fa'),'quiz-position');position.setAttribute('aria-live','polite');
  const progress=el('progress',undefined,'quiz-progress');progress.max=count;progress.value=this.total;progress.setAttribute('aria-label','تعداد پاسخ‌های ثبت‌شده');
  const score=el('p','امتیاز: '+this.score+' / '+this.total,'counter');score.setAttribute('aria-live','polite');
  const title=el('h2',this.mode==='flag'?'این پرچم متعلق به کدام کشور است؟':names[q.field]+' کشور '+c.name+' چیست؟');
  bilingual(title,title.textContent,this.mode==='flag'?'Which country does this flag belong to?':'What is the '+namesEn[q.field].toLowerCase()+' of '+c.name_en+'?');
  const hint=el('p','پس از انتخاب پاسخ، کارت برمی‌گردد.','muted quiz-caption');
  const opts=el('div',undefined,'options quiz-options-grid'),status=el('p',undefined,'feedback quiz-feedback');status.setAttribute('role','status');
  const prev=button('',()=>this.quizMove(-1,'prev'),'side prev quiz-side-arrow'),next=button('',()=>this.quizMove(1,'next'),'side next quiz-side-arrow');
  prev.append(el('span','›','arrow-icon'));next.append(el('span','‹','arrow-icon'));
  prev.setAttribute('aria-label','کارت سؤال قبلی');next.setAttribute('aria-label','کارت سؤال بعدی');
  const prevBtn=button('سؤال قبلی',()=>this.quizMove(-1,'prev'),'quiz-prev-button'),nextBtn=button('سؤال بعدی',()=>this.quizMove(1,'next'),'primary quiz-next-button');
  const flip=button('↻ نمایش اطلاعات',()=>setReveal(!revealed),'flip-button quiz-flip-button');
  flip.setAttribute('aria-pressed','false');
  let revealed=false,answer=state.answer;
  front.append(el('small','پرچم کشور','eyebrow'),this.image(c,true));
  // Do not insert the answer into the back face until a choice is committed.
  back.inert=true;back.setAttribute('aria-hidden','true');
  inner.append(front,back);shell.append(inner);rail.append(prev,shell,next);visual.append(position,rail,flip,hint);
  const nav=el('div',undefined,'quiz-bottom-nav');nav.append(prevBtn,nextBtn);
  const restart=button('شروع مجدد آزمون',()=>{if(this.total&&!confirm('امتیاز و پاسخ‌های این آزمون پاک شود؟'))return;this.resetQuiz();this.show()},'quiz-restart');
  side.append(score,progress,title,opts,status,nav,restart);
  const toolbar=el('div',undefined,'quiz-layout-toolbar');
  let swapped=pref('quiz-columns','flag-right')==='flag-left';
  const swap=button('⇄ جابه‌جایی ستون‌ها',()=>{swapped=!swapped;save('quiz-columns',swapped?'flag-left':'flag-right');applyOrder()},'quiz-swap-button');
  const layoutStatus=el('small',undefined,'quiz-layout-status muted');layoutStatus.setAttribute('aria-live','polite');
  swap.setAttribute('aria-label','جابه‌جایی ستون‌ها');swap.title='تغییر جای کارت و گزینه‌ها';
  function applyOrder(){
    // Move existing nodes; never recreate a question or reset its reveal/score.
    layout.classList.toggle('swapped',swapped);
    if(swapped)layout.append(side,visual);else layout.append(visual,side);
    swap.setAttribute('aria-pressed',String(swapped));
    layoutStatus.textContent=swapped?'گزینه‌ها در اولویت نمایش':'پرچم در اولویت نمایش';
  }
  toolbar.append(swap,layoutStatus);p.append(toolbar,layout);applyOrder();
  function setReveal(value){
    if(state.answer===null)return;
    if(value&&!back.childElementCount)back.append(this.details(c));
    revealed=value;inner.classList.toggle('revealed',value);front.inert=value;back.inert=!value;front.setAttribute('aria-hidden',String(value));back.setAttribute('aria-hidden',String(!value));flip.setAttribute('aria-pressed',String(value));flip.textContent=value?'↻ نمایش پرچم':'↻ نمایش اطلاعات';
  }
  setReveal=setReveal.bind(this);
  const refresh=()=>{
    const done=state.answer!==null;
    prev.disabled=prevBtn.disabled=this.index===0;
    next.disabled=nextBtn.disabled=!done||this.index===count-1;
    flip.disabled=!done;
    score.textContent='امتیاز: '+this.score+' / '+this.total;progress.value=this.total;
    for(const b of opts.children){b.disabled=done;if(done&&b.dataset.answer===c[q.field])b.classList.add('correct');if(done&&b.dataset.answer===state.answer&&state.answer!==c[q.field])b.classList.add('wrong')}
    if(done){status.textContent=state.answer===c[q.field]?'✓ آفرین! پاسخ درست است.':'پاسخ درست: '+c[q.field]+(c[q.field+'_en']?' — '+c[q.field+'_en']:'');hint.textContent='برای مرور پرچم و اطلاعات، از دکمه چرخش کارت استفاده کنید.';if(this.total===count)status.textContent+=' · آزمون کامل شد.'}
    else status.textContent='یک گزینه را انتخاب کنید.';
  };
  for(const o of q.options){let b=button(o,()=>{
    if(state.answer!==null)return;
    state.answer=o;this.total++;const correct=o===c[q.field];if(correct)this.score++;
    refresh();setReveal(true);flip.focus({preventScroll:true});
    this.dispatchEvent(new CustomEvent('flags-answer',{detail:{country:c.code,field:q.field,correct,score:this.score,total:this.total},bubbles:true}));
  });b.dataset.answer=o;const match=o===c[q.field]?c:this.data.find(x=>x[q.field]===o);bilingual(b,o,match?.[q.field+'_en']||'Translation pending');opts.append(b)}
  refresh();if(answer!==null)setReveal(true);this.preload();
 }

}
if(!customElements.get('flags-game'))customElements.define('flags-game',FlagsGame);
