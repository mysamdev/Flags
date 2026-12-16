// Local, explicit study marks; no account or tracking.
const KEY='flags:studied';
export function studied(){try{const a=JSON.parse(localStorage.getItem(KEY)||'[]');return new Set(Array.isArray(a)?a.filter(x=>typeof x==='string'&&/^[A-Z]{2}$/.test(x)):[])}catch{return new Set()}}
export function toggleStudy(code){const s=studied();if(!/^[A-Z]{2}$/.test(code))return s;s.has(code)?s.delete(code):s.add(code);try{localStorage.setItem(KEY,JSON.stringify([...s].sort()))}catch{return studied()}window.dispatchEvent(new Event('flags-study-change'));return s}
export function studyButton(code){const b=document.createElement('button');b.type='button';b.className='study-mark';const update=()=>{const yes=studied().has(code);b.textContent=yes?'✓ مطالعه شد / Studied':'ثبت مطالعه / Mark studied';b.setAttribute('aria-pressed',String(yes))};b.onclick=()=>{toggleStudy(code);update()};update();return b}
