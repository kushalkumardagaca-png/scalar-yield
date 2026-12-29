"""Browser acceptance for the exact hub block selected for removal."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 errors=[]
 for width in [320,393,768,1440]:
  page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');page.on('pageerror',lambda e:errors.append(str(e)))
  assert page.goto(BASE+'/money-atlas/',wait_until='networkidle').status==200
  assert page.locator('main h1').inner_text()=='186 economies. One financial atlas.'
  assert page.locator('main h1 .flip,main h1 [data-words]').count()==0
  assert page.locator('#ka-root > *').first.get_attribute('id')=='atlas-desk'
  assert page.locator('#ka-root .at-hero,#ka-root .at-pagelinks,#ka-tick,#ka-note').count()==0
  assert page.get_by_role('heading',name='Every economy has its own page',exact=True).count()==0
  assert page.locator('.at-more,.me-atlas-src').count()==0
  assert page.get_by_text('Sixteen measures, every economy.',exact=False).count()==0
  assert page.locator('.me-atlas-ssr tbody tr').count()==30
  assert page.locator('#atlas-desk,#atlas-rank,#atlas-board').count()==3
  assert page.locator('#ka-base input').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  page.close()
 assert not errors,errors
 b.close()
r={'passed':True,'base':BASE,'widths':[320,393,768,1440],'selected_block_removed':True,'workbench_starts_with_comparison':True,'no_browser_errors':True,'comparison_ranking_board_preserved':True}
(R/'.deployment/atlas-hub-trim-browser-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
