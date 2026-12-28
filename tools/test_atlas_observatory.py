"""All 188 Atlas pages, responsive typography, motion and existing controls."""
from pathlib import Path
import hashlib,json,os
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'.deployment';report=json.loads((O/'atlas-observatory-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');checks=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox']);ctx=b.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy-consent-choice','denied');localStorage.setItem('sy-consent','denied')")
 pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 for i,item in enumerate(report['pages']):
  assert pg.goto(BASE+item['path'],wait_until='domcontentloaded').status==200
  pg.wait_for_function("document.documentElement.dataset.atlasObservatoryReady==='true'");pg.evaluate('document.fonts.ready')
  for width in [320,393,768,1440]:
   pg.set_viewport_size({'width':width,'height':1000});pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(item['path'],width,pg.evaluate('document.documentElement.scrollWidth'))
   h=pg.locator('h1')
   if h.count():assert 'Atlas Syne' in h.evaluate('n=>getComputedStyle(n).fontFamily'),item
   assert pg.locator('.ax-motion').is_visible();assert pg.locator('.ax-motion').get_attribute('aria-pressed')=='true'
   checks.append({'path':item['path'],'width':width})
  if i%20==0:print('Verified Atlas pages:',i+1,flush=True)
  assert not errors,(item,errors)
 pg.goto(BASE+'/money-atlas/directory/',wait_until='networkidle');q=pg.locator('#mdx-q');q.fill('India');pg.wait_for_timeout(200);assert pg.locator('#mdx-body tr:visible').count()>=1;assert pg.locator('#mdx-body tr:visible').count()<186;pg.locator('#mdx-reset').click();assert pg.locator('#mdx-body tr:visible').count()==186
 ctx.close()
 ctx=b.new_context(reduced_motion='no-preference');pg=ctx.new_page();pg.goto(BASE+'/money-atlas/india/',wait_until='networkidle');assert pg.locator('main').get_attribute('data-motion')=='running';pg.locator('.ax-motion').click();assert pg.locator('main').get_attribute('data-motion')=='paused';assert pg.locator('.ax-orbit').evaluate('n=>getComputedStyle(n).animationPlayState')=='paused';pg.reload(wait_until='networkidle');assert pg.locator('main').get_attribute('data-motion')=='paused';assert float(pg.locator('h1').evaluate('n=>getComputedStyle(n).opacity'))>.99
 for path in ['/money-atlas/','/money-atlas/india/']:
  pg.set_viewport_size({'width':1440,'height':1050});pg.goto(BASE+path,wait_until='networkidle');pg.screenshot(path=str(R/'tools/design-assets/atlas'/('hub-desktop.png' if path=='/money-atlas/' else 'country-desktop.png')))
  pg.set_viewport_size({'width':393,'height':900});pg.screenshot(path=str(R/'tools/design-assets/atlas'/('hub-mobile.png' if path=='/money-atlas/' else 'country-mobile.png')))
 ctx.close();b.close()
for rel,digest in report['source_files'].items():assert hashlib.sha256((R/'tools'/rel).read_bytes()).hexdigest()==digest
result={'passed':True,'pages':len(report['pages']),'country_pages':report['country_pages'],'viewport_checks':len(checks),'motion_toggle_and_persistence':True,'reduced_motion':True,'directory_search_and_reset':True,'source_files':report['source_files'],'assets':report['assets'],'no_browser_errors':True};(O/'atlas-observatory-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
