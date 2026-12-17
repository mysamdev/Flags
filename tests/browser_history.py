import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');page.goto(os.environ['FLAGS_TEST_URL']);page.locator('.picture').wait_for()
  page.locator('#home-tab-history').click();page.locator('[data-home-action=history]').click()
  assert page.locator('#historical-library figure:visible').count()==3
  page.locator('#historical-start').click()
  seen=set()
  for i in range(3):
   target=page.locator('#historical-image').get_attribute('src');assert target not in seen;seen.add(target)
   assert page.locator('#historical-options button').count()==3
   page.locator('#historical-options button[data-flag="'+target+'"]').click()
   assert page.locator('#historical-score').inner_text()==f'{i+1} / {i+1}'
   assert page.locator('#historical-options button:disabled').count()==3
   page.locator('#historical-next').click()
  assert page.locator('#historical-library').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.locator('#historical-close').click();assert page.locator('#historical-game').is_hidden()
  print('PASS three documented historical designs, quiz score and finish',width);page.close()
 b.close()
