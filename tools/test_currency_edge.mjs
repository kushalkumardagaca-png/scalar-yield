/* Deterministic edge geography, cache isolation, failure and privacy tests. */
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),source=await fs.readFile(new URL('tools/currency_edge.mjs',root),'utf8'),mapping=await fs.readFile(new URL('tools/design-assets/currency/country-currencies.json',root),'utf8');
const {scalarCurrencyContext}=await import('data:text/javascript;base64,'+Buffer.from(source.replace('__COUNTRY_CURRENCIES__',mapping.trim())).toString('base64'));
let network=0,lastHeaders;const storage=new Map();globalThis.caches={default:{async match(req){const body=storage.get(req.url);return body?new Response(body):null;},async put(req,res){storage.set(req.url,await res.text());}}};
const rates=Object.fromEntries('USD EUR INR JPY GBP AUD CAD CHF CNY HKD SGD AED SAR KRW NZD BRL ZAR MXN IDR THB MYR PHP VND TRY SEK NOK DKK'.split(' ').map(c=>[c,1]));Object.assign(rates,{USD:1,EUR:.9,INR:80,JPY:150});
globalThis.fetch=async (url,options)=>{network++;assert.equal(url,'https://open.er-api.com/v6/latest/USD');lastHeaders=options.headers;return Response.json({result:'success',base_code:'USD',rates,time_last_update_unix:Math.floor(Date.now()/1000)});};
function request(country,method='GET'){const r=new Request('https://scalaryield.com/api/display-currency',{method,headers:{Cookie:'sy_currency=EUR','X-Forwarded-For':'test-fixture-only'}});Object.defineProperty(r,'cf',{value:{country}});return r;}
for(const [country,currency] of [['IN','INR'],['US','USD'],['JP','JPY'],['GB','GBP'],['DE','EUR']]){const response=await scalarCurrencyContext(request(country));assert.match(response.headers.get('Cache-Control'),/no-store/);const result=await response.json();assert.equal(result.country,country);assert.equal(result.suggestedCurrency,currency);assert.equal(result.rates.JPY,150);assert.equal(result.available,true);assert.equal('ip'in result,false);}
assert.equal(network,1,'Only rates, never visitor country, may be shared in cache');assert.deepEqual(Object.keys(lastHeaders),['Accept']);for(const body of storage.values()){const c=JSON.parse(body);assert.equal('country'in c,false);assert.equal('suggestedCurrency'in c,false);}
assert.equal((await scalarCurrencyContext(request('JP','POST'))).status,405);assert.equal(await (await scalarCurrencyContext(request('JP','HEAD'))).text(),'');const unknown=await (await scalarCurrencyContext(request('XX'))).json();assert.equal(unknown.suggestedCurrency,null);
storage.clear();globalThis.fetch=async()=>{throw new Error('simulated offline');};const failure=await (await scalarCurrencyContext(request('IN'))).json();assert.equal(failure.available,false);assert.equal(failure.suggestedCurrency,'INR');assert.equal('rates'in failure,false);
globalThis.fetch=async()=>Response.json({result:'success',base_code:'USD',rates,time_last_update_unix:Math.floor(Date.now()/1000)-9*86400});const stale=await (await scalarCurrencyContext(request('JP'))).json();assert.equal(stale.available,false);
console.log('PASS edge country defaults, 5 countries, shared-rate/cache isolation, private no-store context, no IP forwarding, unsupported-country fallback, POST/HEAD, offline and stale-feed rejection.');
// Validate the actual generated router rather than only the isolated helper.
const workerText=await fs.readFile(new URL('.deployment/main/_worker.js',root),'utf8');
const {default:worker}=await import('data:text/javascript;base64,'+Buffer.from(workerText).toString('base64'));
storage.clear();globalThis.fetch=async()=>Response.json({result:'success',base_code:'USD',rates,time_last_update_unix:Math.floor(Date.now()/1000)});
const routed=await worker.fetch(request('JP'),{});assert.equal((await routed.json()).suggestedCurrency,'JPY');
const staticPage=await worker.fetch(new Request('https://scalaryield.com/about/'),{ASSETS:{fetch:async()=>new Response('original static body')}});assert.equal(await staticPage.text(),'original static body');
assert.equal((await worker.fetch(new Request('https://scalaryield.com/instruments/'),{})).status,404);
const routes=JSON.parse(await fs.readFile(new URL('.deployment/main/_routes.json',root),'utf8'));assert(routes.include.includes('/api/display-currency'));
console.log('PASS actual generated API routing, unchanged static-page handling and removed-hub 404.');
