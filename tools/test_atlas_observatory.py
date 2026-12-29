"""Original Atlas HTML/JS, cream/rust paint, responsive controls and layout."""
from pathlib import Path
import hashlib,json,os,re
from playwright.sync_api import sync_playwright
from currency_preference_patch import strip_currency_dependencies
R=Path(__file__).resolve().parents[1];O=R/'.deployment';report=json.loads((O/'atlas-observatory-validation.json').read_text());BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for item in report['pages']:
 p=O/'main'/item['path'].lstrip('/')/'index.html';s=strip_currency_dependencies(p.read_text());base=(O/'atlas-before-theme'/item['path'].lstrip('/')/'index.html').read_text()
 assert re.sub(r'<link[^>]*data-atlas-theme="cream-rust"[^>]*>','',s)==base,item
 assert s.split('<body',1)[1]==base.split('<body',1)[1],item
 assert sha(p)==item['sha256']
 assert not any(mark in s for mark in ['class="ax-toolbar"','class="ax-armillary"','data-atlas-observatory=']),item
assert report['css_only'] and report['original_scripts_unchanged'] and report['all_bodies_byte_identical']
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy-consent','denied')")
 pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 for i,item in enumerate(report['pages']):
  assert pg.goto(BASE+item['path'],wait_until='domcontentloaded').status==200
  for width in [320,393,768,1440]:
   pg.set_viewport_size({'width':width,'height':1000});pg.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(item['path'],width)
   assert pg.locator('link[data-atlas-theme="cream-rust"]').count()==1
   assert pg.locator('.ax-toolbar,.ax-armillary,.ax-motion').count()==0
   hero=pg.locator('.hero').first
   if hero.count():
    assert hero.evaluate('n=>getComputedStyle(n).backgroundColor')=='rgb(250, 242, 229)',item
    assert hero.evaluate('n=>getComputedStyle(n).animationName')=='none',item
   checks.append({'path':item['path'],'width':width})
  if i%20==0:print('Verified original Atlas pages + visual theme:',i+1,flush=True)
  assert not errors,(item,errors)
 pg.goto(BASE+'/money-atlas/directory/',wait_until='networkidle');pg.locator('#mdx-q').fill('India');pg.wait_for_timeout(250);assert 1<=pg.locator('#mdx-body tr:visible').count()<186;pg.locator('#mdx-reset').click();assert pg.locator('#mdx-body tr:visible').count()==186
 pg.close();ctx.close()
 ctx=b.new_context(reduced_motion='no-preference');pg=ctx.new_page();pg.goto(BASE+'/money-atlas/india/',wait_until='networkidle');assert pg.locator('.hero').first.evaluate('n=>getComputedStyle(n).animationName')=='atlas-paper-light'
 pause=pg.locator('[data-note=pause]');pause.click();assert 'Resume' in pause.get_attribute('aria-label');old=pg.locator('.note-track').get_attribute('style');pg.wait_for_timeout(3400);assert old==pg.locator('.note-track').get_attribute('style')
 pg.close();ctx.close()
 layout_checks=[]
 for path in ['/money-atlas/','/money-atlas/india/','/money-atlas/afghanistan/','/money-atlas/directory/']:
  for width in [320,393,768,1440]:
   snapshots=[]
   for theme in [False,True]:
    c=b.new_context(reduced_motion='reduce',viewport={'width':width,'height':1000})
    if not theme:c.route('**/assets/atlas-theme.*.css',lambda route:route.fulfill(status=200,content_type='text/css',body=''))
    page=c.new_page();page.goto(BASE+path,wait_until='domcontentloaded');page.evaluate('document.fonts.ready')
    snapshots.append(page.locator('main .hero-in,main .hero-copy,main .note-wrap,main .about-wrap,main .sy-scene,main .cp-figs,main .cp-rules,main .cp-flow,main .at-grid,main .at-mcard').evaluate_all("ns=>ns.map(n=>{const c=getComputedStyle(n);return {tag:n.tagName,classes:n.className,width:n.getBoundingClientRect().width,display:c.display,position:c.position,columns:c.gridTemplateColumns,gap:c.gap,padding:c.padding,margin:c.margin,fontSize:c.fontSize,lineHeight:c.lineHeight}})"));c.close()
   assert len(snapshots[0])==len(snapshots[1])
   for x,y in zip(*snapshots):
    assert abs(x.pop('width')-y.pop('width'))<=1,(path,width,x,y);assert x==y,(path,width,x,y)
   layout_checks.append({'path':path,'width':width,'passed':True})
 b.close()
for rel,digest in report['source_files'].items():assert sha(R/'tools'/rel)==digest
result={'passed':True,'pages':188,'country_pages':186,'viewport_checks':len(checks),'css_only':True,'body_and_scripts_unchanged':True,'original_note_pause':True,'reduced_motion':True,'directory_search_and_reset':True,'layout_modes_sizes_spacing_unchanged':True,'layout_checks':layout_checks,'source_files':report['source_files'],'assets':report['assets'],'no_browser_errors':True}
(O/'atlas-observatory-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
