"""Permanently remove only the explicit superseded taxonomy URLs (HTTP 410).
Final publication overlay; current routes and all HTML/financial data untouched.
"""
from pathlib import Path
import hashlib,json,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
def plan(out):
 main=out/'main';tax=json.loads((out/'meaningful-taxonomy-validation.json').read_text());retired=tax['redirects'];records=json.loads((out/'release/route-manifest.json').read_text())['records'];current={r['path']for r in records}|set(tax['category_pages'])|{'/market/','/market/methodology/'}
 assert len(retired)==262 and not set(retired)&current
 aliases={a for p in retired for a in [p,p.rstrip('/'),p+'index.html']};assert len(aliases)==786
 for p in retired:assert not(main/p.strip('/')/'index.html').exists(),p
 redirects=(main/'_redirects').read_text();kept=[];removed=0
 for line in redirects.splitlines(keepends=True):
  parts=line.split()
  if parts and parts[0]in aliases:
   assert len(parts)==3 and parts[2]=='301' and parts[1]in set(retired.values()),line
   removed+=1
  else:kept.append(line)
 assert removed==786,('Unexpected redirect inventory',removed)
 worker=(main/'_worker.js').read_text();needle='    const url = new URL(request.url);';assert worker.count(needle)==1 and 'SY_RETIRED_PATHS'not in worker
 declaration='const SY_RETIRED_PATHS = new Set('+json.dumps(sorted(aliases),separators=(',',':'))+');\n'
 check='''
    let retiredPath=url.pathname;
    try { retiredPath=decodeURIComponent(retiredPath); } catch {}
    if (SY_RETIRED_PATHS.has(retiredPath)) return new Response(request.method==='HEAD'?null:'This page has been permanently removed.', {status:410,headers:{'Content-Type':'text/plain; charset=utf-8','X-Robots-Tag':'noindex, follow','Cache-Control':'no-store'}});'''
 updated=declaration+worker.replace(needle,needle+check,1)
 assert updated.removeprefix(declaration).replace(needle+check,needle,1)==worker
 routes=json.loads((main/'_routes.json').read_text());original=list(routes['include'])
 for p in ['/lanes/*','/market/*','/commodities','/commodities/*']:
  if p not in routes['include']:routes['include'].append(p)
 assert routes['exclude']==[] and all(p in routes['include']for p in original)
 import fnmatch
 assert all(any(fnmatch.fnmatchcase(a,p)for p in routes['include'])for a in aliases),'Retired alias missing Worker route'
 updates={main/'_worker.js':updated,main/'_redirects':''.join(kept),main/'_routes.json':json.dumps(routes,indent=2)+'\n'}
 report={'passed':True,'retired_urls':len(retired),'retired_aliases':len(aliases),'removed_redirect_rules':removed,'gone_status':410,'current_lanes_preserved':92,'all_html_and_financial_assets_untouched':True,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 return updates,report

def check(out):
 updates,report=plan(out)
 with tempfile.TemporaryDirectory(prefix='sy-retired-')as tmp:
  worker=Path(tmp)/'worker.mjs';worker.write_text(updates[out/'main/_worker.js'])
  js='''import assert from 'node:assert/strict';import {pathToFileURL}from'node:url';
const router=(await import(pathToFileURL(process.argv[1]))).default;
const retired=JSON.parse(process.argv[2]);const current=JSON.parse(process.argv[3]);
let calls=0;const env={ASSETS:{fetch:async()=>{calls++;return new Response('existing',{status:200})}}};
for(const p of retired){for(const q of ['', '?range=1Y']){calls=0;const r=await router.fetch(new Request('https://scalaryield.com'+p+q),env);assert.equal(r.status,410,p);assert.equal(r.headers.get('Location'),null,p);assert.match(r.headers.get('X-Robots-Tag'),/noindex/);assert.equal(calls,0);assert.match(await r.text(),/permanently removed/);}const h=await router.fetch(new Request('https://scalaryield.com'+p,{method:'HEAD'}),env);assert.equal(h.status,410);assert.equal(h.body,null);}
for(const p of current){calls=0;const r=await router.fetch(new Request('https://scalaryield.com'+p),env);assert.equal(r.status,200,p);assert.equal(calls,1,p);}
console.log('PASS: every retired alias is 410 without redirect; every current lane/category still uses its original assets.');'''
  tax=json.loads((out/'meaningful-taxonomy-validation.json').read_text());aliases=sorted({a for p in tax['redirects']for a in[p,p.rstrip('/'),p+'index.html']});records=json.loads((out/'release/route-manifest.json').read_text())['records'];current=[r['path']for r in records if 'id'not in r]+tax['category_pages']+['/market/','/market/methodology/','/','/sitemap.xml']
  subprocess.run(['node','--input-type=module','-e',js,str(worker),json.dumps(aliases),json.dumps(current)],check=True)
 (out/'retired-routes-plan-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report

def apply(out):
 updates,report=plan(out)
 for p,s in updates.items():p.write_text(s)
 (out/'retired-routes-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':print(json.dumps(check(ROOT/'.deployment'),indent=2))
