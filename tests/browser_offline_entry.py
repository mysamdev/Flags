import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL'].rstrip('/')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base+'/');page.wait_for_function("() => document.querySelector('flags-game').data?.length===195")
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('() => !!navigator.serviceWorker.controller')
  ctx.set_offline(True)
  page.goto(base+'/?entry=learning#learn/JP');page.locator('flags-game').wait_for()
  assert page.locator('.picture img').get_attribute('src').endswith('JP.svg')
  page.goto(base+'/index.html?entry=history#history');page.locator('#historical-game').wait_for()
  page.wait_for_function("() => [...document.querySelectorAll('#historical-library img')].length===3 && [...document.querySelectorAll('#historical-library img')].every(x=>x.naturalWidth>0)")
  assert not page.evaluate("async()=>{for(const k of await caches.keys())for(const r of await (await caches.open(k)).keys())if(new URL(r.url).searchParams.has('entry'))return true;return false}")
  page.locator('#home-return').click();page.locator('#home-hub').wait_for()
  assert page.locator('#home-hub svg').count()==9
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  print('PASS offline root and index query entry links, flag assets, no query cache entries',width);ctx.close()
 b.close()
