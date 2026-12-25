"""Use the approved instrument/lane visual language on every other existing page.
Presentation only: no text, controls, links, images, data, scripts or page URLs are rewritten.
"""
from pathlib import Path
import hashlib,json,re
EXCLUDED={'instruments/index.html','commodities/index.html'}
def add_body_class(text):
 def body(m):
  tag=m[0]
  if re.search(r'\bclass=',tag):return re.sub(r'\bclass=([\"\'])(.*?)\1',lambda c:'class='+c[1]+c[2]+' sy-unified'+c[1],tag,count=1)
  return tag[:-1]+' class="sy-unified">'
 result,n=re.subn(r'<body\b[^>]*>',body,text,count=1);assert n==1
 return result

def apply_site_design(main,root):
 css=(Path(__file__).parent/'design-assets/site-design.css').read_bytes();name='site-design.'+hashlib.sha256(css).hexdigest()[:12]+'.css';(main/'assets'/name).write_bytes(css);dependency='<link rel="stylesheet" href="/assets/'+name+'" data-site-design="approved-shared">'
 pages=[]
 for source in sorted((root/'public').rglob('*.html')):
  rel=source.relative_to(root/'public').as_posix()
  if rel in EXCLUDED:continue
  target=main/rel;assert target.is_file(),rel;before=target.read_text();after=add_body_class(before).replace('</head>',dependency+'</head>',1)
  # The exact existing body and head are recoverable by removing our presentation annotations.
  restored=after.replace(dependency,'',1)
  original_body=re.search(r'<body\b[^>]*>',before)[0];new_body=re.search(r'<body\b[^>]*>',after)[0];restored=restored.replace(new_body,original_body,1)
  assert restored==before,('Unexpected content or functionality edit',rel)
  assert len(re.findall(r'\bsy-unified\b',re.search(r'<body\b[^>]*>',after)[0]))==1
  target.write_text(after);pages.append({'file':rel,'content_sha256_before':hashlib.sha256(before.encode()).hexdigest(),'content_and_functions_unchanged':True})
 assert len(pages)==230,len(pages)
 assert not (main/'instruments/index.html').exists()
 report={'existing_pages_restyled':len(pages),'new_pages':0,'shared_css':'/assets/'+name,'theme':'Approved instrument/lane cream, paper, terracotta, Playfair Display and Inter','content_controls_scripts_images_and_links_unchanged':True,'instrument_and_lane_designs_not_replaced':True,'deleted_market_page_not_recreated':True,'pages':pages}
 (main.parent/'site-design-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 return {k:v for k,v in report.items() if k!='pages'}
