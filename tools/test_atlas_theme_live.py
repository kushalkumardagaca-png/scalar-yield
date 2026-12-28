"""Live-only acceptance of every Atlas page and representative responsive layouts."""
from pathlib import Path
import hashlib,json,os
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'.deployment';r=json.loads((O/'atlas-observatory-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','https://scalaryield.com');checks=[];responsive=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage']);c=b.new_context(reduced_motion='reduce');pg=c.new_page()
 for i,item in enumerate(r['pages']):
  response=pg.goto(BASE+item['path'],wait_until='domcontentloaded');assert response.status==200,item
  text=response.text();assert 'data-atlas-theme="cream-rust"'in text and r['assets'][0]in text,item
  assert not any(mark in text for mark in ['data-atlas-observatory=','class="ax-toolbar"','class="ax-armillary"']),item
  assert pg.locator('link[data-atlas-theme]').count()==1
  checks.append(item['path'])
  if i%30==0:print('Production Atlas pages verified:',i+1,flush=True)
 for path in ['/money-atlas/','/money-atlas/india/','/money-atlas/japan/','/money-atlas/afghanistan/','/money-atlas/directory/']:
  pg.goto(BASE+path,wait_until='networkidle')
  for width in [320,393,768,1440]:
   pg.set_viewport_size({'width':width,'height':1000});assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(path,width)
   assert pg.locator('.hero').first.evaluate('n=>getComputedStyle(n).backgroundColor')=='rgb(250, 242, 229)'
   assert pg.locator('.hero').first.evaluate('n=>getComputedStyle(n).animationName')=='none';responsive.append({'path':path,'width':width})
 pg.close();c.close();b.close()
result={'passed':True,'base':BASE,'pages':len(checks),'country_pages':186,'current_assets':r['assets'],'responsive_checks':len(responsive),'no_observatory_toolbar_or_maps':True,'theme_verified':True};(O/'atlas-theme-live-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
