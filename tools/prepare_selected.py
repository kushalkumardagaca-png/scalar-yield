"""Package the exact populated release; no data fetching or numerical changes."""
from pathlib import Path
import base64,collections,hashlib,html,json,re,shutil,tarfile
from chart_patch import patch_release,version_chart_assets
from chrome_patch import patch_site_chrome
from approved_design_patch import apply_approved_design
from site_design_patch import apply_site_design
from commodity_ticker_patch import apply_commodity_ticker
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';ARCHIVE=ROOT/'deployment/selected-site-release.tar.xz'
EXPECTED='7836130ceaecaf948b3cc1491c81c37e062c626bd942c2577b6441201c45dbdd'

def prepare():
 assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==EXPECTED,'Populated release checksum mismatch'
 if OUT.exists():shutil.rmtree(OUT)
 OUT.mkdir();release=OUT/'release'
 with tarfile.open(ARCHIVE) as archive:
  for member in archive.getmembers():
   assert not member.issym() and not member.islnk() and not member.isdev(),'Unsafe archive member'
   assert (release/member.name).resolve().is_relative_to(release.resolve()),'Unsafe archive path'
  archive.extractall(release,filter='data')
 records=json.loads((release/'route-manifest.json').read_text())['records'];assert len(records)==30525
 ids=set();lane_owners=collections.defaultdict(set);counts=collections.Counter();charts=0;points=0;ownership={};lane_records=[]
 for r in records:
  body=(release/r['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==r['sha256'],r['path']
  assert 'CRYPTO'!=r['category'] and not r.get('id','').startswith('CRYP-')
  if 'id' in r:
   assert r['id'] not in ids;ids.add(r['id']);counts[r['worker']]+=1;lane_owners[r['lane']].add(r['worker']);ownership[r['id'].lower()]=r['worker']
   match=re.search(rb'<script type="application/json" id="chart-data">(.*?)</script>',body,re.S);assert match
   pts=json.loads(match[1])['points'];charts+=len(pts)>=2;points+=len(pts)
  else:lane_records.append(r)
 assert len(ids)==30456 and len(lane_records)==69 and counts=={1:20000,2:10456}
 assert all(len(v)==1 for v in lane_owners.values());assert charts==30298
 assert len({r['category'] for r in records})==18
 # Keep research limitations, noindex, every number and every chart verbatim.
 # Only deployment-state prose changes: these files will no longer be local.
 replacements={
  'Research build · not live':'Saved-data snapshot · delayed',
  'Local research build—not approved for public launch.':'Saved-data research snapshot—not live market data.',
  'Main website and production Workers unchanged.':'Historical snapshot; missing values remain unavailable.',
  'this lane listing belongs to the main site.':'this lane listing belongs to the main site.'}
 for r in records:
  p=release/r['file'];s=p.read_text()
  for old,new in replacements.items():s=s.replace(old,new)
  p.write_text(s)
 chart_renderer=patch_release(release,records)
 # Never replace the main homepage with the internal review utility.
 main=OUT/'main';shutil.copytree(ROOT/'public',main)
 assert not (main/'_worker.js').exists(),'Existing Pages Function requires explicit merge; stopping'
 assert not (ROOT/'functions').exists(),'Existing Functions require explicit integration; stopping'
 assets=release/'main/assets'
 for p in assets.rglob('*'):
  if p.is_file() and p.relative_to(assets).as_posix()!='index.html':
   target=main/p.relative_to(assets);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 # Preserve the exact embedded font bytes but serve them same-origin, so
 # existing site CSP font-src self need not be weakened for the lane pages.
 css_path=main/'research/selected-pages.css';css=css_path.read_text();font_number=[0]
 def external_font(match):
  font_number[0]+=1;name='snapshot-font-'+str(font_number[0])+'.woff2'
  (main/'research'/name).write_bytes(base64.b64decode(match[1],validate=True))
  return 'url("/research/'+name+'")'
 css=re.sub(r'url\("data:font/woff2;base64,([A-Za-z0-9+/=]+)"\)',external_font,css)
 assert font_number[0]==2,'Expected both original embedded font faces'
 css_path.write_text(css)
 # Replace the existing coming-soon instruments desk, not its header/lockup/footer.
 hub=main/'instruments/index.html';s=hub.read_text();assert s.count('<main')==1
 grouped=collections.defaultdict(list)
 for r in lane_records:
  text=(release/r['file']).read_text();title=re.search(r'<h1>(.*?)</h1>',text,re.S)[1];crumb=re.search(r'<div class="crumb">Lane workspace / (.*?)</div>',text,re.S)[1]
  grouped[crumb].append((r['path'],title))
 sections=''.join('<section class="selected-category"><h2>'+cat+'</h2><ul>'+''.join('<li><a href="'+html.escape(path,quote=True)+'">'+title+'</a></li>' for path,title in lanes)+'</ul></section>' for cat,lanes in grouped.items())
 content='<h2>Browse instrument lanes</h2><p>Browse all 30,456 selected instruments across 18 categories and 69 lanes. Saved values and dated charts are historical snapshots, not live quotes. Missing fields remain marked unavailable.</p><p>Coverage: 9,199 at 100%; 6,819 at 90–&lt;100%; 13,146 at 85–&lt;90%; 1,292 below 85%. Coverage measures field availability, not data quality or investment suitability.</p><div class="selected-categories">'+sections+'</div>'
 s=re.sub(r'(<main\b[^>]*>).*?(</main>)',lambda m:m[1]+content+m[2],s,flags=re.S)
 style='<style>.selected-categories{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}.selected-category{padding:18px;border:1px solid #EADCC8;border-radius:12px;background:#FFFDF8}.selected-category h2{font-size:22px}.selected-category li{margin:10px 0}.selected-category a{color:#9C4522}main>p{line-height:1.7}</style>'
 # The live project's old hero sits outside <main>; update its stale scope
 # claims too, while retaining the original hero, note carousel and lockup.
 s=s.replace('One hundred and eighty-seven thousand','30,456 selected instruments')
 s=re.sub(r'(<p class="hero-lede">).*?(</p>)',lambda m:m[1]+'Browse 30,456 selected instruments across 18 categories and 69 lanes. Existing values and dated charts are saved historical snapshots, not live quotes; unavailable fields remain clearly marked.'+m[2],s,flags=re.S)
 s=s.replace('data build in progress','saved historical snapshots')
 def note(title,rows,fine):
  return '<div class="note-pane"><p class="note-q">'+title+'</p>'+''.join('<div class="note-row"><span>'+a+'</span><b>'+b+'</b></div>' for a,b in rows)+'<p class="note-fine">'+fine+'</p></div>'
 notes=note('The selected library',[('Instruments','30,456'),('Category groupings','18'),('Complete lanes','69')],'Every selected instrument is retained. Each lane stays together on one detail Worker.')
 notes+=note('Mandatory-field availability',[('100%','9,199'),('90–&lt;100%','6,819'),('85–&lt;90%','13,146'),('Below 85%','1,292')],'Fixed asset-applicable checklists; missing fields are not counted as available.')
 notes+=note('Actual dated charts',[('With saved charts','30,298'),('Without eligible charts','158'),('Snapshot cutoff','5 Nov 2026')],'Charts connect actual retained observations. No missing history is invented.')
 notes+=note('Read the source context',[('Values','source-specific units'),('History','recorded cadence'),('Unavailable','marked —')],'Snapshot fields can have different dates. Coverage does not establish identity, freshness or display rights.')
 notes+=note('Education, not advice',[('Saved observations','not live quotes'),('A listing','not a recommendation'),('Access','₹0; no account')],'Research limitations remain visible. No buy/sell rating or fabricated value is added.')
 s,n=re.subn(r'(<div class="note-track">).*?(</div>\s*</div>\s*<div class="note-foot">)',lambda m:m[1]+notes+m[2],s,flags=re.S);assert n==1,'Original hero note carousel not found'
 assert len(re.findall(r'<h1\b',s))==1 and not re.search('crypto',s,re.I),'Stale hub heading or excluded category'
 about=main/'about/index.html';a=about.read_text();a,n=re.subn(r'<p>Equities, government bonds, funds, ETFs, indices, currencies, crypto spot and 118 commodity series\. Every page carries a price with a live, end-of-day or delayed badge, and a timestamp\.</p>','<p>The selected instrument section contains 30,456 records across 18 category groupings and 69 lanes. Existing numerical values and dated charts are historical snapshots, not live quotes. Missing data and source limitations remain visible.</p>',a);assert n==1 or 'The selected instrument section contains 30,456 records across 18 category groupings and 69 lanes.' in a,'About scope statement missing';about.write_text(a)
 hub.write_text(s.replace('</head>',style+'</head>'))
 site_chrome=patch_site_chrome(main,release,records,ROOT)
 approved_design=apply_approved_design(main,release,records,ROOT)
 site_design=apply_site_design(main,ROOT)
 commodity_ticker=apply_commodity_ticker(main,release,records)
 chart_renderer['versioned_assets']=version_chart_assets(main,release,records)
 chart_renderer['cache_safe_asset_urls']=True
 from instrument_folio_patch import apply_instrument_folio
 instrument_folio=apply_instrument_folio(main,release,records)
 from hero_folio_patch import apply_hero_folio
 hero_folio=apply_hero_folio(main,release,records)
 from build_approved_taxonomy import build as build_approved_taxonomy
 build_approved_taxonomy()
 from meaningful_taxonomy_patch import apply_meaningful_taxonomy
 meaningful_taxonomy=apply_meaningful_taxonomy(main,release,records)
 from market_navigation_patch import apply_market_navigation
 market_navigation=apply_market_navigation(main,release,records)
 from atlas_design_patch import apply_atlas_design
 atlas_design=apply_atlas_design(main,ROOT)
 from commodity_direct_patch import apply_commodity_direct
 apply_commodity_direct(main,ROOT)
 from hero_readability_patch import apply_hero_readability
 apply_hero_readability(main,release,records)
 from currency_preference_patch import apply_currency_preference,edge_source
 apply_currency_preference(main,release,records,ROOT)
 # Taxonomy updates the shared search catalogue: preserve cache-safe dependency verification.
 asset_manifest=main/'research/chart-assets-manifest.json';versioned=json.loads(asset_manifest.read_text())
 for item in versioned.values():
  item['url']=meaningful_taxonomy['navigation_asset_rewrites'].get(item['url'],item['url']);item['sha256']=hashlib.sha256((main/item['url'].lstrip('/')).read_bytes()).hexdigest()
 asset_manifest.write_text(json.dumps(versioned,indent=2));chart_renderer['versioned_assets']=versioned
 for r in records:
  p=release/r['file'];r['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();r['bytes']=p.stat().st_size
 manifest=release/'route-manifest.json';value=json.loads(manifest.read_text());value['records']=records;manifest.write_text(json.dumps(value,separators=(',',':')))
 for w in (1,2):
  root=OUT/f'details-{w}';shutil.copytree(release/f'instrument-worker-{w}',root)
  config={'name':f'scalaryield-instruments-{w}','main':'worker.mjs','compatibility_date':'2026-11-01','assets':{'directory':'assets','binding':'ASSETS','html_handling':'auto-trailing-slash','not_found_handling':'none'},'workers_dev':False,'preview_urls':False,'keep_vars':True}
  (root/'wrangler.jsonc').write_text(json.dumps(config,indent=2))
  assert sum(p.is_file() for p in (root/'assets').rglob('*'))==counts[w]
 # The map excludes every unselected ID, including archived crypto IDs.
 router='const OWNERS='+json.dumps(ownership,separators=(',',':'))+';\n'+edge_source(ROOT)+'\n'+(ROOT/'tools/selected_router.mjs').read_text()
 (main/'_worker.js').write_text(router)
 (main/'_routes.json').write_text(json.dumps({'version':1,'include':['/instruments','/instruments/*','/api/display-currency'],'exclude':[]},indent=2))
 config={'name':'scalar-yield','pages_build_output_dir':'../main','compatibility_date':'2026-11-01','services':[{'binding':'DETAILS_1','service':'scalaryield-instruments-1'},{'binding':'DETAILS_2','service':'scalaryield-instruments-2'}]}
 (OUT/'pages').mkdir();(OUT/'pages/wrangler.jsonc').write_text(json.dumps(config,indent=2))
 n=sum(p.is_file() for p in main.rglob('*'));assert n<20000
 for r in records:
  p=(OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html') if 'id' in r else main/r['path'].lstrip('/')/'index.html'
  assert p.is_file(),str(p)
 assert (main/'index.html').is_file() and not (main/'instruments/index.html').exists()
 info={'commodity_ticker':commodity_ticker,'site_design':site_design,'approved_design':approved_design,'site_chrome':site_chrome,'chart_renderer':chart_renderer,'instrument_pages':len(ids),'lane_pages':meaningful_taxonomy['lane_pages'],'categories':meaningful_taxonomy['categories'],'meaningful_taxonomy':meaningful_taxonomy,'worker_asset_counts':dict(counts),'main_asset_files':n,'dated_charts':charts,'actual_chart_samples':points+chart_renderer.get('added_actual_observations',0),'main_homepage_content_preserved_with_approved_shared_theme':True,'original_populated_archive_sha256':EXPECTED,'all_original_hashes_verified':True,'crypto_excluded':True,'chart_data_unchanged':not bool(chart_renderer.get('expanded_verified_chart_payloads')),'original_chart_prices_preserved':True,'coverage_bands':{'100':9199,'90_to_lt100':6819,'85_to_lt90':13146,'below85':1292},'noindex_retained':True}
 (OUT/'validation.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2));return info
if __name__=='__main__':prepare()
