// Portable local-only settings; no identity, tokens, cookies or arbitrary storage keys.
export function setupProfile(atlas,validCodes,categories){
 const box=atlas.querySelector('#atlas-profile'),area=atlas.querySelector('#atlas-profile-json'),status=atlas.querySelector('#atlas-profile-status');
 const entries={
  practice:{key:'flags:practice-history',default:{},valid:v=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.entries(v).every(([k,a])=>validCodes.has(k)&&Array.isArray(a)&&a.length===2&&a.every(n=>Number.isInteger(n)&&n>=0&&n<=1000000))},
  studied:{key:'flags:studied',default:[],valid:v=>Array.isArray(v)&&v.length<=validCodes.size&&new Set(v).size===v.length&&v.every(c=>validCodes.has(c))},
  bookmarks:{key:'flags:atlas-bookmarks',default:[],valid:v=>Array.isArray(v)&&v.length<=validCodes.size&&new Set(v).size===v.length&&v.every(c=>validCodes.has(c))},
  colors:{key:'flags:atlas-paint',default:{},valid:v=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.entries(v).every(([k,c])=>validCodes.has(k)&&typeof c==='string'&&/^#[a-f0-9]{6}$/i.test(c))},
  layers:{key:'flags:geo-layers',default:[],valid:v=>Array.isArray(v)&&v.length<=categories.length&&new Set(v).size===v.length&&v.every(k=>categories.includes(k))},
  view:{key:'flags:atlas-view',default:'globe',raw:true,valid:v=>['globe','flat'].includes(v)},
  style:{key:'flags:atlas-style',default:'color',raw:true,valid:v=>['color','classic','night'].includes(v)},
  illustrated:{key:'flags:atlas-illustrated',default:'0',raw:true,valid:v=>['0','1'].includes(v)},
  motion:{key:'flags:atlas-motion',default:'0',raw:true,valid:v=>['0','1'].includes(v)},
  tv:{key:'flags:atlas-tv',default:'0',raw:true,valid:v=>['0','1'].includes(v)}
 };
 function snapshot(){const settings={};for(const [k,d] of Object.entries(entries)){let v=d.default;try{const raw=localStorage.getItem(d.key);if(raw!==null){const x=d.raw?raw:JSON.parse(raw);if(d.valid(x))v=x}}catch{}settings[k]=v}return {schema:2,settings}}
 function validate(text){
  if(text.length>32768)throw Error('size');
  const obj=JSON.parse(text);
  if(!obj||typeof obj!=='object'||Array.isArray(obj)||Object.keys(obj).sort().join(',')!=='schema,settings'||![1,2].includes(obj.schema))throw Error('schema');
  const s=obj.settings;if(!s||typeof s!=='object'||Array.isArray(s))throw Error('fields');const expected=Object.keys(entries).filter(k=>obj.schema===2||k!=='practice').sort().join(',');if(Object.keys(s).sort().join(',')!==expected)throw Error('fields');if(obj.schema===1)s.practice=snapshot().settings.practice;
  for(const [k,d] of Object.entries(entries))if(!d.valid(s[k]))throw Error('invalid '+k);
  return s
 }
 function exportProfile(){area.value=JSON.stringify(snapshot(),null,2);status.textContent='آماده کپی / Ready to copy';area.focus();area.select()}
 function restore(){
  let s;try{s=validate(area.value)}catch{status.textContent='پشتیبان نامعتبر؛ هیچ تغییری اعمال نشد / Invalid backup; no changes';return}
  if(!confirm('تنظیمات محلی و پیشرفت جایگزین و صفحه دوباره بارگذاری شود؟ / Replace local settings and reload?'))return;
  const before=[];try{for(const d of Object.values(entries))before.push([d.key,localStorage.getItem(d.key)]);for(const [k,d] of Object.entries(entries))localStorage.setItem(d.key,d.raw?s[k]:JSON.stringify(s[k]))}catch{for(const [k,v] of before)try{if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch{}status.textContent='ذخیره ناموفق / Storage failed';return}
  if(document.getElementById('home-hub'))history.replaceState(null,'','#atlas');
  location.reload()
 }
 atlas.querySelector('#atlas-profile-export').onclick=exportProfile;
 atlas.querySelector('#atlas-profile-import').onclick=restore;
 atlas.querySelector('#atlas-profile-clear').onclick=()=>{area.value='';status.textContent=''};
 return {setEnabled(v){box.hidden=!v;if(!v)box.open=false}};
}
