import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8208')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  page.locator('#atlas-geography input[value=city]').check()
  assert page.locator('#atlas-geo-select option').count()==285
  tehran=page.locator('#atlas-geo-select option').filter(has_text='Tehran').first
  page.locator('#atlas-geo-select').select_option(tehran.get_attribute('value'))
  assert 'Tehran' in page.locator('#atlas-geo-details').inner_text()
  assert 'Iran' in page.locator('#atlas-geo-details').inner_text()
  page.locator('#atlas-activity').select_option('geoquiz')
  page.locator('#atlas-geoquiz-kind').select_option('mountain')
  assert page.locator('#atlas-search').is_disabled()
  assert page.locator('#atlas-geo-select').is_disabled()
  assert page.locator('#atlas-geoquiz-options button').count()==4
  sel=page.locator('.atlas-globe .geo-selected')
  page.wait_for_function("() => document.querySelector('.atlas-globe .geo-selected .geo-marker')?.getAttribute('visibility')==='visible'")
  code=sel.get_attribute('data-geography')
  assert sel.get_attribute('aria-label')=='عارضه آزمون / Quiz feature'
  assert page.locator('.atlas-globe .geo-feature:visible').count()==1
  assert page.locator('#atlas-geo-details').is_hidden()
  assert page.locator('#atlas-geoquiz-next').is_disabled()
  page.locator('#atlas-view').select_option('flat')
  assert page.locator('.atlas-map .geo-selected').get_attribute('data-geography')==code
  page.locator('#atlas-geoquiz-options button[data-feature="'+code+'"]').click()
  assert page.locator('#atlas-geoquiz-score').inner_text().startswith('1 / 1')
  assert page.locator('#atlas-geoquiz-options button:disabled').count()==4
  assert page.locator('#atlas-geoquiz-options .correct').count()==1
  page.locator('#atlas-geoquiz-next').click()
  assert page.locator('#atlas-geoquiz-next').is_disabled()
  assert page.locator('.atlas-map .geo-selected').get_attribute('data-geography')!=code
  page.locator('#atlas-geoquiz-kind').select_option('waterfall')
  assert page.locator('#atlas-geoquiz-score').inner_text().endswith('/ 4')
  page.locator('#atlas-activity').select_option('explore')
  assert page.locator('#atlas-geoquiz-tools').is_hidden()
  assert page.locator('#atlas-geography input[value=city]').is_checked()
  assert page.locator('.atlas-map .geo-city:visible').count()==284
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('() => !!navigator.serviceWorker.controller')
  ctx.set_offline(True);page.reload();page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
  page.locator('#atlas-activity').select_option('geoquiz');page.locator('#atlas-geoquiz-kind').select_option('landmark')
  assert page.locator('#atlas-geoquiz-options button').count()==4
  assert not errors,errors
  print('PASS cities, bilingual geoquiz, view switch, unique score, restored layers, offline',width);ctx.close()
 b.close()
