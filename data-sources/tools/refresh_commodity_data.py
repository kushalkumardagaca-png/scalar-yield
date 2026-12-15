#!/usr/bin/env python3
"""Fetch zero-key official downloads. Never buy data or fall back to invented prices."""
from pathlib import Path
from datetime import date,datetime
import csv,json,re,hashlib,calendar,concurrent.futures,requests
import pymupdf,xlrd
R=Path(__file__).resolve().parents[2];REF=R/'data-sources/downloads';REF.mkdir(exist_ok=True)
TODAY=date(2026,11,5) # trusted research cutoff; pass --as-of explicitly for later refreshes
import argparse
ap=argparse.ArgumentParser();ap.add_argument('--as-of',default=TODAY.isoformat());args=ap.parse_args();TODAY=date.fromisoformat(args.as_of)
LANDING='https://www.worldbank.org/en/research/commodity-markets'
landing=requests.get(LANDING,timeout=25);landing.raise_for_status()
match=re.search(r'https://thedocs\.worldbank\.org/[^\s\"<>]+/CMO-Historical-Data-Monthly\.xlsx',landing.text)
if not match:raise ValueError('Official workbook directory not found; do not guess a source host')
BASE=match[0].rsplit('/',1)[0]+'/'
def fetch_month(m):
 url=BASE+f'CMO-Pink-Sheet-{calendar.month_name[m]}-{TODAY.year}.pdf';p=REF/f'wb-{TODAY.year}-{m:02}.pdf'
 try:
  if not p.exists():
   r=requests.get(url,timeout=25);r.raise_for_status();p.write_bytes(r.content)
  doc=pymupdf.open(p);txt='\n'.join(doc[i].get_text() for i in range(min(2,len(doc))))
  dates=re.findall(r'([A-Z][a-z]+ \d{1,2}, '+str(TODAY.year)+')',txt)
  if not dates:raise ValueError('No release date')
  release=datetime.strptime(dates[-1],'%B %d, %Y').date()
  if release>TODAY:raise ValueError('Future-dated release quarantined')
  result={}
  for i in range(min(2,len(doc))):
   lines=[z.strip() for z in doc[i].get_text().splitlines() if z.strip()]
   for j,line in enumerate(lines):
    if line not in ['$/mt','$/bbl','$/mmbtu','$/kg','$/cum','¢/sheets','$/dmt','$/toz']:continue
    name=lines[j-1].replace(' **','').strip();vals=[]
    for z in lines[j+1:]:
     if z in ['a/','b/','c/']:continue
     if z in ['…','...','..']:vals.append(None)
     elif re.fullmatch(r'-?\d[\d,]*(?:\.\d+)?',z):vals.append(float(z.replace(',','')))
     else:break
    if len(vals)!=11:continue
    hist=[]
    for k,val in enumerate(vals[-3:]):
     total=TODAY.year*12+(m-1)-3+k;yr,mo=divmod(total,12);period=f'{yr}-{mo+1:02}'
     if val is not None:hist.append([period,val])
    result[name]={'unit':line,'points':hist}
  return release.isoformat(),url,result,hashlib.sha256(p.read_bytes()).hexdigest()
 except Exception as e:return None,url,{},str(e)
releases=list(concurrent.futures.ThreadPoolExecutor(max_workers=4).map(fetch_month,range(1,TODAY.month+1)))
series={};sources=[]
for release,url,items,sha in sorted(releases,key=lambda x:x[0] or ''):
 if not release:print('Excluded',url,sha);continue
 sources.append({'release':release,'url':url,'sha256':sha})
 for name,x in items.items():
  s=series.setdefault(name,{'unit':x['unit'],'observations':{}})
  for period,val in x['points']:s['observations'][period]={'date':period,'value':val,'release':release,'url':url}
# Explicit one-to-one benchmark mapping; no JKM->Japan LNG, TTF->European average, or Urals->Brent substitution.
wbmap={'Gold':'Gold','Silver':'Silver','Platinum':'Platinum','Copper':'Copper','Aluminium':'Aluminum','Zinc':'Zinc','Lead':'Lead','Nickel':'Nickel','Tin':'Tin','Iron ore':'Iron ore','Crude oil — Dubai':'Crude oil, Dubai','Coal — Australia':'Coal, Australia','Coal — South Africa':'Coal, South Africa','Wheat — US HRW':'Wheat, U.S., HRW','Wheat — US SRW':'Wheat, U.S., SRW','Maize (corn)':'Maize','Rice — Thailand 5%':'Rice, Thailand 5%','Rice — Thailand 25%':'Rice, Thailand 25%','Rice — Thailand A1':'Rice, Thailand A1','Rice — Vietnam 5%':'Rice, Vietnam 5%','Barley':'Barley','Sorghum':'Sorghum','Soybeans':'Soybeans','Soybean meal':'Soybean meal','Soybean oil':'Soybean oil','Palm oil':'Palm oil','Palm-kernel oil':'Palmkernel oil','Coconut oil':'Coconut oil','Groundnut oil':'Groundnut oil','Groundnuts':'Groundnuts','Cocoa':'Cocoa','Coffee — Arabica':'Coffee, Arabica','Coffee — Robusta':'Coffee, Robusta','Tea — Colombo':'Tea, Colombo','Tea — Kolkata':'Tea, Kolkata','Tea — Mombasa':'Tea, Mombasa','Tea — average':'Tea, average','Sugar — world':'Sugar, World','Sugar — EU':'Sugar, EU','Cotton':'Cotton','Rubber (TSR20)':'Rubber, TSR20','Beef':'Beef','Chicken':'Chicken','Lamb':'Lamb','Shrimp (Mexico)':'Shrimp','Fish meal':'Fish meal','Bananas — EU':'Bananas, EU','Bananas — US':'Bananas, U.S.','Oranges':'Oranges','Urea — Eastern Europe':'Urea, E. Europe','DAP':'DAP','TSP':'TSP','Phosphate rock':'Phosphate rock','Potassium chloride':'Potassium chloride','Logs — Africa':'Logs, Africa','Logs — SE Asia':'Logs, S.E. Asia','Sawnwood — Africa':'Sawnwood, Africa','Sawnwood — SE Asia':'Sawnwood, S.E. Asia','Plywood':'Plywood','Tobacco':'Tobacco, US import u.v.'}
unitmap={'$/mt':'USD/tonne','$/bbl':'USD/barrel','$/mmbtu':'USD/MMBtu','$/kg':'USD/kg','$/cum':'USD/cubic m','¢/sheets':'US cents/sheet','$/dmt':'USD/dry tonne','$/toz':'USD/troy oz'}
entries={}
for name,benchmark in wbmap.items():
 s=series.get(benchmark)
 if not s or not s['observations']:continue
 obs=sorted(s['observations'].values(),key=lambda x:x['date'])
 entries[name]={'provider':'World Bank','official_id':None,'source_series':benchmark,'precise_name':benchmark+' — World Bank monthly average','frequency':'Monthly average','unit':unitmap[s['unit']],'history':[[x['date'],x['value']] for x in obs],'source_url':obs[-1]['url'],'release':obs[-1]['release'],'license_url':'https://datacatalog.worldbank.org/search/dataset/0038238/commodity-prices-history-and-projections','attribution':'World Bank Commodity Price Data (Pink Sheet), CC BY 4.0. Reformatted by Scalar Yield; no endorsement.','note':'Monthly average, not a live quote or futures contract. Source precision retained; changes calculated between consecutive available months. No daily OHLC is supplied.'}
eia=[('Crude oil — Brent','RBRTE','https://www.eia.gov/dnav/pet/hist_xls/RBRTEd.xls','USD/barrel'),('Crude oil — WTI','RWTC','https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls','USD/barrel'),('Natural gas — Henry Hub','RNGWHHD','https://www.eia.gov/dnav/ng/hist_xls/RNGWHHDd.xls','USD/MMBtu')]
for name,code,url,unit in eia:
 try:
  r=requests.get(url,timeout=25);r.raise_for_status();p=REF/(code+'.xls');p.write_bytes(r.content);w=xlrd.open_workbook(file_contents=r.content);s=w.sheet_by_index(1);obs=[]
  for i in range(3,s.nrows):
   v=s.row_values(i)
   if len(v)<2 or not isinstance(v[0],(int,float)) or not isinstance(v[1],(int,float)):continue
   dt=xlrd.xldate_as_datetime(v[0],w.datemode).date()
   if date(2016,1,1)<=dt<=TODAY:obs.append([dt.isoformat(),v[1]])
  assert obs
  entries[name]={'provider':'EIA','official_id':code,'source_series':s.cell_value(2,1),'precise_name':s.cell_value(2,1),'frequency':'Daily spot observation','unit':unit,'history':obs,'source_url':url,'release':None,'license_url':'https://www.eia.gov/about/copyrights_reuse.php','attribution':'Source: U.S. Energy Information Administration. Observation dates shown; Scalar Yield calculations.','note':'Published daily spot observation, not an executable or real-time quote. Daily open, intraday high, intraday low, volume and open interest are not supplied by this series.'}
 except Exception as e:print('EIA unavailable',name,str(e))
master=list(csv.DictReader((R/'data-sources/inventory-commodities.csv').open()));data=[]
for x in master:
 name=x['commodity_name'];v={'id':x['instrument_id'],'name':name,'catalog_unit':x['unit'],'group':x['group'],'provider':None,'official_id':None,'precise_name':name+' — benchmark/contract not verified','history':[],'unit':x['unit'],'note':'No verified zero-cost reusable price series connected for this specific material/benchmark. Catalog source labels were research suggestions, not verified feeds.'};v.update(entries.get(name,{}));data.append(v)
assert len(data)==118
payload={'as_of':TODAY.isoformat(),'mode':'published-observation snapshot; not streaming','refresh_policy':'Reproducible zero-key downloads; updated when refresh tool is run and mandatory publish succeeds. No background schedule enabled.','items':data,'world_bank_releases':sources}
p=R/'data-sources/commodity-snapshot.json';p.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')))
print('Connected:',sum(bool(x['history']) for x in data),'of',len(data),'providers', {p:sum(x['provider']==p for x in data) for p in ['EIA','World Bank']});print('World Bank releases',len(sources));print('First',[(x['name'],x['history'][-1]) for x in data if x['history']][:5])
