import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8196')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,390,780,1100,1440]:
        context=browser.new_context(viewport={'width':width,'height':900})
        page=context.new_page()
        page.goto(base)
        page.locator('.picture').wait_for()
        page.locator('.controls select').nth(1).select_option('3')
        page.locator('.controls select').nth(2).select_option('flag')
        v=page.locator('.quiz-visual-col').bounding_box(); o=page.locator('.quiz-options-col').bounding_box()
        if width>780:
            assert v['x']>o['x'] and abs(v['y']-o['y'])<2
        else: assert o['y']>=v['y']+v['height']-1
        assert page.locator('.quiz-shell .back .facts').count()==0
        assert page.locator('.quiz-flip-button').is_disabled()
        assert page.locator('.quiz-side-arrow.next').is_disabled()
        assert page.locator('.quiz-side-arrow.prev').is_disabled()
        initial=page.locator('.options button').all_text_contents()
        initial_flag=page.locator('.quiz-shell .flag').get_attribute('src')
        page.locator('.options button').first.click()
        assert page.locator('.quiz-shell .flip-inner').evaluate("(e)=>e.classList.contains('revealed')")
        assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='false'
        assert page.locator('.facts-table tr').count()==11
        page.wait_for_timeout(550)
        assert page.locator('.quiz-shell .flip-inner').evaluate("(e)=>getComputedStyle(e).transform!=='none'")
        score=page.locator('.counter').inner_text()
        assert score.endswith('/ 1')
        page.locator('.quiz-flip-button').click()
        assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='true'
        page.locator('.quiz-side-arrow.next').click()
        assert page.locator('.quiz-flip-button').is_disabled()
        assert page.locator('.quiz-shell .flag').get_attribute('src')!=initial_flag
        page.locator('.quiz-side-arrow.prev').click()
        assert page.locator('.options button').all_text_contents()==initial
        assert page.locator('.options button:disabled').count()==4
        assert page.locator('.counter').inner_text()==score
        assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='false'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('.controls select').nth(0).select_option('Asia')
        assert page.locator('.counter').inner_text().endswith('/ 0')
        assert page.locator('.quiz-flip-button').is_disabled()
        for mode in ['capital','currency','language']:
            page.locator('.controls select').nth(2).select_option(mode)
            assert page.locator('.quiz-layout').count()==1
            page.locator('.options button').first.click()
            assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='false'
        print('PASS quiz layout, flip, navigation, score, filters and all modes',width)
        context.close()
    browser.close()

