"""First concrete 10-source investigation: benchmark vs contract identity is explicit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,csv,json
D=Path(__file__).resolve().parents[1]
rows=[
('World Bank','https://www.worldbank.org/en/research/commodity-markets','Monthly benchmark price/history','Existing benchmark connection; not an MCX quote','monthly'),
('IMF','https://www.imf.org/en/Research/commodity-prices','Monthly commodity benchmarks','Exact Gold series, rights and units not yet validated','monthly'),
('USGS','https://www.usgs.gov/centers/national-minerals-information-center/gold-statistics-and-information','Gold production, supply and annual statistics','Context only; not a contract quote','publication-dependent'),
('FRED','https://fred.stlouisfed.org/legal/','Series discovery and legal conditions','Third-party rights require series-specific review; not an independent feed by default','series-dependent'),
('LBMA','https://www.lbma.org.uk/prices-and-data/precious-metal-prices','Gold benchmark definitions and price data','Benchmark/display licence must be checked; no free redistribution assumed','benchmark fixing schedule'),
('MCX','https://www.mcxindia.com/market-data/market-watch','Exchange contract identity and market data','Exact expiry and public-display rights required; not connected','not verified'),
('CME','https://www.cmegroup.com/markets/metals/precious/gold.html','COMEX Gold contract information','Different contract from MCX Gold; no substitution or redistribution assumed','not verified'),
('World Gold Council','https://www.gold.org/goldhub/data','Gold demand, supply and investment datasets','Per-dataset rights/access required; not connected','dataset-dependent'),
('iShares Gold Trust issuer','https://www.ishares.com/us/products/239561/ishares-gold-trust-fund','Related ETF identity, NAV and holdings','ETF context only; not Gold spot/futures price; issuer terms not verified','dataset-dependent'),
('SPDR Gold Shares issuer','https://www.spdrgoldshares.com/usa/','Related ETF identity, NAV and holdings','ETF context only; not Gold spot/futures price; issuer terms not verified','dataset-dependent')]
def check(x):
 name,url,fields,status,freq=x
 try:
  r=requests.get(url,timeout=22,headers={'User-Agent':'ScalarYieldSourceResearch/1.0'},stream=True)
  code=str(r.status_code);resolved=r.url;r.close()
 except requests.RequestException as e:code=type(e).__name__;resolved=url
 return dict(provider=name,url=url,resolved_url=resolved,http_access_result=code,proposed_fields=fields,identity_and_rights_status=status,provider_frequency=freq,connection_status='EXISTING_MONTHLY_BENCHMARK' if name=='World Bank' else 'RESEARCH_ONLY_NOT_CONNECTED',access_note='HTTP success is not feed validation, exact-identity proof or permission to redistribute')
with ThreadPoolExecutor(max_workers=5) as pool:out=list(pool.map(check,rows))
with (D/'gold-ten-source-investigation.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
print(json.dumps(out,indent=2))
