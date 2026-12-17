import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in [390,1100]:
  c=b.new_context(viewport={'width':w,'height':1000});page=c.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click()
  page.locator('#atlas-bookmark').click();assert page.locator('#atlas-bookmark').get_attribute('aria-pressed')=='true'
  assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  page.locator('#atlas-study').click();page.locator('#atlas-review-kind').select_option('studied');assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  page.locator('#atlas-review-kind').select_option('remaining');assert page.locator('#atlas-review-count').inner_text().startswith('194 ')
  page.reload();page.locator('.picture').wait_for()
  assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  page.locator('#atlas-review-country').select_option('IR');page.locator('#atlas-review-open').click()
  assert 'Iran' in page.locator('#atlas-country-title').inner_text();page.locator('#atlas-bookmark').click();assert page.locator('#atlas-review-count').inner_text().startswith('0 ')
  page.locator('#atlas-activity').select_option('quiz');assert page.locator('#atlas-review-kind').is_disabled()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');c.close();print('PASS bookmark persistence, studied/remaining lists, review focus, quiz guard',w)
 b.close()
