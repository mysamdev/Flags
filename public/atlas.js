const atlas=document.querySelector('.atlas');
if(atlas){
 const groups=[...atlas.querySelectorAll('.atlas-region')],buttons=[...atlas.querySelectorAll('.atlas-legend button')],tooltip=atlas.querySelector('#atlas-tooltip');
 let pinned=null,hovered=null,focused=null;
 function render(){
  const active=hovered||focused||pinned;
  for(const n of [...groups,...buttons]){n.classList.toggle('is-active',n.dataset.continent===active);n.setAttribute('aria-pressed',String(n.dataset.continent===pinned))}
  const region=groups.find(n=>n.dataset.continent===active);
  tooltip.hidden=!region;
  if(region){atlas.querySelector('#atlas-fa').textContent=region.dataset.fa;atlas.querySelector('#atlas-en').textContent=region.dataset.continent;}
 }
 function toggle(name){pinned=pinned===name?null:name;render()}
 for(const n of [...groups,...buttons]){
  const name=n.dataset.continent;
  n.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse'){hovered=name;render()}});
  n.addEventListener('pointerleave',()=>{hovered=null;render()});
  n.addEventListener('focus',()=>{focused=name;render()});
  n.addEventListener('blur',()=>{focused=null;render()});
  n.addEventListener('click',()=>toggle(name));
  n.addEventListener('keydown',e=>{if(n.tagName.toLowerCase()==='g'&&(e.key==='Enter'||e.key===' ')){e.preventDefault();toggle(name)}if(e.key==='Escape'){pinned=null;hovered=null;focused=null;render()}});
 }
 render();
}

