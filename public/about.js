const dialog=document.querySelector('#about-dialog'),open=document.querySelector('#about-open'),close=document.querySelector('#about-close'),details=document.querySelector('#about-details');
const repo='https://github.com/mysamdev/Flags';
let previousFocus=null,start=null;
const version=v=>typeof v==='string'&&/^\d+\.\d+\.\d+$/.test(v)?v:null;
const commit=v=>typeof v==='string'&&/^(?:[a-f0-9]{40}|[a-f0-9]{64})$/.test(v)?v:null;
function row(label,value,href){const dt=document.createElement('dt'),dd=document.createElement('dd'),n=document.createElement(href?'a':'bdi');dt.textContent=label;n.textContent=value||'نامشخص';n.dir='auto';if(href){n.href=href;n.rel='noopener noreferrer'}dd.append(n);details.append(dt,dd)}
function render(info){
 details.replaceChildren();
 const web=version(info.web),pwa=version(info.pwa),android=version(info.android),hash=commit(info.commit);
 row('نسخه موتور Web',web,web?repo+'/releases/tag/v'+web:null);
 if(android){row('نسخه Android',android,repo+'/releases/tag/android-v'+android);row('شماره Build',Number.isInteger(info.build)?String(info.build):null);row('Package ID','ir.masirad.flags');row('نوع اجرا','مستقل و آفلاین')}
 else {row('نسخه PWA',pwa,pwa?repo+'/releases/tag/pwa-v'+pwa:null);row('نوع اجرا','Web / PWA')}
 const branch=typeof info.branch==='string'&&/^[a-zA-Z0-9._/-]{1,100}$/.test(info.branch)?info.branch:null;
 row('شاخه',branch,branch?repo+'/tree/'+encodeURIComponent(branch):null);
 row('Commit',hash?hash.slice(0,12):null,hash?repo+'/commit/'+hash:null);
 row('توسعه‌دهنده','Masirad');row('وب‌سایت','flags.masirad.ir','https://flags.masirad.ir');row('مخزن و انتشارها','mysamdev/Flags',repo+'/releases');
}
render({});
open.addEventListener('click',()=>{previousFocus=document.activeElement;dialog.showModal();close.focus()});
close.addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{if(previousFocus?.isConnected)previousFocus.focus();start=null});
const outside=e=>{const r=dialog.getBoundingClientRect();return e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom};
dialog.addEventListener('pointerdown',e=>{start=e.target===dialog&&outside(e)&&e.isPrimary&&e.button===0?{id:e.pointerId,x:e.clientX,y:e.clientY}:null});
dialog.addEventListener('pointercancel',()=>start=null);
dialog.addEventListener('pointerup',e=>{if(start&&start.id===e.pointerId&&e.target===dialog&&outside(e)&&Math.hypot(e.clientX-start.x,e.clientY-start.y)<8){dialog.close()}start=null});
fetch('./build-info.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(render).catch(()=>{});
