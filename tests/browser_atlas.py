import os
from playwright.sync_api import sync_playwright
base=os.environ.get('FLAGS_TEST_URL','http://127.0.0.1:8197')
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--no-sandbox'])
    for width in [320,390,780,1100,1440]:
        context=browser.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce')
        page=context.new_page();page.goto(base);page.locator('.picture').wait_for()
        assert page.locator('.atlas-region').count()==7
        assert page.locator('.atlas-legend button').count()==7
        assert page.locator('header').bounding_box()['y']<page.locator('.atlas').bounding_box()['y']<page.locator('.controls').bounding_box()['y']
        # Hover an actual SVG land coordinate in Africa, not a rectangular hit area.
        map_el=page.locator('.atlas-map')
        point=map_el.evaluate("""svg=>{let p=svg.createSVGPoint();p.x=510;p.y=210;const q=p.matrixTransform(svg.getScreenCTM());return {x:q.x,y:q.y}}""")
        page.mouse.move(point['x'],point['y'])
        assert page.locator('#atlas-en').inner_text()=='Africa'
        assert page.locator('#atlas-fa').inner_text()=='آفریقا'
        africa=page.locator('.atlas-region[data-continent="Africa"]')
        europe=page.locator('.atlas-region[data-continent="Europe"]')
        assert africa.evaluate("e=>getComputedStyle(e).fill")!=europe.evaluate("e=>getComputedStyle(e).fill")
        page.mouse.move(1,1)
        assert page.locator('#atlas-tooltip').is_hidden()
        for region in ['Asia','Europe','Africa','North America','South America','Oceania','Antarctica']:
            b=page.locator('.atlas-legend button[data-continent="'+region+'"]')
            b.click()
            assert page.locator('#atlas-en').inner_text()==region
            assert page.locator('.atlas-region.is-active').count()==1
            assert b.get_attribute('aria-pressed')=='true'
        page.keyboard.press('Escape')
        assert page.locator('#atlas-tooltip').is_hidden()
        asia=page.locator('.atlas-region[data-continent="Asia"]')
        asia.focus();page.keyboard.press('Enter')
        assert page.locator('#atlas-en').inner_text()=='Asia'
        page.keyboard.press('Escape')
        page.locator('input[type=search]').fill('Kabul')
        page.locator('.controls select').nth(1).select_option('3')
        page.locator('.flip-button').click()
        assert page.locator('.facts-table').get_by_text('Kabul',exact=True).count()==1
        assert page.locator('.facts-table').get_by_text('Afghan afghani',exact=True).count()==1
        assert page.locator('.facts-table th .name-en').count()==11
        assert page.locator('.facts-table td .name-en').count()==11
        for mode in ['flag','capital','currency','language']:
            page.locator('.controls select').nth(2).select_option(mode)
            assert page.locator('.options .name-en').count()==4
            assert page.locator('.options .name-fa').count()==4
            assert 'Translation pending' not in page.locator('.options').inner_text()
            page.locator('.options button').first.click()
            assert page.locator('.options button.correct').count()==1
            assert page.locator('.counter').inner_text().endswith('/ 1')
            page.locator('.quiz-swap-button').click()
            assert page.locator('.counter').inner_text().endswith('/ 1')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        print('PASS atlas real hover, 7 regions, keyboard, bilingual all modes',width)
        context.close()
    ctx=browser.new_context(viewport={'width':390,'height':900},has_touch=True,is_mobile=True)
    page=ctx.new_page();page.goto(base);page.locator('.picture').wait_for()
    page.locator('.atlas-legend button[data-continent="Asia"]').tap()
    assert page.locator('#atlas-en').inner_text()=='Asia'
    page.evaluate('navigator.serviceWorker.ready');page.wait_for_function('!!navigator.serviceWorker.controller')
    ctx.set_offline(True);page.reload();page.locator('.picture').wait_for()
    page.locator('.atlas-legend button[data-continent="Oceania"]').tap()
    assert page.locator('#atlas-en').inner_text()=='Oceania'
    print('PASS atlas touch and offline')
    ctx.close();browser.close()

