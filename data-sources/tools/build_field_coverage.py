"""Field-level evidence from existing observations only. No session field fabrication."""
from pathlib import Path
import json,csv,statistics
D=Path(__file__).resolve().parents[1];R=D.parents[1]
snapshot=json.loads((R/'05-source-data/market-data/commodities.json').read_text())
rows=[];metrics=[]
session=['exchange_contract_symbol','contract_expiry','contract_lot_size','session_open','session_previous_close','session_high','session_low','best_bid','best_ask','session_volume','session_traded_value','open_interest','open_interest_change','intraday_ohlc','daily_ohlc','technical_rating','session_pivots','related_etf_mapping','tradingview_exact_symbol']
for x in snapshot['items']:
 hist=x['history'];vals=[float(v) for _,v in hist];freq=x.get('frequency','');m={'instrument_id':x['id'],'name':x['name'],'source':x.get('provider'),'source_url':x.get('source_url'),'observation_frequency':freq,'snapshot_as_of':snapshot['as_of'],'live':False,'observations':len(hist),'latest_observation_date':hist[-1][0] if hist else None}
 values={'latest_observation': vals[-1] if vals else None,'previous_observation':vals[-2] if len(vals)>1 else None,'observation_change':vals[-1]-vals[-2] if len(vals)>1 else None,'observation_change_percent':(vals[-1]/vals[-2]-1)*100 if len(vals)>1 and vals[-2] else None,'observed_period_low':min(vals) if vals else None,'observed_period_high':max(vals) if vals else None,'observed_period_mean':statistics.mean(vals) if vals else None}
 for n in [5,10,20,50,100,200]:values[f'sma_{n}_observations']=statistics.mean(vals[-n:]) if len(vals)>=n else None
 m['derived_fields']=values;m['warning']='Observation-period calculations, not session OHLC, daily technicals for monthly data, executable quotes or buy/sell recommendations.';metrics.append(m)
 for field,value in values.items():rows.append([x['id'],x['name'],field,'AVAILABLE_FROM_EXISTING_OBSERVATIONS' if value is not None else 'INSUFFICIENT_OR_MISSING_HISTORY',value if value is not None else '',freq,x.get('source_url',''),20,0,'No additional source validated by this builder'])
 for field in session:rows.append([x['id'],x['name'],field,'REQUIRES_EXACT_INSTRUMENT_AND_FIELD_VALIDATION','','', '',20,0,'May be inapplicable to the existing benchmark; no contract identity inferred'])
(D/'commodity-derived-observations.json').write_text(json.dumps({'snapshot_as_of':snapshot['as_of'],'not_live':True,'period_definition':'Each moving-average period is one supplied observation; monthly series produce monthly averages of observations, not daily indicators.','items':metrics},indent=2)+'\n')
with (D/'commodity-field-coverage.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['instrument_id','instrument_name','field','status','value','observation_frequency','source_url','requested_candidate_target','new_validated_sources','limitation']);w.writerows(rows)
assert len(metrics)==118
print(f'{len(metrics)} instruments, {len(rows)} field records, {sum(r[3]=="AVAILABLE_FROM_EXISTING_OBSERVATIONS" for r in rows)} observation-derived fields populated; no new quote feed claimed.')
