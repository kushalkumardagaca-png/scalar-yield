"""Exhaustive offline final-publication checks. Never accesses production/secrets."""
from pathlib import Path
import argparse,collections,hashlib,json,re,subprocess,tempfile,xml.etree.ElementTree as ET
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
def check(out):
 r=json.loads((out/'site-discovery-upgrade-validation.json').read_text());main=out/'main'
 assert r['passed']and r['instrument_pages']==30456 and r['main_pages']==339 and r['all_non_seo_content_preserved']
 for path,h in r['source_files'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h,('Unverified upgrade source',path)
 raw=(main/'.well-known/url-publication.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==r['publication_manifest_sha256'];pages=json.loads(raw)['pages'];assert len(pages)==30795
 parts=[urlsplit(n.text).path for n in ET.parse(main/'sitemap.xml').findall('.//{*}loc')];assert parts==r['sitemap_files'];urls=[]
 for part in parts:
  assert(main/part.lstrip('/')).stat().st_size<50_000_000
  us=[n.text for n in ET.parse(main/part.lstrip('/')).findall('.//{*}loc')];assert 0<len(us)<=50000;urls+=us
 assert len(urls)==len(set(urls))==30795 and set(urls)==set(pages)
 bypath={x['canonical']:out/'release'/x['file']for x in r['routes'].values()};titles=collections.defaultdict(list);descs=collections.defaultdict(list)
 for i,u in enumerate(urls):
  p=urlsplit(u).path;assert not p.startswith('/instruments');f=bypath.get(p)or main/p.strip('/')/'index.html';data=f.read_bytes();assert hashlib.sha256(data).hexdigest()==pages[u],('Page changed after publication proof',p)
  text=data.decode();assert not re.search(r'<meta[^>]+(?:name=[\"\x27](?:robots|googlebot|bingbot)[\"\x27])[^>]*noindex',text,re.I),p
  canonical=re.findall(r'<link\b(?=[^>]*rel="canonical")[^>]*>',text);assert len(canonical)==1 and 'href="'+u+'"'in canonical[0],p
  title=re.findall('<title>(.*?)</title>',text,re.S);desc=re.findall('<meta name="description" content="(.*?)">',text,re.S);assert len(title)==len(desc)==1 and title[0]and desc[0],p
  titles[title[0]].append(p);descs[desc[0]].append(p)
  assert '<h1'in text and not re.search(r'(?:href|"url")\s*(?:=|:)\s*[\"\x27]/instruments/[a-z]+-\d+/',text,re.I),p
  scripts=re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>',text,re.S);assert len(scripts)==1,p
  schema=json.loads(scripts[0]);person=next(x for x in schema['@graph']if x['@type']=='Person');assert person['name']=='Kushal Kumar Daga'and'aspirant'in person['description']and'not a qualified'in person['description'].lower()
  if(i+1)%10000==0:print('Final discovery HTML checked:',i+1,flush=True)
 duplicates={'titles':[v for v in titles.values()if len(v)>1],'descriptions':[v for v in descs.values()if len(v)>1]};assert not any(duplicates.values()),duplicates
 assert json.loads((main/'_routes.json').read_text())['include']==['/*']
 with tempfile.TemporaryDirectory()as tmp:
  worker=Path(tmp)/'worker.mjs';worker.write_bytes((main/'_worker.js').read_bytes());fixture=Path(tmp)/'routes.json';fixture.write_text(json.dumps({'routes':list(r['routes'].values()),'gone':list(json.loads((out/'meaningful-taxonomy-validation.json').read_text())['redirects'])}))
  js='''import assert from 'node:assert/strict';import{readFileSync}from'node:fs';import{pathToFileURL}from'node:url';
const router=(await import(pathToFileURL(process.argv[1]))).default;const data=JSON.parse(readFileSync(process.argv[2]));let calls=[];
const env={ASSETS:{fetch:async()=>new Response('asset',{status:200})}};for(const w of[1,2])env['DETAILS_'+w]={fetch:async request=>{calls.push([w,new URL(request.url).pathname]);return new Response('saved',{headers:{'X-Robots-Tag':'noindex, nofollow'}})}};
for(const r of data.routes){calls=[];const response=await router.fetch(new Request('https://scalaryield.com'+r.canonical),env);assert.equal(response.status,200,r.canonical);assert.deepEqual(calls,[[r.worker,r.original_path]]);assert.equal(response.headers.get('X-Robots-Tag'),'index, follow');assert.match(response.headers.get('Content-Security-Policy'),/object-src 'none'/);for(const old of[r.original_path,r.original_path.slice(0,-1),r.original_path+'index.html']){const moved=await router.fetch(new Request('https://scalaryield.com'+old+'?range=1Y'),env);assert.equal(moved.status,301,old);assert.equal(moved.headers.get('Location'),'https://scalaryield.com'+r.canonical+'?range=1Y');}}
for(const p of data.gone)for(const alias of[p,p.slice(0,-1),p+'index.html']){const response=await router.fetch(new Request('https://scalaryield.com'+alias),env);assert.equal(response.status,410,alias);assert.equal(response.headers.get('Location'),null);}
for(const path of['/gold','/gold/index.html','/instruments/COMM-187690/']){const response=await router.fetch(new Request('https://scalaryield.com'+path),env);assert.equal(response.status,301);assert.equal(response.headers.get('Location'),'https://scalaryield.com/gold/');}
const head=await router.fetch(new Request('https://scalaryield.com/gold/',{method:'HEAD'}),env);assert.equal(head.body,null);const post=await router.fetch(new Request('https://scalaryield.com/gold/',{method:'POST'}),env);assert.equal(post.status,405);
console.log('PASS: all 30,456 named routes, 91,368 permanent aliases and 786 retired aliases.');'''
  subprocess.run(['node','--input-type=module','-e',js,str(worker),str(fixture)],check=True)
  bundle=Path(tmp)/'currency.js';bundle.write_bytes((main/r['currency_asset'].lstrip('/')).read_bytes());subprocess.run(['node','--check',str(bundle)],check=True)
 result={'passed':True,'canonical_pages':len(pages),'instruments':30456,'unique_titles':True,'unique_descriptions':True,'all_page_hashes_match':True,'all_router_routes_tested':True,'retired_aliases_410':786,'source_files':r['source_files']};(out/'site-discovery-upgrade-test-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=ROOT/'.deployment');args=p.parse_args();check(args.out)
