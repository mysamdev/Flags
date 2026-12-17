import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8196')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,390,1100,1440]:
        context=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        page=context.new_page();page.goto(base)
        page.locator('.picture').wait_for()
        page.locator('flags-game input[type=search]').fill('Andorra')
        page.locator('.flip-button').click()
        assert 'Andorra' in page.locator('.facts h2').inner_text()
        page.locator('.controls select').nth(2).select_option('flag')
        assert page.locator('.options .name-en').count()==4
        assert page.locator('.options .name-fa').count()==4
        page.locator('.options button[data-answer="آندورا"]').click()
        assert page.locator('.counter').inner_text().endswith('1 / 1')
        assert page.locator('.options button.correct').count()==1
        score=page.locator('.counter').inner_text()
        page.locator('#about-open').click()
        page.wait_for_function("document.querySelector('#about-details').textContent.includes('0.19.0')")
        assert page.locator('#about-dialog').evaluate('(d)=>d.open')
        assert '0.18.0' in page.locator('#about-details').inner_text()
        page.keyboard.press('Escape')
        assert not page.locator('#about-dialog').evaluate('(d)=>d.open')
        assert page.locator('#about-open').evaluate('(e)=>document.activeElement===e')
        assert page.locator('.counter').inner_text()==score
        page.locator('#about-open').click();page.locator('#about-title').click()
        assert page.locator('#about-dialog').evaluate('(d)=>d.open')
        page.locator('#about-close').click()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        print('PASS bilingual choices, scoring, About, focus',width)
        context.close()
    ctx=browser.new_context();page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for()
    page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('!!navigator.serviceWorker.controller')
    ctx.set_offline(True);page.reload();page.locator('.picture').wait_for();page.locator('#about-open').click()
    page.wait_for_function("document.querySelector('#about-details').textContent.includes('0.19.0')")
    print('PASS offline About metadata')
    ctx.close();browser.close()

