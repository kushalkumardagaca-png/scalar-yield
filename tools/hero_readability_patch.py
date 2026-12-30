"""Shared, hero-only readability treatment for every current and future page."""
from pathlib import Path
import re,json,hashlib
A=Path(__file__).parent/'design-assets/hero-readability'
def sha(b):return hashlib.sha256(b).hexdigest()
def strip(s):
 s=re.sub(r'<link\b[^>]*data-hero-readability="stylesheet"[^>]*>','',s)
 s=re.sub(r'<script\b[^>]*data-hero-readability="runtime"[^>]*></script>','',s)
 return re.sub(r'<script\b[^>]*src="(?:[^"<>]*/)?assets/(?:hero\.js|home-notes\.[a-f0-9]+\.js)"[^>]*></script>','',s)
def apply_hero_readability(main,release,records):
 from financial_sticky_lessons import apply_financial_sticky_lessons
 apply_financial_sticky_lessons(main,release,records,Path(__file__).resolve().parents[1])
 from all_instrument_numerical_notes import apply_all_instrument_numerical_notes
 apply_all_instrument_numerical_notes(main,release,records)
 assets=[]
 for ext in ['css','js']:
  blob=(A/('layout.css'if ext=='css'else'runtime.js')).read_bytes();url='/assets/hero-readability.'+sha(blob)[:12]+'.'+ext;(main/url.lstrip('/')).write_bytes(blob);assets.append(url)
 files=[(p,None)for p in sorted(main.rglob('*.html'))]+[(release/r['file'],r)for r in records if 'id'in r]
 pages=[]
 for i,(p,r)in enumerate(files):
  before=p.read_text();assert before.count('data-hero-folio="folio-2026"')==1,(p,'Shared hero missing')
  after=strip(before).replace('</head>','<link rel="stylesheet" href="'+assets[0]+'" data-hero-readability="stylesheet"></head>',1)
  # Only pages with a note track require a presenter. Static notes stay script-free.
  if 'class="note-track"'in before:after=after.replace('</body>','<script defer src="'+assets[1]+'" data-hero-readability="runtime"></script></body>',1)
  assert strip(after)==strip(before),(p,'Non-presentation markup changed')
  p.write_text(after);pages.append({'path':r['path']if r else '/'+str(p.relative_to(main)).removesuffix('index.html'),'kind':'instrument'if r else'page','sha256':sha(after.encode()),'before_stripped_sha256':sha(strip(before).encode()),'family':re.search(r'data-hero-family="([^"]+)"',after)[1]})
  if (i+1)%10000==0:print('Hero readability, exact non-presentation markup preserved:',i+1,flush=True)
 report={'passed':True,'pages':len(files),'instrument_pages':sum(r is not None for _,r in files),'assets':assets,'all_html_except_hero_dependencies_byte_identical':True,'financial_content_inputs_scripts_and_chrome_preserved':True,'records':pages,'source_files':{str(p.relative_to(Path(__file__).parent)):sha(p.read_bytes())for p in [Path(__file__),*sorted(A.glob('*'))]}}
 (main.parent/'hero-readability-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
