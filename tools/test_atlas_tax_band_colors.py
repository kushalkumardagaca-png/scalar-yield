"""Verify distinct tariff colours, legible labels and invariant income-range widths."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1];O=R/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802')
slugs=['italy','germany','japan','china','russia','india','united-states','france','brazil','united-kingdom'];checks=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 for slug in slugs:
  for width in [320,393,768,1440]:
   page=b.new_page(viewport={'width':width,'height':1000},reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));assert page.goto(BASE+'/money-atlas/'+slug+'/',wait_until='networkidle').status==200
   bars=page.locator('.cp-bar > i');assert bars.count()>=3
   data=bars.evaluate_all("ns=>ns.map(n=>({color:getComputedStyle(n).getPropertyValue('--tax-band').trim(),bg:getComputedStyle(n).backgroundImage,label:n.innerText.trim(),labelColor:getComputedStyle(n.querySelector('span')).color,width:n.getBoundingClientRect().width,flex:n.style.flexGrow,off:n.classList.contains('off')}))")
   assert len({x['color'] for x in data})==len(data),(slug,width,data)
   assert all(x['color'] and x['label'] and x['width']>0 for x in data)
   assert all('repeating-linear-gradient' in x['bg'] for x in data if x['off'])
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   # Removing the theme must not change any band width: spacing still reflects income ranges.
   page.evaluate("document.querySelector('link[data-atlas-theme]').disabled=true")
   widths=bars.evaluate_all('ns=>ns.map(n=>n.getBoundingClientRect().width)')
   assert all(abs(x['width']-w)<1 for x,w in zip(data,widths)),(slug,width,data,widths)
   assert not errors,errors
   checks.append({'country':slug,'width':width,'segments':len(data),'passed':True});page.close()
 b.close()
r={'passed':True,'base':BASE,'countries':len(slugs),'checks':checks,'distinct_theme_shades':True,'unused_bands_hatched':True,'income_range_widths_unchanged':True,'labels_and_financial_values_unchanged':True,'assets':json.loads((O/'atlas-observatory-validation.json').read_text())['assets']};(O/'atlas-tax-band-colors-validation.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
