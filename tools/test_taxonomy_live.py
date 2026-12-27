"""Post-publication browser checks; never substitute a Git push for a live verification."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';BASE=os.environ.get('SY_TEST_URL','https://scalaryield.com');nav=json.loads((OUT/'market-navigation-validation.json').read_text());records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checks=[]
paths=['/','/about/']+[g['path'] for g in nav['catalogue']]+[g['lanes'][0]['path'] for g in nav['catalogue']]+[next(r['path'] for r in records if r.get('worker')==w and 'id'in r) for w in [1,2]]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for path in paths:
  print('Live browser',path,flush=True);pg=b.new_page(reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+path,wait_until='networkidle').status==200
  for width in [393,1440]:
   pg.set_viewport_size({'width':width,'height':900});pg.locator('[data-market-trigger]').click();pg.wait_for_function('()=>{const p=document.querySelector("#syMarketPanel").getBoundingClientRect(),t=document.querySelector("[data-market-trigger]").getBoundingClientRect();return Math.abs(p.width-Math.min(540,innerWidth-24))<1&&Math.abs(p.y-t.bottom-6)<1.5}');pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');panel=pg.locator('#syMarketPanel');assert panel.is_visible();assert pg.locator('.sm-category').count()==5 and pg.locator('.sm-lane').count()==nav['lanes'];assert pg.locator('.sm-count').count()==0
   box=panel.bounding_box();assert box['x']>=0 and box['x']+box['width']<=width+1
   before=pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetTop,n.offsetLeft])');card=pg.locator('button.sm-category').first
   if card.get_attribute('aria-expanded')!='true':card.click()
   assert before==pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetTop,n.offsetLeft])'),(path,width,before,pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetTop,n.offsetLeft])'));assert pg.locator('.sm-category-page').get_attribute('href')==nav['catalogue'][0]['path'];pg.keyboard.press('Escape');assert not panel.is_visible();assert not errors,(path,errors);checks.append({'path':path,'width':width,'passed':True})
  if '/instruments/'in path:assert pg.locator('.tx-classification').count()==1 and pg.locator('#chart-data').count()==1
  if '/lanes/'in path:pg.wait_for_function("document.documentElement.dataset.laneSelectionReady==='true'")
  pg.close()
 pg=b.new_page(viewport={'width':393,'height':900});pg.goto(BASE+'/',wait_until='networkidle')
 for g in nav['catalogue']:
  pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");pg.locator('[data-market-trigger]').click();card=pg.locator('.sm-category[data-category="'+g['id']+'"]');card.click()
  with pg.expect_navigation(wait_until='domcontentloaded'):pg.locator('.sm-lane-group[data-category-group="'+g['id']+'"] a').first.click()
  assert pg.url==BASE+g['lanes'][0]['path']
 pg.close();b.close()
result={'passed':True,'base':BASE,'categories':5,'lanes':nav['lanes'],'viewport_checks':len(checks),'actual_asset_family_lane_navigations':5,'stable_category_grid':True,'checks':checks};(OUT/'taxonomy-live-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
