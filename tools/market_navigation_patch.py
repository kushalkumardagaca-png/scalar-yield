"""Reversible shared Market disclosure; canonical lane URLs and category labels only."""
from pathlib import Path
import hashlib,json,re,html
from lane_folio_patch import CATEGORIES
A=Path(__file__).parent/'design-assets/market-navigation'
OLD='role="link" aria-disabled="true" tabindex="0" data-market-placeholder="true"'
NEW='role="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="syMarketPanel" tabindex="0" data-market-trigger="true"'
def strip_market(s):
 s=re.sub(r'<link\b[^>]*data-market-navigation="stylesheet"[^>]*>','',s)
 s=re.sub(r'<script\b[^>]*data-market-navigation="script"[^>]*></script>','',s)
 return s.replace(NEW,OLD)
def catalogue(release,records):
 fresh=release.parent/'meaningful-taxonomy-catalogue.json'
 if fresh.exists():return json.loads(fresh.read_text())
 groups={}
 for r in records:
  if 'id' in r:continue
  s=(release/r['file']).read_text();title=re.search(r'<title>(.*?)</title>',s,re.S)[1];title=html.unescape(re.sub('<[^>]*>','',title)).removesuffix(' · Scalar Yield').strip()
  g=groups.setdefault(r['category'],{'id':r['category'],'name':CATEGORIES[r['category']][0],'lanes':[]});g['lanes'].append({'name':title,'path':r['path']})
 assert len(groups)==18 and sum(len(g['lanes']) for g in groups.values())==69
 return list(groups.values())
def apply_market_navigation(main,release,records):
 data=catalogue(release,records);js=(A/'runtime.js').read_text().replace('__MARKET_CATALOGUE__',json.dumps(data,ensure_ascii=True,separators=(',',':')));css=(A/'layout.css').read_text();assets=[]
 for ext,value in [('css',css),('js',js)]:
  name='market-navigation.'+hashlib.sha256(value.encode()).hexdigest()[:12]+'.'+ext;(main/'assets'/name).write_text(value);assets.append('/assets/'+name)
 deps='<link rel="stylesheet" href="'+assets[0]+'" data-market-navigation="stylesheet"><script defer src="'+assets[1]+'" data-market-navigation="script"></script>'
 files=list(main.rglob('*.html'))+[release/r['file'] for r in records if 'id'in r];n=0
 for p in files:
  before=p.read_text();assert before.count(OLD)==1,p
  after=before.replace(OLD,NEW).replace('</head>',deps+'</head>',1);assert strip_market(after)==before,p;p.write_text(after);n+=1
 for r in records:
  if 'id' not in r:(release/r['file']).write_bytes((main/r['path'].lstrip('/')/'index.html').read_bytes())
 result={'passed':True,'pages':n,'categories':len(data),'lanes':sum(len(c['lanes']) for c in data),'catalogue':data,'assets':assets,'source_files':{str(p.relative_to(Path(__file__).parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),A/'runtime.js',A/'layout.css']},'page_content_and_all_existing_assets_unchanged':True};assert n==len(files)
 (main.parent/'market-navigation-validation.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 root=Path(__file__).resolve().parents[1];out=root/'.deployment';records=json.loads((out/'release/route-manifest.json').read_text())['records'];apply_market_navigation(out/'main',out/'release',records)
 for r in records:
  if 'id'in r:(out/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html').write_bytes((out/'release'/r['file']).read_bytes())
