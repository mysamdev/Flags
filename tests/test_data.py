import json,unittest,pathlib,xml.etree.ElementTree as ET,hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
class DataTest(unittest.TestCase):
 def test_catalogue(self):
    rows=json.loads((ROOT/'public/countries.json').read_text())
    prov=json.loads((ROOT/'public/flag-provenance.json').read_text())
    self.assertEqual(len(rows),195)
    self.assertEqual(len({r['code'] for r in rows}),195)
    self.assertEqual(len({r['continent'] for r in rows}),6)
    self.assertEqual(sum(bool(r['flag']) for r in rows),195)
    for r in rows:
        self.assertTrue(all(r[f] for f in ['name','name_en','capital','currency','source','review']))
        for field in ('capital','currency','language','native','sample','cities','industry','exports','imports'):
            self.assertEqual(bool(r[field]),bool(r[field+'_en']),(r['code'],field))
        if r['flag']:
            p=ROOT/'public'/r['flag'];ET.parse(p)
            a=prov[r['code']]
            self.assertIn(a['license'],['Public domain','CC0','CC0 1.0','project-authored draft'])
            if 'sha256' in a:self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),a['sha256'])
        else:self.assertNotIn(r['code'],prov)
 def test_oman_variants(self):
    rows=json.loads((ROOT/'public/countries.json').read_text());r=next(x for x in rows if x['code']=='OM');self.assertEqual(len(r['flag_variants']),2)
    a=json.loads((ROOT/'public/flag-provenance.json').read_text())['OM'];p=ROOT/'public/flags/OM-1995.svg';ET.parse(p);self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),a['variants']['OM-1995.svg']['sha256'])
if __name__=='__main__':unittest.main()
