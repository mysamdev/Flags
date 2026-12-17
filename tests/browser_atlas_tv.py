import os
from playwright.sync_api import sync_playwright
base=os.environ['FLAGS_TEST_URL']
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox']);page=b.new_page(viewport={'width':1920,'height':1080})
 page.goto(base);page.locator('.picture').wait_for()
 toggle=page.locator('#atlas-tv-toggle');toggle.click()
 assert page.locator('html').evaluate("e=>e.classList.contains('atlas-tv-mode')")
 toggle.focus();page.keyboard.press('ArrowDown')
 assert page.evaluate("document.activeElement.id")!='atlas-tv-toggle'
 page.keyboard.press('Escape');assert page.evaluate("document.activeElement.id")=='atlas-tv-toggle'
 page.locator('#atlas-search').focus();page.keyboard.type('Oman');page.keyboard.press('Enter')
 assert 'Oman' in page.locator('#atlas-country-title').inner_text()
 page.locator('#atlas-view').select_option('flat')
 page.locator('.atlas-stage').focus();page.keyboard.press('+')
 assert page.locator('#atlas-zoom').inner_text()!='100%'
 page.keyboard.press('Escape');assert page.evaluate("document.activeElement.id")=='atlas-tv-toggle'
 page.reload();page.locator('.picture').wait_for();assert toggle.get_attribute('aria-pressed')=='true'
 toggle.click();assert toggle.get_attribute('aria-pressed')=='false'
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 print('PASS 1920x1080 TV UI, D-pad focus, text entry, map keys, Back and persistence; physical TV not tested');b.close()
