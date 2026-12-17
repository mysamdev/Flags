import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8201')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,390,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
  assert page.locator('#atlas-study-count').inner_text().startswith('0 / 195')
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click()
  page.locator('#atlas-study').click()
  assert page.locator('#atlas-study-count').inner_text().startswith('1 / 195')
  assert page.locator('.globe-country[data-code=IR]').evaluate("e=>e.classList.contains('is-studied')")
  page.locator('#atlas-learn').click();page.locator('.flip-button').click()
  assert page.locator('.study-mark').get_attribute('aria-pressed')=='true'
  page.locator('.study-mark').click()
  assert page.locator('#atlas-study-count').inner_text().startswith('0 / 195')
  page.locator('.study-mark').click()
  page.reload();page.locator('.picture').wait_for()
  assert page.locator('#atlas-study-count').inner_text().startswith('1 / 195')
  page.locator('#atlas-view').select_option('flat')
  assert page.locator('.atlas-country[data-code=IR]').evaluate("e=>e.classList.contains('is-studied')")
  page.locator('#atlas-activity').select_option('quiz')
  assert page.locator('#atlas-search').is_disabled()
  page.locator('#atlas-view').select_option('globe')
  page.wait_for_function("() => document.querySelector('.globe-country[data-code=IR]').getAttribute('d')?.length>0")
  # Score once and do not show globe selection pin during quiz.
  e=page.locator('.globe-country[data-code=IR]');e.scroll_into_view_if_needed()
  pt=e.evaluate("""e=>{let b=e.getBBox();for(let x=b.x;x<b.x+b.width;x+=.5)for(let y=b.y;y<b.y+b.height;y+=.5){let q=new DOMPoint(x,y);if(e.isPointInFill(q)){let v=q.matrixTransform(e.getScreenCTM());if(document.elementFromPoint(v.x,v.y)===e)return {x:v.x,y:v.y}}}return null}""")
  assert pt
  page.mouse.click(pt['x'],pt['y'])
  assert page.locator('.globe-country.is-selected').count()==0
  assert page.locator('#atlas-tooltip').is_hidden()
  page.wait_for_function("() => !document.querySelector('#atlas-quiz-next').disabled")
  score=page.locator('#atlas-quiz-score').inner_text()
  print('score after first',score,flush=True)
  assert '/ 1' in score
  e=page.locator('.globe-country[data-code=IR]');e.scroll_into_view_if_needed()
  pt=e.evaluate("""e=>{let b=e.getBBox();for(let x=b.x;x<b.x+b.width;x+=.5)for(let y=b.y;y<b.y+b.height;y+=.5){let q=new DOMPoint(x,y);if(e.isPointInFill(q)){let v=q.matrixTransform(e.getScreenCTM());if(document.elementFromPoint(v.x,v.y)===e)return {x:v.x,y:v.y}}}return null}""")
  assert pt
  page.mouse.click(pt['x'],pt['y'])
  assert page.locator('#atlas-quiz-score').inner_text()==score,(score,page.locator('#atlas-quiz-score').inner_text())
  page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('() => !!navigator.serviceWorker.controller')
  # Validate the offline cache holds all 194 flags.
  assert page.evaluate("""async()=>{let c=await caches.open('flags-pwa-0.25.0-web-0.26.0');return (await c.keys()).filter(r=>/\\/flags\\/[A-Z]{2}\\.svg$/.test(new URL(r.url).pathname)).length}""")==195
  ctx.set_offline(True);page.reload();page.locator('.picture').wait_for()
  assert page.locator('#atlas-study-count').inner_text().startswith('1 / 195')
  print('PASS study progress, shared marks, quiz guard, 194 cached flags and offline',width);ctx.close()
 b.close()
