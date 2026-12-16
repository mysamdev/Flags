// Historical flag variants are educational comparisons, not additional countries.
export function flagVariants(c){
 const items=c?.flag_variants;if(!Array.isArray(items)||items.length<2)return null;
 const section=document.createElement('section');section.className='flag-variants';
 const title=document.createElement('h3');title.textContent='طرح‌های پرچم / Flag variants';section.append(title);
 const grid=document.createElement('div');grid.className='flag-variants-grid';
 for(const item of items){if(!/^flags\/[A-Z]{2}(?:-\d{4})?\.svg$/.test(item.flag))continue;const fig=document.createElement('figure'),im=document.createElement('img'),cap=document.createElement('figcaption'),fa=document.createElement('span'),en=document.createElement('bdi');im.src=item.flag;im.alt=item.label_fa+' — '+item.label_en;fa.textContent=item.label_fa;en.textContent=item.label_en;en.lang='en';en.dir='ltr';cap.append(fa,en);fig.append(im,cap);grid.append(fig)}
 section.append(grid);return section
}
