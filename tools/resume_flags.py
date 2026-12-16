"""Resume public-domain flag coverage without altering existing curated flags or factual rows."""
import json,re,hashlib,time,urllib.request,urllib.parse,urllib.error,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PUB=ROOT/'public'; REPORT=ROOT/'docs/flag-coverage.json'
UA='MasiradFlags/0.7 (https://flags.masirad.ir; educational atlas)'
def request(url,limit=2_000_001):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=15) as f:return f.read(limit)
def api(host,params):
 d=json.loads(request('https://'+host+'/w/api.php?'+urllib.parse.urlencode(dict(params,format='json')),24_000_000))
 if 'error' in d:raise RuntimeError(d['error'])
 return d
def validate(b):
 if len(b)>2_000_000 or b'<!ENTITY' in b.upper():return False
 root=ET.fromstring(b)
 if root.tag!='{http://www.w3.org/2000/svg}svg':return False
 for e in root.iter():
  t=e.tag.rsplit('}',1)[-1].lower()
  if t in ('script','foreignobject','iframe','image','audio','video','animate','set','animatetransform','animatemotion'):return False
  for k,v in e.attrib.items():
   k=k.rsplit('}',1)[-1].lower()
   if k.startswith('on') or (k=='href' and not v.startswith('#')):return False
   if any(not x.strip(' "\'').startswith('#') for x in re.findall(r'url\(([^)]*)\)',v,re.I)):return False
  if t=='style' and e.text and ('@import' in e.text.lower() or any(not x.strip(' "\'').startswith('#') for x in re.findall(r'url\(([^)]*)\)',e.text,re.I))):return False
 return True
def save(p,v):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n');tmp.replace(p)
def batches(a,n):
 for i in range(0,len(a),n):yield a[i:i+n]
def main():
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--metadata',action='store_true');parser.add_argument('--limit',type=int,default=5);a=parser.parse_args()
 rows=json.loads((PUB/'countries.json').read_text());prov=json.loads((PUB/'flag-provenance.json').read_text())
 report=json.loads(REPORT.read_text()) if REPORT.exists() else {'candidates':{},'skipped':{}}
 missing=[r for r in rows if not r['flag']]
 if a.metadata:
  for batch in batches(missing,30):
   ids={r['source'].rsplit('/',1)[-1]:r['code'] for r in batch}
   try:d=api('www.wikidata.org',{'action':'wbgetentities','ids':'|'.join(ids),'props':'claims'})
   except urllib.error.HTTPError as e:
    if e.code==429:print('RATE_LIMIT',e.headers.get('Retry-After'));return
    raise
   titles={}
   for q,v in d['entities'].items():
    claims=[x for x in v.get('claims',{}).get('P41',[]) if x['rank']!='deprecated' and not x.get('qualifiers',{}).get('P582')]
    pref=[x for x in claims if x['rank']=='preferred'];claims=pref or claims
    names={x.get('mainsnak',{}).get('datavalue',{}).get('value','') for x in claims};names={s for s in names if isinstance(s,str) and s.lower().endswith('.svg')}
    if len(names)==1:titles[ids[q]]='File:'+next(iter(names)).replace('_',' ')
    else:report['skipped'][ids[q]]='ambiguous or missing current SVG'
   if not titles:continue
   time.sleep(2)
   try:d=api('commons.wikimedia.org',{'action':'query','redirects':1,'prop':'imageinfo','iiprop':'url|extmetadata|sha1','titles':'|'.join(titles.values())})['query']
   except urllib.error.HTTPError as e:
    if e.code==429:print('RATE_LIMIT',e.headers.get('Retry-After'));save(REPORT,report);return
    raise
   aliases={x['from']:x['to'] for k in ('normalized','redirects') for x in d.get(k,[])}
   pages={p['title']:p.get('imageinfo',[{}])[0] for p in d['pages'].values()}
   for c,t in titles.items():
    dest=t
    for _ in range(8):
     if dest not in aliases:break
     dest=aliases[dest]
    i=pages.get(dest,{});m=i.get('extmetadata',{});val=lambda k:m.get(k,{}).get('value','')
    lic=val('LicenseShortName');url=i.get('url','')
    if lic in ('Public domain','CC0','CC0 1.0') and val('Copyrighted').lower()=='false' and url.startswith('https://upload.wikimedia.org/'):
     report['candidates'][c]={'file':dest,'source':i.get('descriptionurl',''),'license':lic,'restrictions':val('Restrictions'),'url':url,'source_sha1':i.get('sha1','')}
    else:report['skipped'][c]='license not admitted: '+lic
   save(REPORT,report);print('metadata candidates',len(report['candidates']),flush=True);time.sleep(2)
 else:
  n=0
  for r in missing:
   c=r['code'];i=report['candidates'].get(c)
   if not i or c in report['skipped']:continue
   if n>=a.limit:break
   n+=1
   try:
    b=request(i['url'])
    if not validate(b):raise ValueError('SVG safety review required')
    if i['source_sha1'] and hashlib.sha1(b).hexdigest()!=i['source_sha1']:raise ValueError('source checksum mismatch')
    p=PUB/'flags'/f'{c}.svg';p.write_bytes(b);r['flag']=f'flags/{c}.svg';prov[c]={k:v for k,v in i.items() if k!='url'};prov[c]['sha256']=hashlib.sha256(b).hexdigest()
    save(PUB/'countries.json',rows);save(PUB/'flag-provenance.json',prov);print('added',c,flush=True)
   except urllib.error.HTTPError as e:
    if e.code==429:print('RATE_LIMIT',e.headers.get('Retry-After'),flush=True);break
    report['skipped'][c]=str(e)
   except Exception as e:report['skipped'][c]=str(e)
   time.sleep(2)
  report['flags_available']=sum(bool(r['flag']) for r in rows);report['country_count']=len(rows);save(REPORT,report);print('TOTAL',report['flags_available'],flush=True)
if __name__=='__main__':main()
