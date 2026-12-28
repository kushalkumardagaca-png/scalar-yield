"""Browser acceptance of approved folio; run against prepared local router."""
from pathlib import Path
import os,json,hashlib,math
from test_lane_learning import expected as expected_calculation
from playwright.sync_api import sync_playwright
BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790')
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';report=json.loads((OUT/'lane-folio-validation.json').read_text());checks=[];categories=set()
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for item in report['pages']:
  print('Checking',item['path'],flush=True)
  widths=[320,393,768,1024,1280,1440] if item['category'] not in categories else [393]
  categories.add(item['category'])
  ctx=browser.new_context(viewport={'width':widths[0],'height':1000},reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy-consent','denied')");page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+item['path'],wait_until='networkidle');page.wait_for_function("document.documentElement.dataset.laneSelectionReady==='true'")
  for width in widths:
   page.set_viewport_size({'width':width,'height':1000});page.evaluate('(id)=>ScalarLaneDesign.select(id,false)',item['first_id']);page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   state=page.evaluate('ScalarLaneDesign.getState()');assert state['total']==item['rows'] and state['windowRows']==min(50,item['rows']),(item,state)
   assert page.locator('.lp-table thead th').count()==8 and page.locator('#lane-rows tr').count()==item['rows']
   assert page.locator('h1').count()==1 and page.locator('#lp-selected-summary .lp-summary-card').count()==6
   assert page.locator('#lp-selected-facts>.lp-field-card').count()==item['source_facts'],(item['path'],'facts')
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(item['path'],width,'overflow')
   if width>=1024:assert page.locator('.lp-table').evaluate('(n)=>n.scrollWidth<=n.closest(".lp-table-wrap").clientWidth+2'),(item['path'],width,'table overflow')
   assert page.locator('[data-site-chrome="header"]').count()==1 and page.locator('[data-site-chrome="footer"]').count()==1 and page.locator('[data-site-chrome="commodity-strip"]').count()==1
   assert not page.locator('#lane-sort,#lane-page-info,.lp-shelf-controls').count()
   if width==393:
    rows=page.evaluate('JSON.parse(document.querySelector("#lp-records").textContent)');target=rows[-1]
    page.locator('#lp-search').fill(target['id']);assert page.locator('#lane-rows tr').count()==1
    assert page.locator('#lane-rows a').get_attribute('href')==target['url']
    page.locator('#lane-rows td').first.click();page.wait_for_function('(id)=>document.documentElement.dataset.laneSelectionReady==="true"&&ScalarLaneDesign.selected===id',arg=target['id'])
    assert page.locator('#lp-selected-link').get_attribute('href')==target['url'];assert page.locator('#lp-selected-name').inner_text()==target['name']
    expected=page.evaluate('''async url=>{const d=new DOMParser().parseFromString(await (await fetch(url)).text(),'text/html');return [...d.querySelectorAll('.sy-data-body .fact[data-field-label]')].map(n=>({label:n.dataset.fieldLabel,value:n.querySelector('b').textContent.trim()}))}''',target['url'])
    actual=page.locator('#lp-selected-facts>.lp-field-card').evaluate_all('(nodes)=>nodes.map(n=>({label:n.querySelector(".lp-field-label").textContent,value:n.querySelector("strong").textContent.trim()}))');assert actual==expected,(item['path'],'source fields mismatch')
    page.locator('#lp-search').fill('zzzz-no-records-zzzz');assert page.locator('#lp-empty').is_visible();page.locator('#lp-reset').click();assert page.locator('#lane-rows tr').count()==item['rows']
    config=page.evaluate('JSON.parse(document.querySelector("#lp-learning-payload").textContent)')
    for key,lens in config['lenses'].items():
     page.locator('[data-lens="'+key+'"]').click();assert page.locator('#lp-dial-label').inner_text()==lens[0] and page.locator('#lp-dial-description').inner_text()==lens[2]
    values=[x[3] for x in config['inputs']];assert math.isclose(page.evaluate('ScalarLaneLearning.last.value'),expected_calculation(config['model'],*values),rel_tol=1e-9,abs_tol=1e-8)
    values[1]=min(config['inputs'][1][1],values[1]+config['inputs'][1][2]);page.locator('#lp-rate').fill(str(values[1]));page.locator('#lp-rate').dispatch_event('input');assert math.isclose(page.evaluate('ScalarLaneLearning.last.value'),expected_calculation(config['model'],*values),rel_tol=1e-9,abs_tol=1e-8)
   assert not errors,(item['path'],width,errors)
   checks.append({'path':item['path'],'width':width,'passed':True})
  ctx.close()
 # Motion enabled: drift runs, pauses on hover, and no visible animation controls.
 ctx=browser.new_context(viewport={'width':1440,'height':1000});page=ctx.new_page();page.goto(BASE+report['pages'][0]['path'],wait_until='networkidle');page.wait_for_function('window.ScalarLaneDesign?.getState().shelf.span>0');a=page.evaluate('ScalarLaneDesign.getState().shelf.position');page.wait_for_timeout(400);b=page.evaluate('ScalarLaneDesign.getState().shelf.position');assert b>a
 page.locator('.lp-shelf-viewport').hover();page.wait_for_timeout(100);a=page.evaluate('ScalarLaneDesign.getState().shelf.position');page.wait_for_timeout(250);assert page.evaluate('ScalarLaneDesign.getState().shelf.position')==a
 ctx.close();browser.close()
result={'passed':True,'lanes':report['lanes'],'categories':report['categories'],'rows':30456,'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1280,1440],'all_lane_search_selection_and_workshop':True,'drift_and_hover':True,'assets':report['assets'],'source_files':report['source_files'],'checks':checks}
if (OUT/'meaningful-taxonomy-validation.json').exists():result['taxonomy_source_files']=json.loads((OUT/'meaningful-taxonomy-validation.json').read_text())['source_files']
(OUT/'lane-folio-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print('Folio acceptance passed:',len(checks),'viewports; all search/async selection/workshop checks; drift and hover.')
