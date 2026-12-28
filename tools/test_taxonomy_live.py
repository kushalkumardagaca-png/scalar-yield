"""Production-only browser smoke gate for the approved capsule navigation and memberships."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';BASE=os.environ.get('SY_TEST_URL','https://scalaryield.com');nav=json.loads((OUT/'market-navigation-validation.json').read_text());records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checks=[]
paths=['/','/about/','/market/',nav['catalogue'][0]['path'],nav['catalogue'][0]['lanes'][0]['path']]+[next(r['path'] for r in records if r.get('worker')==w and 'id'in r) for w in [1,2]]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy-consent','denied')")
 for path in paths:
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+path,wait_until='networkidle').status==200;pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'")
  for width in [320,393,768,1440]:
   pg.set_viewport_size({'width':width,'height':900});pg.evaluate('ScalarMarketNavigation.open()');assert pg.locator('#syMarketPanel').is_visible();assert pg.locator('.sm-category').count()==18 and pg.locator('.sm-lane').count()==92
   before=pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetTop,n.offsetLeft])');pg.locator('button.sm-category').first.click();assert pg.locator('#syMarketLanes').is_visible();assert before==pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetTop,n.offsetLeft])');pg.evaluate('ScalarMarketNavigation.close()');assert not pg.locator('#syMarketPanel').is_visible();assert not errors,(path,errors);checks.append({'path':path,'width':width,'passed':True})
  if '/instruments/'in path:assert pg.locator('.tx-classification').count()==1
  if '/lanes/'in path:pg.wait_for_function("document.documentElement.dataset.laneSelectionReady==='true'")
  pg.close()
 pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle')
 for g in nav['catalogue']:
  pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");pg.locator('[data-market-trigger]').click();card=pg.locator('.sm-category[data-category="'+g['id']+'"]')
  if len(g['lanes'])>1:card.click();target=pg.locator('.sm-lane-group[data-category-group="'+g['id']+'"] a').first
  else:target=card
  with pg.expect_navigation(wait_until='domcontentloaded') as response:target.click()
  assert response.value.status==200 and pg.url==BASE+g['lanes'][0]['path']
 # Production hover activation, without a click.
 pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').hover();pg.locator('#syMarketPanel').wait_for(state='visible');pg.locator('button.sm-category').first.hover();pg.locator('#syMarketLanes').wait_for(state='visible');pg.close();ctx.close();b.close()
result={'passed':True,'base':BASE,'categories':18,'lanes':92,'viewport_checks':len(checks),'actual_category_lane_navigations':18,'stable_capsule_grid':True,'adjacent_lane_flyout':True,'hover_verified':True,'checks':checks};(OUT/'taxonomy-live-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
