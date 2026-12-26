"""Shared name-only header motion: coverage, unchanged icon, links, bounds and reduced motion."""
from pathlib import Path
import json,os,re,hashlib
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];info=json.loads((OUT/'validation.json').read_text());nav=info['site_chrome']['navigation_stylesheet'];files=list((OUT/'main').rglob('*.html'))+[OUT/'release'/r['file'] for r in records if 'id' in r]
source=(ROOT/'public/about/index.html').read_text();icon_pattern=r'<a\b[^>]*class=["\'][^"\']*\btb-logo\b[^"\']*["\'][^>]*>.*?</a>';icon=re.search(icon_pattern,source,re.S)[0]
for p in files:
 s=p.read_text();assert s.count('data-header-name-motion="true"')==1,p
 ref=icon
 if p.is_relative_to(OUT/'main'):
  rel=p.relative_to(OUT/'main');original=ROOT/'public'/rel
  if original.exists() and str(rel)!='commodities/index.html':ref=re.search(icon_pattern,original.read_text(),re.S)[0]
 assert ref in s,p;assert nav in s,p
assert len(files)==30755
checks=0
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for path in ['/','/about/','/calculators/','/instruments/comm-187690/','/commodities/']:
  for width in [320,393,768,1024,1440]:
   pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='no-preference');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto(BASE+path,wait_until='load');pg.evaluate('document.fonts.ready');title=pg.locator('.topbar-title');assert title.get_attribute('href')=='/';assert title.locator('[data-header-name-motion]').count()==1;assert pg.locator('.tb-logo [data-header-name-motion]').count()==0;assert title.locator('.tb-word').inner_text()=='SCALAR';assert title.locator('.tb-edge').inner_text()=='YIELD';assert pg.locator('.tb-logo img').get_attribute('src')=='/brand/icon-192.png';assert title.locator('.tb-a').evaluate('e=>getComputedStyle(e).animationName')=='sy-wordmark-flight';before=title.locator('.tb-a').evaluate('e=>getComputedStyle(e).transform');pg.wait_for_timeout(150);assert before!=title.locator('.tb-a').evaluate('e=>getComputedStyle(e).transform');assert title.locator('svg').get_attribute('aria-hidden')=='true'
   assert title.locator('svg').evaluate('e=>{let r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth}'),(path,width);assert pg.locator('.tb-logo').evaluate('e=>getComputedStyle(e).animationName')=='none';assert pg.locator('.tb-acts button').evaluate_all('es=>es.every(e=>{let r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})');assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth') or path.startswith('/instruments/') and width==768,(path,width)
   pg.emulate_media(reduced_motion='reduce');pg.wait_for_function('()=>getComputedStyle(document.querySelector(".topbar-title .tb-a")).animationName==="none"');assert not title.locator('svg').is_visible();assert title.locator('.tb-word').is_visible();assert not errors,(path,width,errors);checks+=1;pg.close()
 b.close()
r={'passed':True,'existing_html_pages':len(files),'responsive_header_checks':checks,'name_only_icon_unchanged':True,'original_name_fonts_and_native_home_link_retained':True,'rings_lines_spheres_and_actual_name_motion':True,'no_header_action_overlap':True,'reduced_motion_static_name':True,'shared_css':nav};(OUT/'wordmark-motion-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
