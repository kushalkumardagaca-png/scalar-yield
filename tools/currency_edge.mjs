/* Coarse country defaults from the existing Cloudflare edge; no raw IP is read or stored. */
const SCALAR_COUNTRY_CURRENCY=__COUNTRY_CURRENCIES__;
export async function scalarCurrencyContext(request) {
 if(!['GET','HEAD'].includes(request.method))return new Response('Method not allowed',{status:405,headers:{Allow:'GET, HEAD','Cache-Control':'no-store'}});
 const country=/^[A-Z]{2}$/.test(request.cf?.country||'')?request.cf.country:null;
 let reference=null;
 const key=new Request(new URL('/__internal/usd-reference-rates-v1',request.url).toString());
 const cache=globalThis.caches?.default;
 try {
  const cached=cache?await cache.match(key):null;
  if(cached)reference=await cached.json();
  if(!reference){
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),6000);
   let response;
   try{response=await fetch('https://open.er-api.com/v6/latest/USD',{headers:{Accept:'application/json'},signal:controller.signal});}finally{clearTimeout(timer);}
   if(!response.ok)throw new Error('Reference feed unavailable');
   const payload=await response.json(),stamp=Number(payload.time_last_update_unix);
   if(payload.result!=='success'||payload.base_code!=='USD'||!Number.isFinite(stamp)||stamp<=0||stamp*1000>Date.now()+86400000||Date.now()-stamp*1000>7*86400000)throw new Error('Unusable reference feed');
   const rates=Object.fromEntries(Object.entries(payload.rates||{}).filter(([code,rate])=>/^[A-Z]{3}$/.test(code)&&typeof rate==='number'&&Number.isFinite(rate)&&rate>0));
   if(rates.USD!==1||Object.keys(rates).length<20)throw new Error('Incomplete reference feed');
   reference={base:'USD',rates,asOf:new Date(stamp*1000).toISOString().slice(0,10),timestamp:stamp,source:'ExchangeRate-API open reference rates',sourceUrl:'https://www.exchangerate-api.com/docs/free',retrievedAt:new Date().toISOString()};
   if(cache)await cache.put(key,new Response(JSON.stringify(reference),{headers:{'Content-Type':'application/json','Cache-Control':'public, max-age=3600'}}));
  }
  if(!Number.isFinite(reference.timestamp)||Date.now()-reference.timestamp*1000>7*86400000)reference=null;
 }catch(_){reference=null;}
 const body={country,suggestedCurrency:country?SCALAR_COUNTRY_CURRENCY[country]||null:null,...(reference||{}),available:!!reference,notice:'Reference equivalents only. Original amounts, chart series and calculator input currencies are unchanged. No raw IP address is retained by this feature.'};
 return new Response(request.method==='HEAD'?null:JSON.stringify(body),{headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'private, no-store, max-age=0','X-Content-Type-Options':'nosniff'}});
}
