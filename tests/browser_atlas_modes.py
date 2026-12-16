import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8199')
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [390,1100]:
  ctx=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for()
  page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
  def tap_path(selector):
   e=page.locator(selector);e.scroll_into_view_if_needed()
   pt=e.evaluate("""e=>{let b=e.getBBox();for(let x=b.x;x<b.x+b.width;x+=.5)for(let y=b.y;y<b.y+b.height;y+=.5){let p=new DOMPoint(x,y);if(e.isPointInFill(p)){let q=p.matrixTransform(e.getScreenCTM());if(document.elementFromPoint(q.x,q.y)===e)return {x:q.x,y:q.y}}}return null}""")
   assert pt,selector
   page.mouse.move(pt['x'],pt['y']);page.mouse.click(pt['x'],pt['y'])
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click()
  page.wait_for_function("() => document.querySelector('.globe-country[data-code=IR]').getAttribute('d')?.length>0")
  page.locator('#atlas-activity').select_option('paint')
  tap_path('.globe-country[data-code=IR]')
  assert page.locator('.globe-country[data-code=IR]').evaluate("e=>e.classList.contains('is-painted')")
  assert page.locator('.atlas-country[data-code=IR]').evaluate("e=>e.classList.contains('is-painted')")
  assert page.locator('#atlas-painted-count').inner_text().startswith('1 ')
  with page.expect_download() as download:page.locator('#atlas-paint-export').click()
  assert download.value.suggested_filename=='atlas-colors.json'
  page.reload();page.wait_for_function("() => document.querySelector('.globe-country[data-code=IR]')?.classList.contains('is-painted')")
  page.locator('#atlas-view').select_option('flat');page.locator('#atlas-activity').select_option('paint')
  tap_path('.atlas-country[data-code=IR]')
  assert not page.locator('.atlas-country[data-code=IR]').evaluate("e=>e.classList.contains('is-painted')")
  page.locator('#atlas-filter').select_option('Asia');page.locator('#atlas-reset').click()
  page.locator('#atlas-activity').select_option('quiz')
  assert page.locator('#atlas-search').is_disabled()
  assert page.locator('#atlas-quiz-next').is_disabled()
  assert page.locator('#atlas-quiz-prompt').inner_text().startswith('روی نقشه پیدا کن:')
  tap_path('.atlas-country[data-code=IR]')
  assert page.locator('#atlas-tooltip').is_hidden()
  assert not page.locator('#atlas-quiz-next').is_disabled()
  score=page.locator('#atlas-quiz-score').inner_text()
  assert '/ 1' in score
  tap_path('.atlas-country[data-code=IR]')
  assert page.locator('#atlas-quiz-score').inner_text()==score
  page.locator('#atlas-quiz-next').click();assert page.locator('#atlas-quiz-next').is_disabled()
  page.locator('#atlas-activity').select_option('explore');assert not page.locator('#atlas-search').is_disabled()
  assert page.locator('#atlas-quiz-tools').is_hidden()
  print('PASS paint persistence/export, shared view, quiz score and no answer leak',width)
  ctx.close()
 b.close()
