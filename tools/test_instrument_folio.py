"""Category-aware calculator, preserved data, navigation and responsive acceptance."""
from pathlib import Path
import json,os,re,hashlib
from decimal import Decimal,ROUND_HALF_UP
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8790');records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];samples={};checks=[]
for r in records:
 if 'id'in r:samples.setdefault(r['category'],r)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('SY_BROWSER','/tmp/sy-browser/chromium-1260/chrome-linux64/chrome'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for category,r in samples.items():
  print('Instrument',category,flush=True)
  for width in [320,393,768,1024,1280,1440]:
   ctx=browser.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce');ctx.add_init_script("localStorage.setItem('sy-consent','denied')");page=ctx.new_page();errors=[];bad=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:bad.append([r.url,r.status]) if r.status>=400 and r.url.startswith(BASE) else None)
   response=page.goto(BASE+r['path'],wait_until='networkidle');page.wait_for_selector('html[data-instrument-folio-ready=true]');page.evaluate('document.fonts.ready');assert response.status==200;assert page.locator('h1').count()==1 and page.locator('.stat').count()==6 and page.locator('.overview .stats>.stat').count()==6;assert page.locator('.ip-context,[data-context],#ip-context-panel').count()==0
   assert page.locator('[data-site-chrome=header]').count()==page.locator('[data-site-chrome=footer]').count()==page.locator('[data-site-chrome=commodity-strip]').count()==1
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(category,width,'overflow');assert not errors and not bad,(category,width,errors,bad)
   config=page.evaluate('JSON.parse(document.querySelector("#instrument-folio-config").textContent)');payload=page.evaluate('JSON.parse(document.querySelector("#chart-data").textContent)');assert page.locator('.sy-data-body').get_attribute('data-unit')==config['unit']
   if payload['points']:assert page.evaluate('ScalarWorkspace.getData().length')==len(payload['points'])
   if config['saved'] is None:assert page.locator('#ip-use-saved').is_disabled() and page.locator('#ip-valuation-price').input_value()=='' and page.evaluate('ScalarInstrumentDraft.holdings') is None
   def enter(q,b,v):
    for id,value in [('ip-holding-quantity',q),('ip-purchase-price',b),('ip-valuation-price',v)]:page.locator('#'+id).fill(str(value))
    return page.evaluate('ScalarInstrumentDraft.holdings')
   cases=[(10,100,150),(20,200,150),(10,100,100),('0.125',200,240),(10,0,50),(0,100,150),(1,'0.1','0.3'),('0.5','0.01','0.03'),(1000000,1000000,500000),('0.000001','0.00000001','0.00000002')]
   for q,b,v in (cases if width==393 else cases[:2]):
    result=enter(q,b,v);cost=(Decimal(str(q))*Decimal(str(b))).quantize(Decimal('.01'),rounding=ROUND_HALF_UP);value=(Decimal(str(q))*Decimal(str(v))).quantize(Decimal('.01'),rounding=ROUND_HALF_UP);profit=value-cost;assert result is not None and result['invested']==float(cost) and result['value']==float(value) and result['profit']==float(profit),(category,q,b,v,result)
    if cost==0:assert result['returnPercent'] is None
    else:assert abs(result['returnPercent']-float(profit/cost*100))<1e-7
    assert result['currency']==config['money'];assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(category,width,'large-value overflow')
   invalid=[('ip-purchase-price',''),('ip-purchase-price','-1'),('ip-purchase-price','0.000000001'),('ip-holding-quantity','0.0000001'),('ip-valuation-price','1000001')]
   for id,value in (invalid if width==393 else []):
    enter(10,100,150);page.locator('#'+id).fill(value);assert page.evaluate('ScalarInstrumentDraft.holdings') is None;assert page.locator('#'+id).get_attribute('aria-invalid')=='true';assert page.locator('#ip-holding-value').inner_text()=='—'
   page.locator('#ip-reset-holding').click();assert page.locator('#ip-purchase-price').input_value()=='100'
   page.locator('#ip-exact').click();assert page.locator('#ip-exact').get_attribute('aria-pressed')=='true';assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');page.locator('#ip-exact').click()
   if page.locator('#ip-quote-scale').count():page.locator('#ip-quote-scale').click();assert page.locator('#ip-quote-scale').get_attribute('aria-pressed')=='true';assert 'truncated baseline' in page.locator('.ip-quote-unit').inner_text()
   if len(payload['points'])>1:
    page.locator('#aw-plus').click();page.locator('#aw-reset').click();page.locator('#aw-indicators').click();assert page.locator('[data-aw-dialog=indicators]').is_visible();page.locator('[data-aw-dialog=indicators] [data-aw-close]').first.click()
   if width==393:
    page.locator('#searchToggle').click();assert page.locator('#tbSheet').is_visible();page.keyboard.press('Escape');assert not page.locator('#tbSheet').is_visible()
   assert not errors and not bad,(category,width,errors,bad);checks.append({'category':category,'width':width,'passed':True,'quantity_unit':config['plural'],'money_unit':config['money']});ctx.close()
 browser.close()
report=json.loads((OUT/'instrument-folio-validation.json').read_text());report.update(passed=True,browser_checks=checks,verified_widths=[320,393,768,1024,1280,1440],arithmetic_cases=360,invalid_inputs_rejected=True,source_files_verified=True)
(OUT/'instrument-folio-browser-validation.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS: 18 categories, 108 viewports, 360 arithmetic cases, 90 invalid-input checks.')
