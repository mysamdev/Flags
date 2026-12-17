import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in [390,1100]:
  c=b.new_context(viewport={'width':w,'height':1000});page=c.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  s=page.locator('#atlas-search');s.fill('Oman');assert page.locator('#atlas-results button').first.inner_text()=='عمان — Oman'
  s.press('ArrowDown');assert page.evaluate("document.activeElement.textContent")== 'عمان — Oman';page.keyboard.press('Enter');assert 'Oman' in page.locator('#atlas-country-title').inner_text()
  s.fill('Tehran');s.press('Enter');assert 'Iran' in page.locator('#atlas-country-title').inner_text()
  page.locator('#atlas-geography input[value=landmark]').check();page.locator('#atlas-feature-search').fill('Persepolis');assert page.locator('#atlas-geo-select option').count()==2
  page.locator('#atlas-geo-select').select_option('Q129072');assert 'Persepolis' in page.locator('#atlas-geo-details').inner_text()
  page.locator('#atlas-activity').select_option('geoquiz');assert page.locator('#atlas-feature-search').is_disabled()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');c.close();print('PASS ranked search, capital lookup, keyboard, filtered geographic picker',w)
 b.close()
