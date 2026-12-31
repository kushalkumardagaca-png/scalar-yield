"""Narrow identity-only final overlay. No financial data, UI assets or URLs change.
Extends homepage/contact identity and corrects the publisher's old qualification
claims on the author, disclaimer and HTML sitemap pages. Source CA-aspirant
status is explicit user authorization, not an inferred professional credential.
"""
from pathlib import Path
import hashlib,html,json,re
ROOT=Path(__file__).resolve().parents[1];BASE='https://scalaryield.com'
PATHS=['/','/contact/','/author/','/disclaimer/','/sitemap/']
def digest(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def transform(before,path):
 from site_discovery_upgrade import metadata,strip_seo
 edits=[]
 def replace(a,b):
  nonlocal before
  assert before.count(a)==1,(path,'Identity anchor missing or ambiguous',a)
  before=before.replace(a,b,1);edits.append((a,b))
 original=before
 if path=='/':
  anchor='<p>A middle-class upbringing in Ambikapur, a path into Chartered Accountancy, and a decision to learn close to local businesses and households.</p>'
  identity='<p data-publisher-identity="home"><a href="/author/" rel="author">Kushal Kumar Daga</a> is the founder and publisher of Scalar Yield and a <strong>CA aspirant</strong>, also known as <strong>Kushal Daga</strong> and <strong>Kushal K. Daga</strong>.</p>'
  replace(anchor,identity+anchor)
  before=metadata(before,path,'Scalar Yield | Financial Education by Kushal Kumar Daga','Explore financial calculators and saved market data at Scalar Yield, founded by Kushal Kumar Daga, a CA aspirant also known as Kushal Daga and Kushal K. Daga.')
 elif path=='/contact/':
  replace('<p>Scalar Yield is written and published by Kushal Kumar Daga, a chartered accountant, in India.', '<p data-publisher-identity="contact">Scalar Yield is founded and published by <a href="/author/" rel="author">Kushal Kumar Daga</a>, a <strong>CA aspirant</strong> in India, also known as <strong>Kushal Daga</strong> and <strong>Kushal K. Daga</strong>. He is not yet a qualified Chartered Accountant.')
  before=metadata(before,path,'Contact Scalar Yield | Kushal Kumar Daga — CA Aspirant','Contact Kushal Kumar Daga, also known as Kushal Daga and Kushal K. Daga: CA aspirant and Scalar Yield founder, for website questions, sources and corrections.')
 elif path=='/author/':
  replace('Kushal Kumar Daga, a chartered accountant.','Kushal Kumar Daga, a CA aspirant.')
  replace('Why a chartered accountant writes about household money','Why a CA aspirant writes about household money')
  replace('Audit teaches an uncomfortable lesson:','A useful financial lesson is this:')
  replace('That is the practice this site comes out of:','That is the educational approach behind this site:')
 elif path=='/disclaimer/':
  replace('The publication is written and published by a chartered accountant.','The publication is written and published by Kushal Kumar Daga, a CA aspirant, not a qualified Chartered Accountant.')
 elif path=='/sitemap/':
  replace('Written and published by Kushal Kumar Daga, a chartered accountant.','Written and published by Kushal Kumar Daga, a CA aspirant.')
 else:raise AssertionError(path)
 if path in('/','/contact/'):
  pattern=r'(<script type="application/ld\+json" data-site-discovery="true">)(.*?)(</script>)';m=re.search(pattern,before,re.S);assert m
  graph=json.loads(m[2]);person=next(x for x in graph['@graph']if x['@type']=='Person');personref={'@id':person['@id']}
  page=next(x for x in graph['@graph']if x.get('@id')==BASE+path+'#webpage');page['about']=personref
  if path=='/contact/':page['@type']='ContactPage';page['mainEntity']=personref
  else:page['mainEntity']={'@id':BASE+'/#organization'}
  updated=json.dumps(graph,ensure_ascii=False,separators=(',',':')).replace('</','<\\/');before=before[:m.start(2)]+updated+before[m.end(2):]
 restored=strip_seo(before)
 for a,b in reversed(edits):
  assert restored.count(b)==1,(path,'Identity change is not exactly reversible',b)
  restored=restored.replace(b,a,1)
 assert restored==strip_seo(original),(path,'Unrelated markup, financial data, assets or controls changed')
 assert 'a chartered accountant'not in strip_seo(before).lower(),(path,'False qualification remains')
 return before,{'path':path,'before_sha256':digest(original),'after_sha256':digest(before),'only_authorized_identity_text_and_metadata_changed':True,'reversible_identity_replacements':len(edits)}

def check(out):
 report=json.loads((out/'publisher-identity-expansion-validation.json').read_text());main=out/'main'
 assert report['passed']and report['paths']==PATHS
 assert report['source_sha256']==digest(Path(__file__).read_bytes()),'Identity module changed after verification'
 for item in report['pages']:
  p=main/item['path'].strip('/')/'index.html';assert digest(p.read_bytes())==item['after_sha256'],item['path']
 for path in ['/','/contact/']:
  s=(main/path.strip('/')/'index.html').read_text();marker=re.search(r'<p data-publisher-identity="[^"]+">.*?</p>',s,re.S);assert marker,path
  for term in ['Kushal Kumar Daga','Kushal Daga','Kushal K. Daga','CA aspirant']:assert term in marker[0],(path,term)
  assert 'href="/author/" rel="author"'in marker[0]
  assert 'name="robots" content="index,follow'in s and f'href="{BASE+path}"'in s
  ld=json.loads(re.search(r'<script type="application/ld\+json" data-site-discovery="true">(.*?)</script>',s,re.S)[1]);person=next(x for x in ld['@graph']if x['@type']=='Person');assert person['name']=='Kushal Kumar Daga'and person['alternateName']==['Kushal Daga','Kushal K. Daga']and'not a qualified'in person['description'].lower()
 # Verify no old publisher-qualification sentence survives on another public main page.
 for p in main.rglob('*.html'):
  text=p.read_text().lower()
  for phrase in ['kushal kumar daga, a chartered accountant','written and published by a chartered accountant','why a chartered accountant writes']:
   assert phrase not in text,(p,'Old qualification claim remains')
 raw=(main/'.well-known/url-publication.json').read_bytes();data=json.loads(raw);assert len(data['pages'])==30795
 assert digest(raw)==report['publication_manifest_sha256']
 for item in report['pages']:
  url=BASE+item['path']
  if url in data['pages']:assert data['pages'][url]==item['after_sha256']
 for url,expected in report['unchanged_discovery_file_hashes'].items():assert digest((main/url.lstrip('/')).read_bytes())==expected,(url,'Sitemap/robots content changed')
 print('PASS: homepage/contact full name + aliases + CA aspirant; five-page exact identity-only scope; qualification contradictions removed; sitemap URLs/XML unchanged.',flush=True)
 return report

def apply(out):
 report_path=out/'publisher-identity-expansion-validation.json'
 if report_path.exists():return check(out)
 main=out/'main';upgrade=json.loads((out/'site-discovery-upgrade-validation.json').read_text());proofs=[];backups=out/'publisher-identity-originals';backups.mkdir(exist_ok=True)
 discovery=['/sitemap.xml','/robots.txt']+upgrade['sitemap_files'];hashes={u:digest((main/u.lstrip('/')).read_bytes())for u in discovery}
 for path in PATHS:
  p=main/path.strip('/')/'index.html';before=p.read_text();after,proof=transform(before,path);backup=backups/('home.html'if path=='/'else path.strip('/')+'.html');backup.write_text(before);p.write_text(after);proofs.append(proof)
 manifest=main/'.well-known/url-publication.json';data=json.loads(manifest.read_text())
 for item in proofs:
  if BASE+item['path']in data['pages']:data['pages'][BASE+item['path']]=item['after_sha256']
 raw=json.dumps(data,separators=(',',':'));manifest.write_text(raw);upgrade['publication_manifest_sha256']=digest(raw);upgrade['publisher_identity_extension']={'paths':PATHS,'source_sha256':digest(Path(__file__).read_bytes())};(out/'site-discovery-upgrade-validation.json').write_text(json.dumps(upgrade,separators=(',',':'))+'\n')
 report={'passed':True,'paths':PATHS,'pages':proofs,'source_sha256':digest(Path(__file__).read_bytes()),'publication_manifest_sha256':digest(raw),'canonical_sitemap_urls':30795,'unchanged_discovery_file_hashes':hashes,'all_non_identity_markup_and_financial_values_preserved':True,'ca_aspirant_not_qualified':True};report_path.write_text(json.dumps(report,indent=2)+'\n');return check(out)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'.deployment');p.add_argument('--check',action='store_true');args=p.parse_args();check(args.out)if args.check else apply(args.out)
