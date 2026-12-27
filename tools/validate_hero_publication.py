"""Publication gate for the explicitly authorised site-wide hero/note-only update."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path.cwd();OUT=ROOT/'.deployment'
def read(name):return json.loads((OUT/name).read_text())
a=read('approved-design-validation.json');assert a['passed'] and a['instrument_pages']==30456 and a['lane_pages']==69 and a['source_fields_checked']==567346 and a['actual_observations_preserved']==8904983 and a['all_membership_and_ownership_preserved']
f=read('hero-folio-validation.json');b=read('hero-folio-browser-validation.json');s=read('hero-folio-scope-validation.json');calc=read('site-design-functions-validation.json')
assert f['passed'] and f['pages']==f['hero_cards']==f['sticky_notes']==30755 and len(f['noninstrument_pages'])==299 and len(f['instrument_longest_title_samples'])==18
assert b['passed'] and b['pages_checked']==317 and b['viewport_checks']==1585 and b['verified_widths']==[320,393,768,1024,1440]
assert b['all_299_noninstrument_pages'] and b['all_18_instrument_categories_longest_titles'] and b['all_69_lane_search_and_async_selection'] and b['all_18_instrument_holding_calculators'] and b['print_and_nojs_fallbacks']
assert f['assets']==b['assets']==s['assets'] and f['source_files']==b['source_files']==s['source_files']
for file,digest in f['source_files'].items():assert hashlib.sha256((ROOT/'tools'/file).read_bytes()).hexdigest()==digest,('Untested hero source',file)
assert s['passed'] and s['unchanged_nonhero_pages_and_shared_assets']==675 and s['all_nonhero_content_controls_scripts_and_shared_chrome_preserved']
assert calc['passed'] and calc['calculator_pages_checked']==27 and calc['original_outputs_and_input_currency_changes_unchanged']
subprocess.run([sys.executable,'tools/test_hero_folio_build.py'],check=True)
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
changes=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines();assert changes and all(x[3:].startswith('tools/') for x in changes),changes
print('PASS: 30,755 heroes and sticky notes; 1,585 responsive checks; all original financial fields/history, page-specific copy, lower content, controls and shared chrome preserved.')
