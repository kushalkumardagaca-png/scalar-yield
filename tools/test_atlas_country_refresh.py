"""Scope, source-fidelity, 186-country responsive and interactive tariff acceptance."""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import hashlib,json,os,re
from playwright.sync_api import sync_playwright
from atlas_country_refresh import refresh_country
from currency_preference_patch import strip_currency_dependencies
R=Path(__file__).resolve().parents[1];O=R/'.deployment';BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802');r=json.loads((O/'atlas-country-refresh-validation.json').read_text());live=BASE.startswith('https://');checks=[];maths=0
for rel,digest in r['source_files'].items():assert hashlib.sha256((R/'tools'/rel).read_bytes()).hexdigest()==digest,rel
for item in r['pages']:
 path=item['path'].lstrip('/')+'index.html';before=(O/'atlas-before-country-refresh'/path).read_text();actual=strip_currency_dependencies((O/'main'/path).read_text());body=re.sub(r'<link[^>]*data-atlas-theme="cream-rust"[^>]*>','',actual)
 expected,config=refresh_country(before,item['path'].strip('/').split('/')[-1]);dep='<link rel="stylesheet" href="'+r['assets'][0]+'" data-country-refresh="true"><script defer src="'+r['assets'][1]+'" data-country-refresh="true"></script>';expected=expected.replace('</head>',dep+'</head>',1)
 assert expected==body,item
 assert hashlib.sha256(body.encode()).hexdigest()==item['sha256'],item
 assert re.findall(r'<table\b.*?</table>',before,re.S)==re.findall(r'<table\b.*?</table>',actual,re.S)
 assert re.findall(r'<script\b.*?</script>',before,re.S)==re.findall(r'<script\b(?![^>]*data-country-refresh).*?</script>',actual,re.S)
assert len(r['pages'])==186 and len(r['tax_examples'])==10

def reference(amount,bands):
 a=Decimal(str(amount));total=Decimal('0')
 for b in bands:
  portion=max(Decimal('0'),min(a,Decimal(str(b['upper'])) if b['upper'] is not None else a)-Decimal(str(b['lower'])))
  total+=(portion*Decimal(str(b['rate']))/100).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
 return float(total)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(reduced_motion='reduce');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 for i,item in enumerate(r['pages']):
  assert page.goto(BASE+item['path'],wait_until='domcontentloaded').status==200
  assert page.locator('.cp-no,.hero-trust,[data-composition=limitations]').count()==0,item
  assert page.locator('[data-composition=macro] .cp-lede,[data-composition=tax] .cp-lede').count()==0
  assert page.locator('.cx-source-card').count()==14
  assert page.locator('#source-verification ul').count()==0
  for url in r['assets']:assert url in page.content(),item
  for width in [320,393,768,1440]:
   page.set_viewport_size({'width':width,'height':1000});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(item,width)
   cols=page.locator('.cx-source-grid').evaluate('n=>getComputedStyle(n).gridTemplateColumns');assert (' ' not in cols) if width<600 else (' ' in cols),(width,cols)
   checks.append({'path':item['path'],'width':width})
  if i%30==0:print('Country refresh checked:',i+1,flush=True)
 assert not errors,errors
 for slug,config in r['tax_examples'].items():
  page.set_viewport_size({'width':393,'height':1000});page.goto(BASE+'/money-atlas/'+slug+'/',wait_until='networkidle');no=page.get_by_role('button',name='No thanks',exact=True)
  if no.count() and no.is_visible():no.click()
  field=page.locator('#cx-tax-amount');assert float(field.input_value())==config['sample'];assert page.locator('.cx-tax-line').count()==len(config['bands'])
  amounts=sorted(set([0,config['sample'],1000000,1e12]+[b['lower'] for b in config['bands']]+[b['lower']+1 for b in config['bands']]))
  for amount in amounts:
   field.fill(str(int(amount)) if int(amount)==amount else str(amount));page.locator('.cx-tax-form button[type=submit]').click();value=page.locator('.cx-tax-summary b').first.inner_text();n=float(re.sub(r'[^0-9.]','',value));expected=reference(amount,config['bands']);assert abs(n-expected)<.011,(slug,amount,n,expected);maths+=1
  for invalid in ['', '-1','1000000000001']:
   field.fill(invalid);page.locator('.cx-tax-form button[type=submit]').click();assert field.get_attribute('aria-invalid')=='true';assert not page.locator('.cx-tax-results').is_visible()
  page.locator('[data-tax-reset]').click();assert float(field.input_value())==config['sample'];assert page.locator('.cx-tax-results').is_visible()
 assert not errors,errors
 ctx.close()
 # The source ledger and original fixed tables must remain available without scripts.
 c=b.new_context(java_script_enabled=False,viewport={'width':393,'height':1000});pg=c.new_page();pg.goto(BASE+'/money-atlas/italy/',wait_until='domcontentloaded');assert pg.locator('.cx-source-card').count()==14;assert pg.locator('.at-bands tbody tr').count()==3;assert pg.locator('.cx-js-fallback').is_visible();assert not pg.locator('.cx-tax-form').is_visible();assert pg.locator('.cx-source-card').first.is_visible();assert pg.locator('.at-bands').is_visible();c.close();b.close()
result={'passed':True,'base':BASE,'country_pages':186,'viewport_checks':len(checks),'tax_examples':10,'independent_arithmetic_checks':maths,'no_browser_errors':True,'no_javascript_static_content_available':True,'source_fidelity_and_exact_authorized_scope':True,'original_tables_and_scripts_unchanged':True,'source_files':r['source_files'],'assets':r['assets']};(O/('atlas-country-refresh-live-validation.json' if live else 'atlas-country-refresh-browser-validation.json')).write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
