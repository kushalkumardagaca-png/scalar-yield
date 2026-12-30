"""Single-currency acceptance: rendered amounts, source invariance and pricing basis.
SY_CURRENCY_SOURCE=1 is a development-only source interception; it cannot write
publication acceptance. All production requests use the real hashed bundle.
"""
from pathlib import Path
import hashlib, json, os, time
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; O=R/'.deployment'
BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8802'); DEBUG=os.environ.get('SY_CURRENCY_SOURCE')=='1'
proof=json.loads((O/'currency-preference-validation.json').read_text())
records=json.loads((O/'release/route-manifest.json').read_text())['records']
rates={c:1 for c in 'USD EUR INR JPY GBP AUD CAD CHF CNY HKD SGD AED SAR KRW NZD BRL ZAR MXN IDR THB MYR PHP VND TRY SEK NOK DKK'.split()}
rates.update(USD=1,EUR=.9,INR=80,JPY=150,GBP=.8,AUD=1.5)
fixture={'country':'IN','suggestedCurrency':'INR','available':True,'base':'USD','rates':rates,'asOf':time.strftime('%Y-%m-%d',time.gmtime()),'timestamp':int(time.time())}
# Follow the composed (rendered) text, rather than reading the intentionally
# unchanged source textContent in the unslotted light DOM.
RENDER="""el=>{const read=n=>{if(n.nodeType===3)return n.data;if(n.nodeType!==1)return '';if(n.shadowRoot)return [...n.shadowRoot.childNodes].map(read).join('');return [...n.childNodes].map(read).join('')};return read(el)}"""
def text(locator): return locator.evaluate(RENDER)
def ready(pg):
 try: pg.wait_for_function('()=>window.ScalarCurrencyPreference?.getState().ready===true')
 except Exception as e: raise AssertionError({'url':pg.url,'page_errors':errors[-8:],'state':pg.evaluate('window.ScalarCurrencyPreference?.getState()')}) from e
def dismiss(pg):
 b=pg.get_by_role('button',name='No thanks',exact=True)
 if b.count() and b.is_visible(): b.click()
def source_nodes(pg):
 return pg.evaluate("()=>Object.fromEntries([...document.querySelectorAll('script[type=\"application/json\"],script#lp-records')].map(n=>[n.id,n.textContent]))")
def choose(pg,code):
 elapsed=pg.evaluate('(c)=>{const t=performance.now();ScalarCurrencyPreference.setCurrency(c);return performance.now()-t}',code)
 assert pg.evaluate('ScalarCurrencyPreference.getState().currency')==code
 assert elapsed<1500,('Synchronous switch took too long',elapsed)
 return elapsed
errors=[];latencies=[];lane_checks=[];instrument_checks=[];calculator_checks=[]
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 ctx=browser.new_context(viewport={'width':393,'height':900},reduced_motion='reduce')
 ctx.route('https://get.geojs.io/**',lambda r:r.fulfill(content_type='application/json',body=json.dumps({'country_code':'IN','country':'India'})))
 ctx.route('**/api/display-currency',lambda r:r.fulfill(content_type='application/json',body=json.dumps(fixture)))
 if DEBUG:
  for ext,name,mime in [('js','runtime.js','application/javascript'),('css','layout.css','text/css')]:
   value=(R/'tools/design-assets/currency'/name).read_text().replace('__COUNTRY_CURRENCIES__',(R/'tools/design-assets/currency/country-currencies.json').read_text())
   def route_asset(body,mimetype):
    return lambda r:r.fulfill(content_type=mimetype,body=body)
   ctx.route('**/assets/currency-preference.*.'+ext,route_asset(value,mime))
 pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto(BASE+'/',wait_until='networkidle');ready(pg);dismiss(pg)
 original=pg.locator('main').text_content()
 latencies.append(choose(pg,'AUD'))
 pane=pg.locator('.note-pane').filter(has_text='50 / 30 / 20').first
 assert 'AUD\xa01,500' in text(pane.locator('.note-q'))
 assert [text(n) for n in pane.locator('.note-row b').all()]==['AUD\xa0750','AUD\xa0450','AUD\xa0300']
 assert '₹'not in text(pane) and '≈'not in text(pane)
 emergency=pg.locator('.note-pane').filter(has_text='The emergency fund, in rupees').first
 assert 'Australian Dollar'in text(emergency.locator('.note-q'))
 assert 'AUD\xa0656.25/mo' in text(emergency)
 assert pg.locator('main').text_content()==original
 # Generated conversion pseudo-elements are gone: there is only one amount.
 assert pane.locator('[data-sy-fx]').first.evaluate("n=>['none','normal','\"\"'].includes(getComputedStyle(n,'::after').content)")
 # The simplified presenter correctly excludes inactive cards from accessibility.
 # Bring this example into view using its supported keyboard navigation before
 # asserting the selected-currency screen-reader output.
 if pane.get_attribute('aria-hidden')=='true':
  pg.locator('.home-hero .note').focus()
  for _ in range(pg.locator('.note-pane').count()):
   if pane.get_attribute('data-note-active')=='true':break
   pg.keyboard.press('ArrowRight')
 assert '₹'not in pane.aria_snapshot() and 'AUD'in pane.aria_snapshot()
 choose(pg,'JPY');assert 'JPY\xa0150,000'in text(pane.locator('.note-q'))
 choose(pg,'AUD');assert 'AUD\xa01,500'in text(pane.locator('.note-q'))
 choose(pg,'ORIGINAL');assert '₹80,000'in text(pane.locator('.note-q'));assert pg.locator('[data-sy-fx]').count()==0
 choose(pg,'AUD');assert 'AUD\xa01,500'in text(pane.locator('.note-q'))
 # The lower homepage commodity reader must update too, not just the paper
 # examples. Its source quote/unit pairing is explicit and remains immutable.
 pg.wait_for_function("()=>document.querySelector('main').dataset.commodityReady==='true'")
 home_price=pg.locator('[data-home-quote-price]');home_unit=pg.locator('[data-home-quote-unit]');source_price=home_price.text_content();source_unit=home_unit.text_content()
 assert 'AUD'in text(home_price) and 'USD'not in text(home_unit)
 pg.locator('[data-home-commodity]').select_option('1');pg.wait_for_timeout(80)
 assert 'AUD'in text(home_price) and home_unit.text_content().startswith('USD')
 pg.evaluate("()=>{const t=document.createElement('table');t.id='typedMoneyTable';t.innerHTML='<thead><tr><th><button type=button>Cost (USD)</button></th><th>Return %</th><th>Quantity</th></tr></thead><tbody><tr><td>100</td><td>12</td><td>3</td></tr></tbody>';t.querySelector('button').addEventListener('click',()=>t.dataset.clicked='yes');document.querySelector('main').append(t)}")
 pg.wait_for_function("()=>document.querySelector('#typedMoneyTable td').hasAttribute('data-sy-fx')")
 assert text(pg.locator('#typedMoneyTable td').nth(0))=='AUD\xa0150'
 assert text(pg.locator('#typedMoneyTable td').nth(1))=='12' and text(pg.locator('#typedMoneyTable td').nth(2))=='3'
 assert text(pg.locator('#typedMoneyTable th').nth(0))=='Cost (AUD)'
 pg.locator('#typedMoneyTable button').click();assert pg.locator('#typedMoneyTable').get_attribute('data-clicked')=='yes'
 pg.locator('#typedMoneyTable').evaluate('n=>n.remove()')
 # Test the exact future monetary/local-quote contract, including rejection of
 # a different country, stale observation, missing provenance and wrong product.
 pg.evaluate("""()=>{const e=document.createElement('b');e.id='localTest';e.dataset.moneyValue='100';e.dataset.moneyCurrency='USD';e.dataset.moneyUnit='/gram';e.dataset.instrumentId='test-gold-999';e.textContent='USD 100/gram';document.querySelector('main').append(e)}""")
 pg.wait_for_function("()=>document.querySelector('#localTest').hasAttribute('data-sy-fx')")
 el=pg.locator('#localTest');assert text(el)=='AUD\xa0150/gram'
 quote={'verified':True,'country':'IN','currency':'INR','instrument':'test-gold-999','unit':'/gram','asOf':time.strftime('%Y-%m-%d',time.gmtime()),'source':'https://example.com/editorially-verified-local-quote','value':8800,'taxTreatment':'Test fixture; taxes explicitly included.'}
 # This is a deterministic test fixture, never a published gold quote.
 el.evaluate('(n,q)=>n.dataset.localQuote=JSON.stringify(q)',quote);pg.evaluate('ScalarCurrencyPreference.refresh()');assert text(el)=='AUD\xa0165/gram';assert el.get_attribute('data-sy-price-basis')=='verified-local'
 for field,value in [('country','US'),('asOf','2000-01-01'),('source',''),('instrument','different-product')]:
  invalid={**quote,field:value};el.evaluate('(n,q)=>n.dataset.localQuote=JSON.stringify(q)',invalid);pg.evaluate('ScalarCurrencyPreference.refresh()');assert text(el)=='AUD\xa0150/gram';assert el.get_attribute('data-sy-price-basis')is None
 el.evaluate('(n)=>n.remove()')
 # Source data remain exact; only a cloned chart presentation is redenominated.
 instrument=next(r for r in records if r.get('path')=='/instruments/equi-006676/')
 pg.goto(BASE+instrument['path'],wait_until='networkidle');ready(pg);dismiss(pg);choose(pg,'USD');raw=source_nodes(pg)
 pg.wait_for_function('()=>window.ScalarInstrumentDraft?.holdings')
 source_h=pg.evaluate('JSON.parse(JSON.stringify(ScalarInstrumentDraft.holdings))');saved=json.loads(raw['chart-data'])['points']
 source_price=pg.locator('.fact[data-field-label=Price] b[data-raw-value]').first.text_content()
 latencies.append(choose(pg,'AUD'))
 assert 'USD'not in text(pg.locator('.ip-quote-number')) and 'AUD'in text(pg.locator('.ip-quote-number'))
 assert pg.locator('#ip-purchase-price-display').input_value()=='150'
 assert pg.locator('#ip-purchase-price').input_value()=='100'
 assert pg.locator('#ip-holding-quantity').input_value()=='10'
 pg.locator('#ip-purchase-price-display').fill('300');pg.locator('#ip-valuation-price-display').fill('450');pg.wait_for_timeout(100)
 assert pg.locator('#ip-purchase-price').input_value()=='200'
 assert pg.locator('#ip-valuation-price').input_value()=='300'
 assert pg.evaluate('ScalarInstrumentDraft.holdings.profit')==1000
 assert text(pg.locator('#ip-profit'))=='AUD\xa01,500'
 assert pg.locator('#ip-return').text_content()=='+50.00%'
 assert 'AUD\xa0300' in text(pg.locator('#ip-holding-equations'))
 assert pg.locator('.fact[data-field-label=Price] b[data-raw-value]').first.text_content()==source_price
 assert source_nodes(pg)==raw
 display_data=pg.evaluate('ScalarWorkspace.getData()')
 assert len(display_data)==len(saved) and abs(display_data[-1]['value']-saved[-1][1]*1.5)<1e-7
 assert pg.locator('.aw-shell').get_attribute('data-display-currency')=='AUD'
 choose(pg,'JPY');assert pg.locator('#ip-purchase-price-display').input_value()=='30000';assert source_nodes(pg)==raw
 choose(pg,'ORIGINAL');assert pg.locator('#ip-purchase-price').is_visible();assert not pg.locator('#ip-purchase-price-display').count();assert pg.locator('#ip-purchase-price').input_value()=='200'
 choose(pg,'AUD')
 # Missing source observations must never become zero-valued quotes after
 # a visitor fills in their own holding valuation.
 pg.goto(BASE+'/instruments/equi-001214/',wait_until='networkidle');ready(pg);choose(pg,'AUD')
 assert json.loads(pg.locator('#instrument-folio-config').text_content())['saved']is None
 pg.locator('#ip-valuation-price-display').fill('150');pg.wait_for_timeout(80)
 assert 'Unavailable'in text(pg.locator('#ip-valuation-note'))
 assert 'AUD\xa00'not in text(pg.locator('#ip-valuation-note'))
 # A listed currency without a rate is not allowed to relabel source prices.
 choose(pg,'PLN');assert pg.locator('[data-sy-fx]').count()==0
 assert 'No rate for PLN'in pg.locator('.sy-currency-status').text_content()
 choose(pg,'AUD')
 # Foreign tax jurisdiction is retained; the selected currency is not a tax law.
 pg.goto(BASE+'/money-atlas/italy/',wait_until='networkidle');ready(pg);choose(pg,'AUD')
 income=pg.locator('#cx-tax-amount-display');income.fill(str(50000*1.5/.9));pg.wait_for_timeout(100)
 assert pg.locator('#cx-tax-amount').input_value()=='50000'
 assert pg.locator('.cx-tax-summary b').first.text_content()=='€13,700.00'
 assert text(pg.locator('.cx-tax-summary b').first)=='AUD\xa022,833.33'
 assert pg.locator('.at-bands tbody tr').count()==3
 # Existing native calculators: selected-currency input is mapped to source
 # currency before invoking their unchanged financial formulas.
 pg.goto(BASE+'/calculators/emergency-fund/',wait_until='networkidle');ready(pg);choose(pg,'AUD')
 pg.locator('#emergency-fund-exp-display').fill('1500');pg.wait_for_timeout(100)
 assert float(pg.locator('#emergency-fund-exp').input_value())==80000
 assert 'AUD\xa09,000'in text(pg.locator('[data-out=target]'))
 # Every existing standalone calculator and both calculator desks inherit
 # the same monetary-entry bridge; percentages and quantities stay native.
 calculator_paths=sorted('/'+str(p.parent.relative_to(O/'main'))+'/' for p in (O/'main').rglob('index.html') if 'data-calc=' in p.read_text())
 for path in calculator_paths:
  pg.goto(BASE+path,wait_until='networkidle');ready(pg);choose(pg,'AUD');pg.wait_for_timeout(60)
  for out in pg.locator('[data-out]').all():
   visible=text(out);assert '₹'not in visible and '≈'not in visible,(path,visible)
  for source in pg.locator('input[type=number][data-fmt=money][data-in]').all():
   proxy=source.locator('xpath=following-sibling::input[@data-sy-currency-input][1]');assert proxy.count()==1,(path,source.get_attribute('id'))
   raw_value=float(source.input_value());assert abs(float(proxy.input_value())-raw_value*1.5/80)<1e-5
  calculator_checks.append(path)
 assert len(calculator_checks)==29
 # Verify all lane templates and one instrument from each browsing category.
 # No untagged rates, indices, quantities or percentages are converted.
 lanes=[r for r in records if 'id'not in r]
 for i,r in enumerate(lanes):
  print('Checking lane:',r['path'],flush=True)
  pg.goto(BASE+r['path'],wait_until='networkidle');ready(pg)
  try: pg.wait_for_function("()=>document.documentElement.dataset.laneSelectionReady==='true'")
  except Exception as e: raise AssertionError({'url':pg.url,'page_errors':errors[-8:],'lane_state':pg.evaluate('document.documentElement.dataset.laneSelectionReady'),'message':pg.locator('#lp-selected-id').text_content()}) from e
  choose(pg,'AUD');payload=source_nodes(pg)
  row=pg.locator('#lane-rows tr').first;cells=row.locator('td');unit=cells.nth(2).locator('small').first.text_content().split('·')[0].strip();source_currency=unit[:3]
  raw_price=row.evaluate("r=>{const c=r.cells[2],h=c.querySelector(':scope>[data-sy-render]');return [...(h||c).childNodes].filter(n=>n.nodeType===3).map(n=>n.data).join('').trim()}")
  if raw_price not in ('','—','–','-') and source_currency in rates and (len(unit)==3 or unit[3:].lstrip().startswith(('/', 'per '))):
   assert 'AUD'in text(cells.nth(2)),(r['path'],unit,text(cells.nth(2)))
  assert source_nodes(pg)==payload
  if r['path'].endswith('commodity-benchmarks-all-commodity-benchmarks/'):
   assert pg.locator('#lane-rows tr').count()==66;assert '/tonne'in text(cells.nth(2));assert cells.nth(2).locator('svg.lp-table-spark').is_visible();assert pg.locator('#lp-principal').input_value()=='100';assert not pg.locator('#lp-principal-display').count();assert 'AUD'in text(pg.locator('#lp-future'))
  lane_checks.append(r['path'])
  if i%15==0:print('Single-currency lanes:',i+1,flush=True)
 chosen={}
 for r in records:
  if 'id'in r:chosen.setdefault(r['browse_category'],r)
 for category,r in chosen.items():
  pg.goto(BASE+r['path'],wait_until='networkidle');ready(pg);raw=source_nodes(pg);choose(pg,'AUD');assert source_nodes(pg)==raw
  assert pg.locator('#syCurrency').count()==1
  assert 'local taxes and fees not included' in pg.locator('[data-sy-pricing-basis]').text_content()
  instrument_checks.append(category)
 assert len(lane_checks)==92 and len(instrument_checks)==18
 # A failed feed must not leave previously converted amounts with a new label.
 offline=browser.new_context();offline.route('**/api/display-currency',lambda r:r.fulfill(content_type='application/json',body=json.dumps({**fixture,'available':False,'rates':None})))
 q=offline.new_page();q.goto(BASE+'/',wait_until='networkidle');ready(q);q.evaluate("ScalarCurrencyPreference.setCurrency('AUD')");assert q.locator('[data-sy-fx]').count()==0;assert '₹80,000'in text(q.locator('.note-pane').filter(has_text='50 / 30 / 20').first.locator('.note-q'));offline.close()
 assert not errors,errors
 ctx.close();browser.close()
result={'passed':True,'base':BASE,'single_rendered_currency_only':True,'heading_and_embedded_amounts':True,'homepage_quote_reader_and_declared_currency_tables':True,'no_secondary_equivalents':True,'source_data_and_calculations_preserved':True,'currency_input_bridges_tested':True,'chart_presentation_converted_without_source_mutation':True,'instant_switch_without_network':True,'max_switch_ms':max(latencies),'all_lane_templates_checked':len(lane_checks),'instrument_categories_checked':len(instrument_checks),'native_calculator_pages_checked':len(calculator_checks),'foreign_tax_jurisdiction_preserved':True,'verified_local_quote_contract_and_rejections':True,'no_invented_tax_inclusive_prices':True,'missing_quotes_and_unsupported_fx_never_become_zero':True,'rate_failure_retains_source_amounts':True,'assets':proof['assets'],'source_files':proof['source_files'],'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'no_browser_errors':True}
path=Path('/var/tmp/single-currency-debug-validation.json') if DEBUG else O/('currency-single-display-live-validation.json' if BASE.startswith('https://') else 'currency-single-display-browser-validation.json')
path.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
