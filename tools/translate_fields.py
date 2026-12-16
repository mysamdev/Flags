"""Translate existing draft facts without claiming factual validation."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def apply(rows):
    m=json.loads((ROOT/'tools/field_names_en.json').read_text())
    def translated(s,group):
        out=[]
        for v in s.split('،'):
            v=v.strip()
            if not v:continue
            val=m[group].get(v)
            if val is None and group=='language':val=m[group].get(v.removeprefix('زبان '))
            if val is None and v.isascii():val=v
            if val is None:return ''
            out.append(val)
        return ', '.join(out)
    for r in rows:
        code=r['code']
        for f in ('capital','cities'):
            r[f+'_en']=m[f].get(code,'') if r[f] and r[f]==m[f+'_source'].get(code) else ''
        for f in ('currency','language'):r[f+'_en']=translated(r[f],f)
        for f in ('industry','exports','imports'):r[f+'_en']=translated(r[f],'economy')
        r['native_en']=r['name_en'] if r['native'] else ''
        r['sample_en']=m['sample_phrase'].get(code,'') if r['sample'] and r['sample']==m['sample_source'].get(code) else (r['name_en'] if r['sample'] and r['sample']==r['native'] else '')
        r['translation_review']='English rendering of existing draft; factual review still pending'
    return rows
if __name__=='__main__':
    p=ROOT/'public/countries.json';rows=apply(json.loads(p.read_text()));p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    print({f:sum(bool(r.get(f+'_en')) for r in rows) for f in ['capital','currency','language','cities','industry','exports','imports','native','sample']})
