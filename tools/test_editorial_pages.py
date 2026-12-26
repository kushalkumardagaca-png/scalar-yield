"""Editorial replacement: unobstructed content, keyboard tabs, print and script-free fallbacks."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');v=json.loads((ROOT/'.deployment/site-design-validation.json').read_text());samples={}
for item in v['pages']:samples.setdefault(item['page_design'],item)
checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for family,item in samples.items():
  f=item['file'];path='/'+f.removesuffix('index.html') if f.endswith('index.html') else '/'+f
  for width in [393,1440]:
   page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');page.goto(BASE+path,wait_until='load');page.wait_for_selector('main[data-editorial-ready="true"]');assert page.locator('[class*="sy-play-"]').count()==0;assert page.locator('main .sy-scene[hidden]').count()==0;assert page.locator('.sy-scene').evaluate_all('es=>es.every(e=>getComputedStyle(e).opacity==="1" && getComputedStyle(e).visibility==="visible")');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.emulate_media(media='print');assert page.locator('.sy-scene').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');checks+=1;page.close()
 page=b.new_page();page.goto(BASE+'/about/',wait_until='load');page.wait_for_selector('main[data-editorial-ready="true"]');tabs=page.get_by_role('tab');assert tabs.count()>1;tabs.first.focus();page.keyboard.press('End');assert tabs.last.get_attribute('aria-selected')=='true';assert page.get_by_role('tabpanel').count()==1;page.emulate_media(media='print');assert page.locator('.sy-method-panel').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');page.close()
 for path in ['/about/','/privacy/','/terms/','/calculators/loan-emi/']:
  c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});page=c.new_page();page.goto(BASE+path,wait_until='load');assert page.locator('.sy-scene').count()>0;assert page.locator('.sy-scene[hidden]').count()==0;assert page.locator('h1').count()==1;c.close()
 b.close()
r={'passed':True,'page_design_families':len(samples),'mobile_desktop_checks':checks,'no_playful_overlays':True,'print_full_text':True,'keyboard_method_tabs':True,'no_javascript_fallback':True,'shared_css':v['shared_css'],'shared_js':v['shared_js']};(ROOT/'.deployment/editorial-design-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
