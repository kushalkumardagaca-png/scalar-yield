"""Check sitewide centring, overflow access and destination-free Market tab."""
import os
from playwright.sync_api import sync_playwright
BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for path in ['/','/about/','/calculators/','/instruments/comm-187690/','/commodities/']:
  for width in [320,393,768,1024,1440]:
   page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');page.goto(BASE+path,wait_until='networkidle');page.evaluate('document.fonts.ready')
   market=page.locator('nav.kd-nav [data-market-placeholder]');assert market.count()==1;assert market.text_content().strip()=='Market';assert market.get_attribute('href') is None and market.get_attribute('aria-disabled')=='true';assert page.locator('nav.kd-nav a[href="/instruments/"]').count()==0
   metrics=page.locator('nav.kd-nav ul.tabs').evaluate_all('rows=>rows.map(r=>{r.scrollLeft=0;let a=[...r.children].map(x=>x.getBoundingClientRect()),b=r.getBoundingClientRect();return {justify:getComputedStyle(r).justifyContent,left:a[0].left-b.left,right:b.right-a.at(-1).right,overflow:r.scrollWidth>r.clientWidth}})')
   assert len(metrics)==2
   for m in metrics:
    assert m['justify'] in ['safe center','flow-start','center'],(path,width,m)
    if not m['overflow']:assert abs(m['left']-m['right'])<2,(path,width,m)
    else:assert m['left']>=0,(path,width,'first tab clipped',m)
   assert page.locator('nav.kd-nav').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1'),(path,width)
   page.close()
 print('Navigation: both rows centred where fitting, overflowing tabs reachable, Market has no destination; 25 desktop/tablet/mobile checks passed.')
 assert b.new_page().goto(BASE+'/instruments/').status==404
 b.close()
