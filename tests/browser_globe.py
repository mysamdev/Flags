import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8197')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100,1440]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242 && document.querySelector('.globe-ocean').getAttribute('d')?.length>0")
  globe=page.locator('.atlas-globe')
  assert globe.is_visible() and page.locator('.atlas-map').is_hidden()
  assert page.locator('.globe-country[data-code=JP]').get_attribute('visibility')=='hidden'
  globe.scroll_into_view_if_needed();box=globe.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
  old=page.locator('.globe-country[data-code=DE]').get_attribute('d')
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+min(55,box['width']/5),y+18,steps=6);page.mouse.up()
  page.wait_for_function("(old)=>document.querySelector('.globe-country[data-code=DE]').getAttribute('d')!==old",arg=old)
  assert page.locator('#atlas-info').is_hidden()
  page.locator('#atlas-plus').click();page.wait_for_function("() => document.querySelector('#atlas-zoom').textContent==='140%'")
  page.locator('#atlas-reset').click();page.wait_for_function("() => document.querySelector('#atlas-zoom').textContent==='100%'")
  page.locator('#atlas-search').fill('Japan');page.locator('#atlas-results button').first.click()
  page.wait_for_function("() => document.querySelector('.globe-country[data-code=JP]').getAttribute('d')?.length>0")
  assert 'Japan' in page.locator('#atlas-country-title').inner_text()
  assert page.locator('.globe-country[data-code=JP]').evaluate("e=>e.classList.contains('is-selected')")
  assert page.locator('.globe-country[data-code=JP]').get_attribute('visibility')=='visible'
  page.locator('#atlas-close').click()
  # A point inside the actual rendered country path (not a bounding rectangle).
  globe.scroll_into_view_if_needed()
  pt=page.locator('.globe-country[data-code=JP]').evaluate("""e=>{let b=e.getBBox();for(let x=b.x;x<b.x+b.width;x+=1)for(let y=b.y;y<b.y+b.height;y+=1){let p=new DOMPoint(x,y);if(e.isPointInFill(p)){let q=p.matrixTransform(e.getScreenCTM());if(document.elementFromPoint(q.x,q.y)===e)return {x:q.x,y:q.y}}}return null}""")
  assert pt
  page.mouse.move(pt['x'],pt['y']);assert page.locator('#atlas-en').inner_text()=='Japan'
  page.mouse.click(pt['x'],pt['y']);assert 'Japan' in page.locator('#atlas-country-title').inner_text()
  page.locator('#atlas-style').select_option('night');assert globe.get_attribute('data-style')=='night'
  page.locator('#atlas-grid').uncheck();page.wait_for_function("() => document.querySelector('.globe-grid').getAttribute('d')===''")
  page.locator('#atlas-view').select_option('flat');assert globe.is_hidden()
  assert page.locator('.atlas-map').is_visible()
  page.locator('#atlas-view').select_option('globe');assert globe.is_visible()
  page.locator('#atlas-learn').click();page.locator('.flip-button').click()
  assert 'Japan' in page.locator('.facts h2').inner_text()
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert not errors,errors
  print('PASS globe rotate, zoom, hemisphere, search, real path hover/click, theme, view, flashcard',width)
  ctx.close()
 ctx=b.new_context(viewport={'width':390,'height':900},has_touch=True,is_mobile=True)
 page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for();page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
 globe=page.locator('.atlas-globe');globe.scroll_into_view_if_needed();box=globe.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
 c=ctx.new_cdp_session(page)
 def touches(t,pts):c.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':a,'y':b,'id':i} for i,(a,b) in enumerate(pts)]})
 touches('touchStart',[(x-25,y),(x+25,y)]);touches('touchMove',[(x-70,y),(x+70,y)]);touches('touchEnd',[])
 page.wait_for_function("() => parseInt(document.querySelector('#atlas-zoom').textContent)>100");assert page.locator('#atlas-info').is_hidden()
 page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('!!navigator.serviceWorker.controller')
 ctx.set_offline(True);page.reload();page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
 page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.tap();assert 'Iran' in page.locator('#atlas-country-title').inner_text()
 print('PASS globe pinch and offline reload');ctx.close();b.close()
