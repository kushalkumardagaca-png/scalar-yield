"""Refresh only the two shared Market dependencies in an already verified prepared build.
Checks that stripping Market dependencies gives byte-identical HTML, syncs manifests/Workers.
The normal CI build still generates the same assets from prepare_selected.py.
"""
from pathlib import Path
import hashlib,json
from market_navigation_patch import strip_market,A
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment'
def sha(b):return hashlib.sha256(b).hexdigest()
def atomic(p,data):
 tmp=p.with_name(p.name+'.market-refresh');tmp.write_bytes(data);tmp.replace(p)
def main():
 report=json.loads((OUT/'market-navigation-validation.json').read_text());old=report['assets'];new=[]
 for ext,value in [('css',(A/'layout.css').read_text()),('js',(A/'runtime.js').read_text().replace('__MARKET_CATALOGUE__',json.dumps(report['catalogue'],ensure_ascii=True,separators=(',',':'))))]:
  url='/assets/market-navigation.'+sha(value.encode())[:12]+'.'+ext;(OUT/'main'/url.lstrip('/')).write_text(value);new.append(url)
 manifest=OUT/'release/route-manifest.json';v=json.loads(manifest.read_text());records=v['records'];files=list((OUT/'main').rglob('*.html'))+[OUT/'release'/r['file'] for r in records if 'id'in r]
 for p in files:
  before=p.read_text();after=before
  for x,y in zip(old,new):after=after.replace(x,y)
  assert strip_market(before)==strip_market(after),p
  if after!=before:atomic(p,after.encode())
 for i,r in enumerate(records):
  p=OUT/'release'/r['file']
  if 'id'not in r:atomic(p,(OUT/'main'/r['path'].lstrip('/')/'index.html').read_bytes())
  r['sha256']=sha(p.read_bytes());r['bytes']=p.stat().st_size
  if 'id'in r:atomic(OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html',p.read_bytes())
  if (i+1)%10000==0:print('Refreshed dependency and Worker copies:',i+1,flush=True)
 manifest.write_text(json.dumps(v,separators=(',',':')));report['assets']=new
 for rel in report['source_files']:report['source_files'][rel]=sha((ROOT/'tools'/rel).read_bytes())
 (OUT/'market-navigation-validation.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Market-only refresh complete; all stripped HTML byte-identical.',flush=True)
if __name__=='__main__':main()
