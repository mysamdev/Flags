import os,json
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in [390,1100]:
  c=b.new_context(viewport={'width':w,'height':1000});page=c.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click();page.locator('#atlas-bookmark').click();page.locator('#atlas-study').click()
  page.locator('#atlas-profile summary').click();page.locator('#atlas-profile-export').click();area=page.locator('#atlas-profile-json')
  raw=json.loads(area.input_value());assert raw['settings']['bookmarks']==['IR'] and raw['settings']['studied']==['IR']
  bad=json.loads(area.input_value());bad['settings']['password']='not allowed';area.fill(json.dumps(bad));page.locator('#atlas-profile-import').click()
  assert 'Invalid backup' in page.locator('#atlas-profile-status').inner_text();assert page.evaluate("localStorage.getItem('flags:studied')")=='["IR"]'
  raw['settings']['bookmarks']=['JP'];raw['settings']['studied']=['JP','CA'];raw['settings']['view']='flat'
  area.fill(json.dumps(raw));page.once('dialog',lambda d:d.accept())
  with page.expect_navigation():page.locator('#atlas-profile-import').click()
  page.locator('.picture').wait_for();assert page.locator('#atlas-study-count').inner_text().startswith('2 / 195')
  assert page.locator('.atlas-map').is_visible();assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  page.locator('#atlas-review-country').select_option('JP');page.locator('#atlas-review-open').click();assert 'Japan' in page.locator('#atlas-country-title').inner_text()
  page.locator('#atlas-activity').select_option('quiz');assert page.locator('#atlas-profile').is_hidden()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');c.close();print('PASS portable profile, rejected unknown key, explicit restore, persistence, quiz guard',w)
 b.close()
