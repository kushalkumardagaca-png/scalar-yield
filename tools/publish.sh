#!/usr/bin/env bash
# Sole approved entrypoint: local validated source publication -> ordered CI deploy.
set -euo pipefail
cd "$(dirname "$0")/.."
MSG="${1:-Publish approved instrument and lane design}"
if [[ "${GITHUB_ACTIONS:-}" == "true" ]]; then
  exec python3 tools/deploy_selected.py
fi
# The instrument rollout has its own exhaustive data/browser gate and exact-hash
# regression proof for every unchanged lane/service/chrome output.
if [[ -f .deployment/meaningful-taxonomy-validation.json ]]; then
  python3 tools/validate_taxonomy_publication.py
elif [[ -f .deployment/market-navigation-validation.json ]]; then
  python3 tools/validate_market_publication.py
elif [[ -f .deployment/hero-folio-validation.json ]]; then
  python3 tools/validate_hero_publication.py
elif [[ -f .deployment/instrument-folio-scope-validation.json ]]; then
  python3 tools/validate_instrument_publication.py
else
# Only a complete, locally verified existing-scope build can enqueue production.
python3 - <<'PY'
from pathlib import Path
import json,subprocess
root=Path.cwd();v=json.loads((root/'.deployment/approved-design-validation.json').read_text());b=json.loads((root/'.deployment/approved-design-browser-validation.json').read_text())
assert v['passed'] and v['instrument_pages']==30456 and v['lane_pages']==69 and v['categories']==18
assert v['all_original_field_values_preserved'] and v['all_membership_and_ownership_preserved'] and v['actual_observations_preserved']==8904983
assert b['passed'] and b['instrument_category_templates']==18 and b['all_lane_pages']==69
t=json.loads((root/'.deployment/site-design-browser-validation.json').read_text());f=json.loads((root/'.deployment/site-design-functions-validation.json').read_text());assert t['passed'] and t['existing_pages_checked']==230 and t['viewport_checks']==1150 and t['verified_widths']==[320,393,768,1024,1440];assert f['passed'] and f['calculator_pages_checked']==27
assert t['shared_css']==json.loads((root/'.deployment/site-design-validation.json').read_text())['shared_css']
p=json.loads((root/'.deployment/editorial-design-validation.json').read_text());assert p['passed'] and p['page_design_families']==19 and p['mobile_desktop_checks']==38 and p['no_playful_overlays'] and p['print_full_text'] and p['boxed_about_method_cards'] and p['no_javascript_fallback'];assert p['shared_css']==t['shared_css'];assert p['shared_js']==json.loads((root/'.deployment/site-design-validation.json').read_text())['shared_js']
c=json.loads((root/'.deployment/commodity-ticker-browser-validation.json').read_text());d=json.loads((root/'.deployment/commodity-ticker-validation.json').read_text());assert c['passed'] and c['all_current_html_pages']==d['current_pages'] and c['commodities_per_page']==66 and c['one_instance_per_page'] and c['hover_and_touch_pause'] and c['bidirectional_drag_keyboard_and_resume'] and c['future_page_fixture_and_idempotence'];assert all(c[k]==d[k] for k in ['shared_css','shared_js','shared_data'])
w=json.loads((root/'.deployment/wordmark-motion-validation.json').read_text());assert w['passed'] and w['existing_html_pages']==30755 and w['responsive_header_checks']==25 and w['name_only_icon_unchanged'] and w['reduced_motion_static_name'];assert w['shared_css']==json.loads((root/'.deployment/validation.json').read_text())['site_chrome']['navigation_stylesheet']
import hashlib
lane=json.loads((root/'.deployment/lane-folio-validation.json').read_text());lb=json.loads((root/'.deployment/lane-folio-browser-validation.json').read_text())
assert lane['passed'] and lb['passed'] and lane['lanes']==lb['lanes']==69 and lane['rows']==lb['rows']==30456
assert lb['all_lane_search_selection_and_workshop'] and lb['drift_and_hover'] and lb['verified_widths']==[320,393,768,1024,1280,1440]
assert lane['assets']==lb['assets'] and lane['source_files']==lb['source_files']
for file,digest in lane['source_files'].items():assert hashlib.sha256((root/'tools'/file).read_bytes()).hexdigest()==digest,('Untested lane source',file)
scope=json.loads((root/'.deployment/lane-editorial-scope-validation.json').read_text());assert scope['passed'] and scope['lane_source_payloads_unchanged']==69 and scope['only_hero_note_and_two_learning_sections_changed']
editorial=json.loads((root/'.deployment/lane-editorial-validation.json').read_text());assert editorial['passed'] and editorial['unique_hero_messages']==69 and editorial['unique_note_messages']==69 and editorial['category_lessons']==18 and editorial['arithmetic_checks']==162
assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='main'
changed=subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],text=True).splitlines()
assert changed,'No reviewed source changes to publish'
for line in changed:
 path=line[3:]
 assert path.startswith('tools/') or path in {'public/about/index.html','public/index.html'},('Unreviewed path outside the approved scope',path)
 if path.startswith('tools/design-assets/service-pages.') or path in {'tools/service_design_patch.py','tools/service_artwork.py'}:
  import hashlib
  service=json.loads((root/'.deployment/service-pages-validation.json').read_text());assert service['passed'] and service['viewport_checks']==20 and service['distinct_page_designs']==4 and service['policy_body_text_and_links_preserved'] and service['approved_palette_only'] and service['consistent_components_within_sections'] and service['financial_only_heroes'] and service['contact_and_privacy_controls'] and service['clipboard_fallback'] and service['print_nojs_keyboard'] and service['unrelated_pages_untouched']
  assert service['redundant_local_navigation_removed'] and service['decorative_numbering_removed']
  assert service['consistent_heading_typeface'] and service['heading_designs']==6 and service['heading_animation_and_reduced_motion_verified']
  for rel,digest in service['source_hashes'].items():assert digest==hashlib.sha256((root/'public'/rel).read_bytes()).hexdigest()
  for ext in ['css','js']:assert service[ext+'_sha256']==hashlib.sha256((root/('tools/design-assets/service-pages.'+ext)).read_bytes()).hexdigest()
  assert service['helper_sha256']==hashlib.sha256((root/'tools/service_design_patch.py').read_bytes()).hexdigest()
  assert service['bespoke_section_compositions']==47 and service['decorative_art_accessible_and_motion_safe'] and service['artwork_sha256']==hashlib.sha256((root/'tools/service_artwork.py').read_bytes()).hexdigest()
 if path.startswith('tools/design-assets/about-signature.'):
  import hashlib
  a=json.loads((root/'.deployment/about-signature-validation.json').read_text());assert a['passed'] and a['source_unchanged'] and a['viewport_checks']==7 and a['interactions_keyboard_print_nojs'] and a['approved_orbital_logo_preserved'] and a['homepage_untouched'] and a['consistent_pattern_within_each_section'] and a['approved_palette_only']
  assert a['source_sha256']==hashlib.sha256((root/'public/about/index.html').read_bytes()).hexdigest()
  for ext in ['css','js']:assert a[ext+'_sha256']==hashlib.sha256((root/('tools/design-assets/about-signature.'+ext)).read_bytes()).hexdigest()
 if path=='public/index.html':
  import hashlib
  h=json.loads((root/'.deployment/home-redesign-validation.json').read_text());assert h['passed'] and h['source_sha256']==hashlib.sha256((root/path).read_bytes()).hexdigest() and h['viewports']==[320,393,768,1024,1440] and h['existing_lanes']==69 and h['interactive_checks'] and h['shared_header_footer_unchanged'] and h['financial_only_hero']
 if path=='public/about/index.html':
  import hashlib
  a=json.loads((root/'.deployment/about-story-validation.json').read_text());assert a['passed'] and a['source_sha256']==hashlib.sha256((root/path).read_bytes()).hexdigest() and a['viewports']==[320,393,768,1024,1440] and a['biography_and_education_boundary_checked']
print('Publication gate passed: existing 30,456 instruments, 69 lanes, all source fields/history retained, browser checks passed.')
PY
fi
# Expanded discovery has an independent final-overlay proof. Do not weaken the
# original exhaustive financial-data/calculator gates above.
if [[ -f tools/site_discovery_upgrade.py ]]; then
  python3 - <<'DISCOVERY_GATE'
from pathlib import Path
import hashlib,json,os
out=Path(os.environ.get('SY_UPGRADE_OUT','/var/tmp/sy-discovery-stage'))
r=json.loads((out/'site-discovery-upgrade-test-validation.json').read_text());b=json.loads((out/'site-discovery-upgrade-browser-validation.json').read_text())
assert r['passed']and r['canonical_pages']==30795 and r['all_router_routes_tested']
assert b['passed']and b['commodities']==66 and b['currency_chart_cases']==264 and b['zero_quantity_and_inverse_inputs']and b['original_restoration']
assert r['source_files']==b['source_files']
for path,digest in r['source_files'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,('Untested discovery source',path)
assert b['test_sha256']==hashlib.sha256(Path('tools/test_commodity_measurements_browser.py').read_bytes()).hexdigest()
print('PASS: all readable routes, expanded discovery, 66 commodity browser tests and 264 chart/currency checks.')
DISCOVERY_GATE
fi
# Additional authorized publisher identity text has an independent narrow scope.
if [[ -f tools/publisher_identity_expansion.py ]]; then
  python3 tools/publisher_identity_expansion.py --out "${SY_UPGRADE_OUT:-/var/tmp/sy-discovery-stage}" --check
  python3 - <<'IDENTITY_GATE'
from pathlib import Path
import hashlib,json,os
out=Path(os.environ.get('SY_UPGRADE_OUT','/var/tmp/sy-discovery-stage'))
b=json.loads((out/'publisher-identity-expansion-browser-validation.json').read_text())
assert b['passed']and b['viewport_checks']==25 and b['no_overflow']and b['no_browser_errors']
assert b['source_sha256']==hashlib.sha256(Path('tools/publisher_identity_expansion.py').read_bytes()).hexdigest()
assert b['test_sha256']==hashlib.sha256(Path('tools/test_publisher_identity_browser.py').read_bytes()).hexdigest()
print('PASS: identity extension source and25 responsive browser checks.')
IDENTITY_GATE
fi
git add -- tools
# Separately authorised Bing API automation; exact workflow is locally tested.
if [[ -f .github/workflows/bing-url-submission.yml ]]; then git add -- .github/workflows/bing-url-submission.yml; fi
# About narrative and homepage redesign are the separately authorised source edits.
if ! git diff --quiet -- public/about/index.html; then git add -- public/about/index.html; fi
if ! git diff --quiet -- public/index.html; then git add -- public/index.html; fi
git -c user.name='Arena Agent' -c user.email='agent@arena.ai' commit -m "$MSG"
git push origin HEAD:main
printf '\nOrdered deployment queued for commit: '
git rev-parse HEAD
printf 'GitHub Actions invokes this same publisher, stages and verifies before Pages production, with rollback on failure.\n'
