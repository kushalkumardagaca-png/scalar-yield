"""Market disclosure accessibility, all category/lane links, mobile and fallback behaviour."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';report=json.loads((OUT/'market-navigation-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checks=[];shots=ROOT/'tools/design-assets/market-navigation/screenshots';shots.mkdir(exist_ok=True)
paths=['/','/about/','/contact/','/calculators/loan-emi/','/money-atlas/india/','/categories/equity-stocks-country-and-region/','/commodities/','/lanes/eq-class-atlas/']+[next(r['path'] for r in records if r.get('worker')==w and 'id'in r) for w in [1,2]]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for path in paths:
  print('Checking',path,flush=True);ctx=browser.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy_consent','denied');localStorage.setItem('sy-consent','denied')");pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));response=pg.goto(BASE+path,wait_until='networkidle');assert response.status==200;pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");trigger=pg.locator('[data-market-trigger]');panel=pg.locator('#syMarketPanel')
  for width in [320,393,768,1024,1440]:
   pg.set_viewport_size({'width':width,'height':900});trigger.click();assert panel.is_visible();assert trigger.get_attribute('aria-expanded')=='true';assert pg.locator('.sm-category').count()==18 and pg.locator('.sm-lane').count()==69
   assert pg.locator('.sm-count,.sm-arrow,.sm-link-arrow,.sm-icon,.sm-cover-art,.sm-family,.sm-card-hint,.sm-foot').count()==0
   assert pg.locator('.sm-chevron').count()==16 and pg.locator('.sm-direct .sm-chevron').count()==0
   box=panel.bounding_box();tab=trigger.bounding_box();assert abs(box['y']-(tab['y']+tab['height']+6))<2
   expected=max(12,min(tab['x']+tab['width']/2-box['width']/2,width-box['width']-12));assert abs(box['x']-expected)<2
   assert pg.locator('.sm-categories').evaluate('n=>{const cards=[...n.children].map(c=>c.getBoundingClientRect());return cards.every((a,i)=>cards.every((b,j)=>i===j||a.right<=b.left+1||b.right<=a.left+1||a.bottom<=b.top+1||b.bottom<=a.top+1))}')
   assert pg.locator('.sm-categories').evaluate('n=>getComputedStyle(n).gridTemplateColumns.split(" ").length')==3
   box=panel.bounding_box();assert box['x']>=0 and box['x']+box['width']<=width+1 and box['y']>=0 and box['y']+box['height']<=901,(path,width,box);assert panel.evaluate('n=>n.scrollWidth<=n.clientWidth'),(path,width,'panel overflow');assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),(path,width,'page overflow');assert panel.evaluate("n=>getComputedStyle(n).position==='fixed'")
   for group in report['catalogue']:
    detail=pg.locator('.sm-category[data-category="'+group['id']+'"]')
    if len(group['lanes'])==1:
     assert detail.evaluate('n=>n.tagName')=='A' and detail.get_attribute('href')==group['lanes'][0]['path'];assert detail.locator('summary').count()==0;continue
    summary=detail.locator('summary')
    if detail.get_attribute('open') is None:summary.click()
    pg.wait_for_function("document.querySelectorAll('.sm-category[open]').length===1");assert detail.locator('a').evaluate_all('ns=>ns.map(n=>n.getAttribute("href"))')==[l['path'] for l in group['lanes']];assert detail.locator('a').last.is_visible()
   pg.keyboard.press('Escape');assert not panel.is_visible() and trigger.get_attribute('aria-expanded')=='false';assert trigger.evaluate('n=>n===document.activeElement')
   trigger.press('Space');assert panel.is_visible();trigger.click();assert not panel.is_visible();trigger.press('Enter');assert panel.is_visible();pg.mouse.click(width-4,890);assert not panel.is_visible()
   if path=='/' and width in [393,1440]:
    trigger.click();pg.locator('.sm-category').first.locator('summary').click();pg.screenshot(path=str(shots/('market-'+str(width)+'.png')));pg.keyboard.press('Escape')
   assert not errors,(path,errors);checks.append({'path':path,'width':width,'passed':True})
  if '/lanes/' in path or path=='/commodities/':
   trigger.click();assert pg.locator('.sm-lane[aria-current=page]').count()==1;assert pg.locator('.sm-lane[aria-current=page]').is_visible();pg.keyboard.press('Escape')
  ctx.close()
 # Actual browser navigation through every existing lane, with menus recreated on destination.
 ctx=browser.new_context(viewport={'width':393,'height':900},reduced_motion='reduce')
 # Isolate the exhaustive link-navigation pass from unrelated financial renderers.
 # Full-script compatibility is covered by the ten-page/fifty-viewport pass above;
 # every existing renderer and data payload is also protected by exact-byte scope tests.
 ctx.route('**/*',lambda route:route.abort() if route.request.resource_type=='script' and 'market-navigation.' not in route.request.url else route.continue_())
 pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');navigated=[]
 for group in report['catalogue']:
  for lane in group['lanes']:
   pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");pg.locator('[data-market-trigger]').click();detail=pg.locator('.sm-category[data-category="'+group['id']+'"]')
   if len(group['lanes'])>1 and detail.get_attribute('open') is None:detail.locator('summary').click()
   with pg.expect_navigation(wait_until='domcontentloaded') as navigation:
    (detail if len(group['lanes'])==1 else detail.locator('a[href="'+lane['path']+'"]')).click()
   assert navigation.value.status==200 and pg.url==BASE+lane['path'];navigated.append(lane['path']);print('Lane',len(navigated),lane['path'],flush=True)
 ctx.close()
 # Compactness is a fixed acceptance criterion, not merely a responsive grid.
 ctx=browser.new_context(viewport={'width':393,'height':900});pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').click()
 for width in [320,393,768,1024,1440]:
  pg.set_viewport_size({'width':width,'height':900});pg.wait_for_timeout(60);box=pg.locator('#syMarketPanel').bounding_box();assert box['width']<=360 and box['height']<=210,(width,box);assert not pg.locator('#syMarketTitle').is_visible();assert pg.locator('.sm-category').first.evaluate('n=>getComputedStyle(n).backgroundColor')=='rgb(156, 69, 34)';assert pg.locator('.sm-category').evaluate_all('ns=>new Set(ns.map(n=>n.getBoundingClientRect().top)).size')==6
 ctx.close()
 # Older browsers without Popover API retain floating placement, dismissal and keyboard control.
 ctx=browser.new_context(viewport={'width':320,'height':700});ctx.add_init_script('HTMLElement.prototype.showPopover=undefined');pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').click();assert pg.locator('#syMarketPanel').is_visible();assert not pg.evaluate('ScalarMarketNavigation.getState().nativePopover');pg.keyboard.press('Escape');assert not pg.locator('#syMarketPanel').is_visible();ctx.close();browser.close()
result={'passed':True,'pages_checked':len(paths),'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1440],'categories':18,'lanes_navigated':len(navigated),'all_lanes':navigated,'keyboard_escape_outside_click_close':True,'legacy_popover_fallback':True,'colourful_category_grid':True,'simple_capsule_grid_6_by_3':True,'compact_max_width_360_height_210':True,'anchored_below_market_tab':True,'chevrons_only_for_multi_lane_categories':True,'no_category_counts':True,'single_lane_categories_direct_links':True,'assets':report['assets'],'source_files':report['source_files'],'checks':checks};(OUT/'market-navigation-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS Market navigation:',len(checks),'viewport checks;',len(navigated),'actual lane navigations')
