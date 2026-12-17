import {studied} from './progress.js';
import {bookmarks} from './atlas-review.js';
import {practiceHistory} from './atlas-practice.js';
// Accessible local hash routing. One visible activity; no server routes or external requests.
import {openHistory} from './atlas-history.js';
const hub=document.querySelector('#home-hub');
if(hub){
 const tabs=[...hub.querySelectorAll('[role=tab]')],status=hub.querySelector('#home-status'),atlas=document.querySelector('.atlas'),game=document.querySelector('flags-game'),historical=document.querySelector('#historical-game');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const groups={learn:'flags',guess:'flags',review:'flags',continents:'world',globe:'world',atlas:'world',geoquiz:'world',af:'history',om:'history',history:'history'};
 const homeReturn=document.createElement('button');homeReturn.type='button';homeReturn.id='home-return';homeReturn.className='home-return';homeReturn.textContent='⌂ بازگشت به صفحه اصلی / Home';homeReturn.hidden=true;hub.after(homeReturn);
 let current='',pending='',lastTab='flags';const workspaces=new Map();
 const progress=document.createElement('p');progress.id='home-progress';progress.className='home-progress';progress.setAttribute('role','status');hub.querySelector('.home-intro').append(progress);
 function updateProgress(){const valid=new Set((game?.data||[]).map(c=>c.code)),count=s=>[...s].filter(k=>valid.has(k)).length;const total=valid.size;if(!total){progress.textContent='در حال بارگذاری / Loading';return}const mistakes=Object.entries(practiceHistory()).filter(([k,a])=>valid.has(k)&&a[1]>0).length;progress.textContent='مطالعه / Studied: '+count(studied())+' / '+total+' · نشان‌ها / Saved: '+count(bookmarks())+' · نیاز به مرور / Practice: '+mistakes}
 for(const e of ['flags-study-change','flags-bookmarks-change','flags-practice-change','storage'])window.addEventListener(e,updateProgress);
 document.addEventListener('flags-ready',updateProgress);updateProgress();

 function tab(t,focus=false){tabs.forEach(n=>{const yes=n===t;n.setAttribute('aria-selected',String(yes));n.tabIndex=yes?0:-1;document.getElementById(n.getAttribute('aria-controls')).hidden=!yes});lastTab=t.id.slice(9);if(focus)t.focus()}
 for(const t of tabs){t.onclick=()=>tab(t);t.onkeydown=e=>{let i=tabs.indexOf(t);if(e.key==='Home')i=0;else if(e.key==='End')i=tabs.length-1;else if(e.key==='ArrowRight')i=(i-1+tabs.length)%tabs.length;else if(e.key==='ArrowLeft')i=(i+1)%tabs.length;else return;e.preventDefault();tab(tabs[i],true)}}
 function activeCards(){return [...hub.querySelectorAll('.home-cards:not([hidden]) .home-card')]}
 hub.addEventListener('keydown',e=>{
  if(e.defaultPrevented)return;const card=e.target.closest('.home-card'),t=e.target.closest('[role=tab]');
  if(t&&e.key==='ArrowDown'){const first=activeCards()[0];if(first){e.preventDefault();first.focus()}return}
  if(!card)return;const cards=activeCards(),i=cards.indexOf(card);if(i<0)return;
  if(e.key==='ArrowUp'){e.preventDefault();tabs.find(n=>n.getAttribute('aria-selected')==='true')?.focus();return}
  let next=i;const rtl=getComputedStyle(card).direction==='rtl';
  if(e.key==='ArrowLeft')next=i+(rtl?1:-1);else if(e.key==='ArrowRight')next=i+(rtl?-1:1);else if(e.key==='Home')next=0;else if(e.key==='End')next=cards.length-1;else return;
  e.preventDefault();cards[Math.min(cards.length-1,Math.max(0,next))]?.focus();
 });
 function scroll(target){target?.scrollIntoView({block:'start',behavior:reduced.matches?'auto':'smooth'})}
 function set(id,value){const n=document.getElementById(id);if(!n||n.querySelector('option[value="'+value+'"]')?.disabled)return false;if(n.value!==value){n.value=value;n.dispatchEvent(new Event('change',{bubbles:true}))}return true}
 function show(target){if(atlas.classList.contains('atlas-expanded'))document.getElementById('atlas-expand').click();for(const n of [hub,atlas,game,historical])n.hidden=n!==target;homeReturn.hidden=target===hub;document.documentElement.dataset.learningRoute=target===hub?'home':target===game?'flags':target===atlas?'atlas':'history'}
 function remember(){if(!current||game.hidden||!game.data)return;const [kind,code]=current.split('/');if(!['learn','guess'].includes(kind))return;if(kind==='guess'&&game.mode!=='flag'||kind==='learn'&&game.mode!=='learn'||code&&game.search!==code)return;const fields=['region','level','mode','series','score','total','index','search','quizDeck','quizKey','quizLimit'];workspaces.set(current,Object.fromEntries(fields.map(k=>[k,game[k]])));if(workspaces.size>12)workspaces.delete(workspaces.keys().next().value)}
 function home(focus=true){remember();updateProgress();pending='';current='';show(hub);status.hidden=true;if(focus){scroll(hub);tabs.find(t=>t.id==='home-tab-'+lastTab)?.focus({preventScroll:true})}}
 function navigate(route){const hash=route?'#'+route:'';if(location.hash===hash)apply();else location.hash=route}
 function explore(view,mode='country'){set('atlas-activity','explore');set('atlas-mode',mode);set('atlas-view',view);set('atlas-filter','All');return !!atlas}
 function country(code){explore('globe');const q=document.getElementById('atlas-search');q.value=code;q.dispatchEvent(new Event('input',{bubbles:true}));const b=document.querySelector('#atlas-results button');if(!b)return false;b.click();return true}
 function apply(){
  const raw=location.hash.slice(1),[a,code,extra]=raw.split('/');
  if(!Object.hasOwn(groups,a)||extra||code&&(a!=='learn'||!/^[A-Z]{2}$/.test(code))){if(raw)history.replaceState(null,'',location.pathname+location.search);home(!!current);return}
  if(raw===current)return;
  // Direct links wait for the real local controllers to load.
  if(!game?.data?.length||(a==='geoquiz'&&document.querySelector('#atlas-activity option[value=geoquiz]')?.disabled)){pending=raw;show(hub);status.textContent='در حال آماده‌سازی فعالیت / Loading activity';status.hidden=false;return}
  if(code&&!game.data.some(c=>c.code===code)){history.replaceState(null,'',location.pathname+location.search);home(true);return}
  const group=groups[a];tab(document.getElementById('home-tab-'+group));status.hidden=true;
  const target=['learn','guess'].includes(a)?game:a==='history'?historical:atlas;remember();show(target);
  let ok=true;
  if(target===game){const next=a==='guess'?'flag':'learn',search=code||'';const saved=workspaces.get(raw);if(saved){Object.assign(game,saved);game.render()}else{game.region='All';game.mode=next;game.search=search;game.quizLimit='all';game.resetQuiz();game.render()}}
  else if(a==='review'){explore('globe');set('atlas-review-kind','practice')}
  else if(a==='continents')explore('flat','continent');
  else if(a==='globe')explore('globe');
  else if(a==='atlas'){/* Keep the restored atlas view and preferences. */}
  else if(a==='geoquiz'){explore('globe');ok=set('atlas-activity','geoquiz')}
  else if(a==='af'||a==='om')ok=country(a==='af'?'AF':'OM');
  else if(a==='history')ok=openHistory(game.data);
  if(!ok){pending=raw;show(hub);status.textContent='فعالیت در دسترس نیست / Activity unavailable';status.hidden=false;return}
  pending='';current=raw;scroll(a==='review'?document.getElementById('atlas-review'):target);homeReturn.focus({preventScroll:true})
 }
 hub.addEventListener('click',e=>{const b=e.target.closest('[data-home-action]');if(b)navigate(b.dataset.homeAction)});
 homeReturn.onclick=()=>navigate('');
 document.addEventListener('flags-open-country',e=>{if(/^[A-Z]{2}$/.test(e.detail?.code||''))navigate('learn/'+e.detail.code)});
 document.getElementById('historical-close').onclick=()=>navigate('');
 window.addEventListener('hashchange',apply);
 document.addEventListener('flags-ready',()=>{if(pending)apply()});
 document.addEventListener('flags-geography-ready',()=>{if(pending)apply()});
 // Escape leaves an activity only when a dialog, input or expanded map does not own it.
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!e.defaultPrevented&&current&&!document.querySelector('dialog[open]')&&!atlas.classList.contains('atlas-expanded')&&!e.target.closest('input,textarea,select,#atlas-results')){e.preventDefault();navigate('')}});
 home(false);apply();
}
