"""Exhaustive scope, membership, financial-payload, route and capacity regression gate."""
from pathlib import Path
import collections,gzip,hashlib,json,re
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment'
def sha(v):return hashlib.sha256(v).hexdigest()
def get(s,id):return json.loads(re.search(r'<script type="application/json" id="'+id+r'">(.*?)</script>',s,re.S)[1])
def normalized(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/').encode()
def main():
 data=json.loads(gzip.decompress((ROOT/'tools/taxonomy-data/meaningful-taxonomy.json.gz').read_bytes()));a=data['assignments'];cats=data['categories'];lanes={l['id']:l for c in cats for l in c['lanes']};records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];instruments={r['id']:r for r in records if 'id'in r};baseline=json.loads((OUT/'taxonomy-financial-baseline.json').read_text());nav=json.loads((OUT/'market-navigation-validation.json').read_text());report=json.loads((OUT/'meaningful-taxonomy-validation.json').read_text());seen=set();observations=0;ownership=collections.Counter();max_file=0
 assert set(a)==set(instruments)==set(baseline) and len(a)==30456
 assert len(cats)==18 and len(lanes)==report['lane_pages']==nav['lanes'] and nav['categories']==18
 assert {r['path'] for r in records if 'id'not in r}=={l['path'] for l in lanes.values()}
 assert len(lanes)==92
 for c in cats:
  if c['number']!=17:assert len(c['lanes'])>=4 and min(l['count'] for l in c['lanes'])>=80
  else:assert len(c['lanes'])==1 and c['count']==66
  s=(OUT/'main'/c['path'].lstrip('/')/'index.html').read_text()
  if c['number']==17:
   original=(OUT/'main'/c['lanes'][0]['path'].lstrip('/')/'index.html').read_text()
   assert s==original and len(get(s,'lp-records'))==66,'Commodity entry must be the complete unchanged existing lane'
  else:assert '<h1>'+__import__('html').escape(c['name'])+'</h1>' in s
  for l in c['lanes']:
   assert all(a[id]['lane']==l['id'] and a[id]['category']==c['id'] for id in l['members']);assert len(set(l['members']))==l['count'];assert not seen.intersection(l['members']);seen.update(l['members']);s=(OUT/'main'/l['path'].lstrip('/')/'index.html').read_text();rows=get(s,'lp-records');assert [r['id'] for r in rows]==l['members'];assert len(rows)==l['count'];assert '<h1>'+__import__('html').escape(l['name'])+'</h1>' in s
   assert len(re.findall(r'data-market-trigger="true"',s))==1 and 'id="lane-rows"' in s and len(re.findall(r'<tr tabindex="0"',s))==len(rows)
   assert set(get(s,'lp-detail-payload'))=={rows[0]['id']};assert get(s,'lp-learning-payload')['category']==c['id'];assert 'data-hero-folio="folio-2026"' in s
   if l['unverified']:assert 'Classification still unresolved.' in s
 assert seen==set(a)
 versioned=json.loads((OUT/'main/research/chart-assets-manifest.json').read_text())
 for item in versioned.values():assert sha((OUT/'main'/item['url'].lstrip('/')).read_bytes())==item['sha256']
 for index,(id,r) in enumerate(instruments.items()):
  p=OUT/'release'/r['file'];s=p.read_text();b=baseline[id];assert sha(s.encode())==r['sha256'] and p.stat().st_size==r['bytes'],(id,'final manifest hash')
  for item in versioned.values():assert '="'+item['url']+'"' in s,(id,'versioned chart dependency',item['url'])
  for key,pid in [('chart','chart-data'),('calculator','instrument-folio-config')]:assert sha(normalized(get(s,pid)))==b[key],(id,key)
  if 'financial_body'in b:assert sha(re.search(r'<div class="sy-data-body".*?(?=<section class="ip-workshop)',s,re.S)[0].encode())==b['financial_body'],(id,'financial_body')
  assert r['path']=='/instruments/'+id.lower()+'/' and r['lane']==a[id]['lane'];assert 'data-taxonomy-id="'+id+'"' in s and 'href="'+a[id]['path']+'"' in s
  assert s.count('data-market-trigger="true"')==1 and s.count('data-site-chrome="header"')==1 and s.count('data-site-chrome="footer"')==1
  copy=OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html';assert sha(copy.read_bytes())==sha(p.read_bytes()),(id,'worker copy');ownership[r['worker']]+=1;observations+=len(get(s,'chart-data')['points']);max_file=max(max_file,p.stat().st_size)
  if (index+1)%10000==0:print('Verified financial payloads and detail URLs:',index+1,flush=True)
 assert ownership=={1:20000,2:10456} and observations==8904983
 for w,count in ownership.items():assert sum(p.is_file() for p in (OUT/f'details-{w}'/'assets').rglob('*'))==count<=20000
 redirects=(OUT/'main/_redirects').read_text()
 for old,new in report['redirects'].items():
  for alias in [old,old.rstrip('/'),old+'index.html']:assert alias+' '+new+' 301' in redirects
  assert not (OUT/'main'/old.lstrip('/')/'index.html').exists()
 assert len(report['redirects'])>=69 and not (OUT/'main/instruments/index.html').exists()
 assert all('atlas'not in l['path'] and 'beacon'not in l['path'] and 'crest'not in l['path'] and 'delta'not in l['path'] for l in lanes.values())
 pages=list((OUT/'main').rglob('*.html'))
 assert len(pages)+len(instruments)==nav['pages']
 for page in pages:
  s=page.read_text();assert s.count('data-market-trigger="true"')==1,(str(page),'market trigger');assert s.count('data-hero-folio="folio-2026"')==1,(str(page),'hero count')
  assert not set(re.findall(r'href="([^"]+)"',s)).intersection(report['redirects']),(str(page),'retired navigation')
  for asset in nav['assets']:assert s.count('="'+asset+'"')==1,(str(page),asset)
 for p in (OUT/'main').rglob('*'):
  if p.is_file():max_file=max(max_file,p.stat().st_size)
 assert max_file<25*1024*1024
 for rel,digest in report['source_files'].items():assert sha((ROOT/'tools'/rel).read_bytes())==digest,('stale tested taxonomy source',rel)
 result={'passed':True,'instruments':len(a),'categories':len(cats),'lanes':len(lanes),'observations_preserved':observations,'worker_asset_counts':dict(ownership),'all_memberships_exact':True,'all_financial_payloads_preserved':True,'all_69_old_lane_redirects':True,'max_asset_bytes':max_file,'source_files':report['source_files'],'market_assets':nav['assets']}
 (OUT/'meaningful-taxonomy-test-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2));return result
if __name__=='__main__':main()
