"""Generate a small interactive world atlas from public-domain Natural Earth map units."""
import urllib.request,json,hashlib,html
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
url='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/ne_110m_admin_0_map_units.geojson'
with urllib.request.urlopen(url,timeout=20) as f:raw=f.read()
data=json.loads(raw)
names={'North America':'آمریکای شمالی','South America':'آمریکای جنوبی','Europe':'اروپا','Africa':'آفریقا','Asia':'آسیا','Oceania':'اقیانوسیه','Antarctica':'جنوبگان'}
paths=defaultdict(list)
def clip(ring,limit,west):
    out=[]
    prev=ring[-1]
    def inside(p):return p[0]<=limit if west else p[0]>=limit
    for cur in ring:
        if inside(cur)!=inside(prev):
            t=(limit-prev[0])/(cur[0]-prev[0])
            out.append([limit,prev[1]+t*(cur[1]-prev[1])])
        if inside(cur):out.append(cur)
        prev=cur
    return out
def project(p):
    lon,lat=p[:2]
    # Compact equirectangular overview with full polar extent.
    return f'{(lon+180)*2.5+10:.1f} {(90-lat)*2.5+10:.1f}'
def path(rings):
    return ' '.join('M'+'L'.join(project(p) for p in ring)+'Z' for ring in rings if len(ring)>2)
for f in data['features']:
    pr=f['properties']; c=pr['CONTINENT'];g=f['geometry']
    if c not in names or not g:continue
    polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for poly in polys:
        if pr['ADMIN']=='Russia':
            # Educational approximation of the Ural separation; eastern antimeridian islands are Asia.
            if max(p[0] for p in poly[0])<0:paths['Asia'].append(path(poly));continue
            for reg,west in [('Europe',True),('Asia',False)]:
                part=path([clip(r,60,west) for r in poly])
                if part:paths[reg].append(part)
        else:paths[c].append(path(poly))
assert set(paths)==set(names)
parts=['<svg class="atlas-map" viewBox="0 0 920 470" xmlns="http://www.w3.org/2000/svg" aria-label="World continents — قاره‌های جهان" role="group">']
for c,fa in names.items():
    parts.append('<g class="atlas-region" data-continent="'+c+'" data-fa="'+fa+'" tabindex="0" role="button" aria-pressed="false" aria-label="'+fa+' — '+c+'">')
    parts.append('<path fill-rule="evenodd" d="'+' '.join(paths[c])+'"/></g>')
parts.append('</svg>')
svg=''.join(parts)
section='<section class="atlas panel" aria-labelledby="atlas-title"><div class="atlas-heading"><h2 id="atlas-title">اطلس قاره‌ها <bdi lang="en" dir="ltr">World Atlas</bdi></h2><p>برای مشاهده محدوده و نام قاره، نشانگر را روی نقشه ببرید یا آن را لمس کنید.</p></div><div class="atlas-stage">'+svg+'<div class="atlas-tooltip" id="atlas-tooltip" hidden aria-live="polite"><span id="atlas-fa"></span><bdi id="atlas-en" lang="en" dir="ltr"></bdi></div></div><div class="atlas-legend" aria-label="قاره‌ها">'
for c,fa in names.items():section+='<button type="button" data-continent="'+c+'" aria-pressed="false"><span>'+fa+'</span><bdi lang="en" dir="ltr">'+c+'</bdi></button>'
section+='</div><small class="atlas-note">نمای کلی آموزشی؛ مرز قاره‌ها تقریبی است. <bdi lang="en" dir="ltr">Natural Earth · Public Domain</bdi></small></section>'
p=root/'public/index.html';s=p.read_text();assert '<flags-game>' in s
start=s.find('<section class="atlas panel"')
if start!=-1:s=s[:start]+s[s.index('<flags-game>',start):]
s=s.replace('<flags-game>',section+'<flags-game>',1)
p.write_text(s)
(root/'docs/atlas-source.json').write_text(json.dumps({'source':url,'license':'Public domain','terms':'https://www.naturalearthdata.com/about/terms-of-use/','sha256':hashlib.sha256(raw).hexdigest(),'scale':'1:110m','method':'Map-unit continent grouping, approximate Russia split at 60 E; not a legal or precise physical boundary map','regions':list(names)},indent=2)+'\n')
print('atlas generated',len(svg),'bytes',len(paths),'regions')

