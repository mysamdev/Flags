import json,unittest,pathlib,xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
class DataTest(unittest.TestCase):
 def test_seed(self):
    rows=json.loads((ROOT/'public/countries.json').read_text())
    self.assertEqual(len(rows),len({r['code'] for r in rows}))
    self.assertEqual(len({r['continent'] for r in rows}),6)
    for r in rows:
        self.assertTrue(all(r[f] for f in ['native','sample','language','currency','capital','cities','industry','exports','imports']))
        ET.parse(ROOT/'public'/r['flag'])
if __name__=='__main__':unittest.main()
