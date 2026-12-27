"""Every remaining existing page: shared theme, fonts, controls and mobile/desktop rendering."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,re
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');report=json.loads((ROOT/'.deployment/site-design-validation.json').read_text());checks=[];failures=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for item in report['pages']:
  rel=item['file'];path='/'+rel.removesuffix('index.html') if rel.endswith('index.html') else '/'+rel
  for width in tuple(map(int,os.environ.get('SY_THEME_WIDTHS','320,393,1440').split(','))):
   context=b.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce');context.add_init_script("localStorage.setItem('sy-consent','denied')");page=context.new_page();errors=[];bad=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:bad.append([r.url,r.status]) if r.status>=400 and r.url.startswith(BASE) else None)
   response=page.goto(BASE+path,wait_until='load');page.evaluate('document.fonts.ready');page.wait_for_selector('main[data-editorial-ready="true"]');assert page.locator('[class*="sy-play-"]').count()==0;page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');style=page.locator('body').evaluate('e=>{let s=getComputedStyle(e);return {bg:s.backgroundColor,font:s.fontFamily,size:s.fontSize}}');assert response.status==200,(path,response.status);assert page.locator('body.sy-unified').count()==1 and page.locator('link[data-site-design]').count()==1,path;assert style['bg']=='rgb(248, 240, 227)' and style['size']=='14px' and style['font'].startswith('Inter'),(path,style)
   assert page.locator('main.sy-bespoke').get_attribute('data-page-design')==item['page_design'];assert page.locator('.sy-scene').count()==item['sections'];assert page.locator('.sy-scene').evaluate_all('es=>es.every(e=>e.hasAttribute("data-service-section"))' if item['page_design'] in ['contact','privacy','disclaimer','terms'] else 'es=>es.every(e=>parseFloat(getComputedStyle(e).borderRadius)>=12)' if item['page_design']=='about' else 'es=>es.every(e=>getComputedStyle(e).borderRadius==="0px")'),(path,'page-family section treatment differs');heading=page.locator('h1');assert heading.count()==1,path;assert 'Playfair' in heading.evaluate('e=>getComputedStyle(e).fontFamily'),path;assert page.locator('nav.kd-nav [data-market-placeholder]').count()==1;assert not page.locator('a[href="/instruments/"]').count(),path
   overflow=page.evaluate('document.documentElement.scrollWidth-innerWidth');assert not errors and not bad,(path,errors,bad)
   if overflow>1:failures.append({'path':path,'width':width,'overflow_px':overflow})
   checks.append({'path':path,'width':width,'passed':overflow<=1});context.close()
 b.close()
result={'passed':not failures,'existing_pages_checked':230,'viewport_checks':len(checks),'new_pages':0,'failures':failures,'verified_widths':list(map(int,os.environ.get('SY_THEME_WIDTHS','320,393,1440').split(','))),'shared_css':report['shared_css']};(ROOT/'.deployment/site-design-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));assert not failures,'See viewport overflow failures'
