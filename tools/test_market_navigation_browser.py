"""Market grid stability, separate lane drawer, accessibility and every canonical lane link."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';report=json.loads((OUT/'market-navigation-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checks=[];shots=ROOT/'tools/design-assets/market-navigation/screenshots';shots.mkdir(exist_ok=True)
paths=['/','/about/','/contact/','/calculators/loan-emi/','/money-atlas/india/','/categories/equity-stocks-country-and-region/','/commodities/',next(r['path'] for r in records if 'id'not in r)]+[next(r['path'] for r in records if r.get('worker')==w and 'id'in r) for w in [1,2]]
if (OUT/'meaningful-taxonomy-validation.json').exists():paths += json.loads((OUT/'meaningful-taxonomy-validation.json').read_text())['category_pages']+['/market/','/market/methodology/']
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for path in paths:
  print('Checking',path,flush=True);ctx=browser.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy_consent','denied');localStorage.setItem('sy-consent','denied')");pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+path,wait_until='networkidle').status==200;pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");trigger=pg.locator('[data-market-trigger]');panel=pg.locator('#syMarketPanel')
  for width in [320,393,768,1024,1440]:
   pg.set_viewport_size({'width':width,'height':900});trigger.click();pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');assert panel.is_visible() and trigger.get_attribute('aria-expanded')=='true';assert pg.locator('.sm-category').count()==report['categories'] and pg.locator('.sm-lane').count()==report['lanes'];assert pg.locator('.sm-chevron').count()==sum(len(g['lanes'])>1 for g in report['catalogue']) and pg.locator('.sm-direct .sm-chevron').count()==0;assert pg.locator('.sm-count,.sm-icon,.sm-cover-art').count()==0
   assert pg.locator('.sm-categories').evaluate('n=>getComputedStyle(n).gridTemplateColumns.split(" ").length')==(6 if report['categories']==5 else 3)
   active=pg.locator('.sm-category[aria-expanded="true"]')
   if active.count():active.click()
   pg.wait_for_function('()=>{const p=document.querySelector("#syMarketPanel").getBoundingClientRect(),t=document.querySelector("[data-market-trigger]").getBoundingClientRect();return Math.abs(p.y-t.bottom-6)<1.5}')
   box=panel.bounding_box();tab=trigger.bounding_box();assert abs(box['y']-tab['y']-tab['height']-6)<2,(path,width,box,tab);assert box['width']<=540 and box['x']>=0 and box['x']+box['width']<=width+1 and box['y']+box['height']<=901
   expected=max(12,min(tab['x']+tab['width']/2-box['width']/2,width-box['width']-12));assert abs(box['x']-expected)<2
   grid=pg.locator('.sm-categories');before=grid.bounding_box();positions=pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>({x:n.offsetLeft,y:n.offsetTop,h:n.offsetHeight}))')
   for group in report['catalogue']:
    card=pg.locator('.sm-category[data-category="'+group['id']+'"]')
    if len(group['lanes'])==1:
     assert card.evaluate('n=>n.tagName')=='A' and card.get_attribute('href')==group['lanes'][0]['path'];continue
    if card.get_attribute('aria-expanded')!='true':card.click()
    assert pg.locator('.sm-category[aria-expanded=true]').count()==1
    tray=pg.locator('#syMarketLanes');links=pg.locator('.sm-lane-group[data-category-group="'+group['id']+'"]');assert tray.is_visible() and links.is_visible();assert links.locator('a').evaluate_all('ns=>ns.map(n=>n.getAttribute("href"))')==[l['path'] for l in group['lanes']]
    assert pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>({x:n.offsetLeft,y:n.offsetTop,h:n.offsetHeight}))')==positions,(path,width,group['id'],'category layout moved')
    assert abs(grid.bounding_box()['height']-before['height'])<1;assert tray.bounding_box()['y']>=grid.bounding_box()['y']+grid.bounding_box()['height']-1
    assert panel.evaluate('n=>n.scrollWidth<=n.clientWidth');assert links.locator('a').last.is_visible();assert links.locator('a').evaluate_all('ns=>ns.every(n=>n.scrollWidth<=n.clientWidth+1)'),(path,width,group['id'],'clipped lane label')
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,(path,errors)
   pg.keyboard.press('Escape');assert not panel.is_visible() and trigger.evaluate('n=>n===document.activeElement')
   trigger.press('Space');assert panel.is_visible();pg.locator('.sm-close').click();assert not panel.is_visible();trigger.press('Enter');pg.mouse.click(width-4,890);assert not panel.is_visible()
   if path=='/' and width in [393,1440]:
    trigger.click();first=pg.locator('button.sm-category').first
    if first.get_attribute('aria-expanded')!='true':first.click()
    pg.screenshot(path=str(shots/('market-'+str(width)+'.png')));pg.keyboard.press('Escape')
   checks.append({'path':path,'width':width,'passed':True})
  # Grid arrow keys move focus without activating or moving cards.
  trigger.click();first=pg.locator('.sm-category').first;first.focus();pg.keyboard.press('ArrowRight');assert pg.locator('.sm-category').nth(1).evaluate('n=>n===document.activeElement');pg.keyboard.press('Home');assert first.evaluate('n=>n===document.activeElement');pg.keyboard.press('Escape');ctx.close()
 # Every real lane navigation, isolating unrelated financial renderers already protected by scope tests.
 ctx=browser.new_context(viewport={'width':393,'height':900},reduced_motion='reduce');ctx.route('**/*',lambda route:route.abort() if route.request.resource_type=='script' and 'market-navigation.' not in route.request.url else route.continue_());pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');navigated=[]
 for group in report['catalogue']:
  for lane in group['lanes']:
   pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");pg.locator('[data-market-trigger]').click();card=pg.locator('.sm-category[data-category="'+group['id']+'"]')
   if len(group['lanes'])>1:
    if card.get_attribute('aria-expanded')!='true':card.click()
    target=pg.locator('.sm-lane-group[data-category-group="'+group['id']+'"] a[href="'+lane['path']+'"]')
   else:target=card
   with pg.expect_navigation(wait_until='domcontentloaded') as navigation:target.click()
   assert navigation.value.status==200 and pg.url==BASE+lane['path'];navigated.append(lane['path']);print('Lane',len(navigated),lane['path'],flush=True)
 ctx.close()
 if (OUT/'meaningful-taxonomy-validation.json').exists():
  pg=browser.new_page()
  for old,new in json.loads((OUT/'meaningful-taxonomy-validation.json').read_text())['redirects'].items():
   response=pg.goto(BASE+old,wait_until='domcontentloaded');assert response.status==200 and pg.url==BASE+new,(old,new,pg.url)
  pg.close()
 ctx=browser.new_context(viewport={'width':320,'height':700});ctx.add_init_script('HTMLElement.prototype.showPopover=undefined');pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').click();assert pg.locator('#syMarketPanel').is_visible();assert not pg.evaluate('ScalarMarketNavigation.getState().nativePopover');pg.keyboard.press('Escape');assert not pg.locator('#syMarketPanel').is_visible();ctx.close();browser.close()
result={'passed':True,'pages_checked':len(paths),'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1440],'categories':report['categories'],'lanes_navigated':len(navigated),'all_lanes':navigated,'keyboard_escape_outside_click_close':True,'legacy_popover_fallback':True,'simple_capsule_grid_6_by_3':report['categories']==18,'gap_free_taxonomy_grid':report['categories']==5,'stable_grid_and_separate_full_width_lane_drawer':True,'anchored_below_market_tab':True,'chevrons_only_for_multi_lane_categories':True,'no_category_counts':True,'single_lane_categories_direct_links':True,'assets':report['assets'],'source_files':report['source_files'],'checks':checks};(OUT/'market-navigation-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS Market navigation:',len(checks),'viewport checks;',len(navigated),'actual lane navigations; category grid never reflows.')
