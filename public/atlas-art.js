// Original project-authored schematic icons, not photographs or scale drawings.
// Only static geometry is accepted; no remote assets or user-supplied SVG.
const NS='http://www.w3.org/2000/svg';
const elem=(tag,attrs)=>{const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n};
const shapes={
 mountain:'M2 25 12 7l7 11 5-7 10 14Z M8 14l4-7 5 8-5-3Z',
 waterfall:'M3 5h23v5H12v15H5V10H3Z M16 12h4v13h-4Z M24 12h4v13h-4Z M2 28h31',
 river:'M3 5C33 2 3 16 24 20S27 32 5 29',
 lake:'M3 16C3 5 31 5 33 16S21 30 9 25 3 16 3 16Z M9 17h17 M12 21h11',
 sea:'M2 11q4-6 8 0t8 0t8 0t8 0 M2 20q4-6 8 0t8 0t8 0t8 0 M8 28h20',
 city:'M3 29V15h8v14M11 29V5h12v24M23 29V12h10v17M15 10h4M15 15h4M15 20h4M5 19h3M26 17h4M26 22h4M1 29h34',
 landmark:'M2 29h32M5 26h26M8 13v13M15 13v13M21 13v13M28 13v13M3 12 18 3l15 9Z',
 Q243:'M7 29 18 3l11 26M11 20h14M14 13h8M5 29h26M12 29l6-8 6 8',
 Q9141:'M3 29h30M8 29V16h20v13M11 16q0-7 7-11 7 4 7 11M18 5V2M4 29V8h3v21M29 29V8h3v21M15 29v-7q3-4 6 0v7',
 Q12501:'M2 29 8 20 15 23 22 13 29 16 34 8M2 24l6-9 7 3 7-10 7 3 5-8M8 15v5M22 8v5',
 Q676203:'M2 29 8 14l8 5L24 5l10 24M5 29h26M8 25h20M12 21h12',
 Q10285:'M3 29V12q14-9 30-2v19ZM3 20h30M8 28v-5q3-3 6 0v5M21 28v-5q3-3 6 0v5M8 18v-4h5v4M21 18v-4h5v4',
 Q129072:'M2 29h32M5 26h26M8 26V9M14 26V9M22 26V9M28 26V9M5 9h6V5H5ZM25 9h6V5h-6ZM12 9h4V3h-4ZM20 9h4V3h-4Z',
 Q37200:'M2 29 18 4l16 25ZM18 4l5 25M9 29l9-15',
 Q5788:'M3 29h30M6 29V12h24v17M3 12 18 3l15 9M12 12v17M24 12v17M16 29v-7h4v7M9 8h18',
 Q9202:'M13 29h13M16 26l-1-12 5-4 4 7v9M20 10V5M17 7l3-4 3 4M15 14 8 6M8 6V2M5 2h6M24 18l5-3',
 Q45178:'M2 29h32M4 26q6-17 13-21-1 13-6 21M11 26q9-15 17-17-2 12-9 17M20 26q8-10 14-9l-3 9Z',
 Q43473:'M2 29h32M5 29V17l5-7 5 7v12M14 29V12l4-9 4 9v17M21 29V17l5-7 5 7v12M2 25h32',
 Q5859:'M2 29h32M6 25h24M9 21h18M12 17h12M15 13h6V8h-6ZM18 13v16',
 Q79961:'M14 29h8M16 28V12L3 9V6l13 3V5q2-4 4 0v4l13-3v3l-13 3v16',
 Q39671:'M3 29V10h6v19M12 29V8h5v21M21 29V9h5v20M29 29V13h4v16M2 10h16V5H2ZM20 13h14V8H20Z'
};
export function illustration(f){
 const svg=elem('svg',{viewBox:'0 0 36 34',class:'atlas-art','aria-hidden':'true',focusable:'false'});
 const key=shapes[f.id]?f.id:f.properties.kind;
 const color=({mountain:'#587c6d',waterfall:'#277eab',river:'#277eab',lake:'#328cba',sea:'#267a9e',city:'#485b92',landmark:'#986322'})[f.properties.kind]||'#986322';
 svg.append(elem('rect',{x:0,y:0,width:36,height:34,rx:7,fill:'#fff8e6'}));
 svg.append(elem('path',{d:shapes[key]||shapes.landmark,stroke:color,fill:'none','stroke-width':1.9,'stroke-linecap':'round','stroke-linejoin':'round'}));
 return svg
}
export function decorativeScene(){
 const svg=elem('svg',{viewBox:'0 0 320 38',class:'atlas-scene-art','aria-hidden':'true',focusable:'false'});
 const icons=[
 ['atlas-cloud','M2 15q0-6 6-6 2-8 10-5 5 0 6 6 8-1 8 5 0 4-5 4H7q-5 0-5-4Z','#b9dbe8',25,5],
 ['atlas-plane','M2 11 15 8 12 2h4l7 5 8-1 2 3-10 4-4 8h-4l1-8-9 1Z','#39799b',142,4],
 ['atlas-ship','M2 19h31l-6 7H8Z M8 17V9h17v8M13 7V2h7v5','#a26a36',253,1]
 ];
 for(const [cls,d,fill,x,y] of icons){const g=elem('g',{transform:'translate('+x+' '+y+')'});g.append(elem('path',{d,fill,stroke:'#244e64','stroke-width':.8,class:cls}));svg.append(g)}
 return svg
}
