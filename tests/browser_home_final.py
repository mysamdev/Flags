import os,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
root=Path(__file__).parent
for name in ['browser_home.py','browser_history.py','browser_atlas_performance.py']:
 subprocess.run([sys.executable,str(root/name)],check=True)
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  context=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=context.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  page.evaluate('navigator.serviceWorker.ready')
  page.wait_for_function('() => !!navigator.serviceWorker.controller')
  page.locator('#home-tab-world').click();page.locator('[data-home-action=globe]').click()
  assert page.locator('#home-return').is_visible()
  page.locator('#home-return').click();assert page.locator('#home-return').is_hidden()
  assert page.evaluate("document.activeElement.id")== 'home-tab-world'
  context.set_offline(True);page.reload();page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  page.locator('#home-tab-flags').click();page.locator('[data-home-action=guess]').click()
  assert page.locator('.controls select').nth(2).input_value()=='flag'
  page.locator('#home-return').click()
  page.locator('#home-tab-history').click();page.locator('[data-home-action=history]').click()
  page.wait_for_function("() => [...document.querySelectorAll('#historical-library img')].length===3 && [...document.querySelectorAll('#historical-library img')].every(x=>x.naturalWidth>0)")
  page.locator('#historical-start').click();assert page.locator('#historical-options button').count()==3
  page.locator('#home-return').click();assert page.locator('#historical-game').is_hidden()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('PASS home return, focus restoration, offline SVG and historical quiz',width);context.close()
 b.close()
