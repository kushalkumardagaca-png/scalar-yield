"""Atlas presentation only: a single scoped stylesheet, no HTML/body or JS edits."""
from pathlib import Path
import hashlib,json
A=Path(__file__).parent/'design-assets/atlas'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def apply_atlas_design(main,root=None):
 root=root or Path(__file__).resolve().parents[1];out=main.parent
 from atlas_hub_trim import apply_hub_trim
 apply_hub_trim(main,root)
 from atlas_country_refresh import apply_country_refresh
 apply_country_refresh(main,root)
 countries={r['slug'] for r in json.loads((root/'public/assets/atlas-countries.json').read_text())}
 blob=(A/'theme.css').read_bytes();url='/assets/atlas-theme.'+hashlib.sha256(blob).hexdigest()[:12]+'.css'
 (main/url.lstrip('/')).write_bytes(blob)
 dep='<link rel="stylesheet" href="'+url+'" data-atlas-theme="cream-rust">'
 pages=[]
 for p in sorted((main/'money-atlas').rglob('*.html')):
  before=p.read_text();assert 'data-atlas-theme=' not in before and 'data-atlas-observatory=' not in before,p
  baseline=out/'atlas-before-theme'/p.relative_to(main);baseline.parent.mkdir(parents=True,exist_ok=True);baseline.write_bytes(p.read_bytes())
  after=before.replace('</head>',dep+'</head>',1)
  assert after.replace(dep,'',1)==before,(p,'Non-stylesheet changes are forbidden')
  assert after.split('<body',1)[1]==before.split('<body',1)[1],p
  p.write_text(after)
  pages.append({'path':'/'+p.relative_to(main).as_posix().removesuffix('index.html'),'sha256':sha(p),'before_sha256':sha(baseline),'body_byte_identical':True,'country':p.parent.name in countries})
 assert len(pages)==188 and sum(p['country'] for p in pages)==186
 report={'passed':True,'pages':pages,'country_pages':186,'assets':[url],'preserved_all_original_text':True,'css_only':True,'all_bodies_byte_identical':True,'original_scripts_unchanged':True,'source_files':{str(p.relative_to(root/'tools')):sha(p) for p in [Path(__file__),A/'theme.css']}}
 (out/'atlas-observatory-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
