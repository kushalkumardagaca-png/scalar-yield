"""Change-specific publication gate; unchanged-site regression is verified by exact hashes."""
from pathlib import Path
import hashlib,json,subprocess
ROOT=Path.cwd();OUT=ROOT/'.deployment'
def read(name):return json.loads((OUT/name).read_text())
a=read('approved-design-validation.json');assert a['passed'] and a['instrument_pages']==30456 and a['lane_pages']==69 and a['source_fields_checked']==567346 and a['actual_observations_preserved']==8904983 and a['all_membership_and_ownership_preserved']
f=read('instrument-folio-validation.json');b=read('instrument-folio-browser-validation.json');s=read('instrument-folio-scope-validation.json');l=read('lane-folio-browser-validation.json');ab=read('approved-design-browser-validation.json')
assert f['passed'] and f['instruments']==30456 and len(f['categories'])==18 and f['observations']==8904983
assert b['passed'] and len(b['browser_checks'])==108 and b['arithmetic_cases']==360 and b['invalid_inputs_rejected'] and b['verified_widths']==[320,393,768,1024,1280,1440]
assert f['assets']==b['assets'] and f['source_files']==b['source_files']
for file,digest in f['source_files'].items():assert hashlib.sha256((ROOT/'tools'/file).read_bytes()).hexdigest()==digest,('Untested instrument source',file)
for key in ['all_69_lane_pages_byte_identical','all_230_other_pages_and_shared_chrome_byte_identical']:assert s[key]
assert s['passed'] and s['unchanged_files']==673
assert l['passed'] and l['lanes']==69 and l['all_lane_search_selection_and_workshop']
assert ab['passed'] and ab['instrument_category_templates']==18 and ab['all_lane_pages']==69
subprocess.run(['python3','tools/test_instrument_folio_scope.py'],check=True)
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
changes=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines();assert changes
assert all(x[3:].startswith('tools/') for x in changes),changes
print('PASS: all instruments, all source fields/history, 18 category calculators, 108 viewports, 69 lane interactions; unrelated site exact-hash unchanged.')
