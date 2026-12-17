import json,sys,zipfile,mimetypes
from pathlib import Path
from playwright.sync_api import sync_playwright
apk=Path(sys.argv[1] if len(sys.argv)>1 else 'android/dist/Flags-Android-1.11.0.apk')
with zipfile.ZipFile(apk) as z:
    names=set(z.namelist()); assert 'classes.dex' in names and 'AndroidManifest.xml' in names
    base='assets/game/'
    countries=json.loads(z.read(base+'countries.json'))
    assert all(c.get('name_en') for c in countries)
    assert len(countries)==195 and sum(bool(c['flag']) for c in countries)==195
    assert all(base+c['flag'] in names for c in countries if c['flag'])
    assert base+'flags/OM-1995.svg' in names
    assert not any(n.endswith(('.p12','.pass','.jks')) for n in names)
    assert 'admin.html' not in names and base+'admin.html' not in names
    host='https://appassets.androidplatform.net/'
    def handle(route):
        url=route.request.url
        if not url.startswith(host):return route.abort()
        path=url[len(host):] or 'index.html'
        path={'api/countries':'countries.json','api/config':'config.json'}.get(path,path)
        name=base+path
        if name not in names:return route.fulfill(status=404,body='')
        mime='application/javascript' if path.endswith('.js') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
        route.fulfill(status=200,content_type=mime,body=z.read(name))
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--no-sandbox'])
        for width in [320,390,1100]:
            context=b.new_context(viewport={'width':width,'height':850},reduced_motion='reduce')
            page=context.new_page();page.route('**/*',handle);page.goto(host)
            page.locator('.picture').wait_for()
            assert page.locator('.atlas-region').count()==7
            page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
            assert page.locator('.atlas-globe').is_visible()
            page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
            page.locator('#atlas-geography input[value=mountain]').check()
            page.locator('#atlas-geo-select').select_option('Q40758')
            assert 'Damavand' in page.locator('#atlas-geo-details').inner_text()
            page.locator('#atlas-geo-details button').click()
            page.locator('#atlas-geography input[value=mountain]').uncheck()
            page.locator('#atlas-illustrated').check()
            page.locator('#atlas-geography input[value=landmark]').check()
            page.locator('#atlas-geo-select').select_option('Q129072')
            assert page.locator('#atlas-geo-details>.atlas-art').is_visible()
            page.locator('#atlas-geo-details button').click()
            page.locator('#atlas-geography input[value=landmark]').uncheck()
            page.locator('#atlas-illustrated').uncheck()
            page.locator('#atlas-activity').select_option('geoquiz')
            page.locator('#atlas-geoquiz-kind').select_option('city')
            assert page.locator('#atlas-geoquiz-options button').count()==4
            page.locator('#atlas-geoquiz-options button').first.click()
            assert '/ 1' in page.locator('#atlas-geoquiz-score').inner_text()
            page.locator('#atlas-activity').select_option('explore')
            page.locator('#atlas-search').fill('Oman')
            page.get_by_role('button',name='عمان — Oman',exact=True).click()
            page.wait_for_function("() => [...document.querySelectorAll('#atlas-facts .flag-variants img')].length===2 && [...document.querySelectorAll('#atlas-facts .flag-variants img')].every(x=>x.naturalWidth>0)")
            page.locator('#atlas-close').click()
            page.locator('#atlas-tv-toggle').click()
            assert page.locator('#atlas-tv-toggle').get_attribute('aria-pressed')=='true'
            page.locator('#atlas-tv-toggle').click()
            page.locator('#atlas-profile summary').click()
            page.locator('#atlas-profile-export').click()
            profile=json.loads(page.locator('#atlas-profile-json').input_value())
            assert profile['schema']==1 and 'studied' in profile['settings']
            page.locator('#atlas-profile summary').click()
            page.locator('#atlas-search').fill('Iran')
            page.locator('#atlas-results button').first.click()
            assert 'Iran' in page.locator('#atlas-country-title').inner_text()
            page.wait_for_function("() => document.querySelector('.globe-country[data-code=IR]').getAttribute('d')?.length>0")
            page.locator('#atlas-close').click()
            assert '۱۹۵' in page.locator('.counter').inner_text()
            page.locator('.flip-button').click()
            assert page.locator('.facts-table').count()==1
            page.locator('.controls select').nth(1).select_option('3')
            page.locator('.controls select').nth(2).select_option('flag')
            page.locator('.quiz-swap-button').click()
            page.locator('.options button').first.click()
            assert page.locator('.quiz-shell .back').get_attribute('aria-hidden')=='false'
            assert page.locator('.counter').inner_text().endswith('/ 1')
            page.locator('.quiz-side-arrow.next').click()
            assert page.locator('.quiz-swap-button').get_attribute('aria-pressed')=='true'
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('footer').inner_text().find('1.11.0')>=0
            page.locator('#about-open').click()
            page.wait_for_function("document.querySelector('#about-details').textContent.includes('1.11.0')")
            assert 'ir.masirad.flags' in page.locator('#about-details').inner_text()
            page.locator('#about-close').click()
            assert page.locator('.options .name-en').count()==4
            print('PASS APK bundled web assets via synthetic offline origin',width)
            context.close()
        b.close()
print('PASS APK file structure, bundled data and no bundled signing material')

