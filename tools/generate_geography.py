"""Build small educational geographical overlays from pinned Natural Earth and Wikidata CC0."""
import json,urllib.request,urllib.parse,hashlib,collections,math,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
base='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/geojson/'
ua={'User-Agent':'MasiradFlags/0.8 (https://flags.masirad.ir; educational atlas)'}
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers=ua),timeout=20) as f:return f.read()
def wd(params):
 return json.loads(get('https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode(dict(params,format='json'))))
features=[];sources=[]
def add(id,kind,fa,en,g,source,description=None):
 assert fa and en and g
 features.append({'type':'Feature','id':id,'properties':{'kind':kind,'fa':fa,'en':en,'source':source,**({'detail':description} if description else {})},'geometry':g})
def roundgeo(x):
 if isinstance(x,list):return [roundgeo(v) for v in x]
 return round(x,3)
def fix(g):
 g={'type':g['type'],'coordinates':roundgeo(g['coordinates'])}
 if g['type'] in ('Polygon','MultiPolygon'):
  for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
   for i,r in enumerate(poly):
    area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]))
    if (i==0 and area>0) or (i>0 and area<0):r.reverse()
 return g
for name,kind in [('ne_110m_rivers_lake_centerlines','river'),('ne_110m_lakes','lake'),('ne_110m_geography_marine_polys','sea'),('ne_50m_geography_regions_points','waterfall')]:
 url=base+name+'.geojson';raw=get(url);d=json.loads(raw);sources.append({'source':url,'sha256':hashlib.sha256(raw).hexdigest(),'license':'Public domain'})
 for idx,f in enumerate(d['features']):
  p=f['properties'];en=p.get('name_en') or p.get('name');fa=p.get('name_fa')
  if not en or not fa or not f['geometry']:continue
  if kind=='river' and (p['featurecla']!='River'):continue
  if kind=='sea' and p['featurecla']=='ocean':continue
  if kind=='waterfall' and p['featurecla']!='waterfall':continue
  add('ne-'+kind+'-'+str(p['ne_id'])+'-'+str(idx),kind,fa,en,fix(f['geometry']),url)
# Exact entity names, verified by English label and coordinate claim; no arbitrary image licences.
points={'mountain':'Q513 Q43512 Q39231 Q40758 Q39739 Q130018 Q43105 Q583 Q178167 Q163758 Q7296','landmark':'Q243 Q9141 Q12501 Q676203 Q10285 Q129072 Q37200 Q5788 Q9202 Q45178 Q43473 Q5859 Q79961 Q39671'}
for kind,ids in points.items():
 entities=wd({'action':'wbgetentities','ids':'|'.join(ids.split()),'props':'labels|claims','languages':'en|fa'})['entities']
 for q,v in entities.items():
  en=v.get('labels',{}).get('en',{}).get('value');fa=v.get('labels',{}).get('fa',{}).get('value')
  c=[x['mainsnak']['datavalue']['value'] for x in v.get('claims',{}).get('P625',[]) if x['rank']!='deprecated' and x['mainsnak'].get('datavalue')]
  if q=='Q7296' and 'kilimanjaro' not in (en or '').lower():continue
  if not en or not fa or not c:continue
  c=c[0];assert c['globe'].endswith('/Q2');lon,lat=c['longitude'],c['latitude'];assert -180<=lon<=180 and -90<=lat<=90
  add(q,kind,fa,en,{'type':'Point','coordinates':[round(lon,4),round(lat,4)]},'https://www.wikidata.org/wiki/'+q)
  print(q,kind,en,fa,flush=True)
# Populated places: selected capitals, world cities and large settlements; not a legal capital list.
url=base+'ne_50m_populated_places.geojson';raw=get(url);sources.append({'source':url,'sha256':hashlib.sha256(raw).hexdigest(),'license':'Public domain'})
for f in json.loads(raw)['features']:
 p=f['properties'];fa=p.get('NAME_FA');en=p.get('NAME_EN')
 if not fa or not en or not (p['ADM0CAP']==1 or p['WORLDCITY']==1 or p['POP_MAX']>=3000000):continue
 if f['geometry']['type']!='Point':continue
 add('ne-city-'+str(p['NE_ID']),'city',fa,en,fix(f['geometry']),url)
 features[-1]['properties']['country_code']=p.get('ISO_A2','')
 features[-1]['properties']['source_capital']=p['ADM0CAP']==1
assert len({f['id'] for f in features})==len(features)
p=ROOT/'public/geography-data.json';p.write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False,separators=(',',':'))+'\n')
report={'sources':sources,'points_source':'Wikidata structured data CC0; per-feature entity URLs','counts':dict(collections.Counter(f['properties']['kind'] for f in features)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'limitations':'Selected features only; simplified geometry at source scale; point landmarks are not exact site boundaries; no DEM/terrain or photography.'}
(ROOT/'docs/geography-source.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(report['counts'],p.stat().st_size)
