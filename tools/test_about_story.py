"""Focused acceptance for the publisher-approved About narrative; no unrelated page edits."""
from pathlib import Path
import hashlib,json,os,re,subprocess
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');source=(ROOT/'public/about/index.html').read_text();before=subprocess.check_output(['git','show','ae27eb95d8f541ac3d9628ac663fb4f45af7b09d:public/about/index.html'],cwd=ROOT,text=True)
for pattern in [r'<div class="topbar".*?</nav>',r'<footer class="site-footer">.*?</footer>']:
 assert re.search(pattern,source,re.S)[0]==re.search(pattern,before,re.S)[0],'Shared header/footer changed'
assert re.findall(r'<style\b.*?</style>',source,re.S)==re.findall(r'<style\b.*?</style>',before,re.S)
runtime=lambda s:re.findall(r'<script\b(?![^>]*application/ld\+json).*?</script>',s,re.S)
assert runtime(source)==runtime(before)
a=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)[1]);b=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',before,re.S)[1]);a['@graph'][0].pop('description');b['@graph'][0].pop('description');assert a==b
assert 'is a chartered accountant' not in source.lower() and 'Years spent checking' not in source
for phrase in ['Ambikapur','Chhattisgarh','middle-class','Chartered Accountancy','Big Four','articleship','lower-income','personalised financial, investment, tax or legal advice']:
 assert phrase in source,phrase
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox'])
 for width in [320,393,768,1024,1440]:
  pg=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));assert pg.goto(BASE+'/about/',wait_until='load').status==200;pg.wait_for_selector('main[data-editorial-ready="true"]');pg.wait_for_function('()=>window.ScalarCommodityTicker?.getState().length===1');pg.evaluate('document.fonts.ready');assert pg.locator('h1').count()==1;assert pg.locator('.sy-scene').count()==10;assert pg.locator('[data-site-chrome="commodity-strip"]').count()==1;assert pg.locator('.author-note-static').count()==1;assert pg.locator('.note-ctl,.note-track,.flip').count()==0;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),width;assert pg.locator('.sy-scene').evaluate_all('es=>es.every(e=>getComputedStyle(e).opacity==="1")');assert not errors,(width,errors)
  text=pg.locator('main').text_content();assert all(x in text for x in ['Kushal Kumar Daga','Big Four','Purpose','Mission','Vision','Experience and education.']);assert all(pg.locator('.'+selector+'>li').count()==count for selector,count in [('pmv',3),('who',6),('about-process',5),('pg-rules',4),('cover',4)]);assert pg.locator('.about-process>li').count()==5;assert pg.get_by_role('tab').count()==0;assert pg.locator('link[data-about-layout=boxed]').count()==1;assert pg.locator('.sy-scene').evaluate_all('es=>es.every(e=>parseFloat(getComputedStyle(e).borderRadius)>=12)');pg.emulate_media(media='print');assert pg.locator('.about-process>li').evaluate_all('es=>es.every(e=>getComputedStyle(e).display!=="none")');pg.close()
 c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=c.new_page();pg.goto(BASE+'/about/');assert 'Big Four' in pg.locator('main').inner_text();assert pg.locator('.about-process li').count()==5;c.close();b.close()
r={'passed':True,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'viewports':[320,393,768,1024,1440],'biography_and_education_boundary_checked':True,'shared_header_footer_and_scripts_unchanged':True,'single_commodity_strip_preserved':True,'five_visible_method_cards_print_and_no_script_passed':True};(ROOT/'.deployment/about-story-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
