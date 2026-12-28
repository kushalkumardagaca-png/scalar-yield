"""Explicitly authorised taxonomy migration: financial, route and browser gate."""
from pathlib import Path
import json,hashlib,subprocess,sys
root=Path.cwd();out=root/'.deployment'
def read(name):return json.loads((out/name).read_text())
subprocess.run([sys.executable,'tools/test_meaningful_taxonomy.py'],check=True)
a=read('meaningful-taxonomy-test-validation.json');m=read('market-navigation-validation.json');b=read('market-navigation-browser-validation.json');l=read('lane-folio-browser-validation.json')
assert a['passed'] and a['instruments']==30456 and a['categories']==18 and a['observations_preserved']==8904983
assert b['passed'] and b['categories']==18 and b['lanes_navigated']==a['lanes'] and b['gap_free_taxonomy_grid'] and b['stable_grid_and_adjacent_lane_flyout'] and b['hover_and_touch_open']
assert b['independent_hover_lifetimes'] and b['click_pins_until_outside_click']
assert m['assets']==b['assets'] and m['source_files']==b['source_files']
assert l.get('taxonomy_source_files')==a['source_files']
assert l['assets']==read('lane-folio-validation.json')['assets'] and l['source_files']==read('lane-folio-validation.json')['source_files']
assert l['passed'] and l['lanes']==a['lanes'] and l['rows']==30456 and l['all_lane_search_selection_and_workshop']
for file,digest in {**a['source_files'],**m['source_files']}.items():assert hashlib.sha256((root/'tools'/file).read_bytes()).hexdigest()==digest,('untested source',file)
changes=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines();assert changes and all(x[3:].startswith('tools/') for x in changes),changes
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
print('PASS: meaningful taxonomy, exact financial data/history/calculators, redirects, Worker capacity, lane interactions and Market browser checks.')
