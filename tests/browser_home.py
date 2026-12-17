import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base);page.wait_for_function("() => document.querySelector('flags-game').data?.length===195 && document.querySelector('#atlas-geo-status').textContent.includes('372')")
  def home():
   page.locator('#home-return').click();page.locator('#home-hub').wait_for()
   assert page.locator('flags-game').is_hidden() and page.locator('.atlas').is_hidden() and page.locator('#historical-game').is_hidden()
  def launch(tab,action,selector):
   page.locator('#home-tab-'+tab).click();page.locator('[data-home-action='+action+']').click();page.locator(selector).wait_for()
   assert page.locator('#home-hub').is_hidden()
   assert sum(page.locator(s).is_visible() for s in ['flags-game','.atlas','#historical-game'])==1
  assert page.locator('flags-game').is_hidden() and page.locator('.atlas').is_hidden()
  assert page.locator('#home-panel-flags .home-card:visible').count()==3
  assert page.locator('#home-hub svg').count()==9
  assert len(page.locator('#home-panel-flags .home-card').evaluate_all("a=>[...new Set(a.map(e=>Math.round(e.getBoundingClientRect().top)))]"))==1
  launch('flags','guess','flags-game');assert page.locator('.controls select').nth(2).input_value()=='flag';home()
  launch('flags','learn','flags-game');assert page.locator('.controls select').nth(2).input_value()=='learn';home()
  launch('flags','review','.atlas');assert page.locator('#atlas-review-kind').input_value()=='practice';home()
  launch('world','continents','.atlas');assert page.locator('#atlas-mode').input_value()=='continent';assert page.locator('#atlas-view').input_value()=='flat';home()
  launch('world','globe','.atlas');assert page.locator('#atlas-view').input_value()=='globe'
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click();page.locator('#atlas-learn').click();page.locator('flags-game').wait_for();assert page.locator('.picture img').get_attribute('src').endswith('IR.svg')
  page.go_back();page.locator('.atlas').wait_for();home()
  launch('world','geoquiz','.atlas');assert page.locator('#atlas-activity').input_value()=='geoquiz';home()
  launch('history','af','.atlas');assert 'Afghanistan' in page.locator('#atlas-country-title').inner_text();home()
  launch('history','om','.atlas');assert 'Oman' in page.locator('#atlas-country-title').inner_text();home()
  launch('history','history','#historical-game');assert page.locator('#historical-library figure:visible').count()==3
  page.locator('#historical-start').click()
  seen=set()
  for i in range(3):
   target=page.locator('#historical-image').get_attribute('src');assert target not in seen;seen.add(target)
   page.locator('#historical-options button[data-flag="'+target+'"]').click();assert page.locator('#historical-score').inner_text()==f'{i+1} / {i+1}'
   page.locator('#historical-next').click()
  page.locator('#historical-close').click();page.locator('#home-hub').wait_for()
  page.locator('#home-tab-history').focus();page.keyboard.press('Home');assert page.locator('#home-tab-flags').get_attribute('aria-selected')=='true'
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('() => !!navigator.serviceWorker.controller')
  ctx.set_offline(True);page.goto(base+'#learn/JP');page.locator('flags-game').wait_for();assert page.locator('.picture img').get_attribute('src').endswith('JP.svg')
  page.reload();page.locator('flags-game').wait_for();assert page.locator('.picture img').get_attribute('src').endswith('JP.svg');home()
  launch('history','history','#historical-game');page.wait_for_function("() => [...document.querySelectorAll('#historical-library img')].every(x=>x.naturalWidth>0)");home()
  page.goto(base+'#learn/ZZ');page.locator('#home-hub').wait_for();assert not page.evaluate('location.hash')
  assert not errors,errors
  print('PASS 9 isolated routes, browser Back, country flashcard, history score, offline direct link and 3-column home',width);ctx.close()
 b.close()
