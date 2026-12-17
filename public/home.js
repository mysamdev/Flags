// Accessible learning-path launcher; use the existing game/atlas controllers.
import {openHistory} from './atlas-history.js';
const hub=document.querySelector('#home-hub');
if(hub){
 const tabs=[...hub.querySelectorAll('[role=tab]')],status=hub.querySelector('#home-status'),atlas=document.querySelector('.atlas'),game=document.querySelector('flags-game');
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const homeReturn=document.createElement('button');homeReturn.type='button';homeReturn.id='home-return';homeReturn.className='home-return';homeReturn.textContent='⌂ بازگشت به صفحه اصلی / Home';homeReturn.hidden=true;hub.after(homeReturn);
 homeReturn.onclick=()=>{homeReturn.hidden=true;document.getElementById('historical-game')?.setAttribute('hidden','');scroll(hub);tabs.find(t=>t.getAttribute('aria-selected')==='true')?.focus({preventScroll:true})};

 function tab(t,focus=false){tabs.forEach(n=>{const yes=n===t;n.setAttribute('aria-selected',String(yes));n.tabIndex=yes?0:-1;document.getElementById(n.getAttribute('aria-controls')).hidden=!yes});if(focus)t.focus()}
 for(const t of tabs){t.onclick=()=>tab(t);t.onkeydown=e=>{let i=tabs.indexOf(t);if(e.key==='Home')i=0;else if(e.key==='End')i=tabs.length-1;else if(e.key==='ArrowRight')i=(i-1+tabs.length)%tabs.length;else if(e.key==='ArrowLeft')i=(i+1)%tabs.length;else return;e.preventDefault();tab(tabs[i],true)}}
 function scroll(target){target.scrollIntoView({block:'start',behavior:reduced.matches?'auto':'smooth'})}
 function set(id,value){const n=document.getElementById(id);if(!n||n.querySelector('option[value="'+value+'"]')?.disabled)return false;if(n.value!==value){n.value=value;n.dispatchEvent(new Event('change',{bubbles:true}))}return true}
 function startGame(mode){if(!game?.data?.length)return false;game.region='All';game.mode=mode;game.search='';game.resetQuiz();game.render();scroll(game);return true}
 function explore(view,mode='country'){set('atlas-activity','explore');set('atlas-mode',mode);set('atlas-view',view);set('atlas-filter','All');return !!atlas}
 function country(code){explore('globe');const q=document.getElementById('atlas-search');q.value=code;q.dispatchEvent(new Event('input',{bubbles:true}));const b=document.querySelector('#atlas-results button');if(!b)return false;b.click();scroll(document.getElementById('atlas-info'));return true}
 function launch(a){
  if(a==='learn'||a==='guess')return startGame(a==='learn'?'learn':'flag');
  if(a==='review'){explore('globe');set('atlas-review-kind','practice');scroll(document.getElementById('atlas-review'));return true}
  if(a==='continents'){explore('flat','continent');scroll(atlas);return true}
  if(a==='globe'){explore('globe');scroll(atlas);return true}
  if(a==='geoquiz'){explore('globe');if(!set('atlas-activity','geoquiz'))return false;scroll(atlas);return true}
  if(a==='af'||a==='om')return country(a==='af'?'AF':'OM');if(a==='history')return openHistory(game?.data);return false
 }
 hub.addEventListener('click',e=>{const b=e.target.closest('[data-home-action]');if(!b)return;status.hidden=true;if(launch(b.dataset.homeAction)){homeReturn.hidden=false}else{status.textContent='بازی در حال آماده‌سازی است؛ دوباره انتخاب کنید. / Activity not ready. Try again.';status.hidden=false}});
}
