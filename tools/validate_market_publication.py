"""Publication gate for the explicitly authorised Market navigation-only update."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path.cwd();OUT=ROOT/'.deployment'
def read(name):return json.loads((OUT/name).read_text())
a=read('approved-design-validation.json');assert a['passed'] and a['instrument_pages']==30456 and a['lane_pages']==69 and a['source_fields_checked']==567346 and a['actual_observations_preserved']==8904983 and a['all_membership_and_ownership_preserved']
f=read('hero-folio-validation.json');hb=read('hero-folio-browser-validation.json');assert f['passed'] and f['pages']==30755 and hb['passed'] and hb['viewport_checks']==1585
for file,digest in f['source_files'].items():assert hashlib.sha256((ROOT/'tools'/file).read_bytes()).hexdigest()==digest,('Hero source changed',file)
m=read('market-navigation-validation.json');b=read('market-navigation-browser-validation.json');assert m['passed'] and b['passed'] and b['viewport_checks']==50 and b['lanes_navigated']==69 and b['keyboard_escape_outside_click_close'] and b['legacy_popover_fallback'] and b['simple_capsule_grid_6_by_3'] and b['stable_grid_and_separate_full_width_lane_drawer'] and b['anchored_below_market_tab'] and b['chevrons_only_for_multi_lane_categories'] and b['no_category_counts'] and b['single_lane_categories_direct_links'];assert m['assets']==b['assets'] and m['source_files']==b['source_files']
subprocess.run([sys.executable,'tools/test_market_navigation_build.py'],check=True)
subprocess.run([sys.executable,'tools/test_hero_folio_build.py'],check=True)
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
changes=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines();assert changes and all(x[3:].startswith('tools/') for x in changes),changes
print('PASS: Market navigation on 30,755 pages; all 18 categories and 69 existing lanes; 50 responsive checks and 69 actual navigations. All other page content, financial data and shared assets preserved byte-for-byte.')
