"""Replace arbitrary browsing batches with evidence-backed, actual instrument memberships.
The original quote/fact/chart/calculator payloads and detail URL/Worker ownership are immutable.
Applied after the legacy financial renderer, before the shared Market dependencies and Worker copies.
"""
from pathlib import Path
import collections,csv,gzip,hashlib,html,json,re,shutil
from hero_folio_patch import MARK,WATERMARK
from taxonomy_lessons import apply as apply_lesson
from market_navigation_patch import strip_market,OLD
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'tools/taxonomy-data'
def e(v):return html.escape(str(v),quote=True)
def plain(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def j(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load():return json.loads(gzip.decompress((DATA/'meaningful-taxonomy.json.gz').read_bytes()))
def payload(s,id):return json.loads(re.search(r'<script type="application/json" id="'+re.escape(id)+r'">(.*?)</script>',s,re.S)[1])
def set_payload(s,id,v):return re.sub(r'(<script type="application/json" id="'+re.escape(id)+r'">).*?(</script>)',lambda m:m[1]+j(v)+m[2],s,flags=re.S)
def set_title(s,title,path):
 s=re.sub(r'<title>.*?</title>','<title>'+e(title)+' · Scalar Yield</title>',s,flags=re.S)
 s=re.sub(r'(<link[^>]*rel="canonical"[^>]*href=")[^"]*(")',lambda m:m[1]+'https://scalaryield.com'+path+m[2],s)
 s=re.sub(r'(<meta[^>]*property="og:title"[^>]*content=")[^"]*(")',lambda m:m[1]+e(title)+m[2],s)
 s=re.sub(r'(<meta[^>]*property="og:url"[^>]*content=")[^"]*(")',lambda m:m[1]+'https://scalaryield.com'+path+m[2],s)
 return s

def initial_detail(s,id):
 matches=list(re.finditer(r'<(?:div|article)\b[^>]*class="[^"]*\bfact\b[^"]*"[^>]*data-field-label="([^"]+)"[^>]*>',s));facts=[]
 for index,m in enumerate(matches):
  end=matches[index+1].start() if index+1<len(matches) else s.index('</section>',m.end());block=s[m.end():end];b=re.search(r'<b\b[^>]*>(.*?)</b>',block,re.S);unit=re.search(r'<small class="cv-unit">(.*?)</small>',block,re.S);raw=re.search(r'data-raw-value="([^"]*)"',block);mini=re.search(r'<svg\b.*?</svg>',block,re.S)
  facts.append({'label':html.unescape(m[1]),'value':plain(b[1]),'unit':plain(unit[1]) if unit else '', 'raw':html.unescape(raw[1]) if raw else '', 'mini':mini[0] if mini else ''})
 stats=[]
 for block in re.findall(r'<article class="ip-summary-card stat">(.*?)</article>',s,re.S):
  mini=re.search(r'<svg\b.*?</svg>',block,re.S);stats.append({'label':plain(re.search(r'<span>(.*?)</span>',block,re.S)[1]),'value':plain(re.search(r'<b>(.*?)</b>',block,re.S)[1]),'unit':plain(re.search(r'<small>(.*?)</small>',block,re.S)[1]),'mini':mini[0] if mini else ''})
 chart=payload(s,'chart-data');chart['id']=id;assert facts and len(stats)==6,(id,len(facts),len(stats));return {'facts':facts,'stats':stats,'chart':chart}

def row_html(row,index):
 cells=['<td>'+str(index)+'</td>','<td class="lp-fund"><a href="'+e(row['url'])+'" target="_blank" rel="noopener">'+e(row['name'])+'</a><small>'+e(row['identifier'])+'</small></td>','<td>'+e(row['reference'])+'<small>'+e(row['unit'])+'</small></td>']+['<td>'+e(row[k])+'</td>' for k in ['m1','m12','sma','rsi','availability']]
 return '<tr tabindex="0" data-id="'+e(row['id'])+'" aria-selected="false" aria-controls="lane-selected-data">'+''.join(cells)+'</tr>'
def related(row,assignment):
 history=row.get('spark',[]);return {'id':row['id'],'name':row['name'],'symbol':row['identifier'],'kind':assignment['category'],'currency':row['unit'],'unit':row['unit'],'asof':row['date'],'category':assignment['category'],'lane':assignment['lane'],'url':row['url'],'price':history[-1][1] if history else None,'previous':history[-2][1] if len(history)>1 else None,'previous_asof':history[-2][0] if len(history)>1 else None,'history':history,'history_label':'Actual saved observations; source cadence varies','exchange':'Saved source record','asset_family':assignment['category'],'mode':'saved','source':'Retained instrument observations'}

def hero(title,category,description,basis,unverified=False,category_page=False):
 note='Classification still unresolved.' if unverified else 'A reason to belong together.'
 return '<section class="lp-hero hf-hero hf-direct" data-hero-folio="folio-2026" data-hero-family="taxonomy-'+e(category['id'])+'"><div class="lp-hero-copy hf-copy">'+MARK+'<p class="lp-kicker" id="lp-hero-kicker">'+e(category['name'].upper())+' / '+('BROWSE CATEGORY' if category_page else 'CLASSIFIED INSTRUMENTS')+'</p><h1>'+e(title)+'</h1><p class="lp-lede">'+e(description)+'</p><div class="lp-hero-actions"><a class="lp-button" href="#directory">'+('Explore the lanes' if category_page else 'Browse instruments')+' <span>↓</span></a><span class="lp-snapshot-note">Saved observations<br><small>Not live quotes or recommendations.</small></span></div></div><aside class="lp-growth-note hf-note">'+WATERMARK+'<p class="lp-note-kicker">THE CLASSIFICATION NOTE</p><h2>'+e(note)+'</h2><p>'+e('About '+title+'. '+basis)+'</p><p class="lp-fine">'+('No sector or mandate has been invented for these records. Confirm identity and classification before drawing conclusions.' if unverified else 'Classification describes the source grouping, not suitability, guaranteed returns, current holdings or live listing status.')+'</p></aside></section>'

def apply_meaningful_taxonomy(main,release,records):
 data=load();assign=data['assignments'];categories={c['id']:c for c in data['categories']};lanes={l['id']:l for c in data['categories'] for l in c['lanes']};byid={r['id']:r for r in records if 'id'in r};old_lanes=[r.copy() for r in records if 'id'not in r];assert set(assign)==set(byid) and len(assign)==30456
 # The existing build is the approved financial-data source, never an external price feed.
 templates={};rowmap={};old_category={};old_names={};old_paths={}
 for r in old_lanes:
  s=(main/r['path'].lstrip('/')/'index.html').read_text();templates.setdefault(r['category'],s);rows=payload(s,'lp-records')
  for row in rows:assert row['id']not in rowmap;rowmap[row['id']]=row
  members=[x['id'] for x in rows];parents={assign[x]['category'] for x in members};parent=next(iter(parents)) if len(parents)==1 else None;old_category[r['category']]=parent;old_paths[r['path']]=categories[parent]['path'] if parent else '/market/';old_names[r['path']]=plain(re.search(r'<title>(.*?)</title>',s,re.S)[1]).removesuffix(' · Scalar Yield')
 assert set(rowmap)==set(assign)
 old_paths.update(data.get('prior_taxonomy_redirects',{}))
 shell=next(iter(templates.values()));source_hashes={};source_payloads={};financial_fields=0;observations=0
 for id,r in byid.items():
  p=release/r['file'];s=p.read_text();source_hashes[id]=hashlib.sha256(s.encode()).hexdigest();source_payloads[id]={'financial_body':hashlib.sha256(re.search(r'<div class="sy-data-body".*?(?=<section class="ip-workshop)',s,re.S)[0].encode()).hexdigest(),'chart':hashlib.sha256(j(payload(s,'chart-data')).encode()).hexdigest(),'calculator':hashlib.sha256(j(payload(s,'instrument-folio-config')).encode()).hexdigest()};financial_fields+=len(re.findall(r'data-field-label=',s));observations+=len(payload(s,'chart-data')['points'])
 # Clear previous menu dependencies and restore the same trigger for one cache-safe rebuild.
 previous=main.parent/'market-navigation-validation.json'
 if previous.exists():
  for url in json.loads(previous.read_text())['assets']:
   p=main/url.lstrip('/')
   if p.exists():p.unlink()
 for p in list(main.rglob('*.html'))+[release/r['file'] for r in byid.values()]:
  s=p.read_text();p.write_text(strip_market(s))
 css=(DATA/'layout.css').read_text();asset='/assets/meaningful-taxonomy.'+hashlib.sha256(css.encode()).hexdigest()[:12]+'.css';(main/asset.lstrip('/')).write_text(css)
 def deps(s):return s.replace('</head>','<link rel="stylesheet" href="'+asset+'" data-meaningful-taxonomy="true"></head>',1)
 # One compiled substitution, rather than rescanning every large instrument page once per retired URL.
 retired_pattern='|'.join(re.escape(path) for path in sorted(old_paths,key=len,reverse=True))
 link_pattern=re.compile(r'(?P<quote>["\'])(?P<url>'+retired_pattern+r')(?P=quote)|https://scalaryield\.com(?P<absolute>'+retired_pattern+r')')
 def old_links(s):
  def replacement(m):
   if m['absolute']:return 'https://scalaryield.com'+old_paths[m['absolute']]
   return m['quote']+old_paths[m['url']]+m['quote']
  return link_pattern.sub(replacement,s)
 # Category pages are genuine landing pages; instructional category guides remain intact.
 category_urls=[]
 for cat in categories.values():
  cards=''.join('<a class="tx-lane-card'+(' tx-unverified' if l['unverified'] else '')+'" href="'+e(l['path'])+'"><h3>'+e(l['name'])+'</h3><span>Explore lane ↗</span><p>'+('Classification requires verification.' if l['unverified'] else 'Browse the full source-backed group.')+'</p></a>' for l in cat['lanes'])
  content='<main id="main" class="lp-main tx-category" data-taxonomy-category="'+cat['id']+'"><div class="lp-crumb"><a href="/">Home</a><span>／</span><a href="/market/">Market</a><span>／</span><b>'+e(cat['name'])+'</b></div>'+hero(cat['name'],cat,cat['description'],cat['basis'],category_page=True)+'<section class="tx-directory" id="directory"><p class="lp-kicker">BROWSE BY A MEANINGFUL BASIS</p><h2>Choose a lane.</h2><p>'+e(cat['basis'])+'</p><div class="tx-lane-grid">'+cards+'</div></section><section class="tx-method"><h2>How this category is organised</h2><p>'+e(cat['description'])+'</p><p>Every retained instrument belongs to exactly one browsing lane. Original security type, plan/option, units, dates, financial fields and instrument URLs are preserved. Lane sizes follow the classification; they are not balanced into batches.</p><p><a href="/market/methodology/">Read the classification methodology and limitations</a></p></section></main>'
  s=re.sub(r'<main\b.*?</main>',lambda m:content,shell,count=1,flags=re.S);s=re.sub(r'<script type="application/json" id="lp-[^"]+">.*?</script>','',s,flags=re.S);s=re.sub(r'<script\b[^>]*data-lane-folio="true"[^>]*></script>','',s);s=set_title(strip_market(s),cat['name'],cat['path']);s=deps(s);p=main/cat['path'].lstrip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);category_urls.append(cat['path'])
 # Methodology and browse-all entry point reuse the light category chrome, not the deleted instruments hub.
 cat=next(iter(categories.values()));entry=(main/cat['path'].lstrip('/')/'index.html').read_text()
 market_cards=''.join('<a class="tx-lane-card" href="'+e(c['path'])+'"><h2>'+e(c['name'])+'</h2><p>'+e(c['description'])+'</p></a>' for c in categories.values())
 method='<main id="main" class="lp-main tx-category"><section class="tx-directory"><h1>Classification methodology</h1><p>This is an evidence-backed browsing taxonomy, not a recommendation, a ranking, or independent verification of current issuer activity and fund holdings.</p><h2>Rules by asset family</h2>'+''.join('<h3>'+e(c['name'])+'</h3><p>'+e(c['basis'])+'</p>' for c in categories.values())+'<h2>Evidence and unresolved records</h2><ul>'+''.join('<li>'+e(x)+'</li>' for x in data['limitations'])+'</ul><p>FinanceDatabase classifications are matched by listing symbol plus corroborating issuer/fund identity. The open-source reference is attributed to Jeroen Bouma under the MIT licence. Mutual-fund categories use the AMFI scheme code and corroborating scheme name. No prices are imported from these reference datasets.</p><p><a href="https://github.com/JerBouma/FinanceDatabase">FinanceDatabase</a> · <a href="https://portal.amfiindia.com/spages/NAVAll.txt">AMFI classification source</a> · <a href="/market/classification-register.csv">Download all instrument assignments and evidence</a></p><p>Legacy alphabetical batches have been retired. Old lane URLs redirect to the matching category only when all their records share that category; mixed groups redirect to the Market directory.</p><p><a href="/market/">Browse all categories</a></p></section></main>'
 for path,title,content in [('/market/','Market','<main id="main" class="lp-main tx-category"><section class="tx-directory"><h1>Browse the market.</h1><p>Real groupings, not alphabetical batches. Choose one of the 18 categories, then a lane based on industry, mandate, scheme structure, currency region or classification-review scope.</p><div class="tx-lane-grid">'+market_cards+'</div><p><a href="/market/methodology/">Classification methodology</a></p></section></main>'),('/market/methodology/','Classification methodology',method)]:
  content=content.replace('<section class="tx-directory">',hero(title,{'id':'market','name':'Market'},'Understand the classification before comparing saved observations.','Source-backed browsing groups are not investment recommendations, rankings or current-holdings verification.')+'<section class="tx-directory">',1)
  content=re.sub(r'<section class="tx-directory"><h1>.*?</h1>','<section class="tx-directory"><h2>'+e(title)+'</h2>',content,count=1,flags=re.S)
  s=re.sub(r'<main\b.*?</main>',lambda m:content,entry,count=1,flags=re.S);s=set_title(s,title,path);p=main/path.lstrip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
 # Every new lane contains its actual members, not a relabelled old batch.
 new_lane_records=[];lane_results=[]
 for lid,lane in lanes.items():
  cat=categories[lane['category']];members=lane['members'];source_cat=collections.Counter(byid[id]['category'] for id in members).most_common(1)[0][0];s=strip_market(templates[source_cat]);rows=[rowmap[id] for id in members];first=members[0]
  description=(f'{len(members):,} retained instruments grouped as {lane["name"]}. '+cat['description'])
  s=re.sub(r'<section class="lp-hero\b.*?</section>',lambda m:hero(lane['name'],cat,description,lane['basis'],bool(lane['unverified'])),s,count=1,flags=re.S)
  s=re.sub(r'<div class="lp-crumb">.*?</div>',lambda m:'<div class="lp-crumb"><a href="/">Home</a><span>／</span><a href="'+cat['path']+'">'+e(cat['name'])+'</a><span>／</span><b>'+e(lane['name'])+'</b></div>',s,count=1,flags=re.S)
  s=re.sub(r'(<p class="lp-directory-intro">).*?(</p>)',lambda m:m[1]+e(lane['basis'])+' '+('These records remain explicitly unresolved; no business activity or mandate is guessed.' if lane['unverified'] else 'Classifications are source-reported; verify current disclosures before comparing instruments.')+m[2],s,flags=re.S)
  # The register heading and search label must describe the new group, not a prior share class or fund plan.
  start=s.index('<section class="lp-directory');end=s.index('<div class="lp-register"',start);block=s[start:end];block=re.sub(r'<h2>.*?</h2>','<h2>'+e(lane['name'])+'.</h2>',block,count=1,flags=re.S);s=s[:start]+block+s[end:]
  s=re.sub(r'Search all [\d,]+ instruments','Search all '+f'{len(rows):,}'+' instruments',s)
  s=re.sub(r'(<tbody id="lane-rows">).*?(</tbody>)',lambda m:m[1]+''.join(row_html(row,i+1) for i,row in enumerate(rows))+m[2],s,count=1,flags=re.S)
  s=set_payload(s,'lp-records',rows);detail=initial_detail((release/byid[first]['file']).read_text(),first);s=set_payload(s,'lp-detail-payload',{first:detail})
  sample=[related(rowmap[id],assign[id]) for id in members if len(rowmap[id].get('spark',[]))>=2][:8];s=set_payload(s,'lp-similar-payload',sample)
  s=re.sub(r'(<p class="lp-similar-intro">).*?(</p>)',lambda m:m[1]+'Other instruments in this same classified lane. Not a recommendation, a return ranking, or a guarantee of comparable risk.'+m[2],s,flags=re.S)
  siblings=[l for l in cat['lanes'] if l['id']!=lid][:3];doors=''.join('<a class="tx-lane-card" href="'+e(l['path'])+'"><span class="lp-kicker">'+e(cat['name'])+'</span><h3>'+e(l['name'])+'</h3><p>Explore another classified lane.</p></a>' for l in siblings)
  s=re.sub(r'<section class="lp-related".*?</section>',lambda m:'<section class="lp-related"><div class="lp-section-top"><div><p class="lp-kicker">CONTINUE THROUGH '+e(cat['name'].upper())+'</p><h2>Other meaningful lanes.</h2></div><p>These groups follow the stated classification basis, not a performance ranking.</p></div><div class="tx-lane-grid">'+doors+'</div></section>',s,flags=re.S)
  s=re.sub(r'data-category-label="[^"]*"','data-category-label="'+e(cat['name'].upper())+'"',s,count=1);s=old_links(s);s=set_title(s,lane['name']+' — '+cat['name'],lane['path']);s=deps(s);s=apply_lesson(s,lane,cat)
  p=main/lane['path'].lstrip('/')/'index.html';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s);file='main/assets/'+lane['path'].lstrip('/')+'index.html';rp=release/file;rp.parent.mkdir(parents=True,exist_ok=True);rp.write_text(s)
  new_lane_records.append({'lane':lid,'category':cat['id'],'worker':'main','path':lane['path'],'file':file,'sha256':digest(rp),'bytes':rp.stat().st_size});lane_results.append({'path':lane['path'],'category':cat['id'],'lane':lid,'rows':len(rows),'first_id':first,'source_facts':len(detail['facts']),'source_points':len(detail['chart']['points'])})
 # Detail breadcrumbs and related navigation use the new membership, while financial content stays exact.
 financial_baseline={}
 for index,(id,r) in enumerate(byid.items()):
  p=release/r['file'];before=p.read_text();a=assign[id];cat=categories[a['category']];lane=lanes[a['lane']];crumb='<div class="ip-crumb"><a href="/">Home</a><span>／</span><a href="'+e(cat['path'])+'">'+e(cat['name'])+'</a><span>／</span><a href="'+e(lane['path'])+'">'+e(lane['name'])+'</a><span>／</span><b>'+e(a['symbol'])+'</b><span class="ip-draft-chip">SAVED RECORD · NOT LIVE</span></div>'
  after=re.sub(r'<div class="ip-crumb">.*?</div>',lambda m:crumb,before,count=1,flags=re.S)
  source=a['evidence'];url=source.get('url','');evidence='<a href="'+e(url)+'">Classification source</a>' if url else e(source.get('source','No corroborated classification source'))
  badge='<section class="tx-classification" data-taxonomy-id="'+id+'"><div><span>BROWSING CLASSIFICATION</span><h2><a href="'+e(lane['path'])+'">'+e(lane['name'])+'</a></h2><p>'+('Industry: '+e(a['industry'])+'. ' if a['industry'] else '')+('Classification requires verification. No sector or mandate is inferred.' if a['classification_status']=='unverified' else e(cat['basis']))+'</p></div><div>'+evidence+'<br><a href="/market/methodology/">Method & limitations</a></div></section>'
  pos=after.index('</section>',after.index('<section class="instrument-hero'))+len('</section>');after=after[:pos]+badge+after[pos:]
  others=[other for other in lane['members'] if other!=id][:6];cards=''.join('<a class="tx-related-record" href="'+e(byid[other]['path'])+'">'+e(assign[other]['name'])+'</a>' for other in others)
  shelf='<section class="ip-related"><div class="ip-section-head"><div><p class="ip-kicker">MORE IN THIS CLASSIFIED LANE</p><h2>'+e(lane['name'])+'</h2></div></div><p>Shared classification, not a performance or suitability comparison.</p><div class="tx-related-strip">'+cards+'</div></section>' if cards else ''
  after=re.sub(r'<section class="ip-related">.*?</section>',lambda m:shelf,after,count=1,flags=re.S);after=old_links(after);after=deps(after)
  # Prove all values, observations, calculators and the complete financial body survived exactly.
  protected=lambda s:re.search(r'<div class="sy-data-body".*?(?=<section class="ip-workshop|<section class="ip-hold|<section class="ip-section ip-workshop)',s,re.S)
  assert protected(before)[0]==protected(after)[0],(id,'financial-body')
  for pid in ['chart-data','instrument-folio-config']:assert payload(before,pid)==payload(after,pid),(id,pid)
  old_fields=re.findall(r'data-field-label="[^"]*".*?<b[^>]*data-raw-value="[^"]*"[^>]*>.*?</b>',before,re.S);new_fields=re.findall(r'data-field-label="[^"]*".*?<b[^>]*data-raw-value="[^"]*"[^>]*>.*?</b>',after,re.S);assert old_fields==new_fields,id
  p.write_text(after);r['source_category']=r['category'];r['browse_category']=a['category'];r['source_lane']=r['lane'];r['lane']=a['lane'];r['source_sha256']=r.get('source_sha256',r['sha256']);r['sha256']=digest(p);r['bytes']=p.stat().st_size;financial_baseline[id]=source_payloads[id]
  if (index+1)%5000==0:print('Meaningful taxonomy: instrument navigation',index+1,flush=True)
 # Retire old lane pages; do not fake a one-to-one redirect from a mixed old batch to one sector.
 redirects={old:new for old,new in old_paths.items() if old!=new}
 for old in redirects:
  p=main/old.lstrip('/')/'index.html'
  if p.exists():p.unlink()
  if p.parent.exists() and not any(p.parent.iterdir()):p.parent.rmdir()
 records[:]=list(byid.values())+new_lane_records
 # Search menus receive real category/lane titles, with immutable cache-safe script names.
 links=[[c['path'],c['name'],'Market categories'] for c in categories.values()]+[[l['path'],l['name'],categories[l['category']]['name']] for l in lanes.values()];asset_rewrites={}
 for p in list(main.rglob('*.js')):
  if p.name=='_worker.js':continue
  text=p.read_text();updated=re.sub(r'PAGES=PAGES\.concat\(\[.*?\]\);var ATLAS=\[\];',lambda m:'PAGES=PAGES.concat('+j(links)+');var ATLAS=[];',text,flags=re.S)
  updated=updated.replace("count+' of 69 lanes shown'","count+' of '+rows.length+' lanes shown'")
  if updated!=text:
   name='taxonomy-'+p.stem.split('.')[0]+'.'+hashlib.sha256(updated.encode()).hexdigest()[:12]+'.js';target=p.with_name(name);target.write_text(updated);asset_rewrites['/'+p.relative_to(main).as_posix()]='/'+target.relative_to(main).as_posix()
 # Homepage catalogue and filters must enumerate the new lanes, not redirecting old table rows.
 homepage=main/'index.html';s=homepage.read_text();s=re.sub(r'<select data-home-lane-category>.*?</select>','<select data-home-lane-category><option value="">All categories</option>'+''.join('<option value="'+c['id']+'">'+e(c['name'])+'</option>' for c in categories.values())+'</select>',s,flags=re.S)
 rows=''.join('<tr data-home-lane data-category="'+e(l['category'])+'"><td><a href="'+e(l['path'])+'">'+e(l['name'])+'</a></td><td><a href="'+e(categories[l['category']]['path'])+'">'+e(categories[l['category']]['name'])+'</a></td><td>'+f'{l["count"]:,}'+'</td><td><a href="'+e(l['path'])+'">Explore ↗</a></td></tr>' for c in categories.values() for l in c['lanes'])
 s=re.sub(r'(<table class="home-lane-table">.*?<tbody>).*?(</tbody>)',lambda m:m[1]+rows+m[2],s,count=1,flags=re.S);s=s.replace('<b>18</b><span>category groupings</span>','<b>'+str(len(categories))+'</b><span>category groupings</span>').replace('<b>69</b><span>existing lanes</span>','<b>'+str(len(lanes))+'</b><span>classified lanes</span>').replace('organised by its retained category and lane identities','organised by source-backed sectors, strategies, currency bases and commodity families');s=re.sub(r'\d+ of \d+ lanes shown',str(len(lanes))+' of '+str(len(lanes))+' classification lanes shown',s);homepage.write_text(s)
 for p in list(main.rglob('*.html'))+[release/r['file'] for r in byid.values()]+[release/r['file'] for r in new_lane_records]:
  s=p.read_text();s=old_links(s)
  for old,new in asset_rewrites.items():s=s.replace(old,new)
  for old,new in [('5 asset families','18 categories'),('69 lanes',str(len(lanes))+' classification lanes'),('69 complete lanes',str(len(lanes))+' classification lanes')]:s=s.replace(old,new)
  if p.is_relative_to(main) and 'class="ed-eyebrow"' in s and '/categories/' in '/'+p.relative_to(main).as_posix():
   # Educational guides stay educational; the new browse-all directory is a separate destination.
   s=s.replace('</main>','<p class="tx-guide-link"><a href="/market/">Browse actual classified instrument lanes</a></p></main>',1)
  p.write_text(s)
 # Synchronise release lane copies after all cross-site navigation rewrites.
 for r in new_lane_records:(release/r['file']).write_bytes((main/r['path'].lstrip('/')/'index.html').read_bytes())
 redirect_file=main/'_redirects';prior=redirect_file.read_text() if redirect_file.exists() else '';redirect_file.write_text(prior+'\n# Meaningful taxonomy: retired arbitrary batches\n'+''.join(alias+' '+new+' 301\n' for old,new in redirects.items() for alias in [old,old.rstrip('/'),old+'index.html']))
 # Downloadable audit register contains classifications/evidence only, never new market prices.
 fields=['instrument_id','instrument_name','symbol','asset_family','lane','lane_url','classification_status','method','source_url','source_name','source_sector','source_industry','source_category','original_record_category','original_lane']
 register=main/'market/classification-register.csv'
 with register.open('w',newline='') as f:
  writer=csv.writer(f);writer.writerow(fields)
  for id,a in assign.items():
   ev=a['evidence'];writer.writerow([id,a['name'],a['symbol'],categories[a['category']]['name'],a['lane_name'],a['path'],a['classification_status'],a['method'],ev.get('url',''),ev.get('name',ev.get('recorded_name','')),a['sector'],a['industry'],ev.get('classification',ev.get('category','')),a['source_category'],a['source_lane']])
 # Update the public sitemap: obsolete pages are redirects; only current browse pages are canonical.
 p=main/'sitemap.xml';xml=p.read_text()
 for old in old_paths:xml=re.sub(r'<url>\s*<loc>https://scalaryield\.com'+re.escape(old)+r'</loc>.*?</url>','',xml,flags=re.S)
 additions=category_urls+['/market/','/market/methodology/']+[l['path'] for l in lanes.values()];xml=xml.replace('</urlset>',''.join('<url><loc>https://scalaryield.com'+e(url)+'</loc></url>' for url in additions)+'</urlset>');p.write_text(xml)
 catalogue=[{'id':c['id'],'name':c['name'],'path':c['path'],'lanes':[{'name':l['name'],'path':l['path']} for l in c['lanes']]} for c in categories.values()];(main.parent/'meaningful-taxonomy-catalogue.json').write_text(json.dumps(catalogue,indent=2)+'\n')
 # Preserve source financial facts independently of any old lane-membership test.
 (main.parent/'taxonomy-financial-baseline.json').write_text(json.dumps(financial_baseline,separators=(',',':')))
 report={'passed':True,'version':data['version'],'instrument_pages':len(assign),'categories':len(categories),'lane_pages':len(lanes),'category_pages':category_urls,'redirects':redirects,'lane_pages_detail':lane_results,'classification_methods':data['methods'],'unverified':sum(a['classification_status']=='unverified' for a in assign.values()),'no_prices_imported':True,'original_detail_urls_and_worker_ownership_preserved':True,'all_financial_fields_and_chart_payloads_preserved':True,'financial_field_markers':financial_fields,'observations':observations,'source_files':{str(p.relative_to(ROOT/'tools')):digest(p) for p in [Path(__file__),DATA/'meaningful-taxonomy.json.gz',DATA/'layout.css',DATA/'approved-plan.md',DATA/'approved-membership.json.gz',DATA/'source-taxonomy-v1.json.gz',ROOT/'tools/build_approved_taxonomy.py',ROOT/'tools/taxonomy_lessons.py']},'assets':[asset], 'navigation_asset_rewrites':asset_rewrites}
 (main.parent/'meaningful-taxonomy-validation.json').write_text(json.dumps(report,indent=2)+'\n');old_folio=json.loads((main.parent/'lane-folio-validation.json').read_text());old_folio.update(lanes=len(lanes),categories=len(categories),pages=lane_results,rows=len(assign));(main.parent/'lane-folio-validation.json').write_text(json.dumps(old_folio,indent=2)+'\n')
 manifest=release/'route-manifest.json';m=json.loads(manifest.read_text());m['records']=records;m['browsing_taxonomy']={'categories':len(categories),'lanes':len(lanes),'classification_register':'/market/classification-register.csv'};manifest.write_text(json.dumps(m,separators=(',',':')))
 print('Meaningful taxonomy ready:',len(categories),'categories,',len(lanes),'real lanes,',len(assign),'instruments.',flush=True);return report
if __name__=='__main__':
 out=ROOT/'.deployment';records=json.loads((out/'release/route-manifest.json').read_text())['records'];apply_meaningful_taxonomy(out/'main',out/'release',records)
 from market_navigation_patch import apply_market_navigation
 apply_market_navigation(out/'main',out/'release',records)
 for r in records:
  if 'id'in r:(out/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html').write_bytes((out/'release'/r['file']).read_bytes())
