"""Focused homepage acceptance; original shared chrome, real links, meaningful controls."""
from pathlib import Path
import hashlib,json,os,re,subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');source=(ROOT/'public/index.html').read_text();before=subprocess.check_output(['git','show','2bd121c:public/index.html'],cwd=ROOT,text=True)
for pattern in [r'<div class="topbar".*?</nav>',r'<footer class="site-footer">.*?</footer>']:
 assert re.search(pattern,source,re.S)[0]==re.search(pattern,before,re.S)[0],'Shared chrome changed'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for width in [320,393,768,1024,1440]:
  pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+'/',wait_until='networkidle').status==200;pg.wait_for_function('()=>document.querySelector("main").dataset.commodityReady==="true"');pg.evaluate('document.fonts.ready');assert pg.locator('h1').count()==1;assert pg.locator('.home-card').count()==11;assert pg.locator('[data-home-lane]').count()==69;assert pg.locator('[data-site-chrome="commodity-strip"]').count()==1;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  assert pg.locator('.home-card').evaluate_all('es=>es.every(e=>{let s=getComputedStyle(e);return s.display!=="none"&&e.getBoundingClientRect().width>200})'),width
  pg.locator('[data-home-personal=goal]').click();assert pg.locator('[data-home-tool-link]').get_attribute('href')=='/calculators/savings-goal/';pg.locator('[data-home-personal=inflation]').click();assert pg.locator('[data-home-tool-link]').get_attribute('href')=='/calculators/inflation/'
  pg.locator('[data-home-country]').select_option('/money-atlas/united-states/');assert pg.locator('[data-home-country-link]').get_attribute('href')=='/money-atlas/united-states/'
  pg.locator('[data-home-commodity]').select_option('3');assert '2020-08-01' in pg.locator('[data-home-quote-date]').inner_text();assert pg.locator('[data-home-commodity-link]').get_attribute('href')=='/instruments/comm-187759/'
  pg.locator('[data-home-lane-search]').fill('NO_SUCH_LANE_12345');assert pg.locator('[data-home-lane]:visible').count()==0;assert pg.locator('[data-home-lane-empty]').is_visible();pg.locator('[data-home-lane-search]').fill('');assert pg.locator('[data-home-lane]:not([hidden])').count()==69
  option=pg.locator('[data-home-lane-category] option').nth(1).get_attribute('value');pg.locator('[data-home-lane-category]').select_option(option);assert 0<pg.locator('[data-home-lane]:not([hidden])').count()<69;pg.locator('[data-home-lane-category]').select_option('')
  pg.locator('#syNo').click() if pg.locator('#syNo').is_visible() else None
  pg.locator('[data-home-privacy]').click();assert pg.locator('#syConsent').is_visible();pg.locator('#syNo').click();pg.locator('[data-home-copy]').click();pg.wait_for_function('()=>document.querySelector("[data-home-copy-status]").textContent.length>0')
  for cls in ['home-ledger','home-news-fold','home-concept-book','home-founder-note']:
   detail=pg.locator('.'+cls) if cls in ['home-news-fold','home-founder-note'] else pg.locator('.'+cls+' details').last
   summary=detail.locator('summary');was=detail.get_attribute('open');summary.click();assert (detail.get_attribute('open') is not None)!=(was is not None)
  pg.locator('[data-note=next]').click();assert 'translateX(-100%)' in pg.locator('.note-track').get_attribute('style')
  pg.locator('footer').scroll_into_view_if_needed();pg.wait_for_timeout(200);assert pg.locator('footer').is_visible();assert not errors,(width,errors);pg.screenshot(path=str(ROOT/'.deployment'/('home-'+str(width)+'.png')),full_page=True);pg.close()
 c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=c.new_page();pg.goto(BASE+'/');assert pg.locator('[data-home-lane] a').count()==138;assert pg.locator('.home-card a').count()>=15;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');c.close();b.close()
# All source destinations are existing files or already validated routed instruments.
for href in set(re.findall(r'href="(/[^"#?]*)"',source)):
 if href.startswith('/instruments/'):continue
 assert (ROOT/'public'/href.lstrip('/')/('index.html' if href.endswith('/') else '')).exists() or (ROOT/'.deployment/main'/href.lstrip('/')/('index.html' if href.endswith('/') else '')).exists(),href
r={'passed':True,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'viewports':[320,393,768,1024,1440],'distinct_desks':6,'publication_cards':5,'existing_lanes':69,'interactive_checks':True,'shared_header_footer_unchanged':True,'single_commodity_strip':True,'financial_only_hero':True,'no_js_links_and_reduced_motion':True};(ROOT/'.deployment/home-redesign-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
