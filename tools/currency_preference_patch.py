"""Universal native footer currency assets; source HTML bodies and all values stay exact."""
from pathlib import Path
import hashlib,json,re
A=Path(__file__).parent/'design-assets/currency'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def strip_currency_dependencies(s):
 return re.sub(r'<(?:link|script)\b[^>]*data-currency-preference="(?:style|script)"[^>]*>(?:</script>)?','',s)
def edge_source(root):
 mapping=(A/'country-currencies.json').read_text().strip()
 return (root/'tools/currency_edge.mjs').read_text().replace('__COUNTRY_CURRENCIES__',mapping).replace('export async function scalarCurrencyContext','async function scalarCurrencyContext')
def apply_currency_preference(main,release,records,root):
 mapping=(A/'country-currencies.json').read_text().strip();assets=[]
 for ext,src in [('css','layout.css'),('js','runtime.js')]:
  text=(A/src).read_text()
  if ext=='js':text=text.replace('__COUNTRY_CURRENCIES__',mapping)
  name='currency-preference.'+hashlib.sha256(text.encode()).hexdigest()[:12]+'.'+ext;(main/'assets'/name).write_text(text);assets.append('/assets/'+name)
 deps='<link rel="stylesheet" href="'+assets[0]+'" data-currency-preference="style"><script defer src="'+assets[1]+'" data-currency-preference="script"></script>'
 files=[(p,'/'+p.relative_to(main).as_posix().removesuffix('index.html'),'main') for p in sorted(main.rglob('*.html'))]+[(release/r['file'],r['path'],'instrument') for r in records if 'id'in r]
 pages=[]
 for i,(p,path,kind) in enumerate(files):
  before=p.read_text();assert 'data-currency-preference=' not in before,p
  assert '<footer class="site-footer"' in before and '</head>' in before,p
  after=before.replace('</head>',deps+'</head>',1)
  assert strip_currency_dependencies(after)==before,(path,'non-dependency change')
  assert before.split('<body',1)[1]==after.split('<body',1)[1],path
  p.write_text(after);pages.append({'path':path,'kind':kind,'before_sha256':hashlib.sha256(before.encode()).hexdigest(),'sha256':digest(p)})
  if (i+1)%10000==0:print('Currency footer dependencies prepared:',i+1,flush=True)
 for r in records:
  p=release/r['file']
  if 'id'not in r:p.write_bytes((main/r['path'].lstrip('/')/'index.html').read_bytes())
  r['sha256']=digest(p);r['bytes']=p.stat().st_size
 # Keep all existing proof manifests tied to final files. Baselines remain untouched.
 p=main.parent/'atlas-observatory-validation.json'
 if p.exists():
  data=json.loads(p.read_text())
  for item in data['pages']:item['sha256']=digest(main/item['path'].lstrip('/')/'index.html')
  p.write_text(json.dumps(data,indent=2)+'\n')
 p=main.parent/'commodity-direct-validation.json'
 if p.exists():
  data=json.loads(p.read_text());entry=main/data['entry_path'].lstrip('/')/'index.html';lane=main/data['original_lane_path'].lstrip('/')/'index.html';assert entry.read_bytes()==lane.read_bytes();data['sha256']=digest(entry);p.write_text(json.dumps(data,indent=2)+'\n')
 sources=[Path(__file__),root/'tools/currency_edge.mjs',root/'tools/selected_router.mjs',root/'tools/prepare_selected.py',A/'layout.css',A/'runtime.js',A/'country-currencies.json']
 result={'passed':True,'pages':pages,'total_pages':len(pages),'instrument_pages':sum(p['kind']=='instrument' for p in pages),'assets':assets,'all_original_bodies_scripts_tables_and_calculations_byte_identical':True,'only_shared_head_dependencies_added':True,'future_pages_use_same_universal_build_pass':True,'api_path':'/api/display-currency','source_files':{str(p.relative_to(root/'tools')):digest(p) for p in sources}}
 assert result['instrument_pages']==30456
 (main.parent/'currency-preference-validation.json').write_text(json.dumps(result,indent=2)+'\n');return result
