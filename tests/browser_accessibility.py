import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [390,1920]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(base);page.wait_for_function("() => document.querySelector('flags-game').data?.length===195")
  tab=page.locator('#home-tab-flags');tab.focus();page.keyboard.press('ArrowDown')
  assert page.evaluate("document.activeElement.dataset.homeAction")=='learn'
  page.keyboard.press('ArrowLeft');assert page.evaluate("document.activeElement.dataset.homeAction")=='guess'
  page.keyboard.press('End');assert page.evaluate("document.activeElement.dataset.homeAction")=='review'
  page.keyboard.press('ArrowUp');assert page.evaluate("document.activeElement.id")=='home-tab-flags'
  page.locator('#home-tab-world').click();page.locator('[data-home-action=globe]').click();page.locator('.atlas').wait_for()
  page.locator('#atlas-tv-toggle').click()
  assert page.locator('html').evaluate("e=>e.classList.contains('atlas-tv-mode')")
  page.locator('#home-return').click();page.locator('#home-hub').wait_for()
  page.locator('#home-tab-flags').click();page.locator('[data-home-action=learn]').click();page.locator('flags-game').wait_for()
  page.locator('#home-return').focus();page.keyboard.press('Escape');page.locator('#home-hub').wait_for()
  assert page.locator('.atlas').is_hidden()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('PASS home physical arrow navigation, keyboard focus, TV Escape from hidden atlas',width);page.close()
 b.close()
