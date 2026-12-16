import json,urllib.request,tarfile,io,hashlib,base64,math
from pathlib import Path
root=Path.cwd();pub=root/'public'
licenses=[]
for name,version in [('d3-array','3.2.4'),('d3-geo','3.1.1'),('internmap','2.0.3')]:
    with urllib.request.urlopen(f'https://registry.npmjs.org/{name}/{version}',timeout=15) as f:m=json.load(f)
    with urllib.request.urlopen(m['dist']['tarball'],timeout=20) as f:b=f.read()
    assert m['dist']['integrity']=='sha512-'+base64.b64encode(hashlib.sha512(b).digest()).decode()
    with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:
        if name!='internmap':(pub/(name+'.min.js')).write_bytes(t.extractfile('package/dist/'+name+'.min.js').read())
        license=t.extractfile('package/LICENSE').read().decode()
    licenses.append({'name':name,'version':version,'license':m['license'],'integrity':m['dist']['integrity'],'source':m['dist']['tarball'],'notice':license})
(pub/'globe-licenses.json').write_text(json.dumps(licenses,indent=2)+'\n')
# Use the same country geometry and identifiers as the 2D atlas.
import re
from collections import defaultdict
s=(pub/'atlas-fragment.html').read_text()
features=[]
def simplify(points,eps=.12):
    if len(points)<6:return points
    def rdp(a):
        if len(a)<=2:return a
        x,y=a[0];u,v=a[-1];dx=u-x;dy=v-y;den=dx*dx+dy*dy
        def dist(p):
            k=max(0,min(1,((p[0]-x)*dx+(p[1]-y)*dy)/den)) if den else 0
            return (p[0]-x-k*dx)**2+(p[1]-y-k*dy)**2
        k=max(range(1,len(a)-1),key=lambda j:dist(a[j]))
        if dist(a[k])<=eps**2:return [a[0],a[-1]]
        return rdp(a[:k+1])[:-1]+rdp(a[k:])
    # Rings split at farthest point so closed-loop simplification remains valid.
    j=max(range(1,len(points)-1),key=lambda i:(points[i][0]-points[0][0])**2+(points[i][1]-points[0][1])**2)
    a=rdp(points[:j+1])[:-1]+rdp(points[j:])
    return a if len(a)>=4 else points
# Original GeoJSON keeps polygon holes and dateline handling.
source=json.loads((root/'docs/atlas-source.json').read_text())
with urllib.request.urlopen(source['source'],timeout=20) as f:raw=f.read()
assert hashlib.sha256(raw).hexdigest()==source['sha256']
data=json.loads(raw); countries={x['code']:x for x in json.loads((pub/'countries.json').read_text())}
for f in data['features']:
 p=f['properties'];g=f['geometry']
 if not g:continue
 code=p['ISO_A2'];code=code if code in countries else p.get('ISO_A2_EH','')
 if p['ADM0_A3'] in ('IOA','ATC'):code=''
 c=countries.get(code);fa=c['name'] if c else p.get('NAME_FA') or p['NAME'];en=c['name_en'] if c else p['NAME'];reg=c['continent'] if c else p['CONTINENT']
 if reg not in ('North America','South America','Europe','Africa','Asia','Oceania','Antarctica'):reg='Oceania'
 polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
 out=[]
 for poly in polys:
  rings=[]
  for i,ring in enumerate(poly):
   ring=simplify([[round(v,3) for v in x[:2]] for x in ring])
   # D3 spherical winding: exterior clockwise, holes counterclockwise.
   area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]))
   if (i==0 and area>0) or (i>0 and area<0):ring.reverse()
   rings.append(ring)
  out.append(rings)
 features.append({'type':'Feature','properties':{'code':code if c else '', 'fa':fa,'en':en,'continent':reg,'lon':p.get('LABEL_X'),'lat':p.get('LABEL_Y')},'geometry':{'type':'MultiPolygon','coordinates':out}})
assert len(features)==242 and len({f['properties']['code'] for f in features if f['properties']['code']})==195
(pub/'globe-data.json').write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False,separators=(',',':'))+'\n')
print('Globe geometry', (pub/'globe-data.json').stat().st_size,'bytes',sum(len(r) for f in features for poly in f['geometry']['coordinates'] for r in poly),'points; dependencies verified')
