import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8196')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,390,780,1100,1440]:
        context=browser.new_context(viewport={'width':width,'height':900},reduced_motion='reduce')
        page=context.new_page();page.goto(base)
        page.locator('.picture').wait_for()
        page.locator('.controls select').nth(1).select_option('3')
        page.locator('.controls select').nth(2).select_option('flag')
        swap=page.locator('.quiz-swap-button')
        def check(swapped):
            v=page.locator('.quiz-visual-col').bounding_box();o=page.locator('.quiz-options-col').bounding_box()
            assert swap.get_attribute('aria-pressed')==str(swapped).lower()
            assert (v['x']<o['x'] if swapped else v['x']>o['x']) if width>780 else (v['y']>o['y'] if swapped else v['y']<o['y'])
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        check(False)
        initial=page.locator('.options button').all_text_contents()
        flag=page.locator('.quiz-shell .flag').get_attribute('src')
        swap.click();check(True)
        assert page.locator('.options button').all_text_contents()==initial
        assert page.locator('.quiz-shell .flag').get_attribute('src')==flag
        assert page.locator('.quiz-flip-button').is_disabled()
        page.locator('.options button').first.click()
        score=page.locator('.counter').inner_text()
        assert score.endswith('/ 1')
        swap.click();check(False)
        assert page.locator('.counter').inner_text()==score
        assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='false'
        assert page.locator('.options button:disabled').count()==4
        swap.click();check(True)
        page.locator('.quiz-side-arrow.next').click();check(True)
        page.locator('.quiz-side-arrow.prev').click();check(True)
        assert page.locator('.counter').inner_text()==score
        assert page.locator('.options button').all_text_contents()==initial
        for mode in ['capital','currency','language']:
            page.locator('.controls select').nth(2).select_option(mode);check(True)
        page.reload();page.locator('.picture').wait_for()
        page.locator('.controls select').nth(2).select_option('flag');check(True)
        swap.focus();page.keyboard.press('Enter');check(False)
        print('PASS swap, score, flip, navigation, preference, keyboard',width)
        context.close()
    browser.close()

