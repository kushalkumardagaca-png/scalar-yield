"""Focused local staging; CI always reconstructs from original source with prepare()."""
from pathlib import Path
import re,hashlib
from site_design_patch import add_body_class
from bespoke_design import restyle_content
ROOT=Path(__file__).resolve().parents[1];main=ROOT/'.deployment/main';source=(ROOT/'public/index.html').read_text();target=main/'index.html';s=target.read_text()
for pattern in [r'<section class="hero[^\"]*".*?</section>',r'<main\b.*?</main>',r'<title>.*?</title>']:
 s,n=re.subn(pattern,lambda m:re.search(pattern,source,re.S)[0],s,count=1,flags=re.S);assert n==1
s,_=restyle_content(s,'index.html')
s=re.sub(r'<(?:script|link)\b[^>]*(?:data-home-runtime|data-home-layout|/assets/home-notes\.)[^>]*>(?:</script>)?','',s)
s=re.sub(r'<script\b[^>]*src=["\'](?:/)?assets/hero\.js["\'][^>]*></script>','',s)
for label,ext in [('home-redesign','css'),('home-redesign','js'),('home-notes','js')]:
 blob=(ROOT/('public/assets/hero.js' if label=='home-notes' else 'tools/design-assets/'+label+'.'+ext)).read_bytes();name=label+'.'+hashlib.sha256(blob).hexdigest()[:12]+'.'+ext;(main/'assets'/name).write_bytes(blob)
 dep='<link rel="stylesheet" href="/assets/'+name+'" data-home-layout="bespoke">' if ext=='css' else '<script defer src="/assets/'+name+'"'+(' data-home-runtime="true"' if label=='home-redesign' else '')+'></script>'
 tag='</head>' if ext=='css' else '</body>';s=s.replace(tag,dep+tag,1)
target.write_text(s);print('Focused homepage staged')
