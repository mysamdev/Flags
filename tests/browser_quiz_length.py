import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [320,1100]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(base+'#guess');g=page.locator('flags-game');g.wait_for()
  page.locator('#quiz-length').select_option('10')
  assert g.evaluate('e=>e.quizDeck.length===10 && new Set(e.quizDeck.map(x=>x.q.country.code)).size===10')
  target=g.evaluate('e=>e.quizDeck[e.index].q.country.name')
  page.locator('.options button').evaluate_all('(a,v)=>a.find(b=>b.dataset.answer===v).click()',target)
  assert g.evaluate('e=>e.score===1 && e.total===1')
  page.once('dialog',lambda d:d.dismiss());page.locator('#quiz-length').select_option('20')
  assert page.locator('#quiz-length').input_value()=='10' and g.evaluate('e=>e.total===1')
  page.locator('#home-return').click();page.locator('#home-hub').wait_for()
  page.locator('[data-home-action=guess]').click();g.wait_for()
  assert page.locator('#quiz-length').input_value()=='10' and g.evaluate('e=>e.score===1')
  page.once('dialog',lambda d:d.accept());page.locator('#quiz-length').select_option('20')
  assert g.evaluate('e=>e.quizDeck.length===20 && e.total===0')
  page.locator('.controls select').first.select_option('Oceania')
  assert g.evaluate('e=>e.quizDeck.length===e.pool.length && e.quizDeck.length<=20')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print('PASS bounded unique quiz, confirmation, workspace and small region',width);page.close()
 b.close()
