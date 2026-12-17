import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in (390,1100):
  page=b.new_page(viewport={'width':w,'height':1000});page.goto(os.environ['FLAGS_TEST_URL']);page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click()
  page.wait_for_function("() => document.querySelector('#atlas-facts').textContent.includes('Tehran')")
  assert 'Draft facts' in page.locator('#atlas-facts').inner_text()
  assert page.locator('#atlas-facts a').filter(has_text='Selected cities source').count()==1
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.close();print('PASS selected city facts and source link',w)
 b.close()
