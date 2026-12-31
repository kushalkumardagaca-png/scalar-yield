"""Compile a scoped currency runtime extension without mutating its validated base."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def compile_runtime(main):
 old=json.loads((main.parent/'currency-preference-validation.json').read_text())['assets'][1]
 snapshot=json.loads(next((main/'assets').glob('commodity-snapshot.*.json')).read_text())['instruments']
 models={}
 for row in snapshot:
  unit=row['display_unit'];prefix,basis=unit.split('/',1)
  assert prefix in('USD','US cents')
  models[row['id']]={'id':row['id'],'name':row['short_name'],'unit':unit,'basis':basis,'scale':.01 if prefix=='US cents'else 1}
 assert len(models)==66
 text=(main/old.lstrip('/')).read_text();patch=(ROOT/'tools/design-assets/currency/commodity-units.js').read_text().replace('__COMMODITY_UNITS__',json.dumps(models,separators=(',',':')))
 def change(a,b):
  nonlocal text
  assert text.count(a)==1,('Currency extension anchor mismatch',a[:100]);text=text.replace(a,b,1)
 change('function bridgeInputs(){',patch+'\nfunction bridgeInputs(){')
 change("const keep=new Set();for(const [source,code]of candidates){const factor=active?convert(1,code):null;if(factor===null||code===state.currency)continue;", "const cm=commodityOwn();if(cm){const quantity=document.getElementById('ip-holding-quantity');if(quantity)candidates.push([quantity,'USD']);if(!unit(config?.money))for(const id of ['ip-purchase-price','ip-valuation-price']){const el=document.getElementById(id);if(el)candidates.push([el,'USD']);}}\n const keep=new Set();for(const [source,code]of candidates){const factor=active?commodityInputFactor(code,source):null;if(factor===null||factor===1)continue;")
 change('const rate=convert(1,b.code);','const rate=commodityInputFactor(b.code,b.source);')
 change('Number(proxy.value)/rate).toFixed(8)','Number(proxy.value)/rate).toFixed(source.id===\'ip-holding-quantity\'?6:8)')
 change("const u=unit(rec.currency),factor=u&&state.currency!==ORIGINAL?convert(1,u.currency):null,key=", "const u=unit(rec.currency),cm=commodityMeasure(commodityChart(rec.payload)),base=convert(1,'USD'),factor=state.currency!==ORIGINAL?(cm?(base===null?null:base*cm.price):u?convert(1,u.currency):null):null,key=")
 change("factor!==null?state.currency+(u.basis||''):rec.currency", "factor!==null?(cm?cm.unit:state.currency+(u.basis||'')):rec.currency")
 change('}else{bridgeInputs();refreshCharts();}', '}else{bridgeInputs();refreshCharts();commodityRestore();}')
 change('genericPresentation(seen);labels(seen);marketAdapters(seen);','genericPresentation(seen);labels(seen);marketAdapters(seen);commodityPresentation(seen);')
 change('getState:()=>({...state,rates:undefined}),','getState:()=>({...state,rates:undefined}),getCommodityUnit:(id,currency=state.currency)=>commodityMeasure(COMMODITY_UNITS[id],currency),')
 name='/assets/currency-measurements.'+hashlib.sha256(text.encode()).hexdigest()[:12]+'.js'
 return old,name,text,models
