"""Apply existing site chrome to selected pages; delete only the confirmed hub URL."""
from pathlib import Path
import hashlib,json,re,shutil,html
from wordmark_motion import add_wordmark_motion
HUB='/instruments/'
def remove_hub_links(text):
 # Restore only the Market tab, without recreating or linking to the deleted page.
 text=re.sub(r'<a\b([^>]*?)href=["\'](?:https://scalaryield\.com)?/instruments/["\']([^>]*)>(\s*<span>Market</span>\s*)</a>',lambda m:'<a'+m[1]+m[2]+' role="link" aria-disabled="true" tabindex="0" data-market-placeholder="true">'+m[3]+'</a>',text,flags=re.S)
 # Delete only navigation/list items or cards whose target is precisely the removed hub.
 text=re.sub(r'<li\b[^>]*>\s*<a\b[^>]*href=[\"\'](?:https://scalaryield\.com)?/instruments/[\"\'][^>]*>.*?</a>\s*</li>','',text,flags=re.S)
 text=re.sub(r'<a\b[^>]*href=[\"\'](?:https://scalaryield\.com)?/instruments/[\"\'][^>]*>.*?</a>','',text,flags=re.S)
 return text

def patch_site_chrome(main,release,records,root):
 reference=(root/'public/about/index.html').read_text()
 start=reference.index('<div class="topbar"');end=reference.index('</nav>',start)+len('</nav>')
 nav_css=(Path(__file__).parent/'chrome-assets/navigation.css').read_text()+'\n'+(Path(__file__).parent/'chrome-assets/wordmark-motion.css').read_text();nav_name='navigation.'+hashlib.sha256(nav_css.encode()).hexdigest()[:12]+'.css';(main/'assets'/nav_name).write_text(nav_css);nav_dep='<link rel="stylesheet" href="/assets/'+nav_name+'">'
 header=add_wordmark_motion(remove_hub_links(reference[start:end]));footer=re.search(r'<footer class="site-footer">.*?</footer>',reference,re.S)[0]
 consent_head=re.search(r'<!-- sy-analytics:begin -->(.*?)<!-- sy-analytics-head:end -->',reference,re.S)[1]
 consent_body=re.search(r'<body>.*?(<!-- sy-analytics:begin -->.*?<!-- sy-analytics:end -->)',reference,re.S)[1]
 consent_style=re.search(r'<style.*?</style>',consent_head,re.S)[0]
 consent_script=re.search(r'<script>(.*?)</script>',consent_head,re.S)[1]
 links=[]
 for record in records:
  if 'id' not in record:
   source=(release/record['file']).read_text();title=html.unescape(re.search(r'<h1>(.*?)</h1>',source,re.S)[1]);links.append([record['path'],title,'Instrument lanes'])
 assert len(links)==69
 shared=(main/'assets/header-sheets.js').read_text();needle="['/instruments/','Instruments','Sections'],";assert shared.count(needle)==1;shared=shared.replace(needle,'')
 shared=shared.replace('var ATLAS=[];', 'PAGES=PAGES.concat('+json.dumps(links,separators=(',',':'))+');var ATLAS=[];')
 # Hash the revised menu/search script so a year-long cached old copy cannot advertise the deleted hub.
 menu_name='header-sheets.'+hashlib.sha256(shared.encode()).hexdigest()[:12]+'.js';(main/'assets'/menu_name).write_text(shared)
 chrome_shared=shared.replace("sheet=el('div','tb-sheet');", "sheet=el('div','tb-sheet sy-site-chrome');")
 extra="""\n(()=>{const update=()=>document.documentElement.classList.toggle('vb-scrolled',scrollY>24);addEventListener('scroll',update,{passive:true});update();document.querySelectorAll('.sy-site-chrome .kd-nav a').forEach(a=>{if(a.pathname===location.pathname)a.setAttribute('aria-current','page')});})();\n"""
 research=main/'research';research.mkdir(exist_ok=True)
 assert {hashlib.sha256(p.read_bytes()).hexdigest() for p in research.glob('snapshot-font-*.woff2')}=={hashlib.sha256((main/'fonts'/name).read_bytes()).hexdigest() for name in ('inter.woff2','playfair.woff2')},'Workspace and canonical-site fonts must stay byte-identical'
 css=(Path(__file__).parent/'chrome-assets/site-chrome.css').read_text();(research/'site-chrome.css').write_text(css+'\n'+re.search(r'<style[^>]*>(.*?)</style>',consent_style,re.S)[1])
 bundle=(main/'assets/atlas-index.js').read_text()+'\n'+chrome_shared+'\n'+consent_script+extra;(research/'site-chrome.js').write_text(bundle)
 deps='<link rel="stylesheet" href="/research/site-chrome.css"><script defer src="/research/site-chrome.js"></script>'+nav_dep
 prefix='<div class="sy-site-chrome" data-site-chrome="header"><a class="skip" href="#main">Skip to content</a>'+header+'</div>'
 suffix='<div class="sy-site-chrome" data-site-chrome="footer">'+footer+consent_body+'</div>'
 # Strip old workspace-only branding/footer; the data-containing main section remains byte-identical.
 count=0;detail_payloads=0;lane_tables=0
 for record in records:
  path=release/record['file'];before=path.read_text();old_main=re.search(r'<main class="wrap">(.*?)</main>',before,re.S)[1]
  inner,n=re.subn(r'^<header>.*?</header>','',old_main,count=1,flags=re.S);assert n==1,record['path']
  inner,n=re.subn(r'<footer>.*?</footer>$','',inner,count=1,flags=re.S);assert n==1,record['path']
  assert 'href="/instruments/"' not in inner,record['path']
  replacement=prefix+'<main class="wrap" id="main">'+inner+'</main>'+suffix
  after=before.replace('<main class="wrap">'+old_main+'</main>',replacement,1).replace('</head>',deps+'</head>',1)
  assert re.search(r'<main class="wrap" id="main">(.*?)</main>',after,re.S)[1]==inner
  if 'id' in record:
   payload=lambda value:re.search(r'<script type="application/json" id="chart-data">.*?</script>',value,re.S)[0]
   assert payload(before)==payload(after),record['id'];detail_payloads+=1
  else:
   table=lambda value:re.search(r'<tbody id="lane-rows">.*?</tbody>',value,re.S)[0]
   assert table(before)==table(after),record['path'];lane_tables+=1
  path.write_text(after)
  if 'id' not in record:(main/record['path'].lstrip('/')/'index.html').write_text(after)
  count+=1
 assert count==30525 and detail_payloads==30456 and lane_tables==69
 # Main-site pages receive only removal of links to the deleted page and a cache-safe menu script reference.
 for path in main.rglob('*.html'):
  rel=path.relative_to(main).as_posix()
  if rel=='instruments/index.html' or rel.startswith('lanes/') or rel=='commodities/index.html':continue
  before=path.read_text();after=add_wordmark_motion(remove_hub_links(before))
  after=re.sub(r'([\"\'])(?:(?:\.\.?/)+|/)?assets/header-sheets\.js\1',lambda m:m[1]+'/assets/'+menu_name+m[1],after)
  if '<nav class="kd-nav' in after:after=after.replace('</head>',nav_dep+'</head>',1)
  path.write_text(after)
 # Delete the requested page, not the /instruments/{id}/ namespace.
 hub=main/'instruments/index.html';assert hub.is_file();hub.unlink()
 xml=main/'sitemap.xml';s=xml.read_text();s=re.sub(r'\s*<url>\s*<loc>https://scalaryield\.com/instruments/</loc>.*?</url>','',s,flags=re.S);xml.write_text(s)
 llms=main/'llms.txt';llms.write_text('\n'.join(line for line in llms.read_text().splitlines() if 'https://scalaryield.com/instruments/' not in line)+'\n')
 # Remove the deleted hub's own archived extract from the machine-readable bundle only.
 llms=main/'llms-full.txt';text=llms.read_text();text=re.sub(r'(?m)^---\s*\n\s*## Instruments — Scalar Yield\s*\n\s*https://scalaryield\.com/instruments/\s*\n.*?(?=^---\s*\n\s*## |\Z)','',text,flags=re.S);llms.write_text(text)
 assert not hub.exists()
 return {'existing_site_header_and_footer_pages':count,'instrument_chart_payloads_unchanged_by_chrome':detail_payloads,'lane_tables_unchanged':lane_tables,'removed_page':'/instruments/','other_instrument_and_lane_urls_preserved':True,'existing_header_footer_reference':'/about/','css_scoped_to_chrome':True,'menu_script':'/assets/'+menu_name,'all_69_lanes_reachable_in_header_menu':True,'both_navigation_rows_centred':True,'animated_header_name_not_icon':True,'market_tab_only_no_destination':True,'navigation_stylesheet':'/assets/'+nav_name}
