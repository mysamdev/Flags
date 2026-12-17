import {illustration} from './atlas-art.js';
// Shared offline geographic overlays. Existing country gestures own pointer capture.
export const categories={river:['رودخانه‌ها','Rivers'],lake:['دریاچه‌ها','Lakes'],sea:['دریاها و خلیج‌ها','Seas & gulfs'],mountain:['کوه‌ها','Mountains'],waterfall:['آبشارها','Waterfalls'],landmark:['آثار تاریخی','Landmarks'],city:['شهرها','Cities']};
export const geographyReady=fetch('./geography-data.json').then(r=>{if(!r.ok)throw Error('Geography unavailable');return r.json()}).then(d=>d.features);
const NS='http://www.w3.org/2000/svg';
const el=(tag,attr={})=>{const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attr))n.setAttribute(k,v);return n};
export function locationOf(f){return f.geometry.type==='Point'?f.geometry.coordinates:globalThis.d3.geoCentroid(f)}
export function geographyOverlay(parent){
 const group=el('g',{class:'geography-overlay'});parent.append(group);
 let items=[],active=new Set(),selected='',enabled=true,quizFeature='',illustrated=false;
 function setFeatures(features){group.replaceChildren();items=features.map(f=>{
  const kind=f.properties.kind,g=el('g',{'data-geography':f.id,class:'geo-feature geo-'+kind,role:'img','aria-label':f.properties.fa+' — '+f.properties.en});
  const path=el('path',{class:'geo-shape'}),mark=el('g',{class:'geo-marker'}),dot=el('circle',{r:kind==='sea'?3:4.8}),symbol=el('text',{'text-anchor':'middle',dy:3,class:'geo-symbol'});
  symbol.textContent=({mountain:'▲',landmark:'◆',waterfall:'≈',sea:'~',city:'•'})[kind]||'';
  const art=illustration(f);art.setAttribute('x','-10');art.setAttribute('y','-10');art.setAttribute('width','20');art.setAttribute('height','19');art.classList.add('geo-art');mark.append(dot,symbol,art);const title=el('title');title.textContent=f.properties.fa+' — '+f.properties.en;g.append(path,mark,title);group.append(g);return {f,g,path,mark,title,art,center:locationOf(f)}
 });visibility()}
 function visibility(){for(const a of items){const visible=quizFeature?a.f.id===quizFeature:enabled&&active.has(a.f.properties.kind);a.g.style.display=visible?'':'none';a.g.classList.toggle('geo-selected',a.f.id===(quizFeature||selected));const label=quizFeature?'عارضه آزمون / Quiz feature':a.f.properties.fa+' — '+a.f.properties.en;a.title.textContent=label;a.g.setAttribute('aria-label',label);a.g.classList.toggle('geo-illustrated',illustrated&&!quizFeature&&a.f.properties.kind!=='city'&&(a.f.geometry.type==='Point'||a.f.id===selected))}}
 function render(proj,front=()=>true,scale=1,staticGeometry=false){
  const geo=globalThis.d3.geoPath(proj);
  for(const a of items){
   if(quizFeature?a.f.id!==quizFeature:!enabled||!active.has(a.f.properties.kind))continue;
   const point=a.f.geometry.type==='Point',sea=a.f.properties.kind==='sea',p=proj(a.center);
   if(!staticGeometry||a.projector!==proj){a.path.setAttribute('d',point?'':geo(a.f)||'');a.projector=staticGeometry?proj:null}
   const show=(point||sea||a.f.id===(quizFeature||selected))&&front(a.center)&&p&&p.every(Number.isFinite);
   a.mark.setAttribute('visibility',show?'visible':'hidden');
   if(show)a.mark.setAttribute('transform','translate('+p[0]+' '+p[1]+') scale('+1/Math.max(1,scale)+')');
  }
 }
 return {setFeatures,setIllustrated(v){illustrated=v;visibility()},setQuizFeature(id){quizFeature=id||'';visibility()},setLayers(v){active=new Set(v);visibility()},setEnabled(v){enabled=v;visibility()},setSelected(v){selected=v;visibility()},render};
}
