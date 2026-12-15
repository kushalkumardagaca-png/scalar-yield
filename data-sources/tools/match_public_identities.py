"""Exact normalized-name identity evidence only. No fuzzy matches, price ingestion or display clearance."""
from pathlib import Path
from datetime import date,datetime
import csv,json,re,collections
D=Path(__file__).resolve().parents[1];R=D.parents[1];P=D/'research-samples';cutoff=date(2026,11,5)
def norm(s):return re.sub(r'\s+',' ',s.casefold()).strip()
index=collections.defaultdict(list)
for source in ['nasdaq-directory','nasdaq-other']:
 with (P/(source+'.txt')).open() as f:
  for row in csv.DictReader(f,delimiter='|'):
   if row.get('Test Issue')!='N':continue
   name=row.get('Security Name','');symbol=row.get('Symbol',row.get('ACT Symbol',''))
   if name and symbol:index[norm(name)].append((source,symbol,name,row.get('Exchange',row.get('Market Category',''))))
matches=[]
with (R/'02-instruments/instruments-187807-named.csv').open() as f:
 for x in csv.DictReader(f):
  if x['name_origin']!='real':continue
  candidates=index.get(norm(x['instrument_name']),[])
  if len(candidates)==1:
   src,symbol,name,exchange=candidates[0];matches.append(dict(instrument_id=x['instrument_id'],instrument_name=x['instrument_name'],asset_class=x['asset_class'],candidate_symbol=symbol,source=src,source_name=name,source_exchange_code=exchange,match_method='UNIQUE_EXACT_NORMALIZED_NAME',status='IDENTITY_EVIDENCE_ONLY_REQUIRES_DATE_AND_EXCHANGE_REVIEW',price_feed_connected=False,public_display_rights='NOT_ESTABLISHED'))
with (D/'public-identity-evidence.csv').open('w',newline='') as f:
 if matches:
  w=csv.DictWriter(f,fieldnames=matches[0]);w.writeheader();w.writerows(matches)
# Current external payloads may contain dates after the trusted cutoff. Do not publish as current.
future=[];accepted=0
with (P/'amfi-nav.txt').open() as f:
 for row in csv.reader(f,delimiter=';'):
  if len(row)<8 or not row[0].isdigit():continue
  try:dt=datetime.strptime(row[-1],'%d-%b-%Y').date()
  except ValueError:continue
  if dt>cutoff:future.append({'scheme_code':row[0],'date':dt.isoformat()})
  else:accepted+=1
xml=(P/'ecb-fx.txt').read_text();ecb_date=re.search(r"time=['\"]([^'\"]+)",xml)
result={'trusted_cutoff':cutoff.isoformat(),'unique_exact_name_identity_candidates':len(matches),'not_live_feed_connections':True,'amfi_rows_after_cutoff_excluded':len(future),'amfi_rows_on_or_before_cutoff':accepted,'ecb_payload_date':ecb_date[1] if ecb_date else None,'ecb_rate_ingestion_enabled':False,'reason':'future-dated payload relative to trusted cutoff' if ecb_date and ecb_date[1]>cutoff.isoformat() else 'rights and exact pair join still required'}
(D/'public-payload-validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
