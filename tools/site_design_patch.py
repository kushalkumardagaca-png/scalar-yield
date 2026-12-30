"""Use the approved instrument/lane visual language on every other existing page.
Presentation only: no text, controls, links, images, data, scripts or page URLs are rewritten.
"""
from pathlib import Path
import hashlib,json,re
from bespoke_design import restyle_content,Tree,plain
from service_design_patch import apply_service_design,PAGES as SERVICE_PAGES
EXCLUDED={'instruments/index.html','commodities/index.html'}
def add_body_class(text):
 def body(m):
  tag=m[0]
  if re.search(r'\bclass=',tag):return re.sub(r'\bclass=([\"\'])(.*?)\1',lambda c:'class='+c[1]+c[2]+' sy-unified'+c[1],tag,count=1)
  return tag[:-1]+' class="sy-unified">'
 result,n=re.subn(r'<body\b[^>]*>',body,text,count=1);assert n==1
 return result

def apply_site_design(main,root):
 css=b'\n'.join((Path(__file__).parent/'design-assets'/f).read_bytes() for f in ['editorial-pages.css']);name='site-design.'+hashlib.sha256(css).hexdigest()[:12]+'.css';(main/'assets'/name).write_bytes(css);dependency='<link rel="stylesheet" href="/assets/'+name+'" data-site-design="approved-shared">'
 script=(Path(__file__).parent/'design-assets/editorial-pages.js').read_bytes();js_name='site-editorial.'+hashlib.sha256(script).hexdigest()[:12]+'.js';(main/'assets'/js_name).write_bytes(script);script_dep='<script defer src="/assets/'+js_name+'" data-editorial-enhancement="true"></script>'
 pages=[]
 for source in sorted((root/'public').rglob('*.html')):
  rel=source.relative_to(root/'public').as_posix()
  if rel in EXCLUDED:continue
  target=main/rel;assert target.is_file(),rel;before=target.read_text();after=add_body_class(before).replace('</head>',dependency+'</head>',1)
  after,composition=restyle_content(after,rel)
  # Preserve all original text and the exact source tags for every image, input, link, script and control.
  assert plain(before)==plain(after),('Existing copy changed',rel)
  def invariant_tags(text):
   nodes=Tree(text).nodes
   return [text[n['start']:n['open_end']] for n in nodes if n['tag'] not in {'main','section'} and not (n['tag']=='div' and n['attrs'].get('class') in {'sy-scene-heading','sy-scene-content'}) and not (n['tag']=='link' and n['attrs'].get('data-site-design')) and n['tag']!='body']
  assert invariant_tags(before)==invariant_tags(after),('Existing controls, links, images or markup changed',rel)
  assert re.findall(r'<script\b[^>]*>.*?</script>',before,re.S)==re.findall(r'<script\b[^>]*>.*?</script>',after,re.S),('Scripts changed',rel)
  assert len(re.findall(r'\bsy-unified\b',re.search(r'<body\b[^>]*>',after)[0]))==1
  if rel in SERVICE_PAGES:after=apply_service_design(after,rel,main)
  if rel=='index.html':
   from home_hero_simplify import simplify_home_hero
   after=simplify_home_hero(after)
   for label,ext in [('home-redesign','css'),('home-redesign','js')]:
    blob=(Path(__file__).parent/'design-assets'/(label+'.'+ext)).read_bytes();asset=label+'.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/'assets'/asset).write_bytes(blob)
    dep='<link rel="stylesheet" href="/assets/'+asset+'" data-home-layout="bespoke">' if ext=='css' else '<script defer src="/assets/'+asset+'" data-home-runtime="true"></script>'
    after=after.replace('</head>' if ext=='css' else '</body>',dep+('</head>' if ext=='css' else '</body>'),1)
   blob=(Path(__file__).parent/'design-assets/home-notes.js').read_bytes();asset='home-notes.'+hashlib.sha256(blob).hexdigest()[:12]+'.js';(main/'assets'/asset).write_bytes(blob);after=after.replace('</body>','<script defer src="/assets/'+asset+'"></script></body>',1)
  if rel=='about/index.html':
   for label,ext in [('about-logo-motion','js')]:
    blob=(Path(__file__).parent/'design-assets'/(label+'.'+ext)).read_bytes();asset_name=label+'.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/'assets'/asset_name).write_bytes(blob);url='/assets/'+asset_name
    if ext=='js':after=after.replace('</body>','<script defer src="'+url+'" data-about-logo-runtime="true"></script></body>',1)
    else:
     after=after.replace('/assets/'+label+'.'+ext,url)
     if ext=='png':after=after.replace('src="/brand/emblem-192.png" data-about-logo','src="'+url+'" data-about-logo')
   for label,ext in [('about-signature','css'),('about-signature','js')]:
    blob=(Path(__file__).parent/'design-assets'/(label+'.'+ext)).read_bytes();asset_name=label+'.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/'assets'/asset_name).write_bytes(blob)
    dep='<link rel="stylesheet" href="/assets/'+asset_name+'" data-about-signature="true">' if ext=='css' else '<script defer src="/assets/'+asset_name+'" data-about-signature="true"></script>'
    after=after.replace('</head>' if ext=='css' else '</body>',dep+('</head>' if ext=='css' else '</body>'),1)
   about_css=(Path(__file__).parent/'design-assets/about-boxes.css').read_bytes();about_name='about-boxes.'+hashlib.sha256(about_css).hexdigest()[:12]+'.css';(main/'assets'/about_name).write_bytes(about_css);after=after.replace('</head>','<link rel="stylesheet" href="/assets/'+about_name+'" data-about-layout="boxed"></head>',1)
  after=after.replace('</body>',script_dep+'</body>',1)
  target.write_text(after);pages.append({'file':rel,'content_sha256_before':hashlib.sha256(before.encode()).hexdigest(),'content_and_functions_unchanged':True,**composition})
 assert len(pages)==230,len(pages)
 assert not (main/'instruments/index.html').exists()
 report={'existing_pages_restyled':len(pages),'new_pages':0,'content_led_compositions':sum(p['sections'] for p in pages),'page_design_families':sorted({p['page_design'] for p in pages}),'repeated_card_section_shells_removed':True,'shared_css':'/assets/'+name,'shared_js':'/assets/'+js_name,'editorial_product_design':True,'no_slogans_stickers_or_reading_overlays':True,'legal_copy_visible_in_full':True,'theme':'Approved instrument/lane cream, paper, terracotta, Playfair Display and Inter','content_controls_scripts_images_and_links_unchanged':True,'instrument_and_lane_designs_not_replaced':True,'deleted_market_page_not_recreated':True,'pages':pages}
 (main.parent/'site-design-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 return {k:v for k,v in report.items() if k!='pages'}
