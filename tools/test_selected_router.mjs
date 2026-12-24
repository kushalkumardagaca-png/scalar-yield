import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const root=new URL('../.deployment/',import.meta.url);
const source=fs.readFileSync(new URL('main/_worker.js',root),'utf8');
const router=(await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))).default;
const manifest=JSON.parse(fs.readFileSync(new URL('release/route-manifest.json',root))).records;
let calls=[];
const env={ASSETS:{fetch:async r=>{calls.push('main');return new Response('main',{status:new URL(r.url).pathname==='/instruments/'?200:404})}},DETAILS_1:{fetch:async r=>{calls.push(1);return new Response('one')}},DETAILS_2:{fetch:async r=>{calls.push(2);return new Response('two')}}};
let checked=0;
for(const r of manifest.filter(r=>r.id)){
 calls=[];const result=await router.fetch(new Request('https://scalaryield.com'+r.path+'?range=1Y'),env);
 assert.equal(result.status,200);assert.equal(calls[0],r.worker);assert.match(result.headers.get('X-Robots-Tag'),/noindex/);checked++;
}
for(const path of ['/instruments/cryp-000001/','/instruments/equi-999999/','/instruments/__proto__/','/instruments/equi-000010/extra','/instruments/%2e%2e/unknown']){
 calls=[];const r=await router.fetch(new Request('https://scalaryield.com'+path),env);assert.equal(r.status,404,path);assert(!calls.some(v=>typeof v==='number'));
}
const sample=manifest.find(r=>r.id);const canonical=sample.path;
for(const path of [canonical.slice(0,-1),canonical+'index.html',canonical.toUpperCase().replace('/INSTRUMENTS/','/instruments/')]){
 const r=await router.fetch(new Request('https://scalaryield.com'+path+'?range=1Y'),env);assert.equal(r.status,308);assert.equal(r.headers.get('Location'),'https://scalaryield.com'+canonical+'?range=1Y');
}
assert.equal((await router.fetch(new Request('https://scalaryield.com'+canonical,{method:'POST'}),env)).status,405);
assert.equal((await router.fetch(new Request('https://scalaryield.com'+canonical,{method:'HEAD'}),env)).body,null);
for(const path of ['/instruments','/instruments/','/instruments/index.html']){calls=[];const r=await router.fetch(new Request('https://scalaryield.com'+path),env);assert.equal(r.status,404);assert.equal(calls.length,0);}
console.log(JSON.stringify({every_selected_route_tested:checked,canonical_redirects:true,unselected_and_crypto_404:true,post_rejected:true,head_no_body:true}));
