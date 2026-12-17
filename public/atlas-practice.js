// Local practice history; counts are practice signals, not measured mastery.
const KEY='flags:practice-history';
export function practiceHistory(){try{const v=JSON.parse(localStorage.getItem(KEY)||'{}');return Object.fromEntries(Object.entries(v||{}).filter(([k,a])=>/^[A-Z]{2}$/.test(k)&&Array.isArray(a)&&a.length===2&&a.every(n=>Number.isInteger(n)&&n>=0&&n<=1000000)))}catch{return {}}}
export function recordPractice(code,correct){if(!/^[A-Z]{2}$/.test(code)||typeof correct!=='boolean')return;const h=practiceHistory(),a=h[code]||[0,0];const i=correct?0:1;a[i]=Math.min(1000000,a[i]+1);h[code]=a;try{localStorage.setItem(KEY,JSON.stringify(h))}catch{return}window.dispatchEvent(new Event('flags-practice-change'))}
