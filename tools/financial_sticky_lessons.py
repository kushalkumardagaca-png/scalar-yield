"""Worked financial education, never inferred prices, holdings or forecasts.
Only replaces the hero note on taxonomy pages and the 66 commodity records.
"""
from pathlib import Path
import re,json,html,hashlib,gzip
from decimal import Decimal as D
from hero_folio_patch import WATERMARK

def e(x):return html.escape(str(x),quote=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def lesson(title,rows,formula,caution='Hypothetical illustration, not observed prices, a forecast or a recommendation. Excludes taxes and other costs unless shown.'):
 return {'title':title,'rows':rows,'formula':formula,'caution':caution}

def choose(category,name,commodity=False):
 key=(category+' '+name).lower()
 if commodity:
  if any(w in key for w in ['urea','fertili','phosphate','potash','dap','tsp']):
   return lesson('The quote is not the delivered cost.',[('Assumed benchmark / tonne','USD 300'),('Freight + handling / tonne','USD 30 + USD 10'),('Illustrative total / tonne','USD 340'),('Cost above the benchmark','13.33%')],'USD 300 + USD 30 + USD 10 = USD 340. The surcharge is 13.33%. Invented teaching inputs, not a local delivered quote; taxes, duties and financing excluded.')
  if any(w in key for w in ['crude','brent','wti','dubai']):
   return lesson('A barrel and a litre need one unit.',[('Assumed price / oil barrel','USD 79.50'),('Litres / oil barrel, approximately','159'),('Equivalent / litre, approximately','USD 0.50'),('Volume for 10 barrels, approximately','1,590 litres')],'USD 79.50 ÷ 159 ≈ USD 0.50. Unit conversion only: this is not a petrol-pump price. Refining, freight, taxes and retail margins excluded.')
  if any(w in key for w in ['gold','silver','platinum','copper','alumin','zinc','lead','nickel','tin','iron']):
   return lesson('A cheaper-looking unit can mislead.',[('Assumed price / kilogram','USD 10'),('Kilograms / metric tonne','1,000'),('Equivalent / metric tonne','USD 10,000'),('Cost of 25 kg at this price','USD 250')],'USD 10 × 1,000 = USD 10,000; 25 × USD 10 = USD 250. Assumed same product, grade, date and terms; not the actual price of this benchmark.')
  if any(w in key for w in ['wheat','rice','maize','corn','barley','soy','coffee','cocoa','banana','orange','sugar','tea','palm','cotton','rubber','groundnut','sorghum']):
   return lesson('Losses change the cost per usable unit.',[('Hypothetical shipment','1,000 kg'),('Assumed loss in handling','10% = 100 kg'),('Usable quantity','900 kg'),('USD 500 ÷ usable quantity','USD 0.5556 / kg')],'1,000 × (1 − 10%) = 900; USD 500 ÷ 900 ≈ USD 0.5556. The 10% loss is a teaching assumption, not a claim about this commodity; other costs excluded.')
  return lesson('Up 20%, down 20% is not flat.',[('Starting illustrative price index','100'),('After a 20% rise','120'),('Then a 20% fall','96'),('Total change from the start','−4%')],'100 × 1.20 × 0.80 = 96. Percentage changes use changing bases. A price-index illustration, not an investable return; financing, fees, tax and FX excluded.')
 if 'arbitrage' in key:
  return lesson('A spread is not the net result.',[('Assumed cash purchase / unit','₹100'),('Assumed matched sale / unit','₹101'),('Gross spread; assumed total costs','₹1; ₹0.40'),('Illustrative spread after costs','₹0.60 = 0.60%')],'₹101 − ₹100 − ₹0.40 = ₹0.60; net spread / purchase price = 0.60%. Simplified matched-payoff assumption; actual carry, execution, margin and basis risks can change the result. Not a fund return.')
 if 'foreign-exchange' in key:
  return lesson('Reverse the quote, not the percentage.',[('Assumed quote per base unit','1.10 → 1.12'),('Change in the quoted rate','+1.82%'),('Inverse quote per unit','0.90909 → 0.89286'),('Change in the inverse rate','−1.79%')],'(1.12 ÷ 1.10 − 1) × 100 ≈ 1.82%; inverse rates are 1 ÷ 1.10 and 1 ÷ 1.12. These are assumed rate ratios, not current FX quotes; spreads, financing and fees excluded.')
 if 'debt' in key or 'bond' in key or 'gilt' in key:
  return lesson('A yield rise can lower the price.',[('Assumed modified duration','4 years'),('Assumed yield rise','1 percentage point'),('Approximate price change','−4%'),('Illustrative ₹10,000 position','₹9,600 before income')],'Approximate price change ≈ −duration × yield change = −4 × 0.01 = −4%. A first-order duration estimate, ignoring convexity; not a fund-specific forecast or total return.')
 if 'hybrid' in key or 'multi-asset' in key:
  return lesson('Weights turn two moves into one result.',[('Assumed equity allocation','₹60,000; return +10%'),('Assumed debt allocation','₹40,000; return +5%'),('Combined hypothetical gain','₹6,000 + ₹2,000'),('₹1,00,000 becomes','₹1,08,000 = +8%')],'0.60 × 10% + 0.40 × 5% = 8%. Illustrative weights only, not the holdings or returns of any fund; no rebalancing, fees or tax.')
 if 'index-mutual' in key or 'etf' in key:
  return lesson('Track the gap, not just the gain.',[('Assumed starting investment','₹10,000'),('Benchmark return; ending value','10%; ₹11,000'),('Fund return; ending value','9.7%; ₹10,970'),('Return shortfall; value difference','0.3 percentage points; ₹30')],'₹10,000 × (10% − 9.7%) = ₹30. One-period tracking difference, not statistical tracking error. All returns assumed; no specific fund or benchmark is described.')
 if 'mutual-funds' in key:
  return lesson('One percentage point compounds.',[('Assumed starting amount','₹1,00,000'),('10 years at assumed net 8%','₹2,15,892.50'),('10 years at assumed net 7%','₹1,96,715.14'),('Difference after 10 years','₹19,177.36')],'₹1,00,000 × (1.08¹⁰ − 1.07¹⁰) ≈ ₹19,177.36. Constant net rates are teaching assumptions, not fund returns. The 1-point gap could have several causes; tax and cash flows excluded.')
 if 'financial-property' in key:
  return lesson('ROE and ROA use different bases.',[('Hypothetical annual profit','₹100'),('Assumed assets; assumed equity','₹1,000; ₹500'),('Return on assets','100 ÷ 1,000 = 10%'),('Return on equity','100 ÷ 500 = 20%')],'ROA = profit ÷ assets; ROE = profit ÷ equity. Simplified constant, positive balance-sheet bases; real analyses often use period averages. Higher ROE alone does not establish lower risk.')
 if 'consumer' in key or 'healthcare' in key:
  return lesson('Margin is profit divided by sales.',[('Assumed sales; total costs','₹1,00,000; ₹85,000'),('Initial profit and margin','₹15,000; 15%'),('Assumed extra costs, sales unchanged','₹5,000'),('New profit and margin','₹10,000; 10%')],'Profit = sales − costs. ₹15,000 ÷ ₹1,00,000 = 15%; ₹10,000 ÷ ₹1,00,000 = 10%. An assumed 5-point margin decline causes a 33.33% fall in profit; no company results are implied.')
 if 'industrials' in key or 'energy-materials' in key:
  return lesson('Break-even starts with contribution.',[('Assumed selling price / unit','₹100'),('Assumed variable cost / unit','₹70'),('Contribution / unit; fixed costs','₹30; ₹3,000'),('Break-even sales volume','100 units')],'Break-even quantity = fixed cost ÷ (price − variable cost) = ₹3,000 ÷ ₹30 = 100. Assumes constant unit economics and all output sold; taxes and financing excluded.')
 return lesson('A lower share price is not always cheap.',[('Assumed company A: price; EPS','₹100; ₹5'),('A: price / earnings','20×'),('Assumed company B: price; EPS','₹50; ₹1'),('B: price / earnings','50×')],'₹100 ÷ ₹5 = 20; ₹50 ÷ ₹1 = 50. P/E uses positive, comparable earnings per share; growth, debt, one-offs and accounting also matter. These are invented companies, not classifications of the listed records.')

def render(data,instrument=False,unverified=False):
 cls='ip-note'if instrument else'lp-growth-note';foot=data['caution']
 if unverified:foot='Classification still unresolved. '+foot
 return '<aside class="'+cls+' hf-note" data-financial-lesson="worked-example" aria-label="Worked numerical financial lesson">'+WATERMARK+'<h2>'+e(data['title'])+'</h2>'+''.join('<div class="note-row"><span>'+e(k)+'</span><b>'+e(v)+'</b></div>'for k,v in data['rows'])+'<p class="note-fine">'+e(data['formula'])+'</p><p class="'+('ip-note-foot'if instrument else'lp-fine')+'">'+e(foot)+'</p></aside>'

def replace(s,note):
 pattern=r'<aside\b[^>]*class="[^"]*\b(?:lp-growth-note|ip-note)\b[^"]*"[^>]*>.*?</aside>'
 before=re.search(pattern,s,re.S);assert before,'Target note missing'
 result,n=re.subn(pattern,lambda m:note,s,count=1,flags=re.S);assert n==1
 assert re.sub(pattern,'NOTE',s,count=1,flags=re.S)==re.sub(pattern,'NOTE',result,count=1,flags=re.S),'Non-note change'
 return result

def validate_arithmetic():
 assert D(300)+D(30)+D(10)==340
 assert D('79.50')/159==D('0.50')
 assert D(100)*D('1.2')*D('.8')==96
 assert D(1000)*(D('1.12')-D('1.10'))==20
 assert round(D(100000)*(D('1.08')**10-D('1.07')**10),2)==D('19177.36')
 assert D('.6')*D('.1')+D('.4')*D('.05')==D('.08')
 assert round(D(40)/D(300)*100,2)==D('13.33')
 assert D('79.5')/159==D('.5') and 10*159==1590
 assert D(10)*1000==10000 and 25*10==250
 assert D(1000)*(1-D('.1'))==900 and round(D(500)/900,4)==D('.5556')
 assert D(101)-100-D('.4')==D('.6')
 assert round((D('1.12')/D('1.10')-1)*100,2)==D('1.82')
 assert round((D('1.10')/D('1.12')-1)*100,2)==D('-1.79')
 assert D(10000)*(1-4*D('.01'))==9600
 assert D(10000)*(D('.10')-D('.097'))==30
 assert D(100)/1000==D('.1') and D(100)/500==D('.2')
 assert D(15000)/100000==D('.15') and D(10000)/100000==D('.1')
 assert D(3000)/(100-70)==100
 assert D(100)/5==20 and D(50)/1==50
 return True

def apply_financial_sticky_lessons(main,release,records,root):
 validate_arithmetic();data=json.loads(gzip.decompress((root/'tools/taxonomy-data/meaningful-taxonomy.json.gz').read_bytes()));targets=[]
 for cat in data['categories']:
  targets.append((main/cat['path'].lstrip('/')/'index.html',cat['path'],cat['id'],cat['name'],False,False))
  for lane in cat['lanes']:targets.append((main/lane['path'].lstrip('/')/'index.html',lane['path'],cat['id'],lane['name'],False,lane['unverified']))
 # Commodity category entry is the existing lane and must stay byte-identical.
 commodity=next(c for c in data['categories']if c['asset_family']=='commodities');alias=main/commodity['path'].lstrip('/')/'index.html';targets=[t for t in targets if t[0]!=alias]
 for r in records:
  if r.get('category')=='COMMODITIES':
   p=release/r['file'];s=p.read_text();name=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',s,re.S)[1]));targets.append((p,r['path'],'commodity-benchmarks',name,True,False))
 result=[]
 for p,path,category,name,instrument,unverified in targets:
  old=p.read_text();example=choose(category,name,commodity=instrument or category=='commodity-benchmarks');new=replace(old,render(example,instrument,unverified));p.write_text(new);result.append({'path':path,'instrument':instrument,'category':category,'lesson':example,'sha256':sha(new.encode()),'only_note_changed':True,'non_note_sha256':sha(re.sub(r'<aside\b[^>]*class="[^"]*\b(?:lp-growth-note|ip-note)\b[^"]*"[^>]*>.*?</aside>','NOTE',old,count=1,flags=re.S).encode())})
 lane=main/commodity['lanes'][0]['path'].lstrip('/')/'index.html';alias.write_bytes(lane.read_bytes())
 report={'passed':True,'arithmetic_verified':True,'only_target_sticky_notes_changed':True,'lane_pages':sum(not r['instrument']and r['path'].startswith('/lanes/')for r in result),'commodity_instruments':sum(r['instrument']for r in result),'category_pages':sum(not r['instrument']and not r['path'].startswith('/lanes/')for r in result),'commodity_category_exact_lane_copy':True,'pages':result,'source_sha256':sha(Path(__file__).read_bytes())}
 assert report['lane_pages']==92 and report['commodity_instruments']==66
 (main.parent/'financial-sticky-lessons-validation.json').write_text(json.dumps(report,indent=2)+'\n');print('Worked numerical lessons:',report['lane_pages'],'lanes,',report['commodity_instruments'],'commodity instruments,',report['category_pages'],'category pages; exact remaining markup preserved.',flush=True);return report
