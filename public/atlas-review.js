// Local bookmark collection, separate from mastery and quiz score.
const KEY='flags:atlas-bookmarks';
export function bookmarks(){try{const a=JSON.parse(localStorage.getItem(KEY)||'[]');return new Set(Array.isArray(a)?a.filter(c=>typeof c==='string'&&/^[A-Z]{2}$/.test(c)):[])}catch{return new Set()}}
export function toggleBookmark(code){const s=bookmarks();if(!/^[A-Z]{2}$/.test(code))return s;s.has(code)?s.delete(code):s.add(code);try{localStorage.setItem(KEY,JSON.stringify([...s].sort()))}catch{return bookmarks()}window.dispatchEvent(new Event('flags-bookmarks-change'));return s}
