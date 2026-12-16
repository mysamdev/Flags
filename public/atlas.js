// Independent, offline atlas controller; no map SDK or external requests.
const atlas=document.querySelector('.atlas');
if(atlas){
 const $=s=>atlas.querySelector(s), svg=$('.atlas-map'),world=$('.atlas-world'),stage=$('.atlas-stage');
 const paths=[...atlas.querySelectorAll('.atlas-country')],regions=[...atlas.querySelectorAll('.atlas-region')],legend=[...atlas.querySelectorAll('.atlas-legend button')];
 const info=$('#atlas-info'),tooltip=$('#atlas-tooltip'),search=$('#atlas-search'),results=$('#atlas-results'),filter=$('#atlas-filter'),mode=$('#atlas-mode');
 let data=[],scale=1,x=0,y=0,active=null,selected=null,dragged=false,gesture=null,expanded=false;
 const pointers=new Map(),W=920,H=470;
 const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
 const norm=s=>String(s||'').normalize('NFKC').replace(/ي/g,'ی').replace(/ك/g,'ک').toLowerCase().trim();
 const local=(cx,cy)=>{const p=svg.createSVGPoint();p.x=cx;p.y=cy;return p.matrixTransform(svg.getScreenCTM().inverse())};
 function draw(){x=clamp(x,W*(1-scale),0);y=clamp(y,H*(1-scale),0);world.setAttribute('transform','translate('+x+' '+y+') scale('+scale+')');$('#atlas-zoom').textContent=Math.round(scale*100)+'%';$('#atlas-minus').disabled=scale<=1;$('#atlas-plus').disabled=scale>=12;}
 function zoom(k,p={x:W/2,y:H/2}){let n=clamp(scale*k,1,12),r=n/scale;x=p.x-(p.x-x)*r;y=p.y-(p.y-y)*r;scale=n;draw()}
 function reset(){scale=1;x=y=0;draw()}
 function fit(nodes){if(!nodes.length)return;let b=nodes.map(n=>n.getBBox());let l=Math.min(...b.map(v=>v.x)),t=Math.min(...b.map(v=>v.y)),r=Math.max(...b.map(v=>v.x+v.width)),d=Math.max(...b.map(v=>v.y+v.height));scale=clamp(Math.min(W/Math.max(1,r-l),H/Math.max(1,d-t))*.78,1,12);x=W/2-(l+r)/2*scale;y=H/2-(t+d)/2*scale;draw()}
 const regionName=r=>regions.find(n=>n.dataset.continent===r)?.dataset.fa||r;
 function showHover(n,cx,cy){active=n;const reg=n?.dataset.continent;paths.forEach(p=>p.classList.toggle('is-active',!!n&&(mode.value==='continent'?p.dataset.continent===reg:p===n)));legend.forEach(b=>b.classList.toggle('is-active',!!n&&b.dataset.continent===reg));tooltip.hidden=!n;if(!n)return;$('#atlas-fa').textContent=mode.value==='continent'?regionName(reg):n.dataset.fa;$('#atlas-en').textContent=mode.value==='continent'?reg:n.dataset.en;if(cx!==undefined){const b=stage.getBoundingClientRect();tooltip.style.left=clamp(cx-b.left+12,4,Math.max(4,b.width-tooltip.offsetWidth-5))+'px';tooltip.style.top=clamp(cy-b.top+12,4,Math.max(4,b.height-tooltip.offsetHeight-5))+'px';}else{tooltip.style.left='10px';tooltip.style.top='10px'}}
 function renderFilter(){paths.forEach(p=>p.classList.toggle('is-muted',filter.value!=='All'&&p.dataset.continent!==filter.value));legend.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.continent===filter.value)))}
 function setFilter(v){filter.value=v;renderFilter();showHover(null);if(v==='All')reset();else fit(paths.filter(p=>p.dataset.continent===v))}
 function node(tag,text){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n}
 function pick(p){if(!p)return;if(mode.value==='continent'){setFilter(p.dataset.continent);return}
  selected=p;paths.forEach(n=>n.classList.toggle('is-selected',n===p));const c=data.find(r=>r.code===p.dataset.code);
  $('#atlas-country-title').textContent=p.dataset.fa+' — '+p.dataset.en;const box=$('#atlas-facts');box.replaceChildren();
  if(c?.flag){const im=node('img');im.src=new URL(c.flag,location.href);im.alt=c.name+' — '+c.name_en;im.className='atlas-mini-flag';box.append(im)}
  const fields=[['قاره / Continent',regionName(p.dataset.continent),p.dataset.continent],...([['پایتخت / Capital','capital'],['واحد پول / Currency','currency'],['زبان / Language','language'],['شهرها / Cities','cities'],['صنایع / Industries','industry'],['صادرات / Exports','exports'],['واردات / Imports','imports']].map(([l,k])=>[l,c?.[k],c?.[k+'_en']]))];
  const dl=node('dl');for(const [l,fa,en] of fields){const dt=node('dt',l),dd=node('dd'),a=node('span',fa||'هنوز تکمیل نشده'),b=node('bdi',en||'Not yet available');b.dir='ltr';b.lang='en';dd.append(a,b);dl.append(dt,dd)}box.append(dl);info.hidden=false;$('#atlas-learn').hidden=!c||!document.querySelector('flags-game');showHover(p);
 }
 function close(){info.hidden=true;selected=null;paths.forEach(n=>n.classList.remove('is-selected'));showHover(null)}
 svg.addEventListener('pointerover',e=>{if(e.pointerType==='mouse'&&!gesture){const p=e.target.closest('.atlas-country');if(p)showHover(p,e.clientX,e.clientY)}});
 svg.addEventListener('pointerleave',()=>{if(!gesture)showHover(null)});
 function snapshot(){const ps=[...pointers.values()];if(ps.length===1){const p=ps[0];gesture={x,y,scale,cx:p.cx,cy:p.cy,origin:p.origin}}else if(ps.length>=2){const [a,b]=ps;gesture={x,y,scale,cx:(a.cx+b.cx)/2,cy:(a.cy+b.cy)/2,d:Math.max(1,Math.hypot(a.cx-b.cx,a.cy-b.cy))};dragged=true}}
 svg.addEventListener('pointerdown',e=>{if(e.button!==0&&e.pointerType==='mouse')return;if(!pointers.size)dragged=false;pointers.set(e.pointerId,{cx:e.clientX,cy:e.clientY,origin:e.target.closest('.atlas-country')});svg.setPointerCapture(e.pointerId);snapshot()});
 svg.addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId)){if(e.pointerType==='mouse')showHover(e.target.closest('.atlas-country'),e.clientX,e.clientY);return}const old=pointers.get(e.pointerId);pointers.set(e.pointerId,{...old,cx:e.clientX,cy:e.clientY});const ps=[...pointers.values()];if(!gesture)return;let cx=ps[0].cx,cy=ps[0].cy,k=1;if(ps.length>=2){cx=(ps[0].cx+ps[1].cx)/2;cy=(ps[0].cy+ps[1].cy)/2;k=Math.hypot(ps[0].cx-ps[1].cx,ps[0].cy-ps[1].cy)/gesture.d}if(Math.hypot(cx-gesture.cx,cy-gesture.cy)>5||ps.length>=2)dragged=true;if(!dragged)return;showHover(null);const a=local(gesture.cx,gesture.cy),b=local(cx,cy);scale=clamp(gesture.scale*k,1,12);let r=scale/gesture.scale;x=b.x-(a.x-gesture.x)*r;y=b.y-(a.y-gesture.y)*r;draw()});
 function end(e,cancel=false){const p=pointers.get(e.pointerId);if(!p)return;pointers.delete(e.pointerId);if(!cancel&&!dragged&&!pointers.size)pick(p.origin);if(pointers.size)snapshot();else gesture=null}
 svg.addEventListener('pointerup',e=>end(e));svg.addEventListener('pointercancel',e=>end(e,true));svg.addEventListener('lostpointercapture',e=>end(e,true));
 svg.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-150,150)*.0025),local(e.clientX,e.clientY))},{passive:false});
 svg.addEventListener('dblclick',e=>zoom(1.7,local(e.clientX,e.clientY)));
 $('#atlas-plus').onclick=()=>zoom(1.4);$('#atlas-minus').onclick=()=>zoom(1/1.4);$('#atlas-reset').onclick=()=>{filter.value='All';search.value='';results.hidden=true;renderFilter();reset();close()};
 $('#atlas-expand').onclick=()=>{expanded=!expanded;atlas.classList.toggle('atlas-expanded',expanded);$('#atlas-expand').setAttribute('aria-pressed',String(expanded));$('#atlas-expand').textContent=expanded?'⛶ بازگشت / Exit':'⛶ بزرگ‌نمایی صفحه'};
 $('#atlas-close').onclick=close;filter.onchange=()=>setFilter(filter.value);mode.onchange=()=>{close();showHover(null)};
 legend.forEach(b=>{b.onclick=()=>setFilter(filter.value===b.dataset.continent?'All':b.dataset.continent)});
 search.oninput=()=>{const q=norm(search.value);results.replaceChildren();results.hidden=!q;if(!q)return;let matches=paths.filter(p=>[p.dataset.fa,p.dataset.en,p.dataset.code].some(s=>norm(s).includes(q))).slice(0,12);for(const p of matches){const b=node('button',p.dataset.fa+' — '+p.dataset.en);b.type='button';b.onclick=()=>{mode.value='country';filter.value='All';renderFilter();fit([p]);pick(p);results.hidden=true;search.value=p.dataset.fa};results.append(b)}if(!matches.length)results.append(node('p','کشوری یافت نشد / No matches'))};
 $('#atlas-learn').onclick=()=>{const g=document.querySelector('flags-game');if(g&&selected?.dataset.code){g.region='All';g.mode='learn';g.search=selected.dataset.code;g.index=0;g.resetQuiz();g.render();g.scrollIntoView({block:'start',behavior:'smooth'})}};
 atlas.addEventListener('keydown',e=>{if(e.key==='Escape'){results.hidden=true;close();if(expanded)$('#atlas-expand').click()}});
 paths[0].setAttribute('tabindex','0');
 svg.addEventListener('keydown',e=>{const p=e.target.closest('.atlas-country');if(!p)return;if(e.key==='Enter'||e.key===' '){e.preventDefault();pick(p);return}if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();const n=paths[(paths.indexOf(p)+(e.key==='ArrowRight'?1:-1)+paths.length)%paths.length];p.setAttribute('tabindex','-1');n.setAttribute('tabindex','0');n.focus();showHover(n)}});
 svg.addEventListener('focusin',e=>{const p=e.target.closest('.atlas-country');if(p)showHover(p)});
 stage.tabIndex=0;stage.setAttribute('aria-label','Map navigation: arrow keys pan, plus and minus zoom');
 stage.addEventListener('keydown',e=>{if(e.target!==stage)return;const d=40;switch(e.key){case '+':case '=':zoom(1.4);break;case '-':zoom(1/1.4);break;case 'ArrowLeft':x+=d;break;case 'ArrowRight':x-=d;break;case 'ArrowUp':y+=d;break;case 'ArrowDown':y-=d;break;default:return}e.preventDefault();draw()});
 fetch(atlas.dataset.source||'./api/countries').then(r=>{if(!r.ok)throw Error();return r.json()}).then(r=>{data=r;if(selected)pick(selected)}).catch(()=>{});
 draw();renderFilter();
}

