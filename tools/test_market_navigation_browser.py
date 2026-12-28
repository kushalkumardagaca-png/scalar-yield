"""Capsule panel + adjacent lane flyout: real pointer, keyboard, touch and 92 destinations."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';report=json.loads((OUT/'market-navigation-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checks=[];shots=ROOT/'tools/design-assets/market-navigation/screenshots';shots.mkdir(exist_ok=True)
paths=['/','/about/','/contact/','/calculators/loan-emi/','/money-atlas/india/','/commodities/',next(r['path'] for r in records if 'id'not in r)]+[next(r['path'] for r in records if r.get('worker')==w and 'id'in r) for w in [1,2]]
paths+=json.loads((OUT/'meaningful-taxonomy-validation.json').read_text())['category_pages']+['/market/','/market/methodology/']
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for path in paths:
  print('Checking',path,flush=True);ctx=browser.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy_consent','denied');localStorage.setItem('sy-consent','denied')");pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+path,wait_until='networkidle').status==200;pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");trigger=pg.locator('[data-market-trigger]');panel=pg.locator('#syMarketPanel');tray=pg.locator('#syMarketLanes')
  widths=[320,393,768,1024,1440] if path in paths[:9] else [393,1440]
  for width in widths:
   pg.set_viewport_size({'width':width,'height':900});pg.locator('[data-market-trigger]').scroll_into_view_if_needed();pg.evaluate('ScalarMarketNavigation.open()');pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');assert panel.is_visible();assert pg.locator('.sm-category').count()==18 and pg.locator('.sm-lane').count()==92;assert pg.locator('.sm-chevron').count()==17;assert pg.locator('.sm-direct .sm-chevron,.sm-count,.sm-icon,.sm-cover-art').count()==0
   assert pg.locator('.sm-categories').evaluate('n=>getComputedStyle(n).gridTemplateColumns.split(" ").length')==3
   assert pg.locator('.sm-category').first.evaluate('n=>parseFloat(getComputedStyle(n).borderRadius)')>=99
   box=panel.bounding_box();tab=trigger.bounding_box();assert abs(box['y']-(tab['y']+tab['height']+7))<2,(path,width,box,tab);assert box['width']<=660 and box['x']>=0 and box['x']+box['width']<=width+1 and box['y']+box['height']<=901
   positions=pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetLeft,n.offsetTop,n.offsetHeight])')
   # Test all categories on homepage; representative long/many-lane groups on every other page.
   sample=report['catalogue'] if path=='/' else [report['catalogue'][0],report['catalogue'][11],report['catalogue'][17]]
   for group in sample:
    card=pg.locator('.sm-category[data-category="'+group['id']+'"]')
    if len(group['lanes'])==1:assert card.evaluate('n=>n.tagName')=='A' and card.get_attribute('href')==group['lanes'][0]['path'];continue
    if tray.is_visible():pg.locator('#syMarketLanes .sm-close').click()
    card.click();assert tray.is_visible() and card.get_attribute('aria-expanded')=='true';assert pg.locator('.sm-lane-group:visible').count()==1
    links=pg.locator('.sm-lane-group[data-category-group="'+group['id']+'"]');assert links.is_visible();assert links.locator('a').evaluate_all('ns=>ns.map(n=>n.getAttribute("href"))')==[l['path'] for l in group['lanes']]
    assert pg.locator('.sm-category').evaluate_all('ns=>ns.map(n=>[n.offsetLeft,n.offsetTop,n.offsetHeight])')==positions,(path,width,'grid moved')
    tb=tray.bounding_box();assert abs(links.bounding_box()['width']-(tb['width']-2))<2,(path,width,'lane group must fill its flyout');assert tb['x']>=0 and tb['x']+tb['width']<=width+1 and tb['y']>=0 and tb['y']+tb['height']<=901,(path,width,tb)
    assert links.locator('a').evaluate_all('ns=>ns.every(n=>n.scrollWidth<=n.clientWidth+1)'),(path,width,'clipped label');links.locator('a').last.scroll_into_view_if_needed();assert links.locator('a').last.is_visible()
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,(path,errors)
   pg.evaluate('ScalarMarketNavigation.close()');trigger.press('Space');assert panel.is_visible();pg.locator('#syMarketPanel .sm-close').click();assert not panel.is_visible();trigger.press('Enter');pg.mouse.click(width-4,890);assert not panel.is_visible()
   if path=='/' and width in [393,1440]:
    pg.evaluate('ScalarMarketNavigation.open()');pg.locator('button.sm-category').first.click();pg.screenshot(path=str(shots/('market-capsules-'+str(width)+'.png')));pg.evaluate('ScalarMarketNavigation.close()')
   checks.append({'path':path,'width':width,'passed':True})
  ctx.close()
 # All actual lane destinations, including the single direct commodity category.
 ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');ctx.route('**/*',lambda r:r.abort() if r.request.resource_type=='script' and 'market-navigation.' not in r.request.url else r.continue_());pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');navigated=[]
 for group in report['catalogue']:
  for lane in group['lanes']:
   pg.wait_for_function("document.documentElement.dataset.marketNavigationReady==='true'");pg.locator('[data-market-trigger]').click();card=pg.locator('.sm-category[data-category="'+group['id']+'"]')
   if len(group['lanes'])>1:
    card.click();target=pg.locator('.sm-lane-group[data-category-group="'+group['id']+'"] a[href="'+lane['path']+'"]')
   else:target=card
   with pg.expect_navigation(wait_until='domcontentloaded') as navigation:target.click()
   assert navigation.value.status==200 and pg.url==BASE+lane['path'];navigated.append(lane['path']);print('Lane',len(navigated),flush=True)
 ctx.close()
 # Hover opens both levels; moving into the flyout must not close either.
 ctx=browser.new_context(viewport={'width':1440,'height':900});pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').hover();pg.wait_for_function('ScalarMarketNavigation.getState().open');card=pg.locator('button.sm-category').first;card.hover();pg.locator('#syMarketLanes').wait_for(state='visible');pg.locator('.sm-lane-group:not([hidden]) a').first.hover();pg.wait_for_timeout(350);assert pg.locator('#syMarketLanes').is_visible();assert pg.locator('#syMarketLanes').evaluate('n=>getComputedStyle(n).animationName')=='sm-lane-reveal';pg.mouse.move(1435,890);pg.locator('#syMarketPanel').wait_for(state='hidden');ctx.close()
 # Independent lifetimes: hover menus follow their own button/list; click pins until outside click.
 ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');trigger=pg.locator('[data-market-trigger]');panel=pg.locator('#syMarketPanel');tray=pg.locator('#syMarketLanes');first=pg.locator('button.sm-category').first;second=pg.locator('button.sm-category').nth(3)
 trigger.hover();panel.wait_for(state='visible');first.hover();tray.wait_for(state='visible');pg.locator('.sm-lane-group:not([hidden]) a').first.hover();pg.wait_for_timeout(250);assert tray.is_visible() and panel.is_visible()
 # Return to Market's header: parent stays, hover-only child must close.
 head=pg.locator('#syMarketPanel .sm-head').bounding_box();pg.mouse.move(head['x']+8,head['y']+8);tray.wait_for(state='hidden');assert panel.is_visible();trigger.hover();assert panel.is_visible();pg.mouse.move(1435,970);panel.wait_for(state='hidden')
 # A click pins only that level: hovering a category must not pin its lane list.
 trigger.click();pg.mouse.move(1435,970);pg.wait_for_timeout(250);assert panel.is_visible() and pg.evaluate('ScalarMarketNavigation.getState().pinned');first.hover();tray.wait_for(state='visible');head=pg.locator('#syMarketPanel .sm-head').bounding_box();pg.mouse.move(head['x']+8,head['y']+8);tray.wait_for(state='hidden');assert panel.is_visible()
 # Clicking a category pins both levels, even if they were initially opened by hover.
 first.hover();tray.wait_for(state='visible');first.click();first.click();assert tray.is_visible();chosen=pg.evaluate('ScalarMarketNavigation.getState().expanded[0]');pg.mouse.move(1435,970);pg.wait_for_timeout(300);assert panel.is_visible() and tray.is_visible();second.hover();pg.wait_for_timeout(250);assert pg.evaluate('ScalarMarketNavigation.getState().expanded[0]')==chosen
 pg.mouse.click(1435,970);assert not panel.is_visible() and not tray.is_visible()
 # Pinning a category from a hover-opened parent must keep the parent open as well.
 trigger.hover();first.hover();tray.wait_for(state='visible');first.click();pg.mouse.move(1435,970);pg.wait_for_timeout(250);assert panel.is_visible() and tray.is_visible();pg.mouse.click(1435,970);assert not panel.is_visible();ctx.close()
 # Keyboard path: trigger → first capsule → adjacent lanes → Escape returns focus.
 ctx=browser.new_context(viewport={'width':1024,'height':900});pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').focus();pg.keyboard.press('ArrowDown');pg.keyboard.press('ArrowRight');assert pg.locator('.sm-lane-group:not([hidden]) a').first.evaluate('n=>n===document.activeElement');pg.keyboard.press('Escape');assert pg.locator('button.sm-category').first.evaluate('n=>n===document.activeElement');pg.keyboard.press('Escape');assert not pg.locator('#syMarketPanel').is_visible();ctx.close()
 # Real touch taps, and legacy-browser fallback without the Popover API.
 for fallback in [False,True]:
  ctx=browser.new_context(viewport={'width':393,'height':850},has_touch=True,is_mobile=True,reduced_motion='reduce')
  if fallback:ctx.add_init_script('HTMLElement.prototype.showPopover=undefined')
  pg=ctx.new_page();pg.goto(BASE+'/',wait_until='networkidle');pg.locator('[data-market-trigger]').tap();assert pg.locator('#syMarketPanel').is_visible();pg.locator('button.sm-category').first.tap();assert pg.locator('#syMarketLanes').is_visible();pg.locator('#syMarketLanes .sm-close').tap();assert not pg.locator('#syMarketLanes').is_visible();pg.locator('#syMarketPanel .sm-close').tap();assert not pg.locator('#syMarketPanel').is_visible();ctx.close()
 browser.close()
result={'passed':True,'pages_checked':len(paths),'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1440],'categories':18,'lanes_navigated':len(navigated),'all_lanes':navigated,'keyboard_escape_outside_click_close':True,'hover_and_touch_open':True,'independent_hover_lifetimes':True,'click_pins_until_outside_click':True,'legacy_popover_fallback':True,'simple_capsule_grid_6_by_3':True,'gap_free_taxonomy_grid':True,'stable_grid_and_adjacent_lane_flyout':True,'anchored_below_market_tab':True,'chevrons_only_for_multi_lane_categories':True,'no_category_counts':True,'single_lane_categories_direct_links':True,'assets':report['assets'],'source_files':report['source_files'],'checks':checks};(OUT/'market-navigation-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS Market capsules:',len(checks),'viewports;',len(navigated),'actual lane navigations; hover, touch, keyboard and fallback.')
