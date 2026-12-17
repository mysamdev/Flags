import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox'])
 for width in [390,1100]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce')
  page.goto(base);page.wait_for_function("() => document.querySelector('flags-game').data?.length===195")
  def home():
   page.locator('#home-return').click();page.locator('#home-hub').wait_for()
  def launch(a):
   page.locator('[data-home-action='+a+']').click();page.locator('flags-game').wait_for()
  launch('guess')
  q=page.locator('flags-game').evaluate('e=>e.quizDeck[e.index].q.country.name')
  page.locator('.options button').evaluate_all('(a,v)=>a.find(b=>b.dataset.answer===v).click()',q)
  assert page.locator('flags-game').evaluate('e=>e.score===1 && e.total===1')
  home();launch('learn')
  page.locator('flags-game input[type=search]').fill('JP')
  assert page.locator('.picture img').get_attribute('src').endswith('JP.svg')
  home();launch('guess')
  assert page.locator('flags-game').evaluate('e=>e.score===1 && e.total===1 && e.quizDeck[e.index].answer!==null')
  assert page.locator('.options button.correct').count()==1
  home();launch('learn')
  assert page.locator('flags-game input[type=search]').input_value()=='JP'
  assert page.locator('.picture img').get_attribute('src').endswith('JP.svg')
  print('PASS session workspace restoration and independent score',width);page.close()
 b.close()
