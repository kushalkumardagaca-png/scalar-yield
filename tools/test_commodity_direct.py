"""Direct commodity entry: exact lane payload, responsive controls and navigation."""
from pathlib import Path
import hashlib,json,math,os,re
from playwright.sync_api import sync_playwright
from test_lane_learning import expected as expected_calculation
R=Path(__file__).resolve().parents[1];O=R/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');r=json.loads((O/'commodity-direct-validation.json').read_text());checks=[]
entry=O/'main'/r['entry_path'].lstrip('/')/'index.html';lane=O/'main'/r['original_lane_path'].lstrip('/')/'index.html';assert entry.read_bytes()==lane.read_bytes();assert hashlib.sha256(entry.read_bytes()).hexdigest()==r['sha256']
for rel,digest in r['source_files'].items():assert hashlib.sha256((R/'tools'/rel).read_bytes()).hexdigest()==digest
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion='reduce');pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 for route in [r['entry_path'],r['original_lane_path']]:
  assert pg.goto(BASE+route,wait_until='networkidle').status==200
  pg.wait_for_function("document.documentElement.dataset.laneSelectionReady==='true'")
  no=pg.get_by_role('button',name='No thanks',exact=True)
  if no.count() and no.is_visible():no.click()
  for width in [320,393,768,1024,1280,1440]:
   pg.set_viewport_size({'width':width,'height':1000});assert pg.locator('h1').inner_text()=='All commodity benchmarks'
   assert pg.get_by_role('heading',name='Choose a lane.',exact=True).count()==0
   assert pg.locator('#lane-rows tr').count()==66;assert pg.locator('.lp-table thead th').count()==8
   state=pg.evaluate('ScalarLaneDesign.getState()');assert state['total']==66 and state['windowRows']==50
   assert pg.locator('#lp-selected-summary .lp-summary-card').count()==6
   assert pg.locator('#lp-selected-facts > .lp-field-card').count()>0
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(route,width)
   assert pg.locator('[data-site-chrome="header"]').count()==pg.locator('[data-site-chrome="footer"]').count()==1
   checks.append({'path':route,'width':width,'passed':True})
  records=pg.locator('#lp-records').evaluate('n=>JSON.parse(n.textContent)');assert [x['id'] for x in records]==r['ids']
  target=records[-1];pg.locator('#lp-search').fill(target['id']);assert pg.locator('#lane-rows tr').count()==1
  assert pg.locator('#lane-rows a').get_attribute('href')==target['url'];pg.locator('#lane-rows td').first.click()
  pg.wait_for_function('(id)=>document.documentElement.dataset.laneSelectionReady==="true"&&ScalarLaneDesign.selected===id',arg=target['id'])
  assert pg.locator('#lp-selected-name').inner_text()==target['name'];assert pg.locator('#lp-selected-link').get_attribute('href')==target['url']
  expected=pg.evaluate('''async url=>{const d=new DOMParser().parseFromString(await (await fetch(url)).text(),'text/html');return [...d.querySelectorAll('.sy-data-body .fact[data-field-label]')].map(n=>({label:n.dataset.fieldLabel,value:n.querySelector('b').textContent.trim()}))}''',target['url'])
  actual=pg.locator('#lp-selected-facts > .lp-field-card').evaluate_all('ns=>ns.map(n=>({label:n.querySelector(".lp-field-label").textContent,value:n.querySelector("strong").textContent.trim()}))');assert actual==expected
  pg.locator('#lp-search').fill('no-match-commodity-example');assert pg.locator('#lp-empty').is_visible();pg.locator('#lp-reset').click();assert pg.locator('#lane-rows tr').count()==66
  config=pg.locator('#lp-learning-payload').evaluate('n=>JSON.parse(n.textContent)');values=[x[3] for x in config['inputs']]
  assert math.isclose(pg.evaluate('ScalarLaneLearning.last.value'),expected_calculation(config['model'],*values),rel_tol=1e-9,abs_tol=1e-8)
  values[1]=min(config['inputs'][1][1],values[1]+config['inputs'][1][2]);pg.locator('#lp-rate').fill(str(values[1]));pg.locator('#lp-rate').dispatch_event('input');assert math.isclose(pg.evaluate('ScalarLaneLearning.last.value'),expected_calculation(config['model'],*values),rel_tol=1e-9,abs_tol=1e-8)
  assert not errors,errors
 # The top-level Commodities tab opens the full lane at the requested existing entry URL.
 pg.set_viewport_size({'width':1440,'height':1000});pg.goto(BASE+'/',wait_until='networkidle');no=pg.get_by_role('button',name='No thanks',exact=True)
 if no.count() and no.is_visible():no.click()
 pg.locator('a[href="'+r['entry_path']+'"]:visible').filter(has_text='Commodities').first.click();pg.wait_for_function("document.documentElement.dataset.laneSelectionReady==='true'");assert pg.url==BASE+r['entry_path'];assert pg.locator('#lane-rows tr').count()==66
 if BASE.startswith('https://'):
  pg.goto(BASE+'/commodities/',wait_until='networkidle');assert pg.url==BASE+r['entry_path'];assert pg.locator('#lane-rows tr').count()==66
 assert not errors,errors
 ctx.close();b.close()
result={'passed':True,'base':BASE,'entry_path':r['entry_path'],'original_lane_path':r['original_lane_path'],'rows':66,'exact_existing_lane_copy':True,'viewport_checks':len(checks),'original_route_still_works':True,'search_selection_instrument_links_and_calculator':True,'header_tab_opens_full_lane':True,'source_files':r['source_files'],'sha256':r['sha256'],'checks':checks};(O/('commodity-direct-live-validation.json' if BASE.startswith('https://') else 'commodity-direct-browser-validation.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
