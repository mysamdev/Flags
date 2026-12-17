// Ranked bilingual lookup and keyboard access. No external service.
export function normalizeSearch(s){return String(s||'').normalize('NFKC').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/[\u064b-\u065f]/g,'').replace(/[\u200c\u200d]/g,' ').toLowerCase().trim()}
export function rankSearch(query,fields){
 const q=normalizeSearch(query);if(!q)return -1;
 const a=fields.map(normalizeSearch);
 if(a.some(x=>x===q))return 0;
 if(a.some(x=>x.startsWith(q)))return 1;
 return a.some(x=>x.includes(q))?2:-1
}
export function attachResultKeys(input,results){
 const buttons=()=>[...results.querySelectorAll('button:not(:disabled)')];
 input.addEventListener('keydown',e=>{if(results.hidden)return;let b=buttons();if(!b.length)return;
 if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();e.stopPropagation();b[e.key==='ArrowDown'?0:b.length-1].focus()}
 else if(e.key==='Enter'){e.preventDefault();e.stopPropagation();b[0].click()}
 else if(e.key==='Escape'){e.preventDefault();e.stopPropagation();results.hidden=true}});
 results.addEventListener('keydown',e=>{let b=buttons(),i=b.indexOf(document.activeElement);if(i<0)return;if(e.key==='Escape'){e.preventDefault();e.stopPropagation();results.hidden=true;input.focus()}else if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();e.stopPropagation();b[(i+(e.key==='ArrowDown'?1:-1)+b.length)%b.length].focus()}})
}
