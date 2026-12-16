import os, json
from pathlib import Path
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8196')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,390,1100,1440]:
        context=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        page=context.new_page()
        page.goto(base)
        page.locator('.picture').wait_for()
        assert page.locator('.counter').inner_text().startswith('۱ ')
        assert page.locator('.front').get_attribute('aria-hidden') is None
        page.locator('.flip-button').click()
        assert page.locator('.flip-button').get_attribute('aria-pressed')=='true'
        assert page.locator('.facts-table tr').count()==3
        assert page.locator('.back').get_attribute('aria-hidden')=='false'
        page.locator('.side.next').click()
        assert page.locator('.counter').inner_text().startswith('۲ ')
        assert page.locator('.flip-button').get_attribute('aria-pressed')=='false'
        page.locator('.side.prev').click()
        assert page.locator('.counter').inner_text().startswith('۱ ')
        page.locator('.controls select').nth(1).select_option('3')
        page.locator('.picture').click()
        assert page.locator('.facts-table tr').count()==11
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('.controls select').nth(3).select_option('classic')
        assert page.locator('.stage.classic').count()==1
        page.reload();page.locator('.stage.classic').wait_for()
        page.locator('#theme').click()
        assert page.locator('html').get_attribute('data-theme') in ['dark','light']
        page.locator('.controls select').nth(2).select_option('flag')
        assert page.locator('.options button').count()==4
        assert page.get_by_role('button',name='سؤال بعدی',exact=True).is_disabled()
        page.locator('.options button').first.click()
        assert page.locator('.options button:disabled').count()==4
        assert page.get_by_role('button',name='سؤال بعدی',exact=True).is_enabled()
        page.get_by_role('button',name='سؤال بعدی',exact=True).click()
        assert page.locator('.options button:disabled').count()==0
        print('PASS UI',width)
        context.close()
    ctx=browser.new_context();page=ctx.new_page();page.goto(base)
    page.locator('.picture').wait_for()
    page.evaluate('navigator.serviceWorker.ready')
    page.wait_for_function('!!navigator.serviceWorker.controller')
    ctx.set_offline(True)
    page.reload();page.locator('.picture').wait_for()
    page.locator('.flip-button').click()
    assert page.locator('.facts-table').count()==1
    assert page.locator('.picture img').evaluate('img=>img.complete && img.naturalWidth>0')
    page.locator('.side.next').click()
    page.locator('.picture img').wait_for()
    page.wait_for_function('document.querySelector(".picture img").naturalWidth>0')
    print('PASS PWA offline reload, SVG, navigation')
    ctx.close();browser.close()

