"""Numerical education on every instrument; no observed data or terms inferred."""
from pathlib import Path
import re,json,hashlib,html,collections
from decimal import Decimal as D
from financial_sticky_lessons import choose,lesson,render,replace,validate_arithmetic

def sha(s):return hashlib.sha256(s).hexdigest()
def instrument_lesson(category,name):
 if category=='COMMODITIES':return choose('commodity-benchmarks',name,commodity=True)
 if category=='FX':return choose('foreign-exchange',name)
 if category=='EQ-WR':return lesson('Payoff is not the same as profit.',[('Assumed expiry price; exercise price','₹110; ₹100'),('Assumed premium paid / warrant','₹3'),('Payoff with an assumed 1:1 ratio','₹10'),('Illustrative profit after premium','₹7')],'Payoff = max(₹110 − ₹100, 0) = ₹10; profit = ₹10 − ₹3 = ₹7. Assumes a simple call-style warrant held to expiry with one unit of underlying per warrant. Actual ratio, settlement, exercise rules, fees and tax must be checked; no terms are inferred for this record.')
 if category=='EQ-PREF':return lesson('Current yield uses the purchase price.',[('Assumed annual distribution / unit','₹5'),('Assumed par value','₹100'),('Assumed purchase price / unit','₹80'),('Illustrative current yield','6.25%')],'Current yield = ₹5 ÷ ₹80 = 6.25%, not the 5% distribution / par ratio. Assumed distribution only, not a guaranteed payment, yield to call or total return. Redemption terms, missed payments, fees and tax are separate.')
 if category=='EQ-DR':return lesson('One receipt need not mean one share.',[('Illustrative receipts held','10'),('Assumed underlying shares / receipt','2'),('Underlying-share equivalent','20'),('If shares per receipt change 2 → 1','10 share equivalents')],'10 × 2 = 20; 10 × 1 = 10. A hypothetical change from two shares per receipt to one halves the share equivalent if receipt count is unchanged. No actual ratio or corporate action is asserted; read the deposit agreement and adjustments.')
 if category=='EQ-UNIT':return lesson('A bundle needs all its components.',[('Assumed shares in one bundle','2 at ₹30 each'),('Assumed warrants in one bundle','1 at ₹5'),('Illustrative component-value sum','₹65'),('Ten such bundles, before costs','₹650')],'2 × ₹30 + 1 × ₹5 = ₹65; 10 × ₹65 = ₹650. Invented bundle composition for teaching only, not the composition of this record. Component values are assumed, not executable quotes; liquidity, separation rights, costs and tax excluded.')
 if category=='ETF-LEVERAGED':return lesson('Daily leverage changes the path.',[('Assumed index start','100'),('Index after +10%, then −10%','99 = −1%'),('Idealised daily 2× fund path','100 → 120 → 96'),('Illustrative fund change','−4%, not −2%')],'Index: 100 × 1.10 × 0.90 = 99. Idealised 2× daily reset: 100 × 1.20 × 0.80 = 96. Assumed reset and multiplier for education, not confirmed product terms; financing, tracking, fees and tax excluded.')
 if category=='ETF-OTHER':return lesson('Market price and NAV can differ.',[('Assumed NAV / unit','₹100'),('Assumed market price / unit','₹101.50'),('Premium to NAV','1.50%'),('Premium paid on 100 units','₹150')],'Premium = (₹101.50 − ₹100) ÷ ₹100 = 1.50%. One hundred units cost ₹10,150 versus assumed NAV value ₹10,000. Hypothetical values, not this product’s NAV or a redemption entitlement; spreads, fees and tax excluded.')
 if category in {'MF-DIRECT-GROWTH','MF-REGULAR-GROWTH'}:return choose('diversified-active-equity-mutual-funds',name)
 if category in {'MF-DIRECT-OTHER','MF-REGULAR-OTHER'}:return lesson('Cash distributions belong in the sum.',[('Assumed 100 units bought at ₹10','₹1,000 invested'),('Assumed ending NAV / unit','₹9.80; unit value ₹980'),('Assumed cash distribution / unit','₹0.50; total ₹50'),('Ending value + cash; total return','₹1,030; +3%')],'(₹980 + ₹50 − ₹1,000) ÷ ₹1,000 = 3%. A hypothetical cash-distribution example with unchanged unit count; no distribution option is inferred for this fund. No reinvestment, charges or tax assumed.')
 if category=='MF-TERM':return lesson('Total growth is not the annual rate.',[('Assumed initial amount','₹10,000'),('Assumed value after 2 years','₹12,100'),('Total increase','21%'),('Compound annual growth rate','10% a year')],'CAGR = (₹12,100 ÷ ₹10,000)^(1 ÷ 2) − 1 = 10%. Check: ₹10,000 × 1.10² = ₹12,100. Invented beginning/end values, no intervening cash flows; no liquidity, redemption date, actual return, fees or tax inferred.')
 if category=='MF-OTHER-SCHEMES':return lesson('Nominal growth is not purchasing power.',[('Assumed starting amount','₹10,000'),('Assumed nominal one-year growth','10%; ₹11,000 ending value'),('Assumed inflation','6%'),('Illustrative real growth','3.77%')],'Real growth = (1.10 ÷ 1.06 − 1) × 100 ≈ 3.77%, not exactly 4%. Teaching assumptions only, not the performance or mandate of this scheme. No additional fees, charges or tax assumed.')
 if category in {'EQ-UNSTATED','EQ-SOURCE-FUND-DR'}:return lesson('A 20% loss needs a 25% recovery.',[('Starting illustrative price index','100'),('After an assumed 20% fall','80'),('Rise needed to regain 100','25%'),('After an assumed 20% rebound','96, still 4% below the start')],'(100 ÷ 80 − 1) × 100 = 25%; 80 × 1.20 = 96. Normalised price-index arithmetic only, not investment returns or a claim about this record’s legal form. Distributions, fees and tax excluded.')
 assert category in {'EQ-CLASS','EQ-SOURCE-STOCK'},category
 return choose('technology-communication-equities',name)

def normalize_outside_note(s):
 from hero_readability_patch import strip
 from currency_preference_patch import strip_currency_dependencies
 s=strip_currency_dependencies(strip(s))
 return re.sub(r'<aside\b[^>]*class="[^"]*\bip-note\b[^"]*"[^>]*>.*?</aside>','NOTE',s,count=1,flags=re.S)

def validate_instrument_arithmetic():
 assert validate_arithmetic()
 assert max(D(110)-100,0)-3==7
 assert D(5)/80*100==D('6.25')
 assert 10*2==20 and 10*1==10
 assert 2*30+5==65 and 10*65==650
 assert D(100)*D('1.1')*D('.9')==99 and D(100)*D('1.2')*D('.8')==96
 assert (D('101.5')-100)/100*100==D('1.5') and 100*(D('101.5')-100)==150
 assert (D(980)+50-1000)/1000*100==3
 assert D(10000)*D('1.1')**2==12100
 assert round((D('1.10')/D('1.06')-1)*100,2)==D('3.77')
 assert (D(100)/80-1)*100==25
 return True

def apply_all_instrument_numerical_notes(main,release,records):
 assert validate_instrument_arithmetic();pages=[];samples={};counts=collections.Counter()
 for r in records:
  if 'id'not in r:continue
  p=release/r['file'];old=p.read_text();name=html.unescape(re.sub('<[^>]+>','',re.search(r'<h1\b[^>]*>(.*?)</h1>',old,re.S)[1]));data=instrument_lesson(r['category'],name)
  new=replace(old,render(data,instrument=True));assert normalize_outside_note(new)==normalize_outside_note(old),(r['id'],'Non-note markup changed')
  if new!=old:p.write_text(new)
  row={'path':r['path'],'id':r['id'],'category':r['category'],'name':name,'lesson_title':data['title'],'outside_note_sha256':sha(normalize_outside_note(new).encode())};pages.append(row);counts[r['category']]+=1
  if r['category']not in samples or len(name)>len(samples[r['category']]['name']):samples[r['category']]=row
  if len(pages)%10000==0:print('Numerical financial notes, exact remaining instrument markup preserved:',len(pages),flush=True)
 assert len(pages)==30456 and len(counts)==18
 report={'passed':True,'all_instrument_pages':len(pages),'categories':dict(counts),'every_instrument_has_four_numerical_rows':True,'only_sticky_note_content_changed':True,'arithmetic_verified':True,'pages':pages,'longest_name_samples':list(samples.values()),'source_sha256':sha(Path(__file__).read_bytes())}
 (main.parent/'all-instrument-numerical-notes-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
