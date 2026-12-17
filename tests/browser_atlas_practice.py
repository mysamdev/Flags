import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for w in (390,1100):
  page=b.new_page(viewport={'width':w,'height':1000});page.goto(os.environ['FLAGS_TEST_URL']);page.locator('.picture').wait_for()
  page.locator('#atlas-search').fill('Iran');page.locator('#atlas-results button').first.click();page.locator('#atlas-learn').click()
  page.locator('.controls select').nth(2).select_option('flag')
  # Observe the real committed answer; the quiz deck is independent of learn search.
  page.evaluate("document.addEventListener('flags-answer',e=>window.answerEvent=e.detail,{once:true})")
  # The answer text on the option is not a trusted way to infer the target.
  target=page.locator('flags-game').evaluate('e=>e.quizDeck[e.index].q.country.code')
  correct=page.locator('flags-game').evaluate('e=>{let q=e.quizDeck[e.index].q;return q.country[q.field]}')
  page.locator('.options button').evaluate_all('(a,v)=>a.find(b=>b.dataset.answer!==v).click()',correct)
  h=page.evaluate("JSON.parse(localStorage.getItem('flags:practice-history'))")
  assert h[target]==[0,1],(target,h)
  assert page.evaluate('answerEvent.country')==target
  page.locator('#atlas-review-kind').select_option('practice');assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  assert page.locator('#atlas-review-country option[value='+target+']').count()==1
  page.reload();page.locator('.picture').wait_for();page.locator('#atlas-review-kind').select_option('practice')
  assert page.locator('#atlas-review-count').inner_text().startswith('1 ')
  page.close();print('PASS real wrong answer, local practice history and review list',w)
 b.close()
