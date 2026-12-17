import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in (320,1100):
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(os.environ['FLAGS_TEST_URL']);page.wait_for_function("() => document.querySelector('#home-progress')?.textContent.includes('0 / 195')")
  page.locator('[data-home-action=learn]').click();page.locator('flags-game').wait_for()
  page.locator('flags-game input[type=search]').fill('JP');page.locator('.flip-button').click();page.locator('.study-mark').click()
  page.locator('#home-return').click();page.locator('#home-hub').wait_for()
  assert '1 / 195' in page.locator('#home-progress').inner_text()
  assert page.locator('#home-hub svg').count()==9
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.reload();page.wait_for_function("() => document.querySelector('#home-progress')?.textContent.includes('1 / 195')")
  print('PASS home progress, real study mark, persistence and responsive cards',width);page.close()
 b.close()
