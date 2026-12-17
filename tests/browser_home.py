import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in (320,390,1100):
  page=b.new_page(viewport={'width':w,'height':1000},reduced_motion='reduce');page.goto(os.environ['FLAGS_TEST_URL']);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  assert page.locator('#home-hub [role=tab]').count()==3
  assert page.locator('#home-hub button[data-home-action] svg').count()==9
  assert page.locator('#home-panel-flags .home-card:visible').count()==3
  assert len(page.locator('#home-panel-flags .home-card').evaluate_all("a=>[...new Set(a.map(e=>Math.round(e.getBoundingClientRect().top)))]"))==1
  page.locator('[data-home-action=guess]').click();assert page.locator('.controls select').nth(2).input_value()=='flag'
  page.locator('[data-home-action=learn]').click();assert page.locator('.controls select').nth(2).input_value()=='learn'
  page.locator('#home-tab-world').click();page.locator('[data-home-action=continents]').click();assert page.locator('#atlas-mode').input_value()=='continent';assert page.locator('#atlas-view').input_value()=='flat'
  page.locator('[data-home-action=globe]').click();assert page.locator('#atlas-view').input_value()=='globe';assert page.locator('#atlas-mode').input_value()=='country'
  page.locator('[data-home-action=geoquiz]').click();assert page.locator('#atlas-activity').input_value()=='geoquiz'
  page.locator('#home-tab-history').click();page.locator('[data-home-action=af]').click();assert 'Afghanistan' in page.locator('#atlas-country-title').inner_text()
  page.locator('[data-home-action=om]').click();assert 'Oman' in page.locator('#atlas-country-title').inner_text();assert page.locator('#atlas-facts .flag-variants img').count()==2
  page.locator('#home-tab-history').focus();page.keyboard.press('Home');assert page.locator('#home-tab-flags').get_attribute('aria-selected')=='true'
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.close();print('PASS three tabs, nine SVG cards, real activity routing, keyboard and three-column layout',w)
 b.close()
