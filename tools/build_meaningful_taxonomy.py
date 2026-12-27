"""Create evidence-backed browsing assignments; never infer a business sector from a name.
Inputs are cached public classification snapshots. No financial prices are imported.
"""
from pathlib import Path
import collections,csv,gzip,hashlib,html,json,re,unicodedata,datetime,tarfile,difflib
ROOT=Path(__file__).resolve().parents[1];CACHE=Path('/home/user/.cache/taxonomy-rebuild');DEST=ROOT/'tools/taxonomy-data';DEST.mkdir(exist_ok=True)
def norm(s):return re.sub(r'[^A-Z0-9]','',unicodedata.normalize('NFKD',str(s or '')).encode('ascii','ignore').decode().upper().replace('&','AND'))
def issuer(s):
 s=str(s or '').upper().replace('&',' AND ')
 s=re.sub(r'\([^)]*\)',' ',s)
 s=re.split(r'\b(?:AMERICAN DEPOSITARY SHARES|AMERICAN DEPOSITORY SHARES|DEPOSITARY|DEPOSITORY|AMERICAN DEPOSIT|COMMON STOCK|COMMON SHARES|ORDINARY SHARES|CLASS [A-Z](?:\b|$)|PREFERRED|PREFERENCE|WARRANT|RIGHTS|UNITS)\b',s)[0]
 s=re.sub(r'\b(?:INCORPORATED|CORPORATION|CORP|INC|LIMITED|LTD|PLC|CO|COMPANY)\b',' ',s)
 return norm(s)
def slug(s):return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()).strip('-')
CATEGORIES={
 'equities':dict(name='Equities',description='Company shares and equity-linked securities, grouped by the issuer’s reported business sector. Share classes and security types remain recorded separately.',basis='Provider-reported issuer sector; exact listing symbol plus a corroborating issuer-name match.'),
 'etfs':dict(name='ETFs',description='Exchange-traded products grouped by their reported exposure and investment strategy. Leverage and inverse structures remain identified in the original instrument records.',basis='Provider-reported category group and category, matched by ticker and fund identity.'),
 'mutual-funds':dict(name='Mutual funds',description='Fund schemes grouped by their AMFI-reported scheme category, rather than arbitrary batches. Direct/regular plans and growth/distribution options remain identifiable in each instrument name.',basis='AMFI scheme-code match with corroborating scheme name; AMFI scheme category and open/closed/interval structure.'),
 'foreign-exchange':dict(name='Foreign exchange',description='Currency pairs grouped by their explicitly recorded base currency. The first currency is the base; the second is the quote currency.',basis='Exact base-currency code in the retained pair name; no risk or liquidity ranking.'),
 'commodities':dict(name='Commodities',description='Commodity benchmarks grouped by the commodity family explicitly recorded in the retained source name. Native units and benchmark definitions are preserved.',basis='Commodity family explicitly recorded in the existing benchmark identity.')}
SECTOR_LABELS={'Information Technology':'Technology','Consumer Staples':'Food & consumer staples','Consumer Discretionary':'Consumer discretionary','Health Care':'Healthcare','Financials':'Financial services','Materials':'Basic materials','Communication Services':'Communication services'}
FUNDS_LABELS={}
def fund_lane(header):
 structure=header.split('Schemes',1)[0].strip()
 if header.startswith('Interval'):return 'Interval funds'
 if header.startswith('Close Ended'):
  category=header.split('(',1)[1].rstrip(')')
  return {'Income':'Closed-end income funds','Growth':'Closed-end growth funds','ELSS':'Closed-end tax-saving funds'}.get(category,'Closed-end '+re.sub(r'^Income/Debt Oriented Schemes - ','',category).lower())
 cat=header.split('(',1)[1].rstrip(')')
 # Retain the official category distinction; only normalise equivalent legacy wording.
 cat=re.sub(r'^(?:Equity Schemes?|Debt Scheme|Hybrid Schemes?|Other Scheme|Income/Debt Oriented Schemes|Solution Oriented Schemes?(?: \*\*)?|Exchange Traded Funds \(ETFs\)|Index Funds|Overseas Fund of Funds|Fund of Funds Scheme \(Domestic\)|Children’s Fund|Life Cycle Funds) - ','',cat)
 aliases={'Large & Mid Cap Fund':'Large & mid-cap funds','Large Cap Fund':'Large-cap funds','Mid Cap Fund':'Mid-cap funds','Small Cap Fund':'Small-cap funds','Flexi Cap Fund':'Flexi-cap funds','Multi Cap Fund':'Multi-cap funds','ELSS':'Tax-saving funds (ELSS)','ELSS- Tax Saver Fund':'Tax-saving funds (ELSS)','Sectoral/ Thematic':'Sector & thematic funds','Sectoral Fund':'Sector funds','Thematic Fund':'Thematic funds','Liquid Fund':'Liquid funds','Overnight Fund':'Overnight funds','Money Market Fund':'Money market funds','Corporate Bond Fund':'Corporate bond funds','Credit Risk Fund':'Credit-risk funds','Banking and PSU Fund':'Banking & PSU debt funds','Banking and PSU Debt Fund':'Banking & PSU debt funds','Arbitrage Fund':'Arbitrage funds','Equity Savings':'Equity savings funds','Equity Savings Fund':'Equity savings funds','Aggressive Hybrid Fund':'Aggressive hybrid funds','Conservative Hybrid Fund':'Conservative hybrid funds','Balanced Hybrid Fund':'Balanced hybrid funds','Multi Asset Allocation':'Multi-asset allocation funds','Multi Asset Allocation Fund':'Multi-asset allocation funds','Dynamic Asset Allocation or Balanced Advantage':'Balanced advantage & dynamic allocation','Balanced Advantage Fund/ Dynamic Asset Allocation':'Balanced advantage & dynamic allocation','FoF Domestic':'Domestic funds of funds','Fund of Funds Scheme (Domestic)':'Domestic funds of funds','FoF Overseas':'Overseas funds of funds','Fund of Funds investing overseas':'Overseas funds of funds','Childrens\' Fund':'Children’s funds','Children’s Fund':'Children’s funds','Retirement Fund':'Retirement funds','Index Funds':'Index funds — type not stated','Equity Funds':'Equity index funds','Debt Funds':'Debt index funds','Hybrid Fund':'Hybrid index funds','Income':'Income funds — legacy category','Growth':'Growth funds — legacy category','Gilt':'Gilt funds','Gilt Fund':'Gilt funds','Other  ETFs':'Other exchange-traded schemes','Other ETF':'Other exchange-traded schemes','ETFs investing overseas':'Overseas exchange-traded schemes','Equity ETF':'Equity exchange-traded schemes','Debt ETF':'Debt exchange-traded schemes','Gold ETF':'Gold exchange-traded schemes','Silver ETF':'Silver exchange-traded schemes','Hybrid ETF':'Hybrid exchange-traded schemes'}
 return aliases.get(cat,cat[0].upper()+cat[1:] if cat else 'Scheme category not verified')

def build():
 metadata=json.loads((CACHE/'selected-metadata.json').read_text())
 with tarfile.open(ROOT/'deployment/selected-site-release.tar.xz') as archive:
  member=next(x for x in archive.getmembers() if x.name.removeprefix('./')=='route-manifest.json');records=json.load(archive.extractfile(member))['records']
 original={r['id']:r for r in records if 'id'in r};assert len(metadata)==len(original)==30456
 refs={};equities=collections.defaultdict(list);etfs=collections.defaultdict(list)
 for file in sorted(CACHE.glob('*.csv')):
  if not file.name.startswith(('equities-','etfs-')):continue
  family,exchange=file.stem.split('-',1);url=f'https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/database/{family}/{exchange}.csv';refs[file.name]={'url':url,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'licence':'MIT; Jeroen Bouma / FinanceDatabase'}
  for row in csv.DictReader(file.open()):row['_source']=file.name;(equities if family=='equities' else etfs)[row['symbol']].append(row)
 amfi={};header=''
 for line in (CACHE/'amfi.source').read_text().splitlines():
  if line.startswith(('Open Ended','Close Ended','Interval')):header=line.strip()
  if re.match(r'^\d+;',line):
   parts=line.split(';');amfi[parts[0]]={'name':parts[3],'classification':header,'code':parts[0]}
 refs['amfi.source']={'url':'https://portal.amfiindia.com/spages/NAVAll.txt','sha256':hashlib.sha256((CACHE/'amfi.source').read_bytes()).hexdigest(),'note':'Only scheme identity and classification extracted; no NAVs or dates used to replace stored financial data.'}
 assignments={};lanes={};methods=collections.Counter();unmatched=[]
 for m in metadata:
  id=m['Instrument ID'];old=original[id];name=m['Instrument name'];symbol=str(m['Symbol'] or '');asset=m['Asset class'];evidence={};status='source-reported';method='';sector=industry=''
  if asset in ['Equities','ETFs']:
   cat='equities' if asset=='Equities' else 'etfs';pool=equities if cat=='equities' else etfs
   listing_symbol=symbol+('.NS' if m['Stored exchange']=='NSE India' else '.AX' if m['Stored exchange']=='ASX' else '')
   listing_symbol=listing_symbol.replace('^','-P');candidates=pool.get(listing_symbol,[])
   matched=[]
   for r in candidates:
    # Ticker alone is insufficient: exclude recycled symbols and name mismatches.
    if issuer(name) and issuer(name)==issuer(r['name']):matched.append(r)
   if not matched and cat=='etfs':
    matched=[r for r in candidates if len(norm(r['name']))>=20 and (norm(r['name']) in norm(name) or norm(name).removesuffix('ETV')==norm(r['name']).removesuffix('LP'))]
   partial=False
   if not matched and cat=='etfs':
    stop={'ETF','ETFS','TRUST','FUND','FUNDS','INDEX','EXCHANGE','TRADED','SHARES','SERIES','THE','INC','II','III','PORTFOLIO'}
    for r in candidates:
     a,b=norm(name),norm(r['name']);block=difflib.SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
     words=lambda t:set(re.findall(r'[A-Z0-9]+',str(t).upper()))-stop
     leverage=lambda t:set(re.findall(r'\b(?:[234]X|INVERSE|LONG|SHORT|BULL|BEAR)\b',str(t).upper()))
     if block.size>=28 and block.size>=.6*min(len(a),len(b)) and len(words(name)&words(r['name']))>=3 and leverage(name)==leverage(r['name']):matched.append(r);partial=True
   values={(r.get('sector',''),r.get('industry','')) if cat=='equities' else (r.get('category_group',''),r.get('category','')) for r in matched}
   if matched and len(values)==1:
    r=matched[0];method='symbol-and-normalized-issuer' if cat=='equities' else ('symbol-and-distinctive-truncated-fund-name' if partial else 'symbol-and-normalized-fund-name');evidence={k:r.get(k,'') for k in ['symbol','name','sector','industry_group','industry','category_group','category','country','exchange','isin','_source']};evidence['url']=refs[r['_source']]['url']
    if cat=='equities':
     sector=r.get('sector','');industry=r.get('industry','');lane_name=SECTOR_LABELS.get(sector,sector) if sector else 'Industry not verified'
    else:
     group=r.get('category_group','');category=r.get('category','');lane_name=(group+' — '+category).strip(' —') if group or category else 'Exposure not verified'
   else:lane_name='Industry not verified' if cat=='equities' else 'Exposure not verified';method='unverified-identity-or-classification';status='unverified';unmatched.append({'id':id,'name':name,'symbol':symbol,'candidates':len(candidates)})
   if lane_name.endswith('not verified'):status='unverified'
  elif asset=='Mutual funds':
   cat='mutual-funds';r=amfi.get(symbol);base=norm(r['name']) if r else ''
   if r and base and base in norm(name):
    lane_name=fund_lane(r['classification']);method='amfi-scheme-code-and-name';evidence={**r,'url':refs['amfi.source']['url']}
   else:lane_name='Scheme category not verified';method='unverified-scheme-identity';status='unverified';unmatched.append({'id':id,'name':name,'symbol':symbol,'amfi':r})
  elif asset=='FX pairs':
   cat='foreign-exchange';match=re.match(r'^([A-Z]{3})/([A-Z]{3}) spot FX rate$',name);assert match,name;base,quote=match.groups();lane_name=base+' base-currency pairs';method='explicit-base-currency';evidence={'recorded_name':name,'base_currency':base,'quote_currency':quote,'source':'Retained instrument identity'}
  elif asset=='Spot commodities':
   cat='commodities';match=re.findall(r'\(([^)]+)\)',name);lane_name=match[-1] if match else 'Commodity family not verified';method='explicit-source-commodity-family';evidence={'recorded_name':name,'commodity_family':lane_name,'source':'Retained instrument identity'}
  else:raise AssertionError((id,asset))
  lane_id=cat+'--'+slug(lane_name);path='/lanes/'+cat+'-'+slug(lane_name)+'/'
  entry={'id':id,'name':name,'symbol':symbol,'category':cat,'lane':lane_id,'lane_name':lane_name,'path':path,'source_category':old['category'],'source_lane':old['lane'],'classification_status':status,'method':method,'evidence':evidence,'sector':sector,'industry':industry}
  assignments[id]=entry;methods[method]+=1
  lane=lanes.setdefault(lane_id,{'id':lane_id,'name':lane_name,'category':cat,'path':path,'members':[],'basis':CATEGORIES[cat]['basis']});lane['members'].append(id)
 assert len(assignments)==30456 and set(assignments)==set(original)
 for lane in lanes.values():lane['members'].sort(key=lambda id:(assignments[id]['name'].casefold(),id));lane['count']=len(lane['members']);lane['unverified']=sum(assignments[id]['classification_status']=='unverified' for id in lane['members'])
 data={'version':'meaningful-v1','categories':[{'id':key,**value,'path':'/market/'+key+'/','count':sum(1 for a in assignments.values() if a['category']==key),'lanes':sorted([l for l in lanes.values() if l['category']==key],key=lambda l:(l['unverified']>0,l['name'].casefold()))} for key,value in CATEGORIES.items()],'assignments':assignments,'sources':refs,'methods':dict(methods),'limitations':['Classifications are source-reported, not independent verification of current issuer activity or fund holdings.','No issuer sector is inferred from a company name alone. Symbols require a corroborating issuer-name match.','Original instrument type, plan and option, financial fields, timestamps, charts and detail URLs are retained.','Unknown or conflicting identities and missing classifications remain explicitly unverified.','A category assignment does not establish an active listing, current investment mandate, public-display rights or suitability.']}
 blob=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode();(DEST/'meaningful-taxonomy.json.gz').write_bytes(gzip.compress(blob,mtime=0));(DEST/'FinanceDatabase-LICENSE.txt').write_bytes((CACHE/'license.source').read_bytes())
 summary={'instruments':len(assignments),'categories':len(CATEGORIES),'lanes':len(lanes),'methods':dict(methods),'unverified':sum(a['classification_status']=='unverified' for a in assignments.values()),'category_lanes':{c['name']:[(l['name'],l['count']) for l in c['lanes']] for c in data['categories']}}
 (DEST/'classification-audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');(CACHE/'unmatched.json').write_text(json.dumps(unmatched,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':build()
