import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,1100]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(os.environ['FLAGS_TEST_URL']+'#history');page.locator('#historical-game').wait_for()
  page.locator('#historical-start').click()
  missed=None
  for i in range(3):
   target=page.locator('#historical-image').get_attribute('src')
   if i==0:
    missed=target;page.locator('#historical-options button:not([data-flag="'+target+'"])').first.click()
   else:page.locator('#historical-options button[data-flag="'+target+'"]').click()
   page.locator('#historical-next').click()
  assert '2 / 3' in page.locator('#historical-result').inner_text()
  assert page.locator('#historical-result li').count()==1
  page.locator('#historical-result button').click()
  assert page.locator('#historical-image').get_attribute('src')==missed
  assert page.locator('#historical-position').inner_text()=='1 / 1'
  page.locator('#historical-options button[data-flag="'+missed+'"]').click();page.locator('#historical-next').click()
  assert '1 / 1' in page.locator('#historical-result').inner_text()
  assert page.locator('#historical-result button').count()==0
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('PASS history final score, one mistake, retry deck and result',width);page.close()
 b.close()
