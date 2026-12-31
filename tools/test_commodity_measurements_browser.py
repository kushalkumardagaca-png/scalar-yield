"""Browser-only denomination regression using explicitly synthetic FX fixtures."""
from pathlib import Path
import hashlib,json,math,os,time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('SY_UPGRADE_OUT','/var/tmp/sy-discovery-stage'));BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8804')
r=json.loads((OUT/'site-discovery-upgrade-validation.json').read_text());READ="""el=>{const read=n=>{if(n.nodeType===3)return n.data;if(n.nodeType!==1)return '';if(n.shadowRoot)return [...n.shadowRoot.childNodes].map(read).join('');return [...n.childNodes].map(read).join('')};return read(el)}"""
fixture={'country':'IN','suggestedCurrency':'INR','available':True,'base':'USD','rates':{'USD':1,'INR':80,'EUR':.9,'JPY':150,'GBP':.8},'asOf':time.strftime('%Y-%m-%d',time.gmtime()),'timestamp':int(time.time())};checks=[];errors=[]
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 def fresh():
  ctx=browser.new_context(viewport={'width':393,'height':900},reduced_motion='reduce');ctx.route('**/api/display-currency',lambda route:route.fulfill(content_type='application/json',body=json.dumps(fixture)));g=ctx.new_page();g.set_default_timeout(10000);g.on('pageerror',lambda e:errors.append(str(e)));return ctx,g
 ctx,g=fresh()
 for i,m in enumerate(r['commodity_models'].values()):
  if i and i%8==0:ctx.close();ctx,g=fresh()
  g.goto(BASE+r['routes'][m['id']]['canonical'],wait_until='domcontentloaded');g.wait_for_function('()=>window.ScalarCurrencyPreference?.getState().ready&&window.ScalarInstrumentDraft?.holdings');g.evaluate("ScalarCurrencyPreference.setCurrency('INR')");g.wait_for_timeout(65)
  sources=g.locator('#chart-data').text_content();source=json.loads(sources)['points'];original=g.evaluate('ScalarInstrumentDraft.holdings');unit=g.evaluate('(id)=>ScalarCurrencyPreference.getCommodityUnit(id)',m['id'])
  if m['name']=='Gold':assert unit['label']=='10 g'and math.isclose(unit['mass'],.01/.0311034768)
  if m['name']=='Silver':assert unit['label']=='kg'and math.isclose(unit['mass'],1/.0311034768)
  if m['name']=='Cotton':assert unit['label']=='kg'
  if m['basis']=='barrel':assert unit['label']=='barrel'and unit['mass']==1
  q=g.locator('#ip-holding-quantity-display')if unit['mass']!=1 else g.locator('#ip-holding-quantity');assert math.isclose(float(q.input_value()),original['quantity']/unit['mass'],rel_tol=1e-6)
  for code,fx in [('INR',80),('USD',1),('EUR',.9),('GBP',.8)]:
   g.evaluate('(c)=>ScalarCurrencyPreference.setCurrency(c)',code);g.wait_for_timeout(35);cm=g.evaluate('(id)=>ScalarCurrencyPreference.getCommodityUnit(id)',m['id']);quote=g.locator('.ip-quote-number').evaluate(READ);assert '/'+cm['label']in quote,(m['name'],code,quote)
   data=g.evaluate('window.ScalarWorkspace?.getData?.()');
   if source and data:assert math.isclose(data[-1]['value'],source[-1][1]*fx*cm['price'],rel_tol=1e-9,abs_tol=1e-8),(m['name'],code,'chart mismatch',data[-1],source[-1])
   assert g.locator('#chart-data').text_content()==sources,(m['name'],'source series mutated')
   assert g.evaluate('ScalarInstrumentDraft.holdings')==original,(m['name'],'source holdings mutated by switching')
  g.evaluate("ScalarCurrencyPreference.setCurrency('INR')");g.wait_for_timeout(30);q=g.locator('#ip-holding-quantity-display')if unit['mass']!=1 else g.locator('#ip-holding-quantity');q.fill('2');q.dispatch_event('input');g.wait_for_timeout(35);updated=g.evaluate('ScalarInstrumentDraft.holdings');assert math.isclose(updated['quantity'],2*unit['mass'],abs_tol=1e-6)
  q.fill('0');q.dispatch_event('input');g.wait_for_timeout(35);assert g.evaluate('ScalarInstrumentDraft.holdings.quantity')==0,(m['name'],'zero quantity mishandled')
  g.evaluate("ScalarCurrencyPreference.setCurrency('ORIGINAL')");g.wait_for_timeout(35);assert g.locator('#ip-holding-quantity').is_visible()and g.locator('[data-sy-fx]').count()==0,(m['name'],'original restore failed');assert not g.evaluate('document.documentElement.scrollWidth>innerWidth'),(m['name'],'mobile overflow')
  checks.append(m['id']);print('Commodity tested:',i+1,m['name'],flush=True)
 ctx.close();ctx,g=fresh()
 # Non-commodity calculators and lane/home retain source data and functionality.
 for path in ['/','/lanes/commodity-benchmarks-all-commodity-benchmarks/','/calculators/','/corporate-calculators/','/author/','/apple-inc/']:
  g.goto(BASE+path,wait_until='networkidle');g.wait_for_function('()=>window.ScalarCurrencyPreference?.getState().ready');g.evaluate("ScalarCurrencyPreference.setCurrency('INR')");g.wait_for_timeout(70);assert not g.evaluate('document.documentElement.scrollWidth>innerWidth'),(path,'mobile overflow');assert g.locator('a[href^="/instruments/"]').count()==0,path
 assert not errors,errors
 browser.close()
result={'passed':True,'synthetic_fx_fixture':True,'not_market_quotes':True,'commodities':len(checks),'currency_chart_cases':len(checks)*4,'zero_quantity_and_inverse_inputs':True,'immutable_chart_and_holdings_on_currency_switch':True,'original_restoration':True,'mobile_no_overflow':True,'no_browser_errors':True,'source_files':r['source_files'],'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};assert len(checks)==66
(OUT/'site-discovery-upgrade-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
