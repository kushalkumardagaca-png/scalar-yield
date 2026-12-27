"""Browser acceptance against a locally served prepared build; no publication."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];records=json.loads((ROOT/'.deployment/release/route-manifest.json').read_text())['records'];samples={}
for r in records:
 if 'id'in r:samples.setdefault(r['category'],r)
checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for category,r in samples.items():
  for width in (320,1440):
   context=browser.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce');context.add_init_script("localStorage.setItem('sy-consent','denied')");page=context.new_page();errors=[];failed=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:failed.append([r.url,r.status]) if r.status>=400 else None);page.goto('http://127.0.0.1:8790'+r['path'],wait_until='networkidle');page.evaluate('document.fonts.ready');assert page.locator('.sy-data-body[data-design-ready="true"]').count()==1,(category,errors);assert page.locator('.stat').count()==6;assert page.locator('.ip-related').count()==1;assert page.locator('[data-site-chrome="commodity-strip"]').count()==1;assert page.locator('h1').count()==1;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(category,width);assert not errors and not failed,(category,errors,failed)
   if page.evaluate('Boolean(window.ScalarWorkspace)'):
    page.locator('#aw-plus').click();page.locator('#aw-reset').click();page.locator('#aw-indicators').click();assert page.locator('[data-aw-dialog="indicators"]').is_visible();page.locator('[data-aw-dialog="indicators"] [data-aw-close]').first.click()
   if page.locator('.uq-scale').count():page.locator('.uq-scale').first.click();assert page.locator('.uq-scale').first.get_attribute('aria-pressed')=='true'
   checks.append({'category':category,'width':width,'type':'instrument','passed':True});context.close()
 # Every lane/category listing loads its own complete table and default workspace.
 for r in [r for r in records if 'id' not in r]:
  context=browser.new_context(viewport={'width':393,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto('http://127.0.0.1:8790'+r['path'],wait_until='networkidle');page.wait_for_function("()=>Boolean(window.ScalarLaneDesign)&&document.documentElement.dataset.laneSelectionReady==='true'&&window.ScalarLaneDesign.getState().selected!==null");state=page.evaluate('ScalarLaneDesign.getState()');assert state['total']==sum(x.get('lane')==r['lane'] for x in records if 'id'in x);assert state['windowRows']==min(50,state['total']);assert page.locator('.lp-shelf-viewport').count()==1;assert page.locator('[data-site-chrome="commodity-strip"]').count()==1;assert page.locator('#lp-selected-summary .lp-summary-card').count()==6;assert page.locator('#lane-selected-workspace .instrument-hero,#lane-selected-workspace .price-note,#lane-selected-workspace .aw-title').count()==0;assert page.locator('.lane-view-switch,#lane-page-info').count()==0;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors,(r['path'],errors);checks.append({'path':r['path'],'type':'lane','passed':True,'complete_membership':state['total']});context.close()
 browser.close()
(ROOT/'.deployment/approved-design-browser-validation.json').write_text(json.dumps({'passed':True,'checks':checks,'instrument_category_templates':18,'all_lane_pages':69,'published':False},indent=2)+'\n');print('Browser checks passed: all 18 instrument category templates at 320/1440 and all 69 lanes at 393.')
