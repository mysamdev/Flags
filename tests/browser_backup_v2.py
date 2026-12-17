import os,json
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [390,1100]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(base+'#atlas');page.locator('.atlas').wait_for()
  page.evaluate("localStorage.setItem('flags:practice-history',JSON.stringify({IR:[3,2]}))")
  def export():
   page.locator('#atlas-profile summary').click()
   page.locator('#atlas-profile-export').click()
   return json.loads(page.locator('#atlas-profile-json').input_value())
  def restore(value):
   page.locator('#atlas-profile-json').fill(json.dumps(value))
   page.once('dialog',lambda d:d.accept())
   with page.expect_navigation():page.locator('#atlas-profile-import').click()
   page.locator('.atlas').wait_for()
  data=export();assert data['schema']==2 and data['settings']['practice']=={'IR':[3,2]},data
  bad=json.loads(json.dumps(data));bad['settings']['practice']={'ZZ':[1,-1]}
  page.locator('#atlas-profile-json').fill(json.dumps(bad));page.locator('#atlas-profile-import').click()
  assert 'Invalid backup' in page.locator('#atlas-profile-status').inner_text()
  assert page.evaluate("JSON.parse(localStorage.getItem('flags:practice-history'))")=={'IR':[3,2]}
  legacy=json.loads(json.dumps(data));legacy['schema']=1;del legacy['settings']['practice']
  restore(legacy)
  assert page.evaluate("JSON.parse(localStorage.getItem('flags:practice-history'))")=={'IR':[3,2]}
  data=export();data['settings']['practice']={'JP':[1,4]};data['settings']['view']='flat'
  restore(data)
  assert page.evaluate("JSON.parse(localStorage.getItem('flags:practice-history'))")=={'JP':[1,4]}
  assert page.locator('.atlas-map').is_visible()
  page.locator('#atlas-review-kind').select_option('practice')
  assert page.locator('#atlas-review-country option[value=JP]').count()==1
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('PASS backup schema 2, invalid count rejection, schema 1 migration and restored review',width);page.close()
 b.close()
