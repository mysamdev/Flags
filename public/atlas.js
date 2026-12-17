import {practiceHistory,recordPractice} from './atlas-practice.js';
import {setupProfile} from './atlas-profile.js';
import {setupTV} from './atlas-tv.js';
import {bookmarks,toggleBookmark} from './atlas-review.js';
import {normalizeSearch,rankSearch,attachResultKeys} from './atlas-navigation.js';
import {illustration,decorativeScene} from './atlas-art.js';
import {categories,geographyReady,geographyOverlay,locationOf} from './geography.js';
import {flagVariants} from './flag-variants.js';
import {studied,toggleStudy} from './progress.js';
import {createGlobe} from './globe.js';
// Independent, offline atlas controller; no map SDK or external requests.
const atlas=document.querySelector('.atlas');
if(atlas){
 const $=s=>atlas.querySelector(s), svg=$('.atlas-map'),world=$('.atlas-world'),stage=$('.atlas-stage');
 const paths=[...atlas.querySelectorAll('.atlas-country')],regions=[...atlas.querySelectorAll('.atlas-region')],legend=[...atlas.querySelectorAll('.atlas-legend button')];
 const info=$('#atlas-info'),tooltip=$('#atlas-tooltip'),search=$('#atlas-search'),results=$('#atlas-results'),filter=$('#atlas-filter'),mode=$('#atlas-mode');
 let globe=null,view='flat',activity='explore',paint={},quiz=null,data=[],scale=1,x=0,y=0,active=null,selected=null,dragged=false,gesture=null,expanded=false;
 const pointers=new Map(),W=920,H=470;const overlay=geographyOverlay(world);const flatProjection=globalThis.d3?.geoEquirectangular().scale(450/Math.PI).translate([460,235]).precision(.5);
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 const norm=s=>String(s||'').normalize('NFKC').replace(/ي/g,'ی').replace(/ك/g,'ک').toLowerCase().trim();
 const local=(cx,cy)=>{const p=svg.createSVGPoint();p.x=cx;p.y=cy;return p.matrixTransform(svg.getScreenCTM().inverse())};
 function draw(){x=clamp(x,W*(1-scale),0);y=clamp(y,H*(1-scale),0);world.setAttribute('transform','translate('+x+' '+y+') scale('+scale+')');$('#atlas-zoom').textContent=Math.round(scale*100)+'%';$('#atlas-minus').disabled=scale<=1;$('#atlas-plus').disabled=scale>=12;if(flatProjection)overlay.render(flatProjection,undefined,scale,true);}
 function zoom(k,p={x:W/2,y:H/2}){let n=clamp(scale*k,1,12),r=n/scale;x=p.x-(p.x-x)*r;y=p.y-(p.y-y)*r;scale=n;draw()}
 function reset(){scale=1;x=y=0;draw()}
 function fit(nodes){if(!nodes.length)return;let b=nodes.map(n=>n.getBBox());let l=Math.min(...b.map(v=>v.x)),t=Math.min(...b.map(v=>v.y)),r=Math.max(...b.map(v=>v.x+v.width)),d=Math.max(...b.map(v=>v.y+v.height));scale=clamp(Math.min(W/Math.max(1,r-l),H/Math.max(1,d-t))*.78,1,12);x=W/2-(l+r)/2*scale;y=H/2-(t+d)/2*scale;draw()}
 const regionName=r=>regions.find(n=>n.dataset.continent===r)?.dataset.fa||r;
 function showHover(n,cx,cy){if(['quiz','geoquiz'].includes(activity)){tooltip.hidden=true;paths.forEach(p=>p.classList.remove('is-active'));legend.forEach(b=>b.classList.remove('is-active'));return}active=n;const reg=n?.dataset.continent;paths.forEach(p=>p.classList.toggle('is-active',!!n&&(mode.value==='continent'?p.dataset.continent===reg:p===n)));legend.forEach(b=>b.classList.toggle('is-active',!!n&&b.dataset.continent===reg));tooltip.hidden=!n;if(!n)return;$('#atlas-fa').textContent=mode.value==='continent'?regionName(reg):n.dataset.fa;$('#atlas-en').textContent=mode.value==='continent'?reg:n.dataset.en;if(cx!==undefined){const b=stage.getBoundingClientRect();tooltip.style.left=clamp(cx-b.left+12,4,Math.max(4,b.width-tooltip.offsetWidth-5))+'px';tooltip.style.top=clamp(cy-b.top+12,4,Math.max(4,b.height-tooltip.offsetHeight-5))+'px';}else{tooltip.style.left='10px';tooltip.style.top='10px'}}
 function renderFilter(){paths.forEach(p=>p.classList.toggle('is-muted',filter.value!=='All'&&p.dataset.continent!==filter.value));legend.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.continent===filter.value)))}
 function setFilter(v){if(activity==='geoquiz'||(activity==='quiz'&&quiz&&!quiz.done))return;filter.value=v;renderFilter();showHover(null);if(view==='globe'){globe.setFilter(v)}else if(v==='All')reset();else fit(paths.filter(p=>p.dataset.continent===v))}
 function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n}
 function pick(p,inspect=false){if(!p||activity==='geoquiz')return;if(!inspect&&activity==='paint'){applyPaint(p);return}if(!inspect&&activity==='quiz'){answerQuiz(p);return}if(mode.value==='continent'){setFilter(p.dataset.continent);return}
  selected=p;paths.forEach(n=>n.classList.toggle('is-selected',n===p));const c=data.find(r=>r.code===p.dataset.code);
  $('#atlas-country-title').textContent=p.dataset.fa+' — '+p.dataset.en;const box=$('#atlas-facts');box.replaceChildren();
  if(c?.flag){const im=node('img');im.src=new URL(c.flag,location.href);im.alt=c.name+' — '+c.name_en;im.className='atlas-mini-flag';box.append(im)}
  const fields=[['قاره / Continent',regionName(p.dataset.continent),p.dataset.continent],...([['پایتخت / Capital','capital'],['واحد پول / Currency','currency'],['زبان / Language','language'],['شهرها / Cities','cities'],['صنایع / Industries','industry'],['صادرات / Exports','exports'],['واردات / Imports','imports']].map(([l,k])=>[l,c?.[k],c?.[k+'_en']]))];
  const dl=node('dl');for(const [l,fa,en] of fields){const dt=node('dt',l),dd=node('dd'),a=node('span',fa||'هنوز تکمیل نشده'),b=node('bdi',en||'Not yet available');b.dir='ltr';b.lang='en';dd.append(a,b);dl.append(dt,dd)}box.append(dl);if(c){const fields=['capital','currency','language','native','sample','cities','industry','exports','imports'];box.append(node('p','تکمیل فیلدها / Fields available: '+fields.filter(k=>c[k]&&c[k+'_en']).length+' / '+fields.length+' · داده پیش‌نویس / Draft facts'));if(c.cities_source){const a=node('a','منبع شهرهای منتخب / Selected cities source');a.href=c.cities_source.replace('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/','https://github.com/nvkelso/natural-earth-vector/blob/');a.rel='noopener noreferrer';box.append(a)}}const variants=flagVariants(c);if(variants)box.append(variants);if(c?.flag_note)box.append(node('p',c.flag_note));info.hidden=false;$('#atlas-learn').hidden=!c||!document.querySelector('flags-game');$('#atlas-study').hidden=!c;$('#atlas-bookmark').hidden=!c;renderReview();renderStudy();showHover(p);
 }
 function close(){globe?.clear();info.hidden=true;selected=null;paths.forEach(n=>n.classList.remove('is-selected'));showHover(null)}
 svg.addEventListener('pointerover',e=>{if(e.pointerType==='mouse'&&!gesture){const p=e.target.closest('.atlas-country');if(p)showHover(p,e.clientX,e.clientY)}});
 svg.addEventListener('pointerleave',()=>{if(!gesture)showHover(null)});
 function snapshot(){const ps=[...pointers.values()];if(ps.length===1){const p=ps[0];gesture={x,y,scale,cx:p.cx,cy:p.cy,origin:p.origin}}else if(ps.length>=2){const [a,b]=ps;gesture={x,y,scale,cx:(a.cx+b.cx)/2,cy:(a.cy+b.cy)/2,d:Math.max(1,Math.hypot(a.cx-b.cx,a.cy-b.cy))};dragged=true}}
 svg.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;if(!pointers.size)dragged=false;pointers.set(e.pointerId,{cx:e.clientX,cy:e.clientY,origin:e.target.closest('.atlas-country'),geo:e.target.closest('[data-geography]')?.dataset.geography});svg.setPointerCapture(e.pointerId);snapshot()});
 svg.addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId)){if(e.pointerType==='mouse')showHover(e.target.closest('.atlas-country'),e.clientX,e.clientY);return}const old=pointers.get(e.pointerId);pointers.set(e.pointerId,{...old,cx:e.clientX,cy:e.clientY});const ps=[...pointers.values()];if(!gesture)return;let cx=ps[0].cx,cy=ps[0].cy,k=1;if(ps.length>=2){cx=(ps[0].cx+ps[1].cx)/2;cy=(ps[0].cy+ps[1].cy)/2;k=Math.hypot(ps[0].cx-ps[1].cx,ps[0].cy-ps[1].cy)/gesture.d}if(Math.hypot(cx-gesture.cx,cy-gesture.cy)>5||ps.length>=2)dragged=true;if(!dragged)return;showHover(null);const a=local(gesture.cx,gesture.cy),b=local(cx,cy);scale=clamp(gesture.scale*k,1,12);let r=scale/gesture.scale;x=b.x-(a.x-gesture.x)*r;y=b.y-(a.y-gesture.y)*r;draw()});
 function end(e,cancel=false){const p=pointers.get(e.pointerId);if(!p)return;pointers.delete(e.pointerId);if(!cancel&&!dragged&&!pointers.size){if(p.geo&&activity==='explore')selectGeo(p.geo,false);else pick(p.origin)}if(pointers.size)snapshot();else gesture=null}
 svg.addEventListener('pointerup',e=>end(e));svg.addEventListener('pointercancel',e=>end(e,true));svg.addEventListener('lostpointercapture',e=>end(e,true));
 svg.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-150,150)*.0025),local(e.clientX,e.clientY))},{passive:false});
 svg.addEventListener('dblclick',e=>zoom(1.7,local(e.clientX,e.clientY)));
 $('#atlas-plus').onclick=()=>view==='globe'?globe.changeZoom(1.4):zoom(1.4);$('#atlas-minus').onclick=()=>view==='globe'?globe.changeZoom(1/1.4):zoom(1/1.4);$('#atlas-reset').onclick=()=>{if(activity==='geoquiz'){focusGeoQuiz();return}if(activity==='quiz'&&quiz&&!quiz.done){globe?.reset();reset();return}filter.value='All';search.value='';results.hidden=true;renderFilter();reset();globe?.reset();globe?.setFilter('All');close()};
 $('#atlas-expand').onclick=()=>{expanded=!expanded;atlas.classList.toggle('atlas-expanded',expanded);$('#atlas-expand').setAttribute('aria-pressed',String(expanded));$('#atlas-expand').textContent=expanded?'⛶ بازگشت / Exit':'⛶ بزرگ‌نمایی صفحه'};
 $('#atlas-close').onclick=close;filter.onchange=()=>setFilter(filter.value);mode.onchange=()=>{globe?.setMode(mode.value);close();showHover(null)};
 legend.forEach(b=>{b.onclick=()=>setFilter(filter.value===b.dataset.continent?'All':b.dataset.continent)});
 search.oninput=()=>{const q=normalizeSearch(search.value);results.replaceChildren();results.hidden=!q;if(!q)return;let matches=paths.map(p=>{const c=data.find(r=>r.code===p.dataset.code);return {p,rank:rankSearch(q,[p.dataset.fa,p.dataset.en,p.dataset.code,c?.capital,c?.capital_en,c?.native])}}).filter(x=>x.rank>=0).sort((a,b)=>a.rank-b.rank).slice(0,12);for(const {p} of matches){const b=node('button',p.dataset.fa+' — '+p.dataset.en);b.type='button';b.onclick=()=>{mode.value='country';filter.value='All';renderFilter();globe?.setMode('country');globe?.setFilter('All');if(view==='globe')globe.focus(p.dataset);else fit([p]);pick(p,true);results.hidden=true;search.value=p.dataset.fa;search.focus()};results.append(b)}if(!matches.length)results.append(node('p','کشوری یافت نشد / No matches'))};
 attachResultKeys(search,results);
 $('#atlas-learn').onclick=()=>{const g=document.querySelector('flags-game');if(g&&selected?.dataset.code){document.dispatchEvent(new CustomEvent('flags-open-country',{detail:{code:selected.dataset.code}}))}};
 atlas.addEventListener('keydown',e=>{if(e.key==='Escape'){results.hidden=true;close();if(expanded)$('#atlas-expand').click()}});
 paths[0].setAttribute('tabindex','0');
 svg.addEventListener('keydown',e=>{const p=e.target.closest('.atlas-country');if(!p)return;if(e.key==='Enter'||e.key===' '){e.preventDefault();pick(p);return}if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();const n=paths[(paths.indexOf(p)+(e.key==='ArrowRight'?1:-1)+paths.length)%paths.length];p.setAttribute('tabindex','-1');n.setAttribute('tabindex','0');n.focus();showHover(n)}});
 svg.addEventListener('focusin',e=>{const p=e.target.closest('.atlas-country');if(p)showHover(p)});
 stage.tabIndex=0;stage.setAttribute('aria-label','Map navigation: arrow keys pan, plus and minus zoom');
 stage.addEventListener('keydown',e=>{if(e.target!==stage||view==='globe')return;const d=40;switch(e.key){case '+':case '=':zoom(1.4);break;case '-':zoom(1/1.4);break;case 'ArrowLeft':x+=d;break;case 'ArrowRight':x-=d;break;case 'ArrowUp':y+=d;break;case 'ArrowDown':y-=d;break;default:return}e.preventDefault();draw()});
 fetch(atlas.dataset.source||'./api/countries').then(r=>{if(!r.ok)throw Error();return r.json()}).then(r=>{data=r;if(selected&&activity==='explore')pick(selected,true)}).catch(()=>{});
 function flatPath(p){return paths.find(n=>p?.code?n.dataset.code===p.code:n.dataset.en===p?.en)}
 const viewSelect=$('#atlas-view'),styleSelect=$('#atlas-style');
 try{
 globe=createGlobe(stage,{geography:id=>selectGeo(id,false),zoom:z=>{if(view!=='globe')return;$('#atlas-zoom').textContent=Math.round(z*100)+'%';$('#atlas-minus').disabled=z<=1;$('#atlas-plus').disabled=z>=6},hover:(p,x,y)=>{if(view==='globe')showHover(flatPath(p),x,y)},pick:p=>{const target=flatPath(p);if(target){if(activity==='explore'&&mode.value==='continent')setFilter(p.continent);else pick(target)}}});
 globe.ready.catch(()=>{viewSelect.value='flat';switchView('flat');viewSelect.querySelector('[value=globe]').disabled=true;$('#atlas-globe-status').textContent='کره زمین در دسترس نیست / Globe unavailable'});
 }catch{viewSelect.querySelector('[value=globe]').disabled=true;$('#atlas-globe-status').textContent='کره زمین در دسترس نیست / Globe unavailable'}
 function switchView(v){view=v==='globe'&&globe?'globe':'flat';viewSelect.value=view;svg.toggleAttribute('hidden',view==='globe');stage.classList.toggle('is-globe',view==='globe');globe?.enable(view==='globe');showHover(null);if(view==='globe'){globe.setMode(mode.value);globe.setFilter(filter.value);if(selected)globe.focus(selected.dataset)}else draw();if(activity==='geoquiz')focusGeoQuiz();try{localStorage.setItem('flags:atlas-view',view)}catch{}}
 viewSelect.onchange=()=>switchView(viewSelect.value);
 styleSelect.onchange=()=>{atlas.dataset.mapStyle=styleSelect.value;globe?.setStyle(styleSelect.value);try{localStorage.setItem('flags:atlas-style',styleSelect.value)}catch{}};
 $('#atlas-grid').onchange=e=>globe?.setGrid(e.target.checked);
 let saved='globe';try{saved=localStorage.getItem('flags:atlas-view')||'globe';styleSelect.value=localStorage.getItem('flags:atlas-style')||'color'}catch{}
 if(!['color','classic','night'].includes(styleSelect.value))styleSelect.value='color';styleSelect.onchange();
 const activitySelect=$('#atlas-activity'),paintTools=$('#atlas-paint-tools'),quizTools=$('#atlas-quiz-tools'),quizPrompt=$('#atlas-quiz-prompt'),quizScore=$('#atlas-quiz-score'),quizNext=$('#atlas-quiz-next'),quizResult=$('#atlas-quiz-result'),color=$('#atlas-paint-color');
 const readMap=k=>{try{let v=JSON.parse(localStorage.getItem(k)||'{}');return v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).filter(([id,c])=>/^[A-Z]{2}$/.test(id)&&/^#[0-9a-f]{6}$/i.test(c))):{}}catch{return {}}};
 paint=readMap('flags:atlas-paint');
 function renderPaint(){for(const p of paths){const c=paint[p.dataset.code];p.classList.toggle('is-painted',!!c);if(c)p.style.setProperty('--paint',c);else p.style.removeProperty('--paint')}globe?.setPaint(paint);$('#atlas-painted-count').textContent=Object.keys(paint).length+' کشور / countries'}
 function applyPaint(p){if(!p.dataset.code)return;let code=p.dataset.code;if(paint[code]===color.value)delete paint[code];else paint[code]=color.value;try{localStorage.setItem('flags:atlas-paint',JSON.stringify(paint))}catch{}renderPaint();showHover(p)}
 $('#atlas-paint-clear').onclick=()=>{if(!Object.keys(paint).length||confirm('رنگ همه کشورها پاک شود؟ / Clear all colors?')){paint={};try{localStorage.removeItem('flags:atlas-paint')}catch{}renderPaint()}};
 $('#atlas-paint-export').onclick=()=>{const blob=new Blob([JSON.stringify({version:1,colors:paint},null,2)],{type:'application/json'}),url=URL.createObjectURL(blob),a=node('a');a.href=url;a.download='atlas-colors.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
 function startQuiz(){const pool=paths.filter(p=>p.dataset.code&&(filter.value==='All'||p.dataset.continent===filter.value));if(!pool.length){quizPrompt.textContent='کشوری در این محدوده نیست / No countries';return}const deck=[...new Map(pool.map(p=>[p.dataset.code,p])).values()];for(let i=deck.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[deck[i],deck[j]]=[deck[j],deck[i]]}quiz={deck:deck.slice(0,10),index:0,correct:0,answered:0,done:false};showQuestion()}
 function showQuestion(){close();const p=quiz.deck[quiz.index];quiz.done=false;quizPrompt.textContent='روی نقشه پیدا کن: '+p.dataset.fa+' — Find '+p.dataset.en;quizScore.textContent=quiz.correct+' / '+quiz.answered+' · '+(quiz.index+1)+' / '+quiz.deck.length;quizResult.textContent='';quizNext.disabled=true;paths.forEach(p=>p.classList.remove('quiz-target','quiz-wrong'));globe?.setQuiz(null,null)}
 function answerQuiz(p){if(!quiz||quiz.done||!p.dataset.code)return;quiz.done=true;quiz.answered++;const target=quiz.deck[quiz.index],correct=p.dataset.code===target.dataset.code;if(correct)quiz.correct++;recordPractice(target.dataset.code,correct);quizScore.textContent=quiz.correct+' / '+quiz.answered+' · '+(quiz.index+1)+' / '+quiz.deck.length;quizResult.textContent=(correct?'✓ درست / Correct: ':'پاسخ درست / Correct answer: ')+target.dataset.fa+' — '+target.dataset.en;paths.forEach(q=>{q.classList.toggle('quiz-target',q.dataset.code===target.dataset.code);q.classList.toggle('quiz-wrong',!correct&&q.dataset.code===p.dataset.code)});globe?.setQuiz(target.dataset.code,correct?null:p.dataset.code);quizNext.disabled=false;quizNext.textContent=quiz.index===quiz.deck.length-1?'شروع دوباره / Restart':'بعدی / Next'}
 quizNext.onclick=()=>{if(!quiz?.done)return;if(quiz.index===quiz.deck.length-1)startQuiz();else{quiz.index++;showQuestion()}};
 function changeActivity(){activity=activitySelect.value;profile.setEnabled(activity==='explore');syncArt();renderReview();syncGeography();globe?.setActivity(activity);atlas.dataset.activity=activity;close();paintTools.hidden=activity!=='paint';quizTools.hidden=activity!=='quiz';search.disabled=['quiz','geoquiz'].includes(activity);results.hidden=true;mode.disabled=activity!=='explore';filter.disabled=['quiz','geoquiz'].includes(activity);legend.forEach(b=>b.disabled=['quiz','geoquiz'].includes(activity));paths.forEach(p=>p.classList.remove('quiz-target','quiz-wrong'));globe?.setQuiz(null,null);if(activity!=='explore'){mode.value='country';globe?.setMode('country')}if(activity==='quiz')startQuiz();else quiz=null;changeGeoQuiz()}
 activitySelect.onchange=changeActivity;
 function renderStudy(){const saved=studied(),valid=new Set(paths.map(p=>p.dataset.code).filter(Boolean)),done=new Set([...saved].filter(c=>valid.has(c)));for(const p of paths)p.classList.toggle('is-studied',done.has(p.dataset.code));globe?.setStudied(done);$('#atlas-study-count').textContent=done.size+' / '+valid.size+' · '+Math.round(100*done.size/valid.size)+'%';$('#atlas-study-progress').max=valid.size;$('#atlas-study-progress').value=done.size;const yes=done.has(selected?.dataset.code);$('#atlas-study').textContent=yes?'✓ مطالعه شد / Studied':'ثبت مطالعه / Mark studied';$('#atlas-study').setAttribute('aria-pressed',String(yes))}
 $('#atlas-study').onclick=()=>{if(selected?.dataset.code)toggleStudy(selected.dataset.code)};
 window.addEventListener('flags-study-change',renderStudy);window.addEventListener('storage',e=>{if(e.key==='flags:studied')renderStudy()});
 globe?.ready.then(()=>{renderPaint();renderStudy()}).catch(()=>{});
 const geoSearch=$('#atlas-feature-search');const geoPanel=$('#atlas-geography'),geoSelect=$('#atlas-geo-select'),geoDetails=$('#atlas-geo-details'),geoToggles=[...geoPanel.querySelectorAll('input[type=checkbox]')];
 let geographicFeatures=[],geoSelected='';
 let layerPrefs=[];try{const v=JSON.parse(localStorage.getItem('flags:geo-layers')||'[]');if(Array.isArray(v))layerPrefs=v.filter(k=>Object.hasOwn(categories,k))}catch{}
 geoToggles.forEach(n=>{n.checked=layerPrefs.includes(n.value);n.onchange=()=>{syncGeography();try{localStorage.setItem('flags:geo-layers',JSON.stringify(geoToggles.filter(n=>n.checked).map(n=>n.value)))}catch{}}});
 function syncGeography(){
  const keys=geoToggles.filter(n=>n.checked).map(n=>n.value),enabled=activity==='explore';
  geoPanel.disabled=!enabled;geoDetails.hidden=!enabled||!geoSelected;
  overlay.setEnabled(enabled);overlay.setLayers(keys);globe?.setGeographyEnabled(enabled);globe?.setLayers(keys);
  const prev=geoSelect.value;geoSelect.replaceChildren(new Option('انتخاب عارضه / Select feature',''));
  for(const f of geographicFeatures.filter(f=>keys.includes(f.properties.kind)&&(!geoSearch.value.trim()||rankSearch(geoSearch.value,[f.properties.fa,f.properties.en])>=0)).sort((a,b)=>a.properties.en.localeCompare(b.properties.en))){geoSelect.add(new Option(f.properties.fa+' — '+f.properties.en,f.id))}
  if([...geoSelect.options].some(o=>o.value===prev))geoSelect.value=prev;else{geoSelected='';geoDetails.hidden=true;overlay.setSelected('');globe?.selectGeography('')}
  if(flatProjection)overlay.render(flatProjection,undefined,scale,true)
 }
 function selectGeo(id,focus=true){
  if(activity!=='explore')return;const f=geographicFeatures.find(f=>f.id===id);if(!f)return;
  geoSelected=id;geoSelect.value=id;overlay.setSelected(id);globe?.selectGeography(id);geoDetails.replaceChildren();
  const p=f.properties,center=locationOf(f),title=node('strong',p.fa+' — '+p.en),desc=node('p',categories[p.kind].join(' / ')+' · '+center[1].toFixed(2)+'°, '+center[0].toFixed(2)+'°');
  if(p.kind==='city'){const c=data.find(r=>r.code===p.country_code);if(c)desc.textContent+=' · '+c.name+' — '+c.name_en}const link=node('a','منبع / Source');link.href=p.source.replace('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/','https://github.com/nvkelso/natural-earth-vector/blob/');link.rel='noopener noreferrer';link.target='_self';
  const closeGeo=node('button','بستن / Close');closeGeo.type='button';closeGeo.onclick=()=>{geoSelected='';geoSelect.value='';geoDetails.hidden=true;overlay.setSelected('');globe?.selectGeography('')};
  geoDetails.append(illustration(f),title,desc,link,closeGeo);geoDetails.hidden=false;
  if(focus){if(view==='globe')globe.focusGeography(center);else{const q=flatProjection(center);scale=2.5;x=W/2-q[0]*scale;y=H/2-q[1]*scale;draw()}}
  else if(flatProjection)overlay.render(flatProjection,undefined,scale,true);
 }
 geoSearch.oninput=syncGeography;
 geoSelect.onchange=()=>{if(geoSelect.value)selectGeo(geoSelect.value);else{geoSelected='';geoDetails.hidden=true;overlay.setSelected('');globe?.selectGeography('')}};

 const gq=$('#atlas-geoquiz-tools'),gqKind=$('#atlas-geoquiz-kind'),gqPrompt=$('#atlas-geoquiz-prompt'),gqOptions=$('#atlas-geoquiz-options'),gqScore=$('#atlas-geoquiz-score'),gqResult=$('#atlas-geoquiz-result'),gqNext=$('#atlas-geoquiz-next');
 let geoQuiz=null;
 const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
 function focusGeoQuiz(){
  const target=geoQuiz?.deck[geoQuiz.index];if(!target)return;
  const center=locationOf(target);overlay.setQuizFeature(target.id);globe?.setGeoQuizFeature(target.id);
  if(view==='globe')globe.focusGeography(center);else if(flatProjection){const p=flatProjection(center);scale=2.2;x=W/2-p[0]*scale;y=H/2-p[1]*scale;draw()}
 }
 function showGeoQuestion(){
  const target=geoQuiz.deck[geoQuiz.index];geoQuiz.answered=false;
  gqPrompt.textContent='نام عارضه مشخص‌شده چیست؟ / Which feature is highlighted?';
  gqScore.textContent=geoQuiz.correct+' / '+geoQuiz.total+' · '+(geoQuiz.index+1)+' / '+geoQuiz.deck.length;
  gqResult.textContent='';gqNext.disabled=true;gqOptions.replaceChildren();
  const used=new Set([norm(target.properties.en),norm(target.properties.fa)]);
  const choices=[target];
  for(const f of shuffle(geographicFeatures.filter(f=>f.properties.kind===target.properties.kind))){const en=norm(f.properties.en),fa=norm(f.properties.fa);if(used.has(en)||used.has(fa))continue;used.add(en);used.add(fa);choices.push(f);if(choices.length===4)break}
  for(const f of shuffle(choices)){const b=node('button',f.properties.fa+' — '+f.properties.en);b.type='button';b.dataset.feature=f.id;b.onclick=()=>{
    if(geoQuiz.answered)return;geoQuiz.answered=true;geoQuiz.total++;if(f.id===target.id)geoQuiz.correct++;
    for(const n of gqOptions.querySelectorAll('button')){n.disabled=true;n.classList.toggle('correct',n.dataset.feature===target.id);n.classList.toggle('wrong',n===b&&f.id!==target.id)}
    gqResult.textContent=(f.id===target.id?'✓ درست / Correct: ':'پاسخ درست / Correct answer: ')+target.properties.fa+' — '+target.properties.en;
    gqScore.textContent=geoQuiz.correct+' / '+geoQuiz.total+' · '+(geoQuiz.index+1)+' / '+geoQuiz.deck.length;
    gqNext.disabled=false;gqNext.textContent=geoQuiz.index===geoQuiz.deck.length-1?'شروع دوباره / Restart':'بعدی / Next';
  };gqOptions.append(b)}
  focusGeoQuiz();
 }
 function startGeoQuiz(){
  const pool=geographicFeatures.filter(f=>gqKind.value==='All'||f.properties.kind===gqKind.value),seen=new Set();
  const deck=shuffle(pool).filter(f=>{let k=f.properties.kind+':'+norm(f.properties.en);if(seen.has(k))return false;seen.add(k);return true}).slice(0,10);
  if(!deck.length){gqPrompt.textContent='داده موجود نیست / No data';gqOptions.replaceChildren();return}
  geoQuiz={deck,index:0,correct:0,total:0,answered:false};showGeoQuestion();
 }
 function changeGeoQuiz(){gq.hidden=activity!=='geoquiz';if(activity==='geoquiz'){startGeoQuiz()}else{geoQuiz=null;overlay.setQuizFeature('');globe?.setGeoQuizFeature('');if(flatProjection)overlay.render(flatProjection,undefined,scale,true)}}
 gqKind.onchange=startGeoQuiz;gqNext.onclick=()=>{if(!geoQuiz?.answered)return;if(geoQuiz.index===geoQuiz.deck.length-1)startGeoQuiz();else{geoQuiz.index++;showGeoQuestion()}};
 $('#atlas-activity').querySelector('[value=geoquiz]').disabled=true;

 const artToggle=$('#atlas-illustrated'),motionToggle=$('#atlas-motion'),scene=$('#atlas-scene'),reduced=matchMedia('(prefers-reduced-motion: reduce)');
 scene.prepend(decorativeScene());
 function syncArt(){
  const allowed=activity==='explore',art=artToggle.checked&&allowed;
  artToggle.disabled=!allowed;motionToggle.disabled=!art;
  atlas.classList.toggle('atlas-illustrated',art);scene.hidden=!art;
  scene.classList.toggle('atlas-animated',art&&motionToggle.checked&&!reduced.matches&&!document.hidden);
  overlay.setIllustrated(art);globe?.setIllustrated(art);
 }
 try{artToggle.checked=localStorage.getItem('flags:atlas-illustrated')==='1';motionToggle.checked=localStorage.getItem('flags:atlas-motion')==='1'}catch{}
 for(const [n,k] of [[artToggle,'flags:atlas-illustrated'],[motionToggle,'flags:atlas-motion']])n.onchange=()=>{try{localStorage.setItem(k,n.checked?'1':'0')}catch{}syncArt()};
 reduced.addEventListener('change',syncArt);document.addEventListener('visibilitychange',syncArt);syncArt();
 const review=$('#atlas-review'),reviewKind=$('#atlas-review-kind'),reviewSelect=$('#atlas-review-country'),reviewCount=$('#atlas-review-count'),bookmarkButton=$('#atlas-bookmark');
 function renderReview(){
  review.disabled=activity!=='explore';bookmarkButton.hidden=!selected?.dataset.code;
  const marked=bookmarks(),done=studied(),history=practiceHistory(),valid=[...new Map(paths.filter(p=>p.dataset.code).map(p=>[p.dataset.code,p])).values()];
  const yes=marked.has(selected?.dataset.code);bookmarkButton.textContent=yes?'★ نشان‌شده / Saved':'☆ نشان کردن / Bookmark';bookmarkButton.setAttribute('aria-pressed',String(yes));
  const list=valid.filter(p=>reviewKind.value==='saved'?marked.has(p.dataset.code):reviewKind.value==='studied'?done.has(p.dataset.code):reviewKind.value==='practice'?(history[p.dataset.code]?.[1]||0)>0:!done.has(p.dataset.code)).sort((a,b)=>reviewKind.value==='practice'?((history[b.dataset.code]?.[1]||0)-(history[a.dataset.code]?.[1]||0)||a.dataset.en.localeCompare(b.dataset.en)):a.dataset.en.localeCompare(b.dataset.en));
  const old=reviewSelect.value;reviewSelect.replaceChildren(new Option('انتخاب کشور / Select country',''));
  for(const p of list)reviewSelect.add(new Option(p.dataset.fa+' — '+p.dataset.en+(reviewKind.value==='practice'?' · '+history[p.dataset.code][1]+' incorrect':''),p.dataset.code));
  if(list.some(p=>p.dataset.code===old))reviewSelect.value=old;
  reviewCount.textContent=list.length+' کشور / countries';$('#atlas-review-open').disabled=!reviewSelect.value;
 }
 bookmarkButton.onclick=()=>{if(activity==='explore'&&selected?.dataset.code)toggleBookmark(selected.dataset.code)};
 reviewKind.onchange=renderReview;reviewSelect.onchange=()=>{$('#atlas-review-open').disabled=!reviewSelect.value};
 $('#atlas-review-open').onclick=()=>{if(activity!=='explore')return;const p=paths.find(p=>p.dataset.code===reviewSelect.value);if(!p)return;mode.value='country';filter.value='All';renderFilter();globe?.setMode('country');globe?.setFilter('All');if(view==='globe')globe.focus(p.dataset);else fit([p]);pick(p,true)};
 for(const e of ['flags-study-change','flags-bookmarks-change','flags-practice-change'])window.addEventListener(e,renderReview);
 window.addEventListener('storage',e=>{if(['flags:studied','flags:atlas-bookmarks','flags:practice-history'].includes(e.key))renderReview()});
 document.addEventListener('flags-answer',e=>recordPractice(e.detail?.country,e.detail?.correct));
 renderReview();
 geographyReady.then(features=>{geographicFeatures=features;$('#atlas-activity').querySelector('[value=geoquiz]').disabled=false;overlay.setFeatures(features);globe?.setGeography(features);syncGeography();$('#atlas-geo-status').textContent=features.length+' عارضه / features';document.dispatchEvent(new Event('flags-geography-ready'))}).catch(()=>{$('#atlas-geo-status').textContent='داده لایه در دسترس نیست / Layers unavailable';geoPanel.disabled=true});
 renderStudy();
 const profile=setupProfile(atlas,new Set(paths.map(p=>p.dataset.code).filter(Boolean)),Object.keys(categories));
 renderPaint();draw();renderFilter();switchView(saved);setupTV(atlas);
}
