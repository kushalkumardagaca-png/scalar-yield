"""Default shared ticker: exhaustive HTML coverage and real pause/swipe/link tests."""
from pathlib import Path
import json,os,re,hashlib
from playwright.sync_api import sync_playwright
from commodity_ticker_patch import decorate,MARKER
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');report=json.loads((OUT/'commodity-ticker-validation.json').read_text());theme=json.loads((OUT/'site-design-validation.json').read_text());records=json.loads((OUT/'release/route-manifest.json').read_text())['records']
files=list((OUT/'main').rglob('*.html'))+[OUT/'release'/r['file'] for r in records if 'id'in r]
for path in files:
 s=path.read_text();assert s.count(MARKER)==1,path;assert s.count('data-commodity-ticker="true"')==1,path;assert s.count('class="related-strip rs-ticker ')==1,path
 for url in [report['shared_css'],report['shared_js'],report['shared_data']]:assert url in s,path
assert len(files)==report['current_pages']==30755
# This artificial future document is tested only in memory; no new public URL is created.
f='<html><head><title>Future fixture</title></head><body><nav class="kd-nav"></nav><main><h1>Future fixture</h1></main></body></html>'
a=decorate(f,report['shared_css'],report['shared_js'],report['shared_data']);assert a.count(MARKER)==1;assert decorate(a,report['shared_css'],report['shared_js'],report['shared_data'])==a;assert a.index(MARKER)<a.index('<main>');assert '<main><h1>Future fixture</h1></main>'in a
samples={}
for item in theme['pages']:samples.setdefault(item['page_design'],'/'+item['file'].removesuffix('index.html'))
samples['commodity-lane']='/commodities/'
checks=0;reference_styles={}
STYLE_PROBE='e=>[e,...e.querySelectorAll(".rs-pill-name,.rs-value,.rs-pill-date,.rs-change")].map(n=>{let s=getComputedStyle(n);return [s.width,s.height,s.fontSize,s.lineHeight,s.fontFamily,s.padding,s.borderRadius,s.backgroundColor]})'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for width in [320,393,768,1440]:
  pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');pg.goto(BASE+'/instruments/comm-187690/',wait_until='load');pg.wait_for_function('()=>window.ScalarCommodityTicker?.getState().length===1');pg.evaluate('document.fonts.ready');reference_styles[width]=pg.locator('['+MARKER+'] .rs-group:not([aria-hidden]) .rs-card').first.evaluate(STYLE_PROBE);pg.close()
 for family,path in samples.items():
  for width in [320,393,768,1440]:
   pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(BASE+path,wait_until='load');pg.wait_for_function('()=>window.ScalarCommodityTicker?.getState().length===1');assert pg.locator('['+MARKER+']').count()==1;assert pg.locator('['+MARKER+'] .rs-group:not([aria-hidden]) .rs-card').count()==66
   pg.evaluate('document.fonts.ready');assert pg.locator('['+MARKER+'] .rs-group:not([aria-hidden]) .rs-card').first.evaluate(STYLE_PROBE)==reference_styles[width],(path,width,'instrument styles differ');assert pg.locator('['+MARKER+'] .rs-group:not([aria-hidden]) .rs-card').evaluate_all('es=>es.reduce((sum,e)=>sum+e.getBoundingClientRect().width,0)/es.length')<(175 if width>760 else 165);assert pg.locator('['+MARKER+'] svg, ['+MARKER+'] button').count()==0;assert pg.locator('['+MARKER+'] .rs-group:not([aria-hidden]) .rs-card').evaluate_all('es=>es.every(e=>e.tagName==="A"&&e.getAttribute("href").startsWith("/instruments/")&&e.querySelector(".rs-value").textContent&&e.querySelector(".rs-pill-date").textContent)');assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),(path,width);assert not errors,(path,errors);checks+=1;pg.close()
 pg=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='no-preference');pg.goto(BASE+'/about/',wait_until='load');pg.wait_for_function('()=>window.ScalarCommodityTicker?.getState().length===1');pg.evaluate('document.fonts.ready');pg.wait_for_timeout(150);state=lambda:pg.evaluate('ScalarCommodityTicker.getState()[0]');pg.mouse.move(2,900);x=state()['position'];pg.wait_for_timeout(400);assert state()['position']>x+3
 viewport=pg.locator('['+MARKER+'] .rs-viewport');viewport.hover();pg.wait_for_timeout(100);x=state()['position'];pg.wait_for_timeout(350);assert abs(state()['position']-x)<=1 and 'hover'in state()['paused']
 box=viewport.bounding_box();pg.mouse.move(box['x']+300,box['y']+20);x=state()['position'];pg.mouse.down();pg.mouse.move(box['x']+180,box['y']+20,steps=12);pg.mouse.up();assert state()['position']>x+70
 x=state()['position'];pg.mouse.move(box['x']+200,box['y']+20);pg.mouse.down();pg.mouse.move(box['x']+310,box['y']+20,steps=12);pg.mouse.up();assert state()['position']<x-70
 pg.mouse.move(2,900);pg.wait_for_timeout(100);x=state()['position'];pg.wait_for_timeout(350);assert state()['position']>x+3
 viewport.dispatch_event('touchstart');assert 'touch'in state()['paused'];viewport.evaluate("e=>{const event=new Event('touchend',{bubbles:true});Object.defineProperty(event,'touches',{value:[]});e.dispatchEvent(event)}");assert 'touch'not in state()['paused'];viewport.focus();x=state()['position'];pg.keyboard.press('ArrowRight');assert state()['position']>x+100;pg.close()
 for path in ['/about/','/commodities/']:
  c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=c.new_page();pg.goto(BASE+path);assert pg.locator('['+MARKER+'] .rs-fallback').is_visible();c.close()
 pg=b.new_page();pg.route('**/commodity-snapshot.*.json',lambda route:route.abort());pg.goto(BASE+'/about/');assert pg.locator('['+MARKER+'] .rs-fallback').is_visible();pg.close();b.close()
r={'passed':True,'all_current_html_pages':len(files),'commodities_per_page':66,'responsive_checks':checks,'families':len(samples),'one_instance_per_page':True,'original_links_prices_dates_and_units':True,'exact_instrument_capsule_style_parity':True,'content_fitted_narrower_capsules':True,'automatic_right_to_left':True,'hover_and_touch_pause':True,'bidirectional_drag_keyboard_and_resume':True,'no_arrows_buttons_or_charts':True,'no_javascript_and_network_failure_fallback':True,'future_page_fixture_and_idempotence':True,'shared_css':report['shared_css'],'shared_js':report['shared_js'],'shared_data':report['shared_data']};(OUT/'commodity-ticker-browser-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
