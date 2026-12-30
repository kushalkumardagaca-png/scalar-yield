"""Focused hero-only acceptance; no full instrument rebuild is needed."""
from pathlib import Path
import os,json,hashlib
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');r=json.loads((O/'home-hero-simplification-validation.json').read_text());checks=[]
for f,h in r['source_files'].items():assert hashlib.sha256((R/'tools'/f).read_bytes()).hexdigest()==h
with sync_playwright()as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 for width in [320,393,768,1024,1440]:
  c=b.new_context(viewport={'width':width,'height':1100},reduced_motion='reduce');g=c.new_page();errors=[];g.on('pageerror',lambda e:errors.append(str(e)));g.goto(BASE+'/',wait_until='networkidle');g.wait_for_function('()=>document.querySelector(".note").dataset.noteIndex!==undefined');g.evaluate('()=>document.fonts.ready')
  no=g.get_by_role('button',name='No thanks',exact=True)
  if no.count()and no.is_visible():no.click()
  assert g.locator('.home-equation,.home-hero .hero-trust,.note-top,.note-dots,.note-prog').count()==0
  assert g.locator('.note-pane').count()==12
  assert g.locator('.note-pane:visible').count()==1
  assert g.locator('.hero-lede').evaluate('n=>parseFloat(getComputedStyle(n).fontSize)')>=20
  assert g.locator('.note-row>span').first.evaluate('n=>parseFloat(getComputedStyle(n).fontSize)')>=22
  assert g.locator('.note-fine').first.evaluate('n=>parseFloat(getComputedStyle(n).fontSize)')>=21
  assert g.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  note=g.locator('.note');note.focus()
  for i in range(12):
   active=g.locator('.note-pane[data-note-active=true]');assert active.count()==1
   a=active.bounding_box();container=g.locator('.note-stage').bounding_box();assert a['x']>=container['x']-1 and a['x']+a['width']<=container['x']+container['width']+1
   g.keyboard.press('ArrowRight')
  assert note.get_attribute('data-note-index')=='0'
  # Current currency renderer still updates the text inside all twelve notes.
  g.wait_for_function('()=>window.ScalarCurrencyPreference?.getState().ready===true');assert g.locator('#syCurrency').count()==1
  assert g.locator('[data-home-lane]').count()==92
  assert not errors,errors
  g.locator('.home-hero').screenshot(path=str(O/f'hero-simple-{width}.png'));checks.append(width);c.close()
 c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1100});g=c.new_page();g.goto(BASE+'/');assert g.locator('.note-pane:visible').count()==1;assert g.locator('.note-pane').first.is_visible();c.close();b.close()
r.update(browser_passed=True,viewports=checks,all_twelve_examples_fit=True,no_overlapping_notes=True,keyboard_and_reduced_motion=True,nojs_first_note=True,currency_control_preserved=True)
(O/('home-hero-simplification-live-validation.json'if BASE.startswith('https://')else'home-hero-simplification-browser-validation.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
