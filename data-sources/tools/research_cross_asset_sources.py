"""Cross-asset source discovery and HTTP access checks. Never represents discovery as coverage."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import requests,json,csv,gzip,collections
D=Path(__file__).resolve().parents[1]
# Source family relevance only: not an exact per-security match or republication licence.
S=[
('sec-tickers','SEC exchange tickers','https://www.sec.gov/files/company_tickers_exchange.json','Equities|ETFs','identity/exchange'),
('sec-api','SEC EDGAR API documentation','https://www.sec.gov/search-filings/edgar-application-programming-interfaces','Equities|ETFs','filings/fundamentals'),
('gleif','GLEIF API','https://api.gleif.org/api/v1/lei-records?page[size]=1','Equities|ETFs|Government bonds','issuer identity; not quotes'),
('openfigi','OpenFIGI documentation','https://www.openfigi.com/api/documentation','Equities|ETFs|Government bonds|Market indices','security identifier mapping'),
('nasdaq-directory','Nasdaq symbol directory','https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt','Equities|ETFs','US listing identity'),
('nasdaq-other','Nasdaq other listed directory','https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt','Equities|ETFs','US exchange identity'),
('amfi-nav','AMFI daily NAV file','https://www.amfiindia.com/spages/NAVAll.txt','Mutual funds','Indian scheme identity/NAV'),
('mfapi','MFapi documentation','https://www.mfapi.in/','Mutual funds','Indian mutual fund NAV API candidate'),
('ishares','iShares products','https://www.ishares.com/us/products/etf-investments','ETFs','issuer holdings/NAV/fund metadata'),
('vanguard','Vanguard ETF list','https://investor.vanguard.com/investment-products/list/etfs','ETFs','issuer fund metadata'),
('spdr','SPDR ETFs','https://www.ssga.com/us/en/individual/etfs','ETFs','issuer fund metadata'),
('treasury-fiscal','US Treasury Fiscal Data API','https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates?sort=-record_date&page[size]=1','Government bonds','aggregate debt interest rates; NOT individual bond quotes'),
('treasury-yields','US Treasury yield data','https://home.treasury.gov/resource-center-data-chart-center/interest-rates','Government bonds','sovereign yield curves; not every CUSIP'),
('bankofcanada','Bank of Canada Valet API','https://www.bankofcanada.ca/valet/observations/FXUSDCAD/json?recent=2','FX pairs','daily reference USD/CAD'),
('ecb-fx','ECB FX XML','https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml','FX pairs','daily EUR reference rates'),
('frankfurter','Frankfurter API','https://api.frankfurter.dev/v1/latest','FX pairs','daily reference cross rates; publisher lineage required'),
('rbi','RBI data portal','https://data.rbi.org.in/','FX pairs|Government bonds','Indian reference rates and government securities statistics'),
('bis','BIS SDMX API docs','https://data.bis.org/help/tools','FX pairs|Government bonds','statistical reference rates and debt aggregates'),
('coingecko-api','CoinGecko ping','https://api.coingecko.com/api/v3/ping','Crypto spot','API availability; does not prove price coverage'),
('coinpaprika','CoinPaprika API','https://api.coinpaprika.com/v1/global','Crypto spot','global crypto aggregate; individual IDs not validated'),
('coinbase','Coinbase public exchange products','https://api.exchange.coinbase.com/products','Crypto spot','exchange product identity; venue-specific quotes'),
('kraken','Kraken public asset pairs','https://api.kraken.com/0/public/AssetPairs','Crypto spot','exchange product identity; venue-specific quotes'),
('bitstamp','Bitstamp trading pairs','https://www.bitstamp.net/api/v2/trading-pairs-info/','Crypto spot','exchange product identity'),
('gemini','Gemini public symbols','https://api.gemini.com/v1/symbols','Crypto spot','exchange product identity'),
('okx','OKX spot instruments','https://www.okx.com/api/v5/public/instruments?instType=SPOT','Crypto spot','exchange product identity; regional terms apply'),
('nse-products','NSE data products','https://www.nseindia.com/static/nse-data-and-analytics/data-information-vending','Equities|ETFs|Market indices|Government bonds','exchange products and licensing; not a free quote claim'),
('bse','BSE market data','https://www.bseindia.com/market_data.html','Equities|ETFs|Market indices|Government bonds','exchange source discovery; rights unresolved'),
('spindices','S&P index provider','https://www.spglobal.com/spdji/en/','Market indices','index identity/methodology; licensing unresolved'),
('msci','MSCI index provider','https://www.msci.com/indexes','Market indices','index identity/methodology; licensing unresolved'),
('ftserussell','FTSE Russell','https://www.lseg.com/en/ftse-russell','Market indices','index identity/methodology; licensing unresolved'),
('tradingview','TradingView widget data FAQ','https://www.tradingview.com/widget-docs/faq/data/','Equities|ETFs|Crypto spot|Market indices|FX pairs|Government bonds|Spot commodities','hosted charts only; exact symbol availability must be checked'),
('alphavantage','Alpha Vantage documentation','https://www.alphavantage.co/documentation/','Equities|ETFs|FX pairs|Crypto spot|Market indices|Spot commodities','multi-asset API; free scope/quota/display terms unresolved'),
('twelvedata','Twelve Data documentation','https://twelvedata.com/docs','Equities|ETFs|FX pairs|Crypto spot|Market indices|Spot commodities','multi-asset API; public display/free scope unresolved'),
('finnhub','Finnhub documentation','https://finnhub.io/docs/api','Equities|ETFs|FX pairs|Crypto spot','API candidate; free commercial display rights unresolved')]
rawdir=D/'research-samples';rawdir.mkdir(exist_ok=True)
def run(s):
 id,name,url,classes,fields=s
 out=dict(source_id=id,name=name,url=url,asset_classes=classes,proposed_fields=fields,checked_at_utc=datetime.now(timezone.utc).isoformat(),http_status='',content_type='',records_observed=None,verification='ACCESS_CHECK_ONLY',public_display_rights='UNVERIFIED',exact_instrument_matches=0)
 try:
  with requests.get(url,timeout=(8,16),stream=True,headers={'User-Agent':'ScalarYieldSourceResearch/1.0'}) as r:
   out.update(http_status=r.status_code,content_type=r.headers.get('content-type',''),resolved_url=r.url)
   # Bounded public metadata capture. Not a bulk price scrape.
   raw=b''
   for chunk in r.iter_content(65536):
    raw+=chunk
    if len(raw)>2000000:break
   out['response_bytes_sampled']=len(raw)
   if r.status_code==200 and ('json' in out['content_type'] or id in ['nasdaq-directory','nasdaq-other','amfi-nav','ecb-fx']):
    (rawdir/(id+'.txt')).write_bytes(raw)
    try:
     obj=json.loads(raw)
     if isinstance(obj,list):out['records_observed']=len(obj)
     elif id=='kraken':out['records_observed']=len(obj.get('result',{}))
     elif id=='okx':out['records_observed']=len(obj.get('data',[]))
    except (ValueError,TypeError):pass
 except requests.RequestException as e:out['http_status']=type(e).__name__
 return out
with ThreadPoolExecutor(max_workers=6) as pool:results=list(pool.map(run,S))
(D/'cross-asset-source-research.json').write_text(json.dumps({'scope':'Discovery across every asset class; not proof of per-instrument coverage','sources':results},indent=2)+'\n')
# Link whole-inventory research queue to relevant source families, with explicit uncertainty.
byclass=collections.defaultdict(list)
for s in results:
 for c in s['asset_classes'].split('|'):byclass[c].append(s['source_id'])
counts=collections.Counter()
with gzip.open(D/'instrument-source-register.csv.gz','rt') as fi,gzip.open(D/'all-instrument-research-queue.csv.gz','wt',newline='') as fo:
 r=csv.DictReader(fi);w=csv.writer(fo);w.writerow(['instrument_id','instrument_name','asset_class','identity_status','existing_connection_status','discovery_source_families','match_status','requested_candidates_per_applicable_field'])
 for x in r:
  w.writerow([x['instrument_id'],x['instrument_name'],x['asset_class'],x['name_origin'],x['connection_status'],'|'.join(byclass[x['asset_class']]),'SOURCE_FAMILY_RELEVANCE_ONLY_NOT_EXACT_MATCH',20]);counts[x['asset_class']]+=1
print('Provider probes',len(results),'HTTP 200',sum(s['http_status']==200 for s in results));print('Full-inventory research queue',sum(counts.values()),dict(counts))
for s in results:print(s['source_id'],s['http_status'],s['records_observed'])
