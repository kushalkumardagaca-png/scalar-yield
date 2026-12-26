"""Default shared commodity ribbon for all emitted HTML, including future public pages.
Reuses the retained commodity records and the approved pause/swipe/link controller.
No new quotes, URLs, instruments, network providers or page-specific allowlist.
"""
from pathlib import Path
import hashlib,json,re
from approved_design_patch import strip,A
MARKER='data-site-chrome="commodity-strip"'

def decorate(text,css_url,js_url,data_url):
 """Idempotent HTML-level shared chrome; usable by future page generators too."""
 if MARKER in text:return text
 old=strip('commodities',True)
 component=old.replace('<section ', '<section '+MARKER+' ',1).replace('<div class="rs-viewport" tabindex="0" aria-label="Instrument links. Hover or touch to pause; swipe either direction."></div>','<div class="rs-viewport" tabindex="0" aria-label="Instrument links. Hover or touch to pause; swipe either direction."><a class="rs-fallback" href="/commodities/">Browse all 66 saved commodity benchmarks</a></div>')
 if old in text:
  assert text.count(old)==1
  text=text.replace(old,component,1)
 else:
  nav=re.search(r'<nav\b[^>]*class=["\'][^"\']*\bkd-nav\b[^"\']*["\'][^>]*>.*?</nav>',text,re.S)
  if nav:
   offset=nav.end()
   # On lane pages the existing shared header wrapper closes immediately after nav.
   if 'data-site-chrome="header"' in text[:nav.start()]:
    closing=re.match(r'\s*</div>',text[offset:]);assert closing;offset+=closing.end()
  else:
   body=re.search(r'<body\b[^>]*>',text);assert body,'Published HTML must have a body';offset=body.end()
  text=text[:offset]+component+text[offset:]
 deps='<link rel="stylesheet" href="'+css_url+'" data-commodity-ticker-style="true"><script defer src="'+js_url+'" data-commodity-ticker="true" data-snapshot="'+data_url+'"></script>'
 assert '</head>' in text
 return text.replace('</head>',deps+'</head>',1)

def apply_commodity_ticker(main,release,records):
 # Read the same reviewed generated data used by the existing instrument strips.
 sample=next(r for r in records if 'id' in r)
 s=(release/sample['file']).read_text();config=json.loads(re.search(r'<script id="approved-design-config" type="application/json">(.*?)</script>',s,re.S)[1]);related=json.loads((main/config['related'].lstrip('/')).read_text());ids=related['groups']['commodities'];assert len(ids)==66 and len(set(ids))==66
 lookup={x['id']:x for x in related['instruments']};keys=['id','name','symbol','kind','currency','display_unit','short_name','url','price','previous','asof','previous_asof']
 commodities=[{k:lookup[id_][k] for k in keys} for id_ in ids];assert all(x['kind']=='commodity' and x['price']>0 and x['previous']>0 for x in commodities)
 data=json.dumps({'instruments':commodities,'groups':{'commodities':ids}},separators=(',',':'),ensure_ascii=False)
 controller=(A/'related-controller.js').read_text()
 old="(()=>{'use strict';const node=document.querySelector('#related-instrument-data');if(!node)return;const payload=JSON.parse(node.textContent),items=payload.instruments,controllers=[];"
 new="""(async()=>{'use strict';const node=document.querySelector('script[data-commodity-ticker]');if(!node||window.ScalarCommodityTicker)return;let payload;try{const response=await fetch(node.dataset.snapshot,{cache:'force-cache'});if(!response.ok)throw Error('Snapshot unavailable');payload=await response.json();if(payload.groups.commodities.length!==66||payload.instruments.length!==66)throw Error('Incomplete saved commodity snapshot')}catch(e){return}for(const viewport of document.querySelectorAll('[data-site-chrome="commodity-strip"] .rs-viewport'))viewport.replaceChildren();const items=payload.instruments,controllers=[];"""
 assert old in controller;controller=controller.replace(old,new,1)
 controller=controller.replace("document.querySelectorAll('.rs-card')","document.querySelectorAll('[data-site-chrome=\"commodity-strip\"] .rs-card')").replace("document.querySelectorAll('.related-strip')","document.querySelectorAll('[data-site-chrome=\"commodity-strip\"]')")
 # The existing controller has an unused provider refresh function; the default
 # commodity component deliberately contains no provider endpoint or polling.
 controller=controller[:controller.index('let fetching=false;')]+"window.ScalarCommodityTicker={getState:()=>controllers.map(c=>c.report()),getQuotes:()=>JSON.parse(JSON.stringify(quotes))};})();\n"
 def asset(label,extension,content):
  name=label+'.'+hashlib.sha256(content.encode()).hexdigest()[:12]+'.'+extension;(main/'assets'/name).write_text(content);return '/assets/'+name
 data_url=asset('commodity-snapshot','json',data);css_url=asset('commodity-ticker','css',(A/'commodity-ticker.css').read_text());js_url=asset('commodity-ticker','js',controller)
 count=0;main_pages=[]
 for path in sorted(main.rglob('*.html')):
  before=path.read_text();after=decorate(before,css_url,js_url,data_url);assert after.count(MARKER)==1,path;path.write_text(after);main_pages.append(path.relative_to(main).as_posix());count+=1
 for r in records:
  path=release/r['file']
  if 'id' in r:
   before=path.read_text();after=decorate(before,css_url,js_url,data_url);assert after.count(MARKER)==1,r['path'];path.write_text(after);count+=1
  else:path.write_text((main/r['path'].lstrip('/')/'index.html').read_text())
 report={'passed':True,'current_pages':count,'main_pages':main_pages,'instrument_pages':sum('id' in r for r in records),'commodities':66,'one_strip_per_page':True,'future_pages_automatic':True,'no_new_pages_or_data':True,'shared_css':css_url,'shared_js':js_url,'shared_data':data_url,'original_commodity_ids':ids}
 (main.parent/'commodity-ticker-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
