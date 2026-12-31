"""Responsive browser proof for the identity-only publication overlay."""
from pathlib import Path
import hashlib,json,os,time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('SY_UPGRADE_OUT','/var/tmp/sy-discovery-stage'));BASE=os.environ.get('SY_TEST_URL','http://127.0.0.1:8804');report=json.loads((OUT/'publisher-identity-expansion-validation.json').read_text());errors=[];checks=[]
fixture={'country':'IN','suggestedCurrency':'INR','available':True,'base':'USD','rates':{'USD':1,'INR':80,'EUR':.9,'GBP':.8,'JPY':150},'asOf':time.strftime('%Y-%m-%d',time.gmtime()),'timestamp':int(time.time())}
with sync_playwright()as p:
 browser=p.chromium.launch(executable_path='/tmp/sy-browser/chromium-1260/chrome-linux64/chrome',args=['--no-sandbox','--disable-dev-shm-usage'])
 for width in [320,393,768,1024,1440]:
  ctx=browser.new_context(viewport={'width':width,'height':1000},reduced_motion='reduce');ctx.route('**/api/display-currency',lambda r:r.fulfill(content_type='application/json',body=json.dumps(fixture)));g=ctx.new_page();g.set_default_timeout(10000);g.on('pageerror',lambda e:errors.append(str(e)))
  for path in report['paths']:
   response=g.goto(BASE+path,wait_until='networkidle');assert response.status==200,(path,width,response.status);assert g.locator('link[rel=canonical]').get_attribute('href')=='https://scalaryield.com'+path
   assert not g.evaluate('document.documentElement.scrollWidth>innerWidth'),(path,width,'Overflow')
   text=g.locator('body').inner_text().lower()
   for false in ['kushal kumar daga, a chartered accountant','written and published by a chartered accountant','why a chartered accountant writes']:assert false not in text,(path,false)
   if path in('/','/contact/'):
    marker=g.locator('[data-publisher-identity]');assert marker.count()==1;marker.scroll_into_view_if_needed();assert marker.is_visible()
    for term in ['Kushal Kumar Daga','Kushal Daga','Kushal K. Daga','CA aspirant']:assert term in marker.inner_text(),(path,width,term)
    assert marker.locator('a[rel=author]').get_attribute('href')=='/author/'
    graph=json.loads(g.locator('script[data-site-discovery]').text_content());person=next(n for n in graph['@graph']if n['@type']=='Person');assert person['alternateName']==['Kushal Daga','Kushal K. Daga']
    desc=g.locator('meta[name=description]').get_attribute('content');assert all(x in desc for x in ['Kushal Kumar Daga','Kushal Daga','Kushal K. Daga','CA aspirant'])
    assert marker.evaluate('(e)=>e.getBoundingClientRect().left>=0&&e.getBoundingClientRect().right<=innerWidth'),(path,width,'Identity paragraph clipped')
   if path=='/':
    assert g.locator('.home-publisher details').count()==1;g.locator('.home-publisher summary').click();assert g.locator('.home-publisher details').evaluate('(e)=>e.open')
    assert g.locator('[data-home-commodity]').count()==1
   if path=='/contact/':assert g.locator('[data-service-section]').count()==6 and g.locator('[data-service-section=publisher]').count()==1
   checks.append({'path':path,'width':width});print('PASS',path,width,flush=True)
  ctx.close()
 browser.close()
assert not errors,errors
result={'passed':True,'viewport_checks':len(checks),'paths':report['paths'],'widths':[320,393,768,1024,1440],'no_overflow':True,'visible_aliases_and_ca_aspirant_on_home_and_contact':True,'person_links_and_alias_schema':True,'no_qualified_ca_bio_claim':True,'existing_controls_preserved':True,'no_browser_errors':True,'source_sha256':report['source_sha256'],'test_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'synthetic_fx_fixture_not_market_quotes':True};assert result['viewport_checks']==25
(OUT/'publisher-identity-expansion-browser-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
