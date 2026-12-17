import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8203')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Oman');page.get_by_role('button',name='عمان — Oman',exact=True).click()
  page.wait_for_function("() => document.querySelectorAll('#atlas-facts .flag-variants img').length===2 && [...document.querySelectorAll('#atlas-facts .flag-variants img')].every(x=>x.naturalWidth>0)")
  assert page.locator('#atlas-facts .flag-variants').inner_text().find('1995')>=0
  page.locator('#atlas-learn').click()
  assert page.locator('.picture img').get_attribute('src').endswith('OM.svg')
  page.locator('.flip-button').click()
  page.wait_for_function("() => [...document.querySelectorAll('.facts .flag-variants img')].length===2 && [...document.querySelectorAll('.facts .flag-variants img')].every(x=>x.naturalWidth>0)")
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('() => !!navigator.serviceWorker.controller')
  assert page.evaluate("async()=>{let c=await caches.open('flags-pwa-0.25.0-web-0.26.0');return !!(await c.match(location.origin+'/flags/OM-1995.svg'))}")
  ctx.set_offline(True);page.reload();page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Oman');page.get_by_role('button',name='عمان — Oman',exact=True).click()
  page.wait_for_function("() => [...document.querySelectorAll('#atlas-facts .flag-variants img')].length===2 && [...document.querySelectorAll('#atlas-facts .flag-variants img')].every(x=>x.naturalWidth>0)")
  print('PASS Oman both flags, atlas, card and offline',width);ctx.close()
 b.close()
