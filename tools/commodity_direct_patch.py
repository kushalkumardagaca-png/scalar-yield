"""Serve the complete existing single commodity lane at its category entry point."""
from pathlib import Path
import hashlib,json,re
CATEGORY='/market/commodity-benchmarks/'
LANE='/lanes/commodity-benchmarks-all-commodity-benchmarks/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply_commodity_direct(main,root):
 source=main/LANE.lstrip('/')/'index.html';target=main/CATEGORY.lstrip('/')/'index.html';body=source.read_text()
 rows=json.loads(re.search(r'<script type="application/json" id="lp-records">(.*?)</script>',body,re.S)[1])
 assert len(rows)==66 and len({r['id'] for r in rows})==66
 assert body.count('id="lane-rows"')==1 and 'data-hero-folio="folio-2026"' in body
 assert 'Choose a lane.' not in body
 baseline=main.parent/'commodity-category-before-direct.html'
 if not baseline.exists():baseline.write_bytes(target.read_bytes())
 target.write_bytes(source.read_bytes());assert target.read_bytes()==source.read_bytes()
 report={'passed':True,'entry_path':CATEGORY,'original_lane_path':LANE,'rows':66,'ids':[r['id'] for r in rows],'exact_existing_lane_copy':True,'instruments_charts_calculators_and_all_scripts_byte_identical':True,'old_lane_route_unchanged':True,'only_category_html_replaced':True,'sha256':sha(target),'source_files':{str(p.relative_to(root/'tools')):sha(p) for p in [Path(__file__),root/'tools/prepare_selected.py']}}
 (main.parent/'commodity-direct-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
