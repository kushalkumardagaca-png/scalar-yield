"""About signature-design acceptance: preserve source, scoped assets, real interactions."""
from pathlib import Path
import hashlib,json,os,re,subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');source=(ROOT/'public/about/index.html').read_bytes();assert source==subprocess.check_output(['git','show','462980e:public/about/index.html'],cwd=ROOT),'Approved source changed'
css=ROOT/'tools/design-assets/about-signature.css';js=ROOT/'tools/design-assets/about-signature.js';checks=0
approved={'f8f0e3','fffdf8','241610','716252','bc5b33','9c4522','f6e3d3','eadcc8','fdf7ea','e0c6a2','5f5043'}
assert all(c.lower()[:6] in approved for c in re.findall(r'#([0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?)\b',css.read_text())), 'Off-palette colour in About stylesheet'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for width in [320,393,706,768,980,1024,1440]:
  pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+'/about/',wait_until='networkidle').status==200;pg.wait_for_selector('main[data-signature-ready=true]');pg.evaluate('document.fonts.ready');assert pg.locator('[data-about-signature]').count()==2;assert not pg.locator('.as-copy-fallback').is_visible(),'Clipboard fallback must stay hidden until needed';assert pg.locator('.scene').count()==10;assert pg.locator('.as-section-label').count()==10;assert pg.locator('[data-site-chrome="commodity-strip"]').count()==1;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  if pg.locator('#syNo').is_visible():pg.locator('#syNo').click()
  assert pg.locator('body').evaluate('e=>getComputedStyle(e,"::before").backgroundImage')=='none','Legacy off-palette glow remains'
  assert pg.locator('.scene h2 em').evaluate_all('es=>es.every(e=>parseFloat(getComputedStyle(e).fontSize)>25)'),(width,'heading emphasis too small')
  assert pg.locator('.pmv>li,.who>li,.about-process>li,.pg-rules>li,.cover>li,.promi>li').evaluate_all('es=>es.every(e=>{const r=e.getBoundingClientRect();return r.width>=Math.min(innerWidth-110,190)&&r.right<=innerWidth+1&&r.left>=0})'),(width,'card bounds')
  for detail in pg.locator('.pmv>li>.as-disclosure').all():
   detail.locator('summary').click();assert detail.get_attribute('open') is not None
  assert pg.locator('.fs-line>li b').evaluate_all('es=>es.every(e=>getComputedStyle(e).color==="rgb(36, 22, 16)")'),(width,'milestone heading contrast')
  assert pg.locator('.fs-line>li span').evaluate_all('es=>es.every(e=>getComputedStyle(e).color==="rgb(95, 80, 67)")'),(width,'milestone body contrast')
  assert pg.locator('.fs-line>li b').first.evaluate('e=>{const n=e.firstChild,s=n.textContent,start=s.indexOf("Chhattisgarh"),r=document.createRange();r.setStart(n,start);r.setEnd(n,start+12);return r.getClientRects().length===1}'),(width,'Chhattisgarh split inside word')
  cards=pg.locator('.fs-line>li').evaluate_all('es=>es.map(e=>{const r=e.getBoundingClientRect();return {width:r.width,top:r.top,left:r.left}})');assert min(c['width'] for c in cards)>=190,(width,'milestone cards squeezed')
  if width>1100 or width<=640:assert len(set(round(c['left']) for c in cards))==1,(width,'timeline should be one column')
  pg.locator('.fs-line>li:nth-child(3) button').click();assert pg.locator('.fs>div:first-child>p').nth(4).evaluate('e=>e.classList.contains("as-story-selected")');assert pg.locator('.fs-line>li:nth-child(3)').get_attribute('data-selected')=='true'
  for detail in pg.locator('.about-process>li>.as-disclosure').all():
   detail.locator('summary').click();assert detail.get_attribute('open') is not None
  # A single repeated component pattern inside each section, not mixed card treatments.
  for selector in ['.pmv>li','.fs-line>li','.who>li','.about-process>li','.pg-rules>li','.cover>li','.scene-9 .promi>li','.scene-10 .promi>li']:
   styles=pg.locator(selector).evaluate_all('es=>es.map(e=>{let s=getComputedStyle(e);return JSON.stringify([s.background,s.borderRadius,s.borderTopWidth,s.borderTopStyle,s.borderTopColor,s.borderLeftWidth,s.padding,s.color,s.boxShadow])})');assert len(set(styles))==1,(width,selector,styles)
  assert pg.locator('.pmv>li>.as-purpose-art').count()==3
  assert pg.locator('.pmv>li>.as-disclosure').count()==3
  assert pg.locator('.about-process>li>.as-disclosure').count()==5
  for li in pg.locator('.pg-rules>li').all():
   li.locator('button').click();assert li.locator('.as-principle-question').is_visible();li.locator('button').press('Enter');assert not li.locator('.as-principle-question').is_visible()
  for li in pg.locator('.edu-list>li').all():
   li.locator('summary').click();assert li.locator('details p').is_visible()
  assert pg.locator('.edu-list>li').evaluate_all('es=>es.every(e=>{const r=document.createRange();r.setStart(e.firstChild,0);r.setEnd(e.firstChild,e.firstChild.length);return Math.max(...[...r.getClientRects()].map(r=>r.width))>Math.min(120,e.clientWidth-40)})'),(width,'boundary text compressed')
  pg.locator('.as-audit-check input').first.check();assert '1 of 3' in pg.locator('.as-audit-status').inner_text();pg.locator('.as-audit-check input').last.check();assert '2 of 3' in pg.locator('.as-audit-status').inner_text();pg.locator('.as-audit-check input').first.uncheck();assert '1 of 3' in pg.locator('.as-audit-status').inner_text();pg.locator('.lg-sig-acts button').click();pg.wait_for_function('()=>document.querySelector(".as-copy-status").textContent.length>0');assert pg.locator('.as-copy-status').inner_text()
  assert pg.locator('[data-about-logo-scene]').text_content().strip()=='';assert pg.locator('.ao-plane').count()==3;assert pg.locator('.ao-ball,.ao-free-ball').count()==7;assert pg.locator('.ao-logo-flight').evaluate('e=>getComputedStyle(e).animationName')=='none'
  pg.emulate_media(media='print');assert pg.locator('.about-process>li').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');assert pg.locator('.edu-list details p').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');assert not errors,(width,errors);checks+=1;pg.close()
 c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=c.new_page();pg.goto(BASE+'/about/');assert pg.locator('.fs-line>li').count()==4;assert pg.locator('.about-process>li').count()==5;assert all(t in pg.locator('main').inner_text() for t in ['Big Four','lower-income','Experience and education.','No guaranteed returns']);assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');c.close()
 pg=b.new_page();pg.goto(BASE+'/',wait_until='load');assert pg.locator('[data-about-signature]').count()==0,'About assets leaked onto homepage';pg.close();b.close()
# Every new destination is a real existing source page; the immutable original narrative is intact.
for href in ['/calculators/budget-planner/','/calculators/emergency-fund/','/corporate-calculators/burn-runway/','/articles/','/commodities/','/money-atlas/','/contact/','/news/','/calculators/','/disclaimer/']:
 assert (ROOT/'public'/href.lstrip('/')/'index.html').exists(),href
r={'passed':True,'source_unchanged':True,'source_sha256':hashlib.sha256(source).hexdigest(),'css_sha256':hashlib.sha256(css.read_bytes()).hexdigest(),'js_sha256':hashlib.sha256(js.read_bytes()).hexdigest(),'viewport_checks':checks,'viewports':[320,393,706,768,980,1024,1440],'ten_distinct_sections':True,'consistent_pattern_within_each_section':True,'approved_palette_only':True,'interactions_keyboard_print_nojs':True,'approved_orbital_logo_preserved':True,'homepage_untouched':True};(ROOT/'.deployment/about-signature-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
