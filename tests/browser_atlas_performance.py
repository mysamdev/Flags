import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':1000});page.goto(os.environ['FLAGS_TEST_URL']);page.locator('.picture').wait_for()
 page.wait_for_function("() => document.querySelector('#atlas-geo-status').textContent.includes('372')")
 page.locator('#atlas-view').select_option('flat');page.locator('#atlas-geography input[value=river]').check()
 page.wait_for_function("() => !!document.querySelector('.atlas-map .geo-river path').getAttribute('d')")
 page.evaluate("""()=>{window.pathWrites=0;window.ob=new MutationObserver(a=>window.pathWrites+=a.length);for(const n of document.querySelectorAll('.atlas-map .geo-shape'))ob.observe(n,{attributes:true,attributeFilter:['d']})}""")
 page.locator('#atlas-plus').click();page.locator('#atlas-plus').click();page.wait_for_timeout(200)
 assert page.evaluate('pathWrites')==0
 page.locator('#atlas-geography input[value=lake]').check()
 page.wait_for_function("() => !!document.querySelector('.atlas-map .geo-lake path').getAttribute('d')")
 assert page.evaluate('pathWrites')>0
 page.locator('#atlas-view').select_option('globe');page.wait_for_function("() => document.querySelectorAll('.globe-country').length===242")
 page.wait_for_timeout(300)
 page.evaluate("""()=>{window.ob.disconnect();window.pathWrites=0;window.ob=new MutationObserver(a=>window.pathWrites+=a.length);for(const n of document.querySelectorAll('.globe-country'))ob.observe(n,{attributes:true,attributeFilter:['d']})}""")
 page.locator('#atlas-grid').click();page.wait_for_timeout(200);assert page.evaluate('pathWrites')==0
 page.locator('#atlas-plus').click();page.wait_for_timeout(200);assert page.evaluate('pathWrites')>0
 print('PASS zero redundant flat path writes on zoom and globe country writes on grid toggle; new geometry renders on demand');b.close()
