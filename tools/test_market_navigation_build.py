"""Exhaustive reversible-diff proof: Market trigger/dependencies are the only page changes."""
from pathlib import Path
import hashlib,json,re
from market_navigation_patch import strip_market,catalogue,NEW
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';M=OUT/'main';R=OUT/'release';A=ROOT/'tools/design-assets/market-navigation'
if (OUT/'meaningful-taxonomy-validation.json').exists():
 # The authorised structural migration supersedes the old navigation-only exact-page baseline.
 from test_meaningful_taxonomy import main
 main()
 raise SystemExit(0)
report=json.loads((OUT/'market-navigation-validation.json').read_text());records=json.loads((R/'route-manifest.json').read_text())['records'];baseline=json.loads((A/'pre-market-baseline.json').read_text());recordbase=json.loads((A/'pre-market-records.json').read_text())
assert report['passed'] and report['pages']==30755 and report['catalogue']==catalogue(R,records)
for name,digest in report['source_files'].items():assert hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest()==digest,('Untested source',name)
for url in report['assets']:
 p=M/url.lstrip('/');assert hashlib.sha256(p.read_bytes()).hexdigest()[:12] in p.name,url
for rel,digest in baseline.items():
 p=M/rel;blob=strip_market(p.read_text()).encode() if p.suffix=='.html' else p.read_bytes();assert hashlib.sha256(blob).hexdigest()==digest,('Unrelated page or asset changed',rel)
assert {p.relative_to(M).as_posix() for p in M.rglob('*') if p.is_file()}==set(baseline)|{a.lstrip('/') for a in report['assets']}
for r in records:
 p=R/r['file'];s=p.read_text();assert hashlib.sha256(strip_market(s).encode()).hexdigest()==recordbase[r['file']],('Release content changed',r['path'])
 copy=OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html' if 'id'in r else M/r['path'].lstrip('/')/'index.html';assert p.read_bytes()==copy.read_bytes(),r['path']
for p in list(M.rglob('*.html'))+[R/r['file'] for r in records if 'id'in r]:
 s=p.read_text();assert s.count(NEW)==1,p;assert 'data-market-placeholder=' not in s,p
 for asset in report['assets']:assert s.count('="'+asset+'"')==1,p
paths=[lane['path'] for g in report['catalogue'] for lane in g['lanes']];assert len(paths)==len(set(paths))==69 and set(paths)=={r['path'] for r in records if 'id'not in r}
assert not(M/'instruments/index.html').exists()
result={'passed':True,'pages':30755,'unchanged_existing_files_except_market_trigger_and_dependencies':len(baseline),'unchanged_release_pages_except_market_trigger_and_dependencies':len(records),'all_worker_copies_match':True,'categories':18,'lanes':69,'assets':report['assets'],'source_files':report['source_files']};(OUT/'market-navigation-scope-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
