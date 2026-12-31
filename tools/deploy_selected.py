"""Authenticated CI-only deployment; preview verification precedes production.
No token is logged, persisted to reports, or exported as a workflow output.
"""
from pathlib import Path
import concurrent.futures,datetime,difflib,fnmatch,hashlib,json,os,re,subprocess,sys,time,urllib.error,urllib.parse,urllib.request
from prepare_selected import prepare,ROOT,OUT
REPORT=ROOT/'deployment-status/latest.json';REPORT.parent.mkdir(exist_ok=True)
STATE={'status':'STARTING','commit':os.environ.get('GITHUB_SHA'),'workflow_run':os.environ.get('GITHUB_RUN_ID'),'production_deployed':False,'production_verified':False,'worker_3_changed':False,'steps':[]}
TOKEN=os.environ.get('CLOUDFLARE_API_TOKEN','');ACCOUNT=os.environ.get('CLOUDFLARE_ACCOUNT_ID','');API='https://api.cloudflare.com/client/v4';PROJECT='scalar-yield'

def record(step,**data):
 STATE['steps'].append({'step':step,**data});STATE['updated_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();REPORT.write_text(json.dumps(STATE,indent=2));print(step,flush=True)
def api(path,method='GET',payload=None):
 req=urllib.request.Request(API+path,data=json.dumps(payload).encode() if payload is not None else None,headers={'Authorization':'Bearer '+TOKEN,'Content-Type':'application/json'},method=method)
 try:
  with urllib.request.urlopen(req,timeout=60) as r:data=json.load(r)
 except urllib.error.HTTPError as ex:
  try:err=json.load(ex)
  except Exception:err={}
  codes=[{'code':e.get('code'),'message':e.get('message','')[:180]} for e in err.get('errors',[])];raise RuntimeError(f'Cloudflare {method} {path}: HTTP {ex.code}; {codes}') from None
 if not data.get('success'):raise RuntimeError('Cloudflare API rejected '+path+': '+str(data.get('errors',[]))[:350])
 return data.get('result')
def wrangler(*args,cwd=ROOT):
 cmd=['npx','--no-install','wrangler',*args];p=subprocess.run(cmd,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 text=p.stdout.replace(TOKEN,'[REDACTED]') if TOKEN else p.stdout;print(text,flush=True)
 STATE.setdefault('wrangler_commands',[]).append({'command':' '.join(args),'exit_code':p.returncode,'output_tail':text[-3500:]})
 if p.returncode:raise RuntimeError('Wrangler failed: '+args[0]+' (see masked Actions log)')
 return text
def project():return api(f'/accounts/{ACCOUNT}/pages/projects/{PROJECT}')
def normalized_homepage(body):
 # Cloudflare's existing zone-level Email Address Obfuscation changes mailto
 # attributes and injects its decoder script on the custom domain. Do not
 # disable that protection; compare all other homepage bytes unchanged.
 text=body.decode('utf-8')
 text=re.sub(r'href="(?:mailto:[^"]*|/cdn-cgi/l/email-protection#[^"]*)"','href="EXISTING_EMAIL_LINK"',text)
 text=re.sub(r'<script data-cfasync="false" src="/cdn-cgi/scripts/[a-fA-F0-9]+/cloudflare-static/email-decode.min.js"></script>','',text)
 return text

def worked_note_fragment(body):
 text=body.decode('utf-8')if isinstance(body,bytes)else body
 note=re.search(r'<aside\b[^>]*data-financial-lesson="worked-example"[^>]*>.*?</aside>',text,re.S)
 assert note,'Worked numerical lesson missing'
 return note[0]

def verify(base,records,production=False):
 upgrade=json.loads((OUT/'site-discovery-upgrade-validation.json').read_text());rewrites=upgrade['asset_rewrites'];named={r['original_path']:r['canonical']for r in upgrade['routes'].values()}
 base=base.rstrip('/');lane_records=[r for r in records if 'id' not in r];chosen={}
 for r in records:
  if 'id' in r:chosen.setdefault(r['lane'],r)
 tests=[(r['path'],'lane',r) for r in lane_records]+[(r['path'],'instrument',r) for r in chosen.values()]
 direct=json.loads((OUT/'commodity-direct-validation.json').read_text());assert direct['passed'] and direct['rows']==66 and direct['exact_existing_lane_copy']
 tests.append((direct['entry_path'],'lane',{}))
 # Check every new numerical note, not just one instrument per lane. This
 # exact-content check runs on staging before production, then on production.
 education=json.loads((OUT/'financial-sticky-lessons-validation.json').read_text())
 detail_paths={r['path']:OUT/'release'/r['file']for r in records if 'id'in r}
 note_paths={item['path']for item in education['pages']}|{direct['entry_path']}
 assert len(note_paths)==176
 # Every generated instrument is statically checked before upload; live
 # probes include all 18 source types, both Workers and the 92 browse lanes.
 all_notes=json.loads((OUT/'all-instrument-numerical-notes-validation.json').read_text())
 assert all_notes['all_instrument_pages']==30456 and len(all_notes['categories'])==18
 note_paths.update(item['path']for item in all_notes['longest_name_samples'])
 source_samples={}
 for r in records:
  if 'id'in r:source_samples.setdefault((r['category'],r['worker']),r['path'])
 note_paths.update(source_samples.values())
 note_paths.update(r['path']for r in chosen.values())
 for path in sorted(note_paths):
  local=detail_paths.get(path)or OUT/'main'/path.strip('/')/'index.html'
  tests.append((path,'worked-note',{'expected_note':worked_note_fragment(local.read_bytes())}))
 readability=json.loads((OUT/'hero-readability-validation.json').read_text())
 for url in readability['assets']:tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))

 taxonomy=json.loads((OUT/'meaningful-taxonomy-validation.json').read_text())
 tests += [(path,'taxonomy',{}) for path in taxonomy['category_pages']+['/market/','/market/methodology/']]
 tests += [(old,'redirect',{'target':new}) for canonical,new in taxonomy['redirects'].items() for old in [canonical,canonical.rstrip('/'),canonical+'index.html']]
 folio=json.loads((OUT/'lane-folio-validation.json').read_text());assert folio['passed'] and folio['lanes']==len(lane_records) and folio['rows']==30456
 for url in taxonomy['assets']+folio['assets']+json.loads((OUT/'instrument-folio-validation.json').read_text())['assets']+json.loads((OUT/'hero-folio-validation.json').read_text())['assets']+json.loads((OUT/'market-navigation-validation.json').read_text())['assets']:tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))
 # Native currency preference: cache-safe assets and a private edge context.
 currency=json.loads((OUT/'currency-preference-validation.json').read_text());assert currency['passed'] and currency['instrument_pages']==30456 and currency['all_original_bodies_scripts_tables_and_calculations_byte_identical']
 currency['assets']=[rewrites.get(u,u)for u in currency['assets']]
 for url in currency['assets']:tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))
 tests.append(('/api/display-currency','currency-context',{}))
 # User-authorized country refresh: verify immutable dependencies before production.
 country_refresh=json.loads((OUT/'atlas-country-refresh-validation.json').read_text())
 assert country_refresh['passed'] and country_refresh['country_pages']==186 and len(country_refresh['tax_examples'])==10
 country_paths={p['path'] for p in country_refresh['pages']}
 for url in country_refresh['assets']:tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))
 # Check every newly themed existing page and the immutable shared theme CSS.
 theme=json.loads((OUT/'site-design-validation.json').read_text());assert theme['existing_pages_restyled']==230
 for item in theme['pages']:
  file=item['file'];path='/'+file.removesuffix('index.html') if file.endswith('index.html') else '/'+file;tests.append((path,'theme',item))
 theme_css=theme['shared_css'];tests.append((theme_css,'hashed',{'sha256':hashlib.sha256((OUT/'main'/theme_css.lstrip('/')).read_bytes()).hexdigest()}))
 theme_js=theme['shared_js'];tests.append((theme_js,'hashed',{'sha256':hashlib.sha256((OUT/'main'/theme_js.lstrip('/')).read_bytes()).hexdigest()}))
 about_css=re.search(r'href="([^"]+)" data-about-layout="boxed"',(OUT/'main/about/index.html').read_text())[1];tests.append((about_css,'hashed',{'sha256':hashlib.sha256((OUT/'main'/about_css.lstrip('/')).read_bytes()).hexdigest()}))
 for logo_url in re.findall(r'data-(?:motion|still)-src="([^"]+)"',(OUT/'main/about/index.html').read_text())+re.findall(r'src="([^"]+)" data-about-logo-runtime="true"',(OUT/'main/about/index.html').read_text()):
  tests.append((logo_url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/logo_url.lstrip('/')).read_bytes()).hexdigest()}))
 for signature_url in re.findall(r'(?:href|src)="([^"]+)" data-about-signature="true"',(OUT/'main/about/index.html').read_text()):
  tests.append((signature_url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/signature_url.lstrip('/')).read_bytes()).hexdigest()}))
 service_urls=set()
 for family in ['contact','privacy','disclaimer','terms']:
  service_body=(OUT/'main'/family/'index.html').read_text();urls=re.findall(r'(?:href|src)="([^"]+)" data-service-design="'+family+'"',service_body);assert len(urls)==2,(family,'Service design dependencies missing');service_urls.update(urls)
 for url in sorted(service_urls):tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))
 name_css=json.loads((OUT/'validation.json').read_text())['site_chrome']['navigation_stylesheet'];tests.append((name_css,'hashed',{'sha256':hashlib.sha256((OUT/'main'/name_css.lstrip('/')).read_bytes()).hexdigest()}))
 ticker=json.loads((OUT/'commodity-ticker-validation.json').read_text())
 for key in ['shared_css','shared_js','shared_data']:
  ticker[key]=rewrites.get(ticker[key],ticker[key]);url=ticker[key];tests.append((url,'hashed',{'sha256':hashlib.sha256((OUT/'main'/url.lstrip('/')).read_bytes()).hexdigest()}))
 tests += [('/instruments/','excluded',{}),('/research/selected-pages.css','css',{}),('/research/selected-pages.js','js',{}),('/research/scalar-chart.js','chartjs',{}),('/','home',{})]
 versioned=json.loads((OUT/'main/research/chart-assets-manifest.json').read_text())
 tests.extend((item['url'],'hashed',item) for item in versioned.values())
 for path in ['/instruments','/instruments/index.html','/instruments/cryp-000001/','/instruments/equi-999999/','/lanes/crypto/']:
  tests.append((path,'excluded',{}))
 seo=json.loads((OUT/'sitemap-publication-validation.json').read_text())
 tests.append(('/sitemap.xml','hashed',{'sha256':upgrade['sitemap_index_sha256']}))
 tests.append(('/.well-known/url-publication.json','hashed',{'sha256':upgrade['publication_manifest_sha256']}))
 import xml.etree.ElementTree as ET
 for part in upgrade['sitemap_files']:
  tests.append((part,'hashed',{'sha256':hashlib.sha256((OUT/'main'/part.lstrip('/')).read_bytes()).hexdigest()}))
  if part.endswith('/pages.xml'):
   for loc in ET.parse(OUT/'main'/part.lstrip('/')).findall('.//{*}loc'):tests.append((urllib.parse.urlsplit(loc.text).path,'indexable',{}))
 for ident in ['COMM-187690','EQUI-000025']:
  route=upgrade['routes'][ident];tests.append((route['original_path'],'moved',{'canonical':route['canonical']}));tests.append((route['canonical'],'indexable',{}))
 # Transform request addresses only after original data/note expectations have
 # been loaded by physical location; source route manifests stay immutable.
 updated=[]
 for path,kind,item in tests:
  if kind!='moved':path=named.get(path,path)
  if path in rewrites:
   path=rewrites[path]
   if kind=='hashed':item={'sha256':hashlib.sha256((OUT/'main'/path.lstrip('/')).read_bytes()).hexdigest()}
  updated.append((path,kind,item))
 tests=updated
 identity=json.loads((OUT/'publisher-identity-expansion-validation.json').read_text())
 tests.extend((p,'publisher-identity',{})for p in identity['paths'])
 def one(test):
  path,kind,r=test;req=urllib.request.Request(base+path,headers={'User-Agent':'ScalarYieldDeploymentVerification/1.0'})
  class NoRedirect(urllib.request.HTTPRedirectHandler):
   def redirect_request(self,*args,**kwargs):return None
  opener=urllib.request.build_opener(NoRedirect).open if kind=='moved'else urllib.request.urlopen
  try:
   with opener(req,timeout=45) as response:code=response.status;body=response.read();headers=response.headers;final=response.url
  except urllib.error.HTTPError as ex:code=ex.code;body=ex.read();headers=ex.headers;final=base+path
  if kind=='moved':
   assert code==301 and urllib.parse.urlsplit(headers.get('Location','')).path==r['canonical'],(path,'moved instrument failed permanent migration',code,final)
   return
  if kind=='redirect':
   assert code==410 and not headers.get('Location'),(path,'retired URL must be Gone without redirect',code,final)
   assert 'noindex'in headers.get('X-Robots-Tag',''),(path,'retired URL needs noindex')
   return
  if kind=='excluded':assert code==404,(path,'excluded path is not 404',code);return
  assert code==200,(path,code,body[:160].decode('utf-8',errors='replace'))
  if kind in {'instrument','theme','lane','home','worked-note'}:
   assert body.count(b'data-market-trigger="true"')==1 and b'data-market-placeholder=' not in body,(path,'Market navigator trigger missing')
   for asset in json.loads((OUT/'market-navigation-validation.json').read_text())['assets']:assert asset.encode() in body,(path,'Market navigator asset missing')
   assert body.count(b'data-hero-folio="folio-2026"')==1,(path,'New hero/sticky-note theme missing or duplicated')
   for asset in json.loads((OUT/'hero-folio-validation.json').read_text())['assets']:assert asset.encode() in body,(path,'New hero stylesheet absent')
   assert body.count(b'data-site-chrome="commodity-strip"')==1,(path,'shared commodity strip missing or duplicated')
   assert body.count(b'data-header-name-motion="true"')==1 and name_css.encode() in body,(path,'name-only shared header motion missing')
   assert all(ticker[k].encode() in body for k in ['shared_css','shared_js','shared_data']),(path,'shared commodity strip dependency missing')
  assert urllib.parse.urlsplit(final).hostname==urllib.parse.urlsplit(base).hostname,(path,'unexpected cross-host redirect')
  if kind in {'instrument','theme','lane','home','taxonomy'}:
   assert body.count(b'data-currency-preference=')==2 and all(url.encode() in body for url in currency['assets']),(path,'native footer currency dependencies missing')
  if kind=='indexable':
   from sitemap_publication import META,CANON
   text=body.decode();assert 'noindex'not in ''.join(META.findall(text)).lower(),(path,'sitemap HTML blocks indexing')
   # Pages deliberately adds noindex to all preview hosts. Only production
   # must be free of that platform header; never weaken preview protection.
   if production:assert 'noindex'not in headers.get('X-Robots-Tag','').lower(),(path,'production header blocks indexing')
   assert urllib.parse.urlsplit(final).path==path,(path,'sitemap page redirects')
   assert len(CANON.findall(text))==1 and 'href="https://scalaryield.com'+path+'"'in CANON.search(text)[0],(path,'canonical mismatch')
  if kind=='publisher-identity':
   text=body.decode();assert 'kushal kumar daga, a chartered accountant'not in text.lower()and'written and published by a chartered accountant'not in text.lower()and'why a chartered accountant writes'not in text.lower(),(path,'False publisher qualification')
   if path in('/','/contact/'):
    marker=re.search(r'<p data-publisher-identity="[^"]+">.*?</p>',text,re.S);assert marker,(path,'Publisher identity missing')
    assert all(term in marker[0]for term in ['Kushal Kumar Daga','Kushal Daga','Kushal K. Daga','CA aspirant']),(path,'Identity wording missing')
    assert 'href="/author/" rel="author"'in marker[0],(path,'Person link missing')
  if kind=='instrument':
   local=(OUT/'release'/r['file']).read_text();expected=re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',local,re.S)[1];actual=re.search(rb'<script type="application/json" id="chart-data">(.*?)</script>',body,re.S)
   assert actual and json.loads(actual[1])==json.loads(expected),(path,'chart changed or absent')
   assert b'data-site-chrome="header"' in body and b'data-site-chrome="footer"' in body,(path,'standard site chrome missing')
   assert b'data-instrument-folio="true"' in body and b'id="instrument-folio-config"' in body and b'ip-context-tabs' not in body and r['id'].encode() in body and b'mandatory fields' in body,(path,'missing populated detail content')
   local_config=re.search(r'<script type="application/json" id="instrument-folio-config">(.*?)</script>',local,re.S)[1];live_config=re.search(rb'<script type="application/json" id="instrument-folio-config">(.*?)</script>',body,re.S);assert live_config and json.loads(live_config[1])==json.loads(local_config),(path,'calculator category/currency configuration mismatch')
   if production:assert 'noindex'not in headers.get('X-Robots-Tag','').lower(),(path,'instrument header blocks indexing')
   from sitemap_publication import META,CANON
   assert 'noindex'not in ''.join(META.findall(body.decode())).lower(),(path,'instrument meta blocks indexing')
   assert ('href="https://scalaryield.com'+path+'"').encode()in body,(path,'wrong named canonical')
   for item in versioned.values():assert ('="'+item['url']+'"').encode() in body,(path,'chart dependency not versioned')
  elif kind=='theme':
   assert b'sy-unified' in body and b'data-site-design="approved-shared"' in body,(path,'shared approved theme missing')
   assert ('href="'+theme_css+'"').encode() in body,(path,'wrong shared theme CSS')
   assert ('src="'+theme_js+'"').encode() in body and b'data-editorial-enhancement="true"' in body,(path,'editorial enhancement script missing')
   assert ('data-page-design="'+r['page_design']+'"').encode() in body,(path,'content-led page composition missing')
   assert body.count(b'data-composition=')==r['sections'],(path,'section composition count mismatch')
   if path in country_paths:
    assert body.count(b'class="cx-source-card"')==14 and b'data-country-refresh="true"' in body,(path,'country source ledger missing')
    assert b'class="cp-no"' not in body and b'data-composition="limitations"' not in body and b'class="hero-trust"' not in body,(path,'requested country removal missing')
    assert (b'data-tax-example=' in body)==(path.strip('/').split('/')[-1] in country_refresh['tax_examples']),(path,'country tax example scope mismatch')

   if r['page_design'] in ['contact','privacy','disclaimer','terms']:
    assert ('data-service-design="'+r['page_design']+'"').encode() in body and b'ps-financial-note' in body,(path,'Service design or financial lesson missing')
    assert body.count(b'data-service-section=')==r['sections'],(path,'Service policy section missing')
    assert body.count(b'data-service-art=')==r['sections']+1,(path,'Bespoke service section artwork missing')

   assert b'data-market-trigger="true"' in body and b'href="/instruments/"' not in body,(path,'Market tab/destination mismatch')
  elif kind=='worked-note':
   assert worked_note_fragment(body)==r['expected_note'],(path,'numerical lesson content differs from tested build')
   assert readability['assets'][0].encode()in body,(path,'site-wide readability CSS missing')
  elif kind=='currency-context':
   value=json.loads(body);assert value['available'] and value['base']=='USD' and value['rates']['USD']==1 and len(value['rates'])>=30,(path,'reference rates unavailable')
   assert 'no-store' in headers.get('Cache-Control','') and 'ip' not in value,(path,'country context must not be cached or expose IP')
   assert value['country'] is None or re.fullmatch('[A-Z]{2}',value['country']),(path,'invalid edge country')
  elif kind=='hashed':assert hashlib.sha256(body).hexdigest()==r['sha256'],(path,'wrong cached dependency content')
  elif kind=='lane':
   local=(OUT/'main'/path.strip('/')/'index.html').read_text();actual=body.decode();assert b'data-lane-design="folio"' in body and all(url.encode() in body for url in folio['assets']),(path,'approved folio missing')
   for id in ['lp-records','lp-detail-payload','lp-similar-payload','lp-learning-payload']:
    pattern=r'<script type="application/json" id="'+id+r'">(.*?)</script>';assert json.loads(re.search(pattern,actual,re.S)[1])==json.loads(re.search(pattern,local,re.S)[1]),(path,id,'lane data mismatch')
   assert b'id="lane-rows"' in body and b'data-id=' in body and b'data-site-chrome="header"' in body and b'data-site-chrome="footer"' in body,(path,'missing populated lane table')
  elif kind=='taxonomy':
   local=(OUT/'main'/path.strip('/')/'index.html').read_text();actual=body.decode();assert re.search(r'<main\b.*?</main>',local,re.S)[0]==re.search(r'<main\b.*?</main>',actual,re.S)[0],(path,'taxonomy content mismatch')
  elif kind=='hub':assert b'30,456' in body and b'/lanes/' in body,(path,'hub not connected')
  elif kind=='css':assert b'@font-face' in body
  elif kind=='js':assert b'lane-rows' in body
  elif kind=='chartjs':assert b'getContext' in body and b'chart-data' in body
  elif kind=='home':
   expected=normalized_homepage((OUT/'main/index.html').read_bytes());actual=normalized_homepage(body)
   # Uploaded bytes are already checked. Zone-level edge injections outside the
   # main content are not a source edit: compare the live content and assets.
   fragment=lambda text,tag:re.search(r'<'+tag+r'\b[^>]*>.*?</'+tag+'>',text,re.S).group(0)
   if actual!=expected:
    edits=[]
    for op,a,b,c,d in difflib.SequenceMatcher(None,expected,actual,autojunk=False).get_opcodes():
     if op!='equal':edits.append({'operation':op,'expected':expected[a:b][:500],'edge_response':actual[c:d][:500]})
    STATE['homepage_edge_transformations']=edits[:8]
   assert fragment(actual,'main')==fragment(expected,'main'),'Homepage main content changed'
   assert fragment(actual,'title')==fragment(expected,'title'),'Homepage title changed'
   assert re.findall(r'<img\b[^>]*>',actual)==re.findall(r'<img\b[^>]*>',expected),'Homepage images or alt text changed'
   assert re.findall(r'<link\b[^>]*>',actual)==re.findall(r'<link\b[^>]*>',expected),'Homepage stylesheet, canonical or resource links changed'
   STATE['homepage_matches_tested_build_content_and_assets']=True
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:list(executor.map(one,tests))
 return {'publisher_identity_pages_verified':identity['paths'],'publisher_identity_source_sha256':identity['source_sha256'],'sitemap_urls_verified':upgrade['sitemap_urls'],'publication_manifest_sha256':upgrade['publication_manifest_sha256'],'named_instrument_routes_verified':30456,'current_indexable_lanes_verified':seo['current_lane_urls'],'sitemap_includes_all_current_instruments_excludes_retired_lanes':True,'all_instrument_notes_source_validated':30456,'instrument_note_categories_verified':18,'numerical_lesson_urls_checked':len(note_paths),'sitewide_readability_assets_verified':True,'urls_checked':len(tests),'detail_samples':len(chosen),'all_current_lanes_checked':len(lane_records)==taxonomy['lane_pages'],'all_retired_urls_gone_checked':len(taxonomy['redirects'])==262,'sample_charts_match_original':True,'crypto_and_unselected_404':True,'all_230_remaining_pages_themed':True}

def verify_ready(base,records,production=False):
 # Bounded retries only for propagation of our newly deployed assets.
 for attempt in range(12):
  try:return verify(base,records,production)
  except AssertionError as ex:
   # Inspect the actual HTTP status, not digits inside an instrument ID.
   # /equi-000403/ returning 404 is not an HTTP 403 access rejection.
   detail=ex.args[0] if ex.args else None
   access_or_rate_limit=isinstance(detail,tuple) and len(detail)>1 and detail[1] in (403,429)
   if access_or_rate_limit or attempt==11:raise
   record('WAITING_FOR_DEPLOYMENT_PROPAGATION',attempt=attempt+1,detail=str(ex)[:250])
   time.sleep(15)

def main():
 assert TOKEN and re.fullmatch('[a-fA-F0-9]{32}',ACCOUNT),'Required GitHub secrets missing or Account ID malformed'
 STATE['validation']=prepare();subprocess.run([sys.executable,'tools/test_meaningful_taxonomy.py'],cwd=ROOT,check=True);subprocess.run([sys.executable,'tools/test_lane_learning.py'],cwd=ROOT,check=True);subprocess.run([sys.executable,'tools/test_all_instrument_numerical_notes.py','--static-only'],cwd=ROOT,check=True);STATE['taxonomy_validation']=json.loads((OUT/'meaningful-taxonomy-test-validation.json').read_text());subprocess.run(['node','tools/test_selected_router.mjs'],cwd=ROOT,check=True);records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];record('POPULATED_RELEASE_VALIDATED')
 # Apply authorised index/canonical metadata only after immutable content checks.
 from sitemap_publication import apply as apply_sitemap_publication
 STATE['sitemap_publication']=apply_sitemap_publication(OUT);record('CURRENT_ONLY_SITEMAP_PREPARED')
 from site_discovery_upgrade import apply as apply_discovery_upgrade
 upgrade=apply_discovery_upgrade(OUT)
 from publisher_identity_expansion import apply as apply_publisher_identity
 identity=apply_publisher_identity(OUT);STATE['publisher_identity_expansion']={k:identity[k]for k in ['paths','source_sha256','all_non_identity_markup_and_financial_values_preserved','ca_aspirant_not_qualified']}
 upgrade=json.loads((OUT/'site-discovery-upgrade-validation.json').read_text());STATE['discovery_upgrade']={k:upgrade[k]for k in ['instrument_pages','main_pages','sitemap_urls','publication_manifest_sha256','sitemap_index_sha256']}
 subprocess.run([sys.executable,'tools/test_site_discovery_upgrade.py','--out',str(OUT)],cwd=ROOT,check=True);record('FULL_DISCOVERY_AND_READABLE_ROUTES_VALIDATED')
 p=project();prod_branch=p.get('production_branch') or 'main';assert prod_branch=='main','Unexpected Pages production branch'
 domains=p.get('domains',[]);assert 'scalaryield.com' in domains,'Expected hostname is not attached to this Pages project'
 previous=(p.get('canonical_deployment') or {}).get('id');STATE['previous_production_deployment_id']=previous
 STATE['pages_project']=PROJECT;STATE['pages_domains']=domains
 # The API token must be limited to the existing instrument Workers; never edit base Worker or third Worker.
 backups={};changed=[];source_original=None;removed_routes=[];production_attempted=False
 try:
  for w in (1,2):
   name=f'scalaryield-instruments-{w}';settings=api(f'/accounts/{ACCOUNT}/workers/scripts/{name}/settings')
   assert not [x for x in settings.get('bindings',[]) if x.get('name')!='ASSETS'],f'{name} has existing non-asset bindings; explicit merge required'
   deployments=api(f'/accounts/{ACCOUNT}/workers/scripts/{name}/deployments')
   values=deployments.get('deployments',[]) if isinstance(deployments,dict) else deployments
   if values:
    versions=values[0].get('versions',[])
    assert len(versions)==1 and versions[0].get('percentage',100)==100,'Existing split deployment needs explicit preservation'
    backups[w]=versions[0]['version_id']
   else:raise RuntimeError(name+' has no rollback version; stopping before deployment')
  # Detect zone routes that would bypass Pages; only known instrument-only routes can be changed.
  zones=api('/zones?name=scalaryield.com&account.id='+ACCOUNT);assert len(zones)==1,'Expected one exact domain zone';zone=zones[0]['id'];routes=api(f'/zones/{zone}/workers/routes');conflicts=[]
  for route in routes:
   pattern=route.get('pattern','');plain=re.sub(r'^https?://','',pattern)
   if any(fnmatch.fnmatchcase('scalaryield.com'+r['path'],plain) for r in records[:1]+[next(x for x in records if 'id' not in x)]):
    pathpart=plain.partition('/')[2]
    assert route.get('script') in {'scalaryield-instruments-1','scalaryield-instruments-2','scalaryield-instruments-3'} and (pathpart.startswith('instruments/') or pathpart.startswith('lanes/')),'A broader production route intercepts Pages; stopping for safe integration'
    conflicts.append(route)
  record('HOSTING_ACCESS_AND_EXISTING_TARGETS_VERIFIED')
  for w in (1,2):
   wrangler('deploy','--config',str(OUT/f'details-{w}/wrangler.jsonc'));changed.append(w);record('DETAIL_WORKER_DEPLOYED',worker=w)
  # Explicit config supplies the two service bindings without touching the main base Worker.
  preview_branch='selected-staging-'+os.environ.get('GITHUB_RUN_ID','manual')
  wrangler('pages','deploy',str(OUT/'main'),'--project-name',PROJECT,'--branch',preview_branch,'--commit-dirty=true',cwd=OUT/'pages')
  deployments=api(f'/accounts/{ACCOUNT}/pages/projects/{PROJECT}/deployments?per_page=20');candidates=[d for d in deployments if d.get('deployment_trigger',{}).get('metadata',{}).get('branch')==preview_branch]
  assert candidates,'Preview deployment not returned by Pages';preview=candidates[0]['url'];STATE['preview_url']=preview
  STATE['preview_verification']=verify_ready(preview,records);record('STAGING_VERIFIED')
  # Replace native Git auto-builds with this ordered workflow. Otherwise a later
  # source-only Git build would erase the generated lanes and service router.
  fresh=project();source=fresh.get('source')
  if source:
   source_original=json.loads(json.dumps(source));new=json.loads(json.dumps(source));new.setdefault('config',{})['production_deployments_enabled']=False;new['config']['preview_deployment_setting']='none'
   api(f'/accounts/{ACCOUNT}/pages/projects/{PROJECT}','PATCH',{'source':new})
   check=project().get('source',{}).get('config',{});assert check.get('production_deployments_enabled') is False,'Native auto-build disable not confirmed'
   record('ORDERED_WORKFLOW_REPLACES_NATIVE_GIT_AUTO_BUILDS')
  for route in conflicts:
   api(f'/zones/{zone}/workers/routes/{route["id"]}','DELETE');removed_routes.append(route)
  production_attempted=True
  wrangler('pages','deploy',str(OUT/'main'),'--project-name',PROJECT,'--branch',prod_branch,'--commit-dirty=true',cwd=OUT/'pages')
  STATE['production_deployed']=True;record('PAGES_PRODUCTION_DEPLOYED')
  STATE['production_verification']=verify_ready('https://scalaryield.com',records,True);STATE['production_verified']=True;STATE['production_url']='https://scalaryield.com/market/';STATE['status']='SUCCESS';record('PRODUCTION_VERIFIED')
 except Exception:
  rollback=[]
  if production_attempted and previous:
   try:api(f'/accounts/{ACCOUNT}/pages/projects/{PROJECT}/deployments/{previous}/rollback','POST',{});rollback.append('Pages restored');STATE['production_rolled_back']=True
   except Exception as ex:rollback.append('Pages rollback needs attention: '+str(ex)[:300])
  for route in removed_routes:
   try:api(f'/zones/{zone}/workers/routes','POST',{'pattern':route['pattern'],'script':route.get('script')});rollback.append('Previous route restored')
   except Exception as ex:rollback.append('Route restore needs attention: '+str(ex)[:300])
  if source_original:
   try:api(f'/accounts/{ACCOUNT}/pages/projects/{PROJECT}','PATCH',{'source':source_original});rollback.append('Native build settings restored')
   except Exception as ex:rollback.append('Build settings restore needs attention: '+str(ex)[:300])
  for w in reversed(changed):
   try:wrangler('rollback',backups[w],'--config',str(OUT/f'details-{w}/wrangler.jsonc'),'--yes','--message','Automatic rollback after selected release failed');rollback.append('Worker '+str(w)+' restored')
   except Exception as ex:rollback.append('Worker rollback needs attention: '+str(ex)[:300])
  STATE['rollback']=rollback;raise
if __name__=='__main__':
 try:main()
 except Exception as ex:
  STATE['status']='FAILED';STATE['error']=str(ex).replace(TOKEN,'[REDACTED]') if TOKEN else str(ex);record('DEPLOYMENT_STOPPED');print(STATE['error'],file=sys.stderr);sys.exit(1)
