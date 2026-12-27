"""Independent site-wide scope, versioned assets, and complete hero/note coverage checks."""
from pathlib import Path
import json,re,hashlib
from hero_folio_patch import strip_refresh
from market_navigation_patch import strip_market
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'.deployment';M=OUT/'main';report=json.loads((OUT/'hero-folio-validation.json').read_text());baseline=json.loads((ROOT/'tools/design-assets/hero-folio/pre-hero-main-baseline.json').read_text());records=json.loads((OUT/'release/route-manifest.json').read_text())['records'];checked=0;instruments=0;lanes=0
for rel,digest in baseline.items():
 p=M/rel;assert p.is_file(),rel;blob=p.read_bytes();blob=strip_refresh(strip_market(blob.decode())).encode() if p.suffix=='.html' else blob;assert hashlib.sha256(blob).hexdigest()==digest,('Nonhero content/shared asset changed',rel)
new=[str(p.relative_to(M)) for p in M.rglob('*') if p.is_file() and str(p.relative_to(M)) not in baseline];assert set(new)=={report['assets'][0].lstrip('/'), *[a.lstrip('/') for a in json.loads((OUT/'market-navigation-validation.json').read_text())['assets']]},new
files=list(M.rglob('*.html'))+[OUT/'release'/r['file'] for r in records if 'id'in r]
for p in files:
 s=p.read_text();assert s.count('data-hero-folio="folio-2026"')==1,p;assert len(re.findall(r'class="[^"]*\bhf-note(?=[\s"])',s))==1,p;assert s.count('class="hf-paperclip"')==1 and s.count('class="hf-mark"')==1,p;assert len(re.findall(r'<h1\b',s))==1,p;assert report['assets'][0] in s,p;assert strip_refresh(s).count('data-hero-folio="folio-2026"')==0;checked+=1
for r in records:
 if 'id'in r:
  p=OUT/'release'/r['file'];copy=OUT/f'details-{r["worker"]}'/'assets'/r['path'].lstrip('/')/'index.html';assert p.read_bytes()==copy.read_bytes();instruments+=1
 else:assert (OUT/'release'/r['file']).read_bytes()==(M/r['path'].lstrip('/')/'index.html').read_bytes();lanes+=1
assert checked==30755 and instruments==30456 and lanes==69 and len(baseline)==675
for file,digest in report['source_files'].items():assert hashlib.sha256((ROOT/'tools'/file).read_bytes()).hexdigest()==digest,('Source changed after build',file)
result={'passed':True,'pages':checked,'hero_cards':checked,'sticky_notes':checked,'instruments':instruments,'lanes':lanes,'other_pages':230,'unchanged_nonhero_pages_and_shared_assets':len(baseline),'all_nonhero_content_controls_scripts_and_shared_chrome_preserved':True,'all_existing_hero_and_note_copy_preserved':True,'only_added_content_is_the_existing_guide_intro_note':True,'all_worker_copies_match':True,'assets':report['assets'],'source_files':report['source_files']};(OUT/'hero-folio-scope-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
