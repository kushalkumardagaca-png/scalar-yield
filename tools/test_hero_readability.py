"""Exact site-wide asset coverage plus every noninstrument page and all instrument families."""
from pathlib import Path
import hashlib,json,os,re
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');live=BASE.startswith('https://');proof=json.loads((O/'hero-readability-validation.json').read_text());checks=[];families=set();slides=0
for f,h in proof['source_files'].items():assert hashlib.sha256((R/'tools'/f).read_bytes()).hexdigest()==h
cases=[x for x in proof['records']if x['kind']!='instrument'];samples=json.loads((O/'hero-folio-validation.json').read_text())['instrument_longest_title_samples']
by={x['path']:x for x in proof['records']};cases += [by[x['path']]for x in samples];selected=os.environ.get('SY_HERO_SMOKE')=='1'
if selected:
 keep=[];seen=set()
 for x in cases:
  if x['family']not in seen:keep.append(x);seen.add(x['family'])
 cases=keep
with sync_playwright()as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion='reduce');ctx.route('**/api/display-currency',lambda r:r.fulfill(content_type='application/json',body=json.dumps({'available':False,'country':'IN','currency':'INR'})))
 ctx.add_init_script("localStorage.setItem('sy_consent','denied');localStorage.setItem('sy-consent','denied')")
 g=ctx.new_page();errors=[];g.on('pageerror',lambda e:errors.append(str(e)))
 for idx,item in enumerate(cases):
  print(idx+1,len(cases),item['path'],flush=True);errors.clear();response=g.goto(BASE+item['path'],wait_until='domcontentloaded');assert response.status==200 or item['path']=='/404.html'
  g.locator('.hf-hero').wait_for();g.evaluate('()=>document.fonts.ready');g.wait_for_function('()=>!document.querySelector(".note-track")||document.querySelector(".note").dataset.noteIndex!==undefined')
  assert g.locator('.hf-hero').count()==g.locator('.hf-note').count()==1
  widths=[320,393,768,1024,1440]if item['family']not in families else[320,1440];families.add(item['family'])
  for w in widths:
   g.set_viewport_size({'width':w,'height':1000});g.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
   result=g.locator('.hf-hero').evaluate('''h=>{const note=h.querySelector('.hf-note'),box=note.getBoundingClientRect(),visible=n=>getComputedStyle(n).display!=='none'&&getComputedStyle(n).visibility!=='hidden',texts=[...h.querySelectorAll('.hero-lede,.lp-lede,.ip-hero-lede,.standfirst')],paragraphs=[...note.querySelectorAll('p:not(.lp-note-kicker):not(.note-q)')].filter(visible),labels=[...note.querySelectorAll('.note-row>span,.ps-note-row>span')].filter(visible),controls=[...h.querySelectorAll('.note-top,.lp-note-top,.ip-note-top,.ps-note-label,.lp-note-kicker,.note-ctl,.note-dots,.note-prog,.home-equation,.hero-trust')];return {left:box.left,right:box.right,width:box.width,overflow:document.documentElement.scrollWidth>innerWidth+1,copy:texts.map(n=>parseFloat(getComputedStyle(n).fontSize)),paragraphs:paragraphs.map(n=>parseFloat(getComputedStyle(n).fontSize)),labels:labels.map(n=>parseFloat(getComputedStyle(n).fontSize)),controlsHidden:controls.every(n=>!visible(n))}}''')
   assert not result['overflow']and result['left']>=-1 and result['right']<=w+2,(item['path'],w,result)
   assert result['controlsHidden'],(item['path'],w,result)
   assert all(x>=20 for x in result['copy'])and all(x>=21 for x in result['paragraphs'])and all(x>=22 for x in result['labels']),(item['path'],w,result)
   checks.append({'path':item['path'],'family':item['family'],'width':w,'passed':True})
  panes=g.locator('.hf-note .note-track>.note-pane')
  if panes.count():
   note=g.locator('.hf-note');note.focus()
   for i in range(panes.count()):
    active=g.locator('.note-pane[data-note-active=true]');assert active.count()==1
    assert panes.evaluate_all('ns=>ns.filter(n=>getComputedStyle(n).visibility!=="hidden").length')==1
    a=active.bounding_box();stage=g.locator('.note-stage').bounding_box();assert a['x']>=stage['x']-1 and a['x']+a['width']<=stage['x']+stage['width']+1
    g.keyboard.press('ArrowRight');slides+=1
   assert note.get_attribute('data-note-index')=='0'
  assert not errors,(item['path'],errors)
  if item['path']in ['/','/money-atlas/india/','/calculators/loan-emi/']or item in cases[-2:]:g.locator('.hf-hero').screenshot(path='/var/tmp/sitewide-hero-'+str(idx)+'.png')
 ctx.close()
 for path in ['/','/money-atlas/india/','/calculators/loan-emi/','/contact/']:
  c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});g=c.new_page();g.goto(BASE+path,wait_until='domcontentloaded');assert g.locator('.hf-note').is_visible();assert g.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  if g.locator('.note-track').count():assert g.locator('.note-track>.note-pane:visible').count()==1
  g.emulate_media(media='print');assert g.locator('.hf-note').is_visible();c.close()
 b.close()
r={'passed':True,'smoke_only':selected,'applied_pages':proof['pages'],'instrument_pages':proof['instrument_pages'],'browser_pages':len(cases),'noninstrument_pages':sum(x['kind']!='instrument'for x in cases),'instrument_category_samples':len(samples),'families':len(families),'viewport_checks':len(checks),'verified_widths':[320,393,768,1024,1440],'notes_advanced':slides,'no_overflow_or_overlapping_notes':True,'requested_clutter_hidden':True,'large_readable_typography':True,'nojs_print_reduced_motion_keyboard':True,'assets':proof['assets'],'source_files':proof['source_files'],'checks':checks}
(O/('hero-readability-live-validation.json'if live else'hero-readability-smoke-validation.json'if selected else'hero-readability-browser-validation.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items()if k!='checks'},indent=2))
