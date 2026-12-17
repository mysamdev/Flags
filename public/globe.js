import {geographyOverlay} from './geography.js';
// Orthographic sphere; local D3 geometry, no remote map tiles or WebGL.
export function createGlobe(stage, handlers){
 const d3=globalThis.d3;if(!d3?.geoOrthographic)throw Error('Local globe library unavailable');
 const NS='http://www.w3.org/2000/svg', W=720,H=520, R=238, clamp=(n,a,b)=>Math.max(a,Math.min(b,n)), rad=Math.PI/180;
 const el=(tag,attrs={})=>{let e=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);return e};
 const svg=el('svg',{class:'atlas-globe',viewBox:'0 0 720 520',role:'group','aria-label':'Rotatable Earth — کره زمین چرخان',tabindex:'0'});svg.setAttribute('hidden','');
 const defs=el('defs'),gradient=el('radialGradient',{id:'earth-ocean',cx:'32%',cy:'26%',r:'80%'}),shade=el('radialGradient',{id:'earth-shade',cx:'32%',cy:'26%',r:'82%'});
 for(const [offset,color,opacity] of [['0%','#8ed8eb','1'],['100%','#257aab','1']])gradient.append(el('stop',{offset,'stop-color':color,'stop-opacity':opacity}));
 for(const [offset,opacity] of [['0%','0'],['65%','0'],['100%','.28']])shade.append(el('stop',{offset,'stop-color':'#041c35','stop-opacity':opacity}));
 defs.append(gradient,shade);svg.append(defs);
 const ocean=el('path',{class:'globe-ocean'}),grid=el('path',{class:'globe-grid'}),land=el('g'),labels=el('g',{class:'globe-labels','pointer-events':'none'}),gloss=el('path',{class:'globe-gloss',fill:'url(#earth-shade)','pointer-events':'none'}),pin=el('circle',{r:'5',class:'globe-pin','pointer-events':'none'});pin.setAttribute('visibility','hidden');
 svg.append(ocean,grid,land);const geography=geographyOverlay(svg);svg.append(labels,gloss,pin);stage.prepend(svg);
 const proj=d3.geoOrthographic().translate([W/2,H/2]).clipAngle(90).precision(.65).clipExtent([[0,0],[W,H]]);
 const geo=d3.geoPath(proj),sphere={type:'Sphere'},graticule=d3.geoGraticule10();
 const oceanNames=[['اقیانوس آرام','Pacific Ocean',-145,0],['اقیانوس اطلس','Atlantic Ocean',-35,3],['اقیانوس هند','Indian Ocean',76,-26],['اقیانوس منجمد شمالی','Arctic Ocean',10,77],['اقیانوس جنوبی','Southern Ocean',10,-62]];
 const labelNodes=oceanNames.map(([fa,en,lon,lat])=>{let t=el('text',{'text-anchor':'middle'});let a=el('tspan',{x:0,dy:0}),b=el('tspan',{x:0,dy:13,lang:'en'});a.textContent=fa;b.textContent=en;t.append(a,b);labels.append(t);return {t,lon,lat}});
 let lastGeometry='',activity="explore",studiedCodes=new Set(),paints={},quizCorrect=null,quizWrong=null,lon=12,lat=18,zoom=1,items=[],selected=null,hover=null,filter='All',mode='country',pending=null,enabled=false,frame=0,gesture=null,dragged=false,style='color',gridVisible=true;
 const pointers=new Map();
 function center(f){let {lon,lat}=f.properties;if(Number.isFinite(lon)&&Number.isFinite(lat))return [lon,lat];return d3.geoCentroid(f)}
 function front(p){return d3.geoDistance([lon,lat],p)<Math.PI/2-.012}
 function render(){frame=0;if(!enabled)return;proj.rotate([-lon,-lat,0]).scale(R*zoom);ocean.setAttribute('d',geo(sphere)||'');grid.setAttribute('d',gridVisible?(geo(graticule)||''):'');gloss.setAttribute('d',geo(sphere)||'');
 const key=[lon,lat,zoom,items.length].join(':');if(key!==lastGeometry){for(const item of items){const d=geo(item.f);item.e.setAttribute('d',d||'');item.e.setAttribute('visibility',d?'visible':'hidden')}lastGeometry=key}
 for(const {t,lon:x,lat:y} of labelNodes){const p=proj([x,y]);t.setAttribute('visibility',front([x,y])&&gridVisible?'visible':'hidden');t.setAttribute('transform','translate('+p[0]+' '+p[1]+')')}
 if(selected){let p=center(selected.f),q=proj(p);pin.setAttribute('cx',q[0]);pin.setAttribute('cy',q[1]);pin.setAttribute('visibility',front(p)?'visible':'hidden')}else pin.setAttribute('visibility','hidden');
 geography.render(proj,front);handlers.zoom(zoom);
 }
 function schedule(){if(enabled&&!frame)frame=requestAnimationFrame(render)}
 function decorate(){for(const item of items){const p=item.f.properties;item.e.classList.toggle('is-muted',filter!=='All'&&p.continent!==filter);item.e.classList.toggle('is-studied',studiedCodes.has(p.code));item.e.classList.toggle('is-active',!['quiz','geoquiz'].includes(activity)&&!!hover&&(mode==='continent'?p.continent===hover.f.properties.continent:item===hover));item.e.classList.toggle('is-selected',item===selected);const c=paints[p.code];item.e.classList.toggle('is-painted',!!c);if(c)item.e.style.setProperty('--paint',c);else item.e.style.removeProperty('--paint');item.e.classList.toggle('quiz-target',p.code===quizCorrect);item.e.classList.toggle('quiz-wrong',p.code===quizWrong)}}
 function target(e){let n=e.target.closest('.globe-country');return n?items[Number(n.dataset.index)]:null}
 function hoverAt(item,e){if(hover!==item){hover=item;decorate()}handlers.hover(item?.f.properties||null,e?.clientX,e?.clientY)}
 function choose(item){if(!item)return;if(activity==='explore'){selected=item;decorate();schedule()}handlers.pick(item.f.properties)}
 const local=(cx,cy)=>{let p=svg.createSVGPoint();p.x=cx;p.y=cy;return p.matrixTransform(svg.getScreenCTM().inverse())};
 function snapshot(){let a=[...pointers.values()];if(a.length===1){gesture={lon,lat,zoom,x:a[0].x,y:a[0].y,origin:a[0].origin}}else if(a.length>=2){gesture={lon,lat,zoom,x:(a[0].x+a[1].x)/2,y:(a[0].y+a[1].y)/2,d:Math.max(1,Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y))};dragged=true}}
 svg.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'&&e.button!==0)return;if(!pointers.size)dragged=false;let p=local(e.clientX,e.clientY);pointers.set(e.pointerId,{x:p.x,y:p.y,origin:target(e),geo:e.target.closest("[data-geography]")?.dataset.geography});svg.setPointerCapture(e.pointerId);snapshot()});
 svg.addEventListener('pointermove',e=>{if(!pointers.has(e.pointerId)){if(e.pointerType==='mouse')hoverAt(target(e),e);return}let q=local(e.clientX,e.clientY),old=pointers.get(e.pointerId);pointers.set(e.pointerId,{...old,x:q.x,y:q.y});let a=[...pointers.values()],x=a[0].x,y=a[0].y,k=1;if(a.length>=2){x=(a[0].x+a[1].x)/2;y=(a[0].y+a[1].y)/2;k=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)/gesture.d}if(Math.hypot(x-gesture.x,y-gesture.y)>5||a.length>=2)dragged=true;if(!dragged)return;hoverAt(null);const factor=180/(Math.PI*R*gesture.zoom);lon=((gesture.lon-(x-gesture.x)*factor+540)%360)-180;lat=clamp(gesture.lat+(y-gesture.y)*factor,-89,89);zoom=clamp(gesture.zoom*k,1,6);schedule()});
 function end(e,cancel=false){let p=pointers.get(e.pointerId);if(!p)return;pointers.delete(e.pointerId);if(!cancel&&!dragged&&!pointers.size){if(p.geo&&activity==="explore")handlers.geography(p.geo);else choose(p.origin)}if(pointers.size)snapshot();else gesture=null}
 svg.addEventListener('pointerup',e=>end(e));svg.addEventListener('pointercancel',e=>end(e,true));svg.addEventListener('lostpointercapture',e=>end(e,true));
 svg.addEventListener('pointerleave',()=>{if(!gesture)hoverAt(null)});
 function changeZoom(k){zoom=clamp(zoom*k,1,6);schedule()}
 svg.addEventListener('wheel',e=>{e.preventDefault();changeZoom(Math.exp(-clamp(e.deltaY,-150,150)*.0025))},{passive:false});
 svg.addEventListener('dblclick',e=>{e.preventDefault();changeZoom(1.5)});
 svg.addEventListener('keydown',e=>{switch(e.key){case 'ArrowLeft':lon-=12;break;case 'ArrowRight':lon+=12;break;case 'ArrowUp':lat=clamp(lat+12,-89,89);break;case 'ArrowDown':lat=clamp(lat-12,-89,89);break;case '+':case '=':changeZoom(1.4);break;case '-':changeZoom(1/1.4);break;default:return}e.stopPropagation();e.preventDefault();schedule()});
 const ready=fetch('./globe-data.json').then(r=>{if(!r.ok)throw Error('Globe data unavailable');return r.json()}).then(data=>{items=data.features.map((f,i)=>{const e=el('path',{class:'globe-country', 'data-index':i,'data-code':f.properties.code,'data-continent':f.properties.continent,'aria-label':f.properties.fa+' — '+f.properties.en});land.append(e);return {f,e}});if(pending){let p=pending;pending=null;focus(p)}decorate();schedule();return items.length});
 function focus(p){if(!items.length){pending=p;return}const item=items.find(a=>p.code?a.f.properties.code===p.code:a.f.properties.en===p.en);if(!item)return;[lon,lat]=center(item.f);zoom=2.2;selected=item;decorate();schedule()}
 function setFilter(v){filter=v;decorate();let centers={'North America':[-100,40],'South America':[-60,-15],Europe:[20,50],Africa:[18,8],Asia:[95,35],Oceania:[145,-25],Antarctica:[0,-89]};if(centers[v]){[lon,lat]=centers[v];zoom=1.5}else{lon=12;lat=18;zoom=1}schedule()}
 return {ready,svg,enable(v){enabled=v;svg.toggleAttribute('hidden',!v);hoverAt(null);if(v)schedule()},changeZoom,reset(){lon=12;lat=18;zoom=1;selected=null;hover=null;decorate();schedule()},focus,setFilter,setMode(v){mode=v;decorate()},clear(){selected=null;hover=null;decorate();schedule()},setStyle(v){style=v;svg.dataset.style=v},setGrid(v){gridVisible=v;schedule()},setPaint(v){paints=v;decorate()},setStudied(v){studiedCodes=v;decorate()},setActivity(v){activity=v;selected=null;hover=null;decorate();schedule()},setQuiz(a,b){quizCorrect=a;quizWrong=b;decorate()},setGeography(features){geography.setFeatures(features);schedule()},setLayers(v){geography.setLayers(v);schedule()},setGeographyEnabled(v){geography.setEnabled(v);schedule()},selectGeography(id){geography.setSelected(id);schedule()},focusGeography(p){[lon,lat]=p;zoom=2.2;selected=null;decorate();schedule()},setIllustrated(v){geography.setIllustrated(v);schedule()},setGeoQuizFeature(id){geography.setQuizFeature(id);schedule()},getView:()=>({lon,lat,zoom})};
}
