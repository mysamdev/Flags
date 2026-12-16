import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8197')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100,1440]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for();page.locator('#atlas-view').select_option('flat')
  assert page.locator('.atlas-country').count()==242
  assert page.locator('.atlas-region').count()==7
  assert page.locator('.atlas-country[data-code]:not([data-code=""])').count()>=195
  svg=page.locator('.atlas-map');svg.scroll_into_view_if_needed()
  # Real land point in central Iran.
  pt=svg.evaluate("s=>{const p=s.createSVGPoint();p.x=592.5;p.y=155;const q=p.matrixTransform(s.getScreenCTM());return {x:q.x,y:q.y}}")
  page.mouse.move(pt['x'],pt['y'])
  assert page.locator('#atlas-en').inner_text()=='Iran',page.locator('#atlas-en').inner_text()
  assert page.locator('.atlas-country[data-code="IR"]').evaluate("e=>e.classList.contains('is-active')")
  page.mouse.click(pt['x'],pt['y'])
  assert page.locator('#atlas-country-title').inner_text()=='ایران — Iran'
  page.wait_for_function("document.querySelector('#atlas-facts').textContent.includes('Tehran')")
  page.locator('#atlas-close').click()
  page.locator('#atlas-plus').click();page.locator('#atlas-plus').click()
  svg.scroll_into_view_if_needed();box=svg.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
  old=page.locator('.atlas-world').get_attribute('transform')
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+min(50,box['width']/4),y+15,steps=8);page.mouse.up()
  assert page.locator('.atlas-world').get_attribute('transform')!=old
  assert page.locator('#atlas-info').is_hidden()
  page.mouse.move(x,y);old=page.locator('#atlas-zoom').inner_text();page.mouse.wheel(0,-120)
  page.wait_for_function("(old)=>document.querySelector('#atlas-zoom').textContent!==old",arg=old)
  page.locator('#atlas-reset').click();assert page.locator('#atlas-zoom').inner_text()=='100%'
  page.locator('#atlas-mode').select_option('continent')
  svg.scroll_into_view_if_needed();pt=svg.evaluate("s=>{const p=s.createSVGPoint();p.x=592.5;p.y=155;const q=p.matrixTransform(s.getScreenCTM());return {x:q.x,y:q.y}}")
  page.mouse.move(pt['x'],pt['y']);assert page.locator('#atlas-en').inner_text()=='Asia'
  assert page.locator('.atlas-country.is-active').count()>30
  page.locator('#atlas-mode').select_option('country');page.locator('#atlas-search').fill('Japan')
  page.locator('#atlas-results button').first.click()
  assert 'Japan' in page.locator('#atlas-country-title').inner_text()
  assert page.locator('#atlas-zoom').inner_text()!='100%'
  page.locator('#atlas-learn').click();page.locator('.flip-button').click()
  assert 'Japan' in page.locator('.facts h2').inner_text()
  page.locator('#atlas-expand').click();assert page.locator('.atlas-expanded').count()==1
  page.keyboard.press('Escape');assert page.locator('.atlas-expanded').count()==0
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  print('PASS map hover/click, pan, wheel, region, search, flashcard, expand',width)
  ctx.close()
 ctx=b.new_context(viewport={'width':390,'height':900},has_touch=True,is_mobile=True)
 page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for();page.locator('#atlas-view').select_option('flat')
 svg=page.locator('.atlas-map');svg.scroll_into_view_if_needed();box=svg.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
 c=ctx.new_cdp_session(page)
 def touches(t,pts):c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(pts)]})
 touches('touchStart',[(x-25,y),(x+25,y)]);touches('touchMove',[(x-75,y),(x+75,y)]);touches('touchEnd',[])
 assert int(page.locator('#atlas-zoom').inner_text().rstrip('%'))>100
 assert page.locator('#atlas-info').is_hidden()
 page.locator('#atlas-reset').click()
 print('PASS two-finger pinch')
 page.locator('#atlas-search').fill('Canada');page.locator('#atlas-results button').first.tap()
 assert 'Canada' in page.locator('#atlas-country-title').inner_text()
 page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('!!navigator.serviceWorker.controller')
 ctx.set_offline(True);page.reload();page.locator('.picture').wait_for();page.locator('#atlas-view').select_option('flat');page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.tap()
 assert 'Iran' in page.locator('#atlas-country-title').inner_text()
 print('PASS mobile touch and offline');ctx.close();b.close()

