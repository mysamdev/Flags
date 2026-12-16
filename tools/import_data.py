"""Import factual CC0 metadata and individually labelled public-domain SVGs.
No CC-BY/SA, unknown license, or active/external SVG content is accepted."""
import json, pathlib, urllib.request, urllib.parse, xml.etree.ElementTree as ET, time, collections, hashlib, concurrent.futures
ROOT=pathlib.Path(__file__).resolve().parents[1]
PUB=ROOT/'public'
GROUPS={
'Africa':'DZ AO BJ BW BF BI CV CM CF TD KM CG CD DJ EG GQ ER SZ ET GA GM GH GN GW CI KE LS LR LY MG MW ML MR MU MA MZ NA NE NG RW ST SN SC SL SO ZA SS SD TZ TG TN UG ZM ZW',
'Asia':'AF AM AZ BH BD BT BN KH CN CY GE IN ID IR IQ IL JP JO KZ KW KG LA LB MY MV MN MM NP KP OM PK PS PH QA SA SG KR LK SY TJ TH TL TR TM AE UZ VN YE',
'Europe':'AL AD AT BY BE BA BG HR CZ DK EE FI FR DE GR HU IS IE IT LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH UA GB VA',
'North America':'AG BS BB BZ CA CR CU DM DO SV GD GT HT HN JM MX NI PA KN LC VC TT US',
'South America':'AR BO BR CL CO EC GY PY PE SR UY VE',
'Oceania':'AU FJ KI MH FM NR NZ PW PG WS SB TO TV VU'}
REGION={code:region for region,s in GROUPS.items() for code in s.split()}
assert len(REGION)==195
UA='Flags educational geography data/0.3.0 (https://masirad.ir)'
def fetch(url,timeout=35):
    req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'application/json, image/svg+xml, */*'})
    with urllib.request.urlopen(req,timeout=timeout) as f:return f.read(2_000_001)
def query(q):
    u='https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':q,'format':'json'})
    return json.loads(fetch(u))['results']['bindings']
def value(r,k):return r.get(k,{}).get('value','')
def join(values):return '، '.join(sorted(set(x for x in values if x and not (x.startswith('Q') and x[1:].isdigit()))))
def chunks(seq,n):
    for i in range(0,len(seq),n):yield seq[i:i+n]
old={r['code']:r for r in json.loads((PUB/'countries.json').read_text())}
rows={}
for codes in chunks(sorted(REGION),35):
    vals=' '.join('"'+x+'"' for x in codes)
    q='''SELECT ?item ?iso ?itemLabel ?flag ?capitalLabel ?currencyLabel ?langLabel ?native WHERE { VALUES ?iso { '''+vals+''' } ?item wdt:P297 ?iso. { ?item wdt:P31 wd:Q3624078 } UNION { VALUES ?item { wd:Q35 } } OPTIONAL {?item wdt:P41 ?flag} OPTIONAL {?item wdt:P36 ?capital} OPTIONAL {?item wdt:P38 ?currency} OPTIONAL {?item wdt:P37 ?lang} OPTIONAL {?item wdt:P1705 ?native} SERVICE wikibase:label { bd:serviceParam wikibase:language "fa,en". } }'''
    for r in query(q):
        code=value(r,'iso');item=value(r,'item')
        if not code or not item:continue
        d=rows.setdefault(code,{'item':item,'names':set(),'native':set(),'capital':set(),'currency':set(),'language':set(),'flag':set()})
        if d['item']!=item:raise ValueError('Ambiguous ISO '+code)
        for k,src in [('names','itemLabel'),('native','native'),('capital','capitalLabel'),('currency','currencyLabel'),('language','langLabel'),('flag','flag')]:
            if value(r,src):d[k].add(value(r,src))
    print('metadata',len(rows),flush=True)
assert len(rows)==195,(len(rows),sorted(set(REGION)-set(rows)))
# File licence metadata, not Wikidata's CC0 licence, governs SVG eligibility.
titles={}
for code,d in rows.items():
    if len(d['flag'])==1:
        title='File:'+urllib.parse.unquote(next(iter(d['flag'])).split('/Special:FilePath/',1)[-1]).replace('_',' ')
        if title.lower().endswith('.svg'):titles[code]=title
infos={}
for batch in chunks(list(titles.values()),35):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','format':'json','redirects':1,'prop':'imageinfo','iiprop':'url|extmetadata|sha1','titles':'|'.join(batch)})
    data=json.loads(fetch(u))['query']
    aliases={r['from']:r['to'] for k in ('normalized','redirects') for r in data.get(k,[])}
    for page in data['pages'].values():
        infos[page['title']]=page.get('imageinfo',[{}])[0]
    for src,dest in aliases.items():
        while dest in aliases and aliases[dest]!=dest:dest=aliases[dest]
        if dest in infos:infos[src]=infos[dest]
print('license metadata',len(infos),flush=True)
def validate_svg(b):
    if len(b)>2_000_000 or b'<!ENTITY' in b.upper():return False
    root=ET.fromstring(b)
    if root.tag!='{http://www.w3.org/2000/svg}svg':return False
    for e in root.iter():
        tag=e.tag.rsplit('}',1)[-1].lower()
        if tag in ('script','foreignobject','iframe','image','audio','video','animate','set','animatetransform'):return False
        for k,v in e.attrib.items():
            local=k.rsplit('}',1)[-1].lower()
            if local.startswith('on') or (local=='href' and not v.startswith('#')):return False
            if 'url(' in v.lower() and any(not x.strip(' "\'').startswith('#') for x in __import__('re').findall(r'url\(([^)]*)\)',v,flags=__import__('re').I)):return False
        if tag=='style' and e.text and ('@import' in e.text.lower() or any(not x.strip(' "\'').startswith('#') for x in __import__('re').findall(r'url\(([^)]*)\)',e.text,flags=__import__('re').I))):return False
    return True
def asset(code):
    title=titles.get(code);i=infos.get(title,{})
    meta=i.get('extmetadata',{})
    m=lambda k:meta.get(k,{}).get('value','')
    lic=m('LicenseShortName');copy=m('Copyrighted')
    if lic not in ('Public domain','CC0','CC0 1.0') or copy.lower()!='false':return code,None,'not eligible: '+str(lic)
    url=i.get('url','').split('?',1)[0]
    if not url.startswith('https://upload.wikimedia.org/'):return code,None,'missing safe URL'
    try:
        b=fetch(url)
        if not validate_svg(b):return code,None,'SVG safety review required'
        return code,(b,{'file':title,'source':i.get('descriptionurl',''),'license':lic,'restrictions':m('Restrictions'),'sha256':hashlib.sha256(b).hexdigest()}),None
    except Exception as e:return code,None,str(e)[:160]
accepted={};skipped={}
prior_path=PUB/'flag-provenance.json'
prior=json.loads(prior_path.read_text()) if prior_path.exists() else {}
limited=False
for code in sorted(REGION):
    info=prior.get(code,{})
    path=PUB/'flags'/f'{code}.svg'
    if info.get('license') in ('Public domain','CC0','CC0 1.0') and path.is_file():
        b=path.read_bytes()
        if hashlib.sha256(b).hexdigest()==info.get('sha256') and validate_svg(b):
            accepted[code]=(b,info);continue
    if limited:
        skipped[code]='deferred after HTTP 429';continue
    code,result,err=asset(code)
    if result:accepted[code]=result
    else:
        skipped[code]=err
        if 'HTTP Error 429' in err:limited=True
    time.sleep(2)
print('approved assets',len(accepted),'skipped',len(skipped),flush=True)
out=[];provenance={}
for code in sorted(REGION):
    d=rows[code]
    row={'code':code,'name':join(d['names']) or code,'native':join(d['native']),'language':join(d['language']),'sample':'','capital':join(d['capital']),'currency':join(d['currency']),'continent':REGION[code],'cities':'','industry':'','exports':'','imports':'','flag':None,'review':'imported-unreviewed','source':d['item'].replace('http:','https:')}
    if code in old:
        row.update({k:v for k,v in old[code].items() if k not in ('flag','source','review') and v})
        row['review']=old[code].get('review','review pending')
    # Native country name is a writing sample, not a fabricated phrase.
    if not row['sample']:row['sample']=row['native']
    if code in accepted:
        b,info=accepted[code];(PUB/'flags'/f'{code}.svg').write_bytes(b);row['flag']=f'flags/{code}.svg';provenance[code]=info
    elif code in old and (PUB/'flags'/f'{code}.svg').is_file():
        row['flag']=f'flags/{code}.svg';provenance[code]={'license':'project-authored draft','source':'v0.1.0','review':'geometry review pending'}
    row['name_en']=json.loads((ROOT/'tools'/'country_names_en.json').read_text())[code]
    out.append(row)
from translate_fields import apply
out=apply(out)
(PUB/'countries.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
(PUB/'flag-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
(ROOT/'docs'/'data-import-report.json').write_text(json.dumps({'country_count':len(out),'downloaded':len(accepted),'flags_available':sum(bool(r['flag']) for r in out),'skipped':skipped,'source':'Wikidata CC0; Commons individual public-domain/CC0 metadata; region grouping M49 convention'},ensure_ascii=False,indent=2)+'\n')
print('TOTAL',len(out),'FLAGS',sum(bool(r['flag']) for r in out),flush=True)

