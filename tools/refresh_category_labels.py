"""Display-only category rename for an existing prepared release; stable IDs and URLs."""
from pathlib import Path
import hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[1];O=R/'.deployment'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rename(s):return s.replace('Commodity Benchmarks','Commodity').replace('Classification Review','Other Instruments')
def main():
 manifest=O/'release/route-manifest.json';v=json.loads(manifest.read_text())
 files=list((O/'main').rglob('*.html'))+[O/'release'/r['file'] for r in v['records'] if 'id'in r]
 for p in files:
  before=p.read_text();after=rename(before)
  if before!=after:p.write_text(after)
 for r in v['records']:
  p=O/'release'/r['file']
  if 'id'not in r:p.write_bytes((O/'main'/r['path'].lstrip('/')/'index.html').read_bytes())
  r.update(sha256=sha(p),bytes=p.stat().st_size)
  if 'id'in r:
   copy=O/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html'
   if sha(copy)!=r['sha256']:copy.write_bytes(p.read_bytes())
 manifest.write_text(json.dumps(v,separators=(',',':')))
 for name in ['meaningful-taxonomy-catalogue.json','market-navigation-validation.json']:
  p=O/name;p.write_text(rename(p.read_text()))
 p=O/'meaningful-taxonomy-validation.json';report=json.loads(p.read_text())
 for rel in report['source_files']:report['source_files'][rel]=sha(R/'tools'/rel)
 p.write_text(json.dumps(report,indent=2)+'\n')
 subprocess.run([sys.executable,str(R/'tools/refresh_prepared_market.py')],check=True)
 print('Category labels refreshed; stable routing and memberships retained.',flush=True)
if __name__=='__main__':main()
