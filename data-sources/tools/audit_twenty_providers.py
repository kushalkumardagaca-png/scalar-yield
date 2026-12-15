"""Reproducible access investigation, not a claim of connected/licensed data."""
from pathlib import Path
import requests,csv,json,hashlib,datetime
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parents[1]
S=[
('World Bank','https://www.worldbank.org/en/research/commodity-markets','monthly benchmark histories','existing partial monthly connection'),
('EIA','https://www.eia.gov/opendata/documentation.php','energy observations and fundamentals','existing three daily spot series'),
('IMF','https://www.imf.org/en/Research/commodity-prices','monthly commodity benchmarks','candidate'),
('USGS','https://www.usgs.gov/centers/national-minerals-information-center/commodity-statistics-and-information','mineral supply production and historical statistics','candidate'),
('USDA AMS','https://www.ams.usda.gov/market-news','agriculture price and sales reports','candidate'),
('USDA NASS','https://quickstats.nass.usda.gov/api','agriculture prices production and surveys','candidate'),
('USDA FAS','https://apps.fas.usda.gov/psdonline/app/index.html#/app/home','agricultural production supply demand','candidate'),
('FAOSTAT','https://www.fao.org/faostat/en/','agriculture producer prices production and trade','candidate'),
('AGMARKNET via data.gov.in','https://www.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi','Indian market-specific agricultural minimum maximum modal prices','candidate'),
('FRED','https://fred.stlouisfed.org/legal/','series discovery; original-provider rights apply','candidate'),
('LBMA','https://www.lbma.org.uk/prices-and-data/precious-metal-prices','precious metal benchmarks and specifications','candidate'),
('World Gold Council','https://www.gold.org/goldhub/data','gold supply demand and investment data','candidate'),
('MCX','https://www.mcxindia.com/market-data/market-watch','Indian exchange contract identity and session fields','candidate'),
('CME','https://www.cmegroup.com/market-data.html','US futures contract information and market data','candidate'),
('LME','https://www.lme.com/en/Market-data','base metal contracts and market data','candidate'),
('ICE','https://www.ice.com/market-data','energy and softs contracts and market data','candidate'),
('NCDEX','https://www.ncdex.com/market-watch','Indian agricultural futures contract data','candidate'),
('TradingView widgets','https://www.tradingview.com/widget-docs/faq/data/','hosted chart display only; no general data export API','candidate'),
('iShares issuer','https://www.ishares.com/us/products/239561/ishares-gold-trust-fund','related gold ETF metadata NAV and holdings','candidate'),
('SPDR issuer','https://www.spdrgoldshares.com/usa/','related gold ETF metadata NAV and holdings','candidate')]
def inspect(x):
 name,url,role,state=x
 result=dict(provider=name,url=url,proposed_role=role,existing_status=state,checked_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),http_status='',resolved_url='',response_content_type='',sample_sha256='',bytes_sampled=0,exact_series_join='NOT_VERIFIED_IN_THIS_AUDIT',public_display_rights='NOT_VERIFIED_IN_THIS_AUDIT',new_connection_enabled=False)
 try:
  with requests.get(url,timeout=(8,18),stream=True,headers={'User-Agent':'ScalarYieldSourceResearch/1.0'}) as r:
   raw=next(r.iter_content(chunk_size=65536),b'');result.update(http_status=r.status_code,resolved_url=r.url,response_content_type=r.headers.get('content-type',''),sample_sha256=hashlib.sha256(raw).hexdigest(),bytes_sampled=len(raw))
 except requests.RequestException as e:result['http_status']=type(e).__name__
 return result
with ThreadPoolExecutor(max_workers=5) as pool:out=list(pool.map(inspect,S))
(D/'twenty-provider-access-audit.json').write_text(json.dumps({'scope':'20 provider access checks for commodity research; NOT 20 sources per instrument or field','not_a_rights_or_data_validation':True,'results':out},indent=2)+'\n')
with (D/'twenty-provider-access-audit.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
for x in out:print(x['provider'],x['http_status'])
