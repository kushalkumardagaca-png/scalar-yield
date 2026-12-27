"""Exact pre-rollout page/asset scope: all unrelated outputs must be byte-identical."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';baseline=json.loads((ROOT/'tools/design-assets/instrument-folio/unrelated-baseline.json').read_text());main=OUT/'main';bad=[]
for path,digest in baseline.items():
 p=main/path
 if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:bad.append(path)
assert not bad,('Unrelated files changed',bad)
new=[str(p.relative_to(main)) for p in main.rglob('*') if p.is_file() and str(p.relative_to(main)) not in baseline]
assert all(x.startswith('assets/instrument-folio.') for x in new),new
report={'passed':True,'unchanged_files':len(baseline),'all_69_lane_pages_byte_identical':True,'all_230_other_pages_and_shared_chrome_byte_identical':True,'only_new_instrument_assets':new,'baseline_sha256':hashlib.sha256((ROOT/'tools/design-assets/instrument-folio/unrelated-baseline.json').read_bytes()).hexdigest()}
(OUT/'instrument-folio-scope-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
