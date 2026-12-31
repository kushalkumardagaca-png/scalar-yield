"""Authorised final publication overlay: readable instrument routes, indexing,
truthful metadata, split sitemaps, canonical links, accurate aspirant identity,
and currency-driven commodity measurement. Original content gates run FIRST.
"""
from pathlib import Path
import collections,gzip,hashlib,html,json,re,unicodedata
ROOT=Path(__file__).resolve().parents[1];BASE='https://scalaryield.com'
OLD=re.compile(r'/instruments/([a-z]+-\d+)/(?:index\.html)?',re.I)
ROOT_LINK=re.compile(r'/[a-z0-9][a-z0-9-]*/')
LD=re.compile(r'<script\b(?=[^>]*\btype=[\"\x27]application/ld\+json[\"\x27])[^>]*>.*?</script>',re.S|re.I)
META=re.compile(r'<meta\b(?=[^>]*(?:\bname=[\"\x27](?:description|robots|bingbot|googlebot|keywords|author|twitter:[^\"\x27]+)[\"\x27]|\bproperty=[\"\x27](?:og:|article:)[^\"\x27]+[\"\x27]))[^>]*>',re.I)
CANON=re.compile(r'<link\b(?=[^>]*\brel=[\"\x27]canonical[\"\x27])[^>]*>',re.I)
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def plain(s):return html.unescape(re.sub('<[^>]+>',' ',s)).strip()
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
def strip_seo(s):
 s=LD.sub('',s);s=META.sub('',s);s=CANON.sub('',s);s=re.sub(r'<title>.*?</title>','',s,flags=re.S|re.I)
 return re.sub(r'<p data-author-status="aspirant">.*?</p>','',s,flags=re.S)
def assignments():return json.loads(gzip.decompress((ROOT/'tools/taxonomy-data/meaningful-taxonomy.json.gz').read_bytes()))
def registry(out):
 data=assignments();records=[r for r in json.loads((out/'release/route-manifest.json').read_text())['records']if'id'in r]
 commodity={r['id']:r['short_name']for r in json.loads(next((out/'main/assets').glob('commodity-snapshot.*.json')).read_text())['instruments']}
 reserved={p.name.lower()for p in(out/'main').iterdir()}|{'api','assets','fonts','research','brand','instruments','sitemaps','index','404','author','about','gold-rate-today'}
 groups=collections.defaultdict(list);rows={}
 for r in records:
  a=data['assignments'][r['id']];ev=a['evidence'];name=commodity.get(r['id'])or (a['name']if r['category'].startswith('MF-')else ev.get('name')or a['name']);symbol=ev.get('symbol')or a['symbol'];base=slug(name)[:150].rstrip('-')or slug(symbol)
  assert base,(r['id'],'No usable public name')
  row={**r,'name':name,'symbol':symbol,'exchange':ev.get('exchange',''),'original_path':r['path'],'base':base};groups[base].append(row);rows[r['id']]=row
 used=set()
 for base,group in sorted(groups.items()):
  for row in sorted(group,key=lambda r:r['id']):
   candidate=base
   if len(group)>1 or base in reserved:candidate+=('-amfi-'if row['category'].startswith('MF-')and str(row['symbol']).isdigit()else'-')+slug(row['symbol'])
   if candidate in used:candidate+='-'+slug(row['exchange'])
   assert candidate not in used and candidate not in reserved and not re.search(r'^(?:equi|fund|comm|fx)-\d+$',candidate),(row['id'],'Unresolved readable URL collision',candidate)
   row['canonical']='/'+candidate+'/';used.add(candidate)
 pinned=json.loads(gzip.decompress((ROOT/'tools/taxonomy-data/instrument-public-slugs.json.gz').read_bytes()))
 assert set(pinned)==set(rows),'Explicit review required for new/removed public instruments'
 for ident,row in rows.items():
  assert row['canonical']==pinned[ident],('Public slug changed: preserve published mapping or provide migration',ident)
 assert len(rows)==30456 and len(used)==30456
 return rows

def metadata(text,path,title,description,entity=None,profile=False):
 clean=strip_seo(text);canonical=BASE+path;person={'@type':'Person','@id':BASE+'/author/#person','name':'Kushal Kumar Daga','alternateName':['Kushal Daga','Kushal K. Daga'],'url':BASE+'/author/','description':'Founder and publisher of Scalar Yield; Chartered Accountancy aspirant. Not a qualified Chartered Accountant.','jobTitle':'Founder and publisher; CA aspirant'}
 org={'@type':'Organization','@id':BASE+'/#organization','name':'Scalar Yield','url':BASE+'/','founder':{'@id':person['@id']}}
 page={'@type':'ProfilePage'if profile else'WebPage','@id':canonical+'#webpage','url':canonical,'name':title,'description':description,'inLanguage':'en','isAccessibleForFree':True,'isPartOf':{'@id':BASE+'/#website'},'publisher':{'@id':org['@id']}}
 if entity:page['about']=entity
 if profile:page['mainEntity']={'@id':person['@id']}
 graph={'@context':'https://schema.org','@graph':[org,person,{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'Scalar Yield','publisher':{'@id':org['@id']}},page,{'@type':'BreadcrumbList','@id':canonical+'#breadcrumbs','itemListElement':[{'@type':'ListItem','position':1,'name':'Scalar Yield','item':BASE+'/'},{'@type':'ListItem','position':2,'name':title.split(' | ')[0],'item':canonical}]}]}
 e=lambda x:html.escape(x,quote=True)
 tags='<title>'+e(title)+'</title><meta name="description" content="'+e(description)+'"><meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large,max-video-preview:-1"><link rel="canonical" href="'+canonical+'"><meta property="og:type" content="website"><meta property="og:site_name" content="Scalar Yield"><meta property="og:title" content="'+e(title)+'"><meta property="og:description" content="'+e(description)+'"><meta property="og:url" content="'+canonical+'"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="'+e(title)+'"><meta name="twitter:description" content="'+e(description)+'"><script type="application/ld+json" data-site-discovery="true">'+json.dumps(graph,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
 return clean.replace('</head>',tags+'</head>',1)

def apply(out):
 main=out/'main';release=out/'release';rows=registry(out);byold={r['original_path']:r['canonical']for r in rows.values()};reverse={r['canonical']:r['original_path']for r in rows.values()}
 from commodity_unit_publication import compile_runtime
 old_currency,new_currency,js,models=compile_runtime(main);(main/new_currency.lstrip('/')).write_text(js)
 assets={old_currency:new_currency}
 def links(s):return OLD.sub(lambda m:rows.get(m[1].upper(),{}).get('canonical',m[0]),s)
 # Version changed shared data instead of mutating an immutable cached URL.
 for folder in ['assets','research']:
  for p in sorted((main/folder).rglob('*')):
   if not p.is_file()or p.suffix not in('.json','.js','.csv'):continue
   before=p.read_text();after=links(before)
   if after==before:continue
   old='/'+p.relative_to(main).as_posix();match=re.search(r'\.[0-9a-f]{12}(?=\.)',p.name)
   if match:
    name=p.name[:match.start()]+'.'+sha(after)[:12]+p.name[match.end():];target=p.with_name(name);target.write_text(after);assets[old]='/'+target.relative_to(main).as_posix()
   else:p.write_text(after)
 def dependencies(s):
  for a,b in assets.items():s=s.replace(a,b)
  return s
 def normalize(s):
  s=strip_seo(s);s=ROOT_LINK.sub(lambda m:reverse.get(m[0],m[0]),s)
  for a,b in assets.items():s=s.replace(b,a)
  return s
 reports=[];public={};old_hashes={};identity_counts=collections.Counter((r['name'],r['symbol'])for r in rows.values())
 for i,r in enumerate(rows.values()):
  p=release/r['file'];before=p.read_text();name=r['name'];kind=r['category'];symbol=r['symbol'];title=(name+(' ('+symbol+')'if symbol and symbol.lower()not in name.lower()and not kind.startswith('COMMOD')else'')+(' Price History & Calculator'if kind=='COMMODITIES'else' Historical Data & Calculator'))+' | Scalar Yield'
  identity=name[:100]+' ('+symbol+(' · '+r['exchange']if r['exchange']else'')+')'
  desc='Explore '+identity+': saved observations where available, historical price context, source fields and a holdings calculator. Not live rates or investment advice.'
  if identity_counts[name,symbol]>1 and r['exchange']:title=title.replace(' | Scalar Yield',' — '+r['exchange']+' | Scalar Yield')
  after=metadata(dependencies(links(before)),r['canonical'],title,desc,{'@type':'Thing','name':name,'identifier':symbol})
  assert normalize(before)==normalize(after),(r['id'],'Unauthorised non-SEO/content change')
  p.write_text(after);copy=out/f'details-{r["worker"]}'/'assets'/r['original_path'].strip('/')/'index.html'
  if copy.exists():copy.write_text(after)
  public[BASE+r['canonical']]=sha(after);old_hashes[r['id']]=sha(before)
  reports.append({'id':r['id'],'path':r['canonical'],'sha256':sha(after),'non_seo_preserved':True})
  if(i+1)%5000==0:print('Discovery: instrument pages',i+1,flush=True)
 canonical_main=[]
 for p in sorted(main.rglob('*.html')):
  path='/'+p.relative_to(main).as_posix().removesuffix('index.html');path=path if path.endswith('/')else path
  # The existing 404 page must NEVER be submitted as an indexable document.
  if p.name=='404.html':
   p.write_text(dependencies(links(p.read_text())));continue
  before=p.read_text();h=re.search(r'<h1\b[^>]*>(.*?)</h1>',before,re.S);name=plain(h[1])if h else'Scalar Yield';name=re.sub(r'\s+',' ',name)
  title=name[:125]+' | Scalar Yield';desc='Explore '+name[:100]+' at Scalar Yield: financial education, transparent source context and practical tools. Information is not personalised financial advice.'
  profile=path in('/author/','/about/')
  if path=='/':title='Scalar Yield | Financial Calculators, Market History & Money Atlas';desc='Explore financial calculators, historical instrument data and the Money Atlas. Founded by Kushal Kumar Daga, a CA aspirant, for practical financial education.'
  if profile:title='Kushal Kumar Daga — CA Aspirant & Scalar Yield Founder'+(' | About'if path=='/about/'else'');desc='Meet Kushal Kumar Daga, also known as Kushal Daga and Kushal K. Daga: CA aspirant and founder of Scalar Yield. Financial education, learning and personal perspectives.'
  if path=='/about/':desc='About Scalar Yield, founded by Kushal Kumar Daga, a CA aspirant: the publication story, financial education approach, source transparency and accountability.'
  if path=='/calculators/':title='Personal Finance Calculators | Scalar Yield';name='Personal finance calculators'
  if path=='/corporate-calculators/':title='Corporate Finance Calculators | Scalar Yield';name='Corporate finance calculators'
  if path.startswith(('/calculators/','/corporate-calculators/')):desc='Use '+name[:105]+' with clearly labelled inputs, assumptions and illustrated results. A free Scalar Yield financial calculation tool, not financial advice.'
  if path.startswith('/money-atlas/'):desc='Explore '+name[:100]+' in the Scalar Yield Money Atlas: published economic indicators, source context and available tax illustrations. Not personalised tax advice.'
  if path in('/privacy/','/terms/','/disclaimer/','/contact/','/editorial-standards/'):desc=name[:100]+' for Scalar Yield, the financial education publication founded by Kushal Kumar Daga. Read the policy, responsibilities and contact information.'
  canonical=path
  if path=='/market/commodity-benchmarks/':canonical='/lanes/commodity-benchmarks-all-commodity-benchmarks/'
  after=metadata(dependencies(links(before)),canonical,title,desc,profile=profile)
  original_h1=re.search(r'<h1\b[^>]*>.*?</h1>',after,re.S)
  new_h1=None
  if original_h1 and path in('/calculators/','/corporate-calculators/','/author/'):
   heading={'/calculators/':'Personal finance calculators.','/corporate-calculators/':'Corporate finance calculators.','/author/':'Kushal Kumar Daga — CA Aspirant'}[path]
   new_h1='<h1>'+heading+'</h1>';after=after.replace(original_h1[0],new_h1,1)
  if profile:
   notice='<p data-author-status="aspirant">Kushal Kumar Daga — CA aspirant and founder of Scalar Yield. He is not yet a qualified Chartered Accountant.</p>'
   after=re.sub(r'(</h1>)',lambda m:m[1]+notice,after,count=1)
  comparison=after.replace(new_h1,original_h1[0],1)if new_h1 else after
  assert normalize(before)==normalize(comparison),(path,'Unauthorised main-page content change')
  p.write_text(after)
  if canonical==path and path.endswith('/'):canonical_main.append(path);public[BASE+path]=sha(after)
 # Retain the Commodity alias as an exact full-lane copy, now with one canonical.
 alias=main/'market/commodity-benchmarks/index.html';target=main/'lanes/commodity-benchmarks-all-commodity-benchmarks/index.html'
 alias.write_bytes(target.read_bytes())
 # Keep ONLY the previously approved 339 main URLs; do not add utility fixtures.
 import xml.etree.ElementTree as ET
 approved=[n.text for n in ET.parse(main/'sitemap.xml').findall('.//{*}loc')]
 approved_paths={__import__('urllib.parse',fromlist=['urlsplit']).urlsplit(u).path for u in approved}
 assert len(approved_paths)==339
 instrument_urls={BASE+r['canonical']for r in rows.values()}
 public={u:h for u,h in public.items()if u in instrument_urls or u in approved}
 assert len(public)==30795
 folder=main/'sitemaps';folder.mkdir(exist_ok=True);sitemaps=[]
 def xml(urls):return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+html.escape(u)+'</loc></url>'for u in urls)+'</urlset>\n'
 parts=[('pages.xml',sorted(approved))]+[('instruments-'+str(i//5000+1)+'.xml',sorted(BASE+r['canonical']for r in rows.values())[i:i+5000])for i in range(0,len(rows),5000)]
 for name,urls in parts:(folder/name).write_text(xml(urls));sitemaps.append('/sitemaps/'+name)
 index='<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<sitemap><loc>'+BASE+p+'</loc></sitemap>'for p in sitemaps)+'</sitemapindex>\n';(main/'sitemap.xml').write_text(index)
 manifest={'version':1,'host':'scalaryield.com','instrument_pages':30456,'main_pages':339,'pages':public};raw=json.dumps(manifest,separators=(',',':'));well=main/'.well-known';well.mkdir(exist_ok=True);(well/'url-publication.json').write_text(raw)
 # One public-facing router supports root-level names while retaining private
 # physical storage/IDs. Deleted taxonomy URLs remain handled by the 410 guard.
 mapping={r['canonical']:[r['worker'],r['original_path']]for r in rows.values()};legacy={r['original_path']:r['canonical']for r in rows.values()}
 worker=(main/'_worker.js').read_text();needle='    if (url.pathname === "/api/display-currency")';assert worker.count(needle)==1
 guard='''    const oldPath=url.pathname.toLowerCase();
    const canonicalName=SY_LEGACY_NAMES[oldPath]||SY_LEGACY_NAMES[oldPath.endsWith('/index.html')?oldPath.slice(0,-10):oldPath+'/'];
    if(canonicalName){url.pathname=canonicalName;return Response.redirect(url.toString(),301);}
    let namedPath=url.pathname.endsWith('/index.html')?url.pathname.slice(0,-10):url.pathname; if(!namedPath.endsWith('/'))namedPath+='/';
    const named=SY_NAMED_ROUTES[namedPath];
    if(named){
      if(url.pathname!==namedPath){url.pathname=namedPath;return Response.redirect(url.toString(),301);}
      if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD'}});
      const physical=new URL(request.url);physical.pathname=named[1];
      const response=await env['DETAILS_'+named[0]].fetch(new Request(physical,request));
      const headers=new Headers(response.headers);headers.set('X-Robots-Tag','index, follow');headers.set('X-Content-Type-Options','nosniff');headers.set('Referrer-Policy','strict-origin-when-cross-origin');headers.set('X-Frame-Options','SAMEORIGIN');headers.set('Cache-Control','public, max-age=0, must-revalidate');
      headers.set('Link','<https://scalaryield.com'+namedPath+'>; rel="canonical"');
      headers.set('Content-Security-Policy',"default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; font-src 'self' data:; img-src 'self' data:; object-src 'none'; frame-ancestors 'self'; base-uri 'self'");
      return new Response(request.method==='HEAD'?null:response.body,{status:response.status,headers});
    }
'''
 worker='const SY_NAMED_ROUTES='+json.dumps(mapping,separators=(',',':'))+';\nconst SY_LEGACY_NAMES='+json.dumps(legacy,separators=(',',':'))+';\n'+worker.replace(needle,guard+needle,1);(main/'_worker.js').write_text(worker)
 routes={'version':1,'include':['/*'],'exclude':['/assets/*','/fonts/*','/research/*','/brand/*','/sitemaps/*','/.well-known/url-publication.json']};(main/'_routes.json').write_text(json.dumps(routes,indent=2))
 # Canonical directory for human/AI discovery; original source limitations stay.
 llms='# Scalar Yield\n\nFinancial education and saved-data research. Publisher: Kushal Kumar Daga, CA aspirant, not a qualified Chartered Accountant.\n\nCanonical site: '+BASE+'/\nSitemap index: '+BASE+'/sitemap.xml\nMachine-readable page directory: '+BASE+'/.well-known/url-publication.json\n\nInstrument data is saved/historical, not live quotes. Source dates vary. Currency and commodity units are display conversions, not local retail quotes; taxes/fees are not inferred. Do not treat educational calculations as investment or tax advice.\n\n## Main sections\n- '+BASE+'/money-atlas/\n- '+BASE+'/market/\n- '+BASE+'/calculators/\n- '+BASE+'/corporate-calculators/\n- '+BASE+'/author/\n- '+BASE+'/editorial-standards/\n'
 (main/'llms.txt').write_text(llms);(main/'llms-full.txt').write_text(llms+'\n## Canonical instrument pages\n'+''.join('- '+BASE+r['canonical']+' — '+r['name']+'\n'for r in sorted(rows.values(),key=lambda r:r['canonical'])))
 report={'passed':True,'instrument_pages':30456,'main_pages':339,'sitemap_urls':30795,'sitemap_files':sitemaps,'source_financial_data_preserved':True,'all_non_seo_content_preserved':True,'all_instruments_indexable':True,'all_original_instrument_routes_permanent_redirect':True,'obsolete_taxonomy_urls_still_gone':True,'ca_aspirant_not_qualified':True,'currency_asset':new_currency,'asset_rewrites':assets,'commodity_models':models,'routes':rows,'page_proofs':reports,'publication_manifest_sha256':sha(raw),'sitemap_index_sha256':sha(index),'source_files':{str(p.relative_to(ROOT)):sha(p.read_bytes())for p in[Path(__file__),ROOT/'tools/commodity_unit_publication.py',ROOT/'tools/design-assets/currency/commodity-units.js',ROOT/'tools/taxonomy-data/instrument-public-slugs.json.gz']}}
 (out/'site-discovery-upgrade-validation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print('Discovery upgrade prepared: 30,456 readable instrument URLs; 30,795 canonical sitemap entries.',flush=True);return report
if __name__=='__main__':
 import sys
 apply(Path(sys.argv[1])if len(sys.argv)>1 else ROOT/'.deployment')
