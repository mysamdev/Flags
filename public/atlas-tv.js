// Optional ten-foot UI / directional navigation. Native text and map controls retain their keys.
export function setupTV(atlas){
 const toggle=atlas.querySelector('#atlas-tv-toggle'),status=atlas.querySelector('#atlas-tv-status');
 let enabled=false;
 function set(v){enabled=v;document.documentElement.classList.toggle('atlas-tv-mode',v);toggle.setAttribute('aria-pressed',String(v));status.textContent=v?'حالت تلویزیون فعال / TV mode on':'حالت عادی / Standard mode';try{localStorage.setItem('flags:atlas-tv',v?'1':'0')}catch{}}
 function visible(e){const r=e.getBoundingClientRect();return e.isConnected&&!e.disabled&&e.tabIndex>=0&&!e.closest('[hidden],[inert],fieldset:disabled')&&r.width>0&&r.height>0&&getComputedStyle(e).visibility==='visible'}
 function scope(){return [...document.querySelectorAll('dialog[open]')].at(-1)||document}
 function candidates(){return [...scope().querySelectorAll('button,a[href],input,select,textarea,summary,[tabindex="0"]')].filter(e=>visible(e)&&!e.matches('.atlas-country,.globe-country'))}
 function focus(e){e.focus({preventScroll:true});e.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'})}
 function back(){if(!enabled)return false;const d=scope();if(d!==document&&d instanceof HTMLDialogElement){d.close();return true}if(atlas.hidden)return false;if(atlas.classList.contains('atlas-expanded')){atlas.querySelector('#atlas-expand').click();focus(toggle);return true}if(document.activeElement!==toggle){focus(toggle);return true}return false}
 window.flagsAtlasBack=back;
 toggle.onclick=()=>set(!enabled);
 try{set(localStorage.getItem('flags:atlas-tv')==='1')}catch{set(false)}
 document.addEventListener('keydown',e=>{
  if(!enabled||e.defaultPrevented)return;
  if(e.key==='Escape'){if(back()){e.preventDefault();e.stopPropagation()}return}
  if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key))return;
  const from=document.activeElement;
  if(from?.matches('input:not([type=checkbox]):not([type=button]),textarea,select,.atlas-stage,.atlas-globe,.atlas-country')||from?.closest('#atlas-results'))return;
  const nodes=candidates();if(!nodes.length)return;
  if(!nodes.includes(from)){e.preventDefault();focus(nodes[0]);return}
  const a=from.getBoundingClientRect(),ax=a.left+a.width/2,ay=a.top+a.height/2;
  let best=null,score=Infinity;
  for(const n of nodes){if(n===from)continue;const r=n.getBoundingClientRect(),dx=r.left+r.width/2-ax,dy=r.top+r.height/2-ay;
   const h=e.key==='ArrowRight'||e.key==='ArrowLeft',primary=h?dx:dy,cross=h?dy:dx,sign=e.key==='ArrowLeft'||e.key==='ArrowUp'?-1:1;
   if(primary*sign<=2)continue;const value=Math.abs(primary)+3*Math.abs(cross);if(value<score){score=value;best=n}}
  if(best){e.preventDefault();focus(best)}else if(scope()===document&&(e.key==='ArrowDown'||e.key==='ArrowUp')){e.preventDefault();window.scrollBy(0,(e.key==='ArrowDown'?1:-1)*innerHeight*.65)}
 });
}
