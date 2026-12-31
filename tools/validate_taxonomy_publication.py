"""Explicitly authorised taxonomy migration: financial, route and browser gate."""
from pathlib import Path
import json,hashlib,subprocess,sys,re
root=Path.cwd();out=root/'.deployment'
def read(name):return json.loads((out/name).read_text())
subprocess.run([sys.executable,'tools/test_meaningful_taxonomy.py'],check=True)
subprocess.run([sys.executable,'tools/test_lane_learning.py'],check=True)
a=read('meaningful-taxonomy-test-validation.json');m=read('market-navigation-validation.json');b=read('market-navigation-browser-validation.json');l=read('lane-folio-browser-validation.json')
assert a['passed'] and a['instruments']==30456 and a['categories']==18 and a['observations_preserved']==8904983
assert b['passed'] and b['categories']==18 and b['lanes_navigated']==a['lanes'] and b['gap_free_taxonomy_grid'] and b['stable_grid_and_adjacent_lane_flyout'] and b['hover_and_touch_open']
assert b['independent_hover_lifetimes'] and b['click_pins_until_outside_click']
assert m['assets']==b['assets'] and m['source_files']==b['source_files']
assert l.get('taxonomy_source_files')==a['source_files']
assert l['assets']==read('lane-folio-validation.json')['assets'] and l['source_files']==read('lane-folio-validation.json')['source_files']
assert l['passed'] and l['lanes']==a['lanes'] and l['rows']==30456 and l['all_lane_search_selection_and_workshop']
for file,digest in {**a['source_files'],**m['source_files']}.items():assert hashlib.sha256((root/'tools'/file).read_bytes()).hexdigest()==digest,('untested source',file)
if (out/'atlas-observatory-validation.json').exists():
 trim=read('atlas-hub-trim-validation.json');tb=read('atlas-hub-trim-browser-validation.json')
 assert trim['passed'] and trim['all_nonselected_markup_byte_identical'] and trim['removed_every_economy_section'] and trim['all_scripts_unchanged'] and tb['passed']
 assert trim['source_sha256']==hashlib.sha256((root/'tools/atlas_hub_trim.py').read_bytes()).hexdigest()
 cr=read('atlas-country-refresh-validation.json');cb=read('atlas-country-refresh-browser-validation.json')
 assert cr['passed'] and cb['passed'] and cb['country_pages']==186 and cb['viewport_checks']==744 and cb['tax_examples']==10 and cb['source_fidelity_and_exact_authorized_scope']
 assert cr['source_files']==cb['source_files'] and cr['assets']==cb['assets']
 for rel,digest in cr['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested country refresh',rel)
 atlas=read('atlas-observatory-validation.json');ab=read('atlas-observatory-browser-validation.json')
 assert atlas['passed'] and atlas['preserved_all_original_text'] and ab['passed'] and ab['pages']==len(atlas['pages']) and ab['country_pages']==186
 tc=read('atlas-tax-band-colors-validation.json');assert tc['passed'] and tc['countries']==10 and tc['income_range_widths_unchanged'] and tc['distinct_theme_shades'] and tc['unused_bands_hatched'] and tc['assets']==atlas['assets']
 assert ab['source_files']==atlas['source_files'] and ab['assets']==atlas['assets']
 ac=read('atlas-controls-validation.json');assert ac['passed'] and all(ac[k] for k in ['country_search_selection','comparison_cards','ranking_metric_switch','board_search','manual_notes'])
 assert atlas['css_only'] and atlas['all_bodies_byte_identical'] and atlas['original_scripts_unchanged']
 css=(root/'tools/design-assets/atlas/theme.css').read_text();props=set(re.findall(r'(?:[;{])\s*([-a-zA-Z]+)\s*:',css))
 assert not props.intersection({'display','position','width','height','min-width','max-width','margin','padding','gap','grid-template-columns','grid-template-rows','flex-direction','order','transform','font-size','line-height','letter-spacing'}),'Atlas must remain paint-only'
 assert ab['css_only'] and ab['body_and_scripts_unchanged'] and ab['original_note_pause'] and ab['layout_modes_sizes_spacing_unchanged']
 assert ab['reduced_motion'] and ab['directory_search_and_reset'] and ab['no_browser_errors']
 for rel,digest in atlas['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested Atlas source',rel)
 for item in atlas['pages']:assert hashlib.sha256((out/'main'/item['path'].lstrip('/')/'index.html').read_bytes()).hexdigest()==item['sha256'],item
cd=read('commodity-direct-validation.json');cdb=read('commodity-direct-browser-validation.json')
assert cd['passed'] and cdb['passed'] and cd['rows']==cdb['rows']==66 and cdb['viewport_checks']==12 and cdb['header_tab_opens_full_lane'] and cdb['search_selection_instrument_links_and_calculator']
assert cd['source_files']==cdb['source_files'] and cd['sha256']==cdb['sha256']
for rel,digest in cd['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested direct Commodity source',rel)
assert (out/'main'/cd['entry_path'].lstrip('/')/'index.html').read_bytes()==(out/'main'/cd['original_lane_path'].lstrip('/')/'index.html').read_bytes()
cu=read('currency-preference-validation.json');cub=read('currency-preference-browser-validation.json')
assert cu['passed'] and cub['passed'] and cu['instrument_pages']==30456 and cu['total_pages']==cub['total_pages'] and cub['responsive_dropup_checks']==20
assert cub['all_original_html_bodies_and_values_unchanged'] and cub['original_values_quantities_percentages_calculations_and_urls_unchanged'] and cub['session_only_preference_and_cross_page_navigation'] and cub['rate_failure_retains_source_amounts']
assert cub['assets']==cu['assets'] and cub['source_files']==cu['source_files']
for rel,digest in cu['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested currency preference',rel)
single=read('currency-single-display-browser-validation.json')
assert single['passed'] and single['single_rendered_currency_only'] and single['no_secondary_equivalents'] and single['heading_and_embedded_amounts']
assert single['currency_input_bridges_tested'] and single['source_data_and_calculations_preserved'] and single['chart_presentation_converted_without_source_mutation']
assert single['all_lane_templates_checked']==92 and single['instrument_categories_checked']==18 and single['native_calculator_pages_checked']==29 and single['no_invented_tax_inclusive_prices'] and single['verified_local_quote_contract_and_rejections']
assert single['missing_quotes_and_unsupported_fx_never_become_zero'] and single['homepage_quote_reader_and_declared_currency_tables']
assert single['assets']==cu['assets'] and single['source_files']==cu['source_files']
assert single['test_sha256']==hashlib.sha256((root/'tools/test_currency_single_display.py').read_bytes()).hexdigest()
# A homepage hero change also needs exact scoped source + five-width proof.
if (root/'.deployment'/'home-hero-simplification-browser-validation.json').exists():
 hero=read('home-hero-simplification-browser-validation.json')
 assert hero['browser_passed'] and hero['exact_twelve_examples_preserved'] and hero['only_hero_and_two_homepage_asset_dependencies_changed']
 assert hero['viewports']==[320,393,768,1024,1440] and hero['no_overlapping_notes'] and hero['nojs_first_note']
 for rel,digest in hero['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested homepage hero',rel)
 if not (out/'hero-readability-browser-validation.json').exists():assert hashlib.sha256((out/'main/index.html').read_bytes()).hexdigest()==hero['after_sha256']
# Site-wide extension: exact asset-only scope and all noninstrument pages plus
# the longest-title example from each instrument family must pass browser checks.
if (out/'hero-readability-validation.json').exists():
 hr=read('hero-readability-validation.json');hb=read('hero-readability-browser-validation.json')
 assert hr['passed'] and hr['pages']==cu['total_pages'] and hr['instrument_pages']==30456
 assert hr['all_html_except_hero_dependencies_byte_identical'] and hb['passed'] and not hb['smoke_only']
 assert hb['noninstrument_pages']==hr['pages']-30456 and hb['instrument_category_samples']==18
 assert hb['no_overflow_or_overlapping_notes'] and hb['requested_clutter_hidden'] and hb['large_readable_typography'] and hb['nojs_print_reduced_motion_keyboard']
 assert hb['assets']==hr['assets']
 if hb['source_files']!=hr['source_files']:
  # The previous exhaustive site-wide layout proof remains valid only when
  # its exact CSS/runtime are unchanged. The only allowed integration change
  # calls the separately scoped, fully tested numerical-note replacement.
  edu=read('financial-sticky-lessons-validation.json');eb=read('financial-sticky-lessons-browser-validation.json')
  assert edu['passed'] and edu['arithmetic_verified'] and edu['only_target_sticky_notes_changed']
  assert edu['lane_pages']==92 and edu['commodity_instruments']==66 and edu['category_pages']==17
  assert eb['passed'] and eb['worked_notes_only'] and not eb['smoke_only'] and eb['browser_pages']==176
  assert eb['assets']==hr['assets']
  instrument_overlay=(out/'all-instrument-numerical-notes-validation.json').exists()
  if not instrument_overlay:assert eb['source_files']==hr['source_files']
  assert eb['no_overflow_or_overlapping_notes'] and eb['large_readable_typography'] and eb['requested_clutter_hidden']
  assert edu['source_sha256']==hashlib.sha256((root/'tools/financial_sticky_lessons.py').read_bytes()).hexdigest()
  wire=" from financial_sticky_lessons import apply_financial_sticky_lessons\n apply_financial_sticky_lessons(main,release,records,Path(__file__).resolve().parents[1])\n"
  current=(root/'tools/hero_readability_patch.py').read_text();assert current.count(wire)==1
  normalized=current.replace(wire,'',1)
  if instrument_overlay:
   extra=" from all_instrument_numerical_notes import apply_all_instrument_numerical_notes\n apply_all_instrument_numerical_notes(main,release,records)\n"
   assert current.count(extra)==1
   assert hashlib.sha256(current.replace(extra,'',1).encode()).hexdigest()==eb['source_files']['hero_readability_patch.py']
   normalized=normalized.replace(extra,'',1)
   all_notes=read('all-instrument-numerical-notes-validation.json');ns=read('all-instrument-numerical-notes-static-validation.json');nb=read('all-instrument-numerical-notes-browser-validation.json')
   assert all_notes['passed'] and ns['passed'] and nb['passed']
   assert ns['all_instrument_pages']==30456 and ns['categories']==nb['categories']==18
   assert ns['original_non_note_markup_unchanged'] and ns['arithmetic_verified'] and nb['all_have_numeric_notes'] and nb['selected_currency_passed'] and nb['no_overflow']
   assert ns['source_sha256']==nb['source_sha256']==all_notes['source_sha256']==hashlib.sha256((root/'tools/all_instrument_numerical_notes.py').read_bytes()).hexdigest()
   assert ns['manifest_sha256']==hashlib.sha256((out/'release/route-manifest.json').read_bytes()).hexdigest()
   for key,digest in eb['source_files'].items():
    if key!='hero_readability_patch.py':assert hr['source_files'][key]==digest
  assert hashlib.sha256(normalized.encode()).hexdigest()==hb['source_files']['hero_readability_patch.py']
  assert set(hb['source_files'])==set(hr['source_files'])
  for key,digest in hb['source_files'].items():
   if key!='hero_readability_patch.py':assert hr['source_files'][key]==digest
  # Every changed note is the deterministic, audited worked example. All
  # bytes outside that note must remain exactly the validated baseline.
  from financial_sticky_lessons import render,validate_arithmetic
  assert validate_arithmetic()
  note_pattern=r'<aside\b[^>]*class="[^"]*\b(?:lp-growth-note|ip-note)\b[^"]*"[^>]*>.*?</aside>'
  route_map={r['path']:r for r in read('release/route-manifest.json')['records']if 'id'in r}
  for item in edu['pages']:
   page=out/'release'/route_map[item['path']]['file']if item['instrument']else out/'main'/item['path'].lstrip('/')/'index.html'
   text=page.read_text();assert hashlib.sha256(text.encode()).hexdigest()==item['sha256']
   assert hashlib.sha256(re.sub(note_pattern,'NOTE',text,count=1,flags=re.S).encode()).hexdigest()==item['non_note_sha256']
   assert re.search(note_pattern,text,re.S)[0].find('data-financial-lesson="worked-example"')>=0
 else:assert hb['source_files']==hr['source_files']
 for rel,digest in hr['source_files'].items():assert hashlib.sha256((root/'tools'/rel).read_bytes()).hexdigest()==digest,('Untested site-wide hero',rel)
 routes={r['path']:r for r in read('release/route-manifest.json')['records'] if 'id'in r}
 for item in hr['records']:
  p=out/'release'/routes[item['path']]['file']if item['kind']=='instrument'else out/'main'/item['path'].lstrip('/')/'index.html'if item['path'].endswith('/')else out/'main'/item['path'].lstrip('/')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],('Untested final hero page',item['path'])
subprocess.run(['node','tools/test_currency_edge.mjs'],check=True)
subprocess.run([sys.executable,'tools/sitemap_publication.py'],check=True)
subprocess.run([sys.executable,'tools/retired_routes.py'],check=True)
subprocess.run([sys.executable,'tools/test_bing_url_submission.py'],check=True)
changes=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines();assert changes and all(x[3:].startswith('tools/') or x[3:]=='.github/workflows/bing-url-submission.yml' for x in changes),changes
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
print('PASS: meaningful taxonomy, exact financial data/history/calculators, redirects, Worker capacity, lane interactions and Market browser checks.')
