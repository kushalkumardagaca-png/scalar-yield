"""Approved instrument folio across the existing inventory only; no synthetic source data."""
from pathlib import Path
import re,json,html,hashlib,collections,math
from approved_design_patch import number,short,mini,display
from lane_folio_patch import CATEGORIES
A=Path(__file__).parent/'design-assets'/'instrument-folio'
def e(x):return html.escape(str(x),quote=True)
def plain(s):return html.unescape(re.sub('<[^>]+>','',s)).strip()
def j(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def heading(s):return '<div class="ip-heading ip-ink"><h2>'+s+'</h2><svg viewBox="0 0 600 25" preserveAspectRatio="none" aria-hidden="true"><path d="M2 14Q190 1 594 11M14 22Q320 6 583 19"/></svg></div>'
def field_records(s):
 out=[];matches=list(re.finditer(r'<(?:div|article)\b[^>]*data-field-label="([^"]+)"[^>]*>',s))
 for i,m in enumerate(matches):
  block=s[m.end():matches[i+1].start() if i+1<len(matches) else s.index('<section class="sy-notes"',m.end())];b=re.search(r'<b\b[^>]*data-raw-value="([^"]*)"[^>]*>(.*?)</b>',block,re.S)
  if not b:continue
  unit=re.search(r'<small class="cv-unit">(.*?)</small>',block,re.S);svg=re.search(r'<svg\b.*?</svg>',block,re.S)
  out.append({'label':html.unescape(m[1]),'raw':html.unescape(b[1]),'display':plain(b[2]),'unit':plain(unit[1]) if unit else '', 'mini':svg[0] if svg else ''})
 return out

def calculator_config(category,name,unit,currency,points):
 singular,plural='share','shares';money=currency or unit;quantity='Number of shares purchased';buy='Purchase price per share';val='Valuation price per share';result='PRESENT HOLDING VALUE';limit='Unrealized holding profit/loss; not a forecast or executable quote.'
 if category in {'EQ-DR'}:singular,plural='receipt','receipts';limit+=' Values refer to the receipts themselves; no underlying-share ratio, depositary fees or FX is assumed.'
 elif category=='EQ-WR':singular,plural='instrument','instruments';limit+=' This values the quoted right or warrant itself, not an exercise payoff. No strike, multiplier, expiry or underlying exposure is inferred.'
 elif category=='EQ-UNIT':singular,plural='unit','units';limit+=' Units are valued as quoted; bundled components are not separated.'
 elif category=='EQ-SOURCE-FUND-DR':singular,plural='recorded unit','recorded units';limit+=' Confirm whether the security is a fund interest, receipt or other structure; no legal rights or conversion ratios are inferred.'
 elif category.startswith('ETF'):singular,plural='ETF unit','ETF units';limit+=' This uses market prices, not NAV or an assumed benchmark multiple.'
 elif category.startswith('MF-'):singular,plural='fund unit','fund units';limit+=' NAV-only capital change; distributions and reinvestment are excluded, so this is not total investment return. Enter your actual unit count and adjusted cost basis.';buy='Purchase NAV per unit';val='Valuation NAV per unit'
 elif category=='FX':
  pair=re.match(r'([A-Z]{3})/([A-Z]{3})',name);base,quote=pair.groups() if pair else ('base currency','quote currency');singular=plural=base;money=quote;quantity='Base-currency amount · '+base;buy='Acquisition rate · '+quote+' per '+base;val='Valuation rate · '+quote+' per '+base;result='ILLUSTRATED QUOTE-CURRENCY VALUE';limit='Reference conversion-value change, not leveraged FX trading P/L. '+base+' amount × '+quote+' per '+base+' gives '+quote+'. No lots, leverage, inverse pair, rollover or dealing spread is assumed.'
 elif category=='COMMODITIES':
  parts=unit.split('/',1);money=parts[0] if len(parts)==2 else unit;singular=plural=parts[1] if len(parts)==2 else 'native quantity unit';quantity='Quantity · '+singular;buy='Purchase benchmark · '+unit;val='Valuation benchmark · '+unit;result='ILLUSTRATED BENCHMARK VALUE';limit='Benchmark-value change only, not a futures/CFD contract P/L or delivered physical-sale profit. Native quantity × native benchmark; no contract size, leverage, grade, freight or storage adjustment is assumed. US cents remain cents, not USD.'
 if category not in {'FX','COMMODITIES'}:
  quantity='Number of '+plural+' purchased'
  if not category.startswith('MF-'):buy='Purchase price per '+singular;val='Valuation price per '+singular
 saved=points[-1][1] if points and 0<=points[-1][1]<=1000000 else None
 if saved is not None:saved=round(saved,8)
 benchmark=category in {'FX','COMMODITIES'}
 return dict(unit=unit,money=money,singular=singular,plural=plural,quantity=quantity,buy=buy,value=val,result=result,limit=limit,saved=saved,gainLabel='Benchmark value increase' if benchmark else 'Unrealized profit',lossLabel='Benchmark value decrease' if benchmark else 'Unrealized loss',changeLabel='Benchmark value change' if benchmark else 'Unrealized profit / loss')

def render(s,r,related,byid,lane):
 attrs=dict(re.findall(r'data-([\w-]+)="([^"]*)"',re.search(r'<div class="sy-data-body"([^>]+)>',s)[1]));attrs={k:html.unescape(v) for k,v in attrs.items()};name=attrs['display-name'];unit=attrs['unit'];currency=attrs['currency'];kind=attrs['kind'];label,_,description=CATEGORIES[r['category']]
 payload_tag=re.search(r'<script type="application/json" id="chart-data">.*?</script>',s,re.S)[0];payload=json.loads(re.search(r'>(.*?)</script>',payload_tag,re.S)[1]);pts=payload['points'];latest=pts[-1] if pts else None;previous=pts[-2] if len(pts)>1 else None
 price=display(latest[1]) if latest else '—';change='—';date=latest[0] if latest else 'No dated history supplied';change_class=''
 if previous and previous[1]:
  delta=latest[1]-previous[1];change=f'{delta:+,.8f}'.rstrip('0').rstrip('.')+f' ({100*delta/previous[1]:+.2f}%)';change_class=' is-gain' if delta>=0 else ' is-loss'
 fields=field_records(s);assert fields,r['id'];symbol=re.search(r'<p class="hero-lede">(.*?) <span>',s,re.S);symbol=plain(symbol[1]) if symbol else r['id']
 noteart='<div class="ip-note-art" aria-hidden="true"><svg viewBox="0 0 360 160"><g class="ip-art-orbit"><ellipse cx="180" cy="80" rx="150" ry="52" transform="rotate(-17 180 80)"/><ellipse cx="180" cy="80" rx="150" ry="52" transform="rotate(17 180 80)"/><circle cx="180" cy="80" r="74" stroke-dasharray="2 6"/></g><circle cx="180" cy="80" r="52" fill="#fdf7ea"/><text x="180" y="85" class="ip-art-value">≠</text><text x="180" y="106">RECORD ≠ LIVE QUOTE</text></svg></div>'
 hero='<section class="instrument-hero ip-hero" aria-labelledby="instrument-name"><div class="ip-hero-copy"><div class="ip-hero-topline"><span class="ip-asset-stamp" aria-hidden="true">'+e(symbol[:9])+'</span><p class="ip-kicker">THE '+e(kind.upper())+' RESEARCH FOLIO<br><small>ONE INSTRUMENT. ITS OWN CONTEXT.</small></p></div><h1 id="instrument-name">'+e(name)+'</h1><p class="ip-hero-subtitle">'+e(label)+'. A record to examine.</p><p class="ip-hero-lede">Read '+e(name)+' through its retained observations, native units and source fields—not as a live quote or a recommendation.</p><div class="ip-identity"><span>'+e(symbol+' · '+r['id'])+'</span><span>'+e(label)+'</span><span>Native quote unit · '+e(unit)+'</span></div><div class="ip-quote"><span class="ip-price-label"><i></i>LAST RETAINED CHART OBSERVATION</span><div class="ip-quote-number">'+e(price)+'<small>'+e(unit)+'</small></div><p class="ip-quote-change'+change_class+'">'+e(change)+'<small>against the preceding retained observation</small></p><p class="ip-quote-date">'+e(date)+(' · previous '+e(previous[0]) if previous else '')+'</p></div><div class="ip-hero-actions"><a href="#price-history" class="ip-button">Read the chart ↓</a><a href="#source-ledger" class="ip-text-link">Examine every field ↗</a></div></div><aside class="ip-note" aria-label="Category-specific financial field note"><i class="ip-note-pin" aria-hidden="true"></i><div class="ip-note-top"><span>THE FINANCIAL FIELD NOTE</span><b>≠</b></div><h2>'+e(label)+'.<br><em>Read the terms.</em></h2><p>'+e(description)+'</p>'+noteart+'<p class="ip-note-foot">Saved chart observations and separately retained numerical fields can differ in date and basis. Neither is a live or executable quote. Preserve each source’s units and missing fields.</p></aside></section>'
 stats=[]
 for match in re.finditer(r'<div class="stat"><span>(.*?)</span><b>(.*?)</b><small>(.*?)</small>(.*?)</div>',s,re.S):
  k,v,u,extra=match.groups();stats.append('<article class="ip-summary-card stat"><span>'+k+'</span><b><strong>'+v+'</strong></b><small>'+u+'</small>'+extra+'</article>')
 assert len(stats)==6,r['id']
 def card(x):return '<article class="ip-fact fact'+(' is-gap' if x['raw']=='—' else '')+'" data-field-label="'+e(x['label'])+'" data-source-field="'+e(x['label'])+'" tabindex="0"><span class="ip-fact-icon" aria-hidden="true">'+('∅' if x['raw']=='—' else '✧')+'</span><span class="ip-fact-label">'+e(x['label'])+'</span><b data-raw-value="'+e(x['raw'])+'"><strong data-compact="'+e(x['display'])+'" data-exact="'+e(x['raw'])+'">'+e(x['display'])+'</strong></b><small class="cv-unit">'+e(x['unit'])+'</small>'+x['mini']+'<div class="ip-exact-caption">Source value · '+e(x['raw'])+'</div></article>'
 quote=[x for x in fields if x['label'] in {'Price','Open','High','Low','Previous close'}];other=[x for x in fields if x not in quote];qhtml=''
 if quote:
  qhtml='<div class="ip-quote-panel"><div class="ip-quote-panel-head"><div><span class="ip-kicker">SEPARATE SOURCE SNAPSHOT</span><h3>The saved quote table.</h3></div><button class="ip-small-button" id="ip-quote-scale" type="button" aria-pressed="false">Zoom differences</button></div><p class="ip-quote-unit">'+e(unit)+' · zero baseline</p>'+''.join('<div class="ip-quote-row fact" data-field-label="'+e(x['label'])+'" data-source-field="'+e(x['label'])+'"><span>'+e(x['label'])+'</span><div class="ip-bar" aria-hidden="true"><i'+(' data-quote="'+e(number(x['raw']))+'"' if number(x['raw']) is not None else '')+'></i></div><b data-raw-value="'+e(x['raw'])+'">'+e(x['raw'])+'</b><small class="cv-unit" hidden>'+e(unit)+'</small></div>' for x in quote)+'<div class="ip-axis"><span id="ip-axis-min">0</span><span id="ip-axis-max"></span></div><p class="ip-quote-foot">Separate source observations; not substituted for the chart’s last value. Observation times can differ or be unspecified.</p></div>'
 ledger='<section class="ip-section" id="source-ledger"><div class="ip-section-head"><div><p class="ip-kicker">THE SOURCE LEDGER</p>'+heading('The figures.<br><em>Their own meanings.</em>')+'</div><button type="button" class="ip-small-button" id="ip-exact" aria-pressed="false">Show exact figures ↗</button></div><div class="facts dense-facts units-visuals ip-ledger-panel">'+qhtml+'<div class="ip-facts factgrid">'+''.join(card(x) for x in other)+'</div></div></section>'
 config=calculator_config(r['category'],name,unit,currency,pts);work=(A/'workshop.html').read_text();savednote=('Initially the retained observation, rounded to at most eight decimals: '+str(config['saved'])+' '+e(unit)+' · '+e(date)+'. Not live. Edit the valuation price as needed.') if config['saved'] is not None else 'No usable saved price is supplied. Enter your own valuation reference; no history is invented.'
 replacements={'HEADING':heading('Your corpus.<br><em>Your profit or loss.</em>' if r['category'] not in {'FX','COMMODITIES'} else 'Your quantity.<br><em>Its reference value.</em>'),'PLURAL':e(config['plural']),'QUANTITY':e(config['quantity']),'BUY':e(config['buy']+(' · '+config['money'] if r['category'] not in {'FX','COMMODITIES'} else '')),'VALUE':e(config['value']+(' · '+config['money'] if r['category'] not in {'FX','COMMODITIES'} else '')),'MONEY':e(config['money']),'SAVED':e(config['saved']) if config['saved'] is not None else '', 'SAVEDNOTE':savednote,'LIMIT':e(config['limit']),'RESULT':e(config['result'])}
 for k,v in replacements.items():work=work.replace('@@'+k+'@@',v)
 if r['category'] in {'FX','COMMODITIES'}:work=work.replace('present corpus and unrealized profit or loss','reference value and benchmark-value change').replace('Unrealized profit','Benchmark value increase')
 work+='<noscript><p class="ip-fine">Enable JavaScript for interactive calculations. Cost = quantity × acquisition price; value = quantity × valuation price; change = value − cost. Saved source fields above remain readable without scripts.</p></noscript>'
 assert '@@' not in work
 candidates=[byid[i] for i in related['groups'][r['category']] if i!=r['id']][:8];cards=[]
 for x in candidates:
  points=x.get('history',[]);spark=''
  if len(points)>1:
   low=min(p[1] for p in points);high=max(p[1] for p in points);span=high-low or 1;coords=' '.join(('M' if i==0 else 'L')+f'{i/(len(points)-1)*260:.2f} {4+(high-p[1])/span*37:.2f}' for i,p in enumerate(points));spark='<svg class="ip-spark" viewBox="0 0 260 45" aria-hidden="true"><path d="'+coords+'"/></svg>'
  cards.append('<a class="ip-related-card" href="'+e(x['url'])+'"><span>'+e(label.upper())+' ↗</span><h3>'+e(x['name'])+'</h3><small>'+e(x['id'])+'</small>'+spark+'<strong>'+e(display(x['price']))+'<small>'+e(x['unit'])+'</small></strong><small>Saved '+e(x['asof'])+'</small><span class="ip-card-open">Open instrument ↗</span></a>')
 shelf='<section class="ip-related"><div class="ip-section-head"><div><p class="ip-kicker">CONTINUE YOUR RESEARCH</p>'+heading('Another record.<br><em>The same care.</em>')+'</div></div><p>Other retained '+e(label.lower())+' records—not a suitability or performance ranking.</p><div class="ip-shelf" tabindex="0" aria-label="Other instrument links; hover or focus to pause, swipe either way"><div class="ip-shelf-track"><div class="ip-shelf-group">'+''.join(cards)+'</div></div></div></section>' if cards else ''
 source=re.search(r'<section class="sy-notes">(.*?)</section>',s,re.S);notes=source[1] if source else '';sources='<section class="ip-section ip-sources"><div class="ip-section-head"><div><p class="ip-kicker">SOURCES, SCOPE &amp; LIMITS</p>'+heading('Source before<br><em>certainty.</em>')+'</div></div><div class="ip-source-list"><details><summary>Original source limitations &amp; reporting conventions</summary><div class="ip-source-body">'+notes+'</div></details><details><summary>What the chart and calculator do</summary><div class="ip-source-body"><p>The original payload contains '+str(len(pts))+' dated observations. Missing OHLC, volume or history is not fabricated. Source summary measures and on-chart calculations may use different observation sets. The calculator uses your entered quantity and prices; it is not a forecast, quote or order service.</p></div></details></div></section>'
 chart=(A.parent/'chart-template.html').read_text().replace('__PAYLOAD__',payload_tag)
 dataattrs=' '.join('data-'+k+'="'+e(attrs[k])+'"' for k in ['id','display-name','unit','currency','kind'])
 inner='<main id="main" class="ip-main" data-instrument-folio="true" data-category="'+r['category']+'"><div class="ip-bg" aria-hidden="true"><i></i><i></i></div><div class="ip-crumb"><a href="/">Home</a><span>／</span><a href="'+e(lane['path'])+'">'+e(label)+'</a><span>／</span><b>'+e(symbol)+'</b><span class="ip-draft-chip">SAVED RECORD · NOT LIVE</span></div>'+hero+'<div class="sy-data-body" '+dataattrs+'><section class="overview"><div class="stats ip-summary">'+''.join(stats)+'</div></section><section class="ip-section" id="price-history"><div class="ip-section-head"><div><p class="ip-kicker">THE RETAINED PRICE HISTORY</p>'+heading('The price,<br><em>with its dates.</em>')+'</div><p>Saved observations · '+e(unit)+' · no synthetic history</p></div>'+chart+'</section>'+ledger+'</div>'+work+shelf+sources+'<aside class="ip-closing"><span class="ip-closing-mark">≠</span><div><p class="ip-kicker">KEEP THE BOUNDARY CLEAR</p><h2>A record to examine.<br><em>Not a recommendation to act.</em></h2><p>Verify the exact instrument, current source disclosures and applicable terms.</p></div><a class="ip-text-link" href="/disclaimer/">Read the disclaimer ↗</a></aside><script type="application/json" id="instrument-folio-config">'+j(config)+'</script></main>'
 ticker=re.search(r'<section[^>]*data-site-chrome="commodity-strip".*?</section>',s,re.S)
 if ticker:inner=ticker[0]+inner
 out=re.sub(r'<main\b.*?</main>',lambda m:inner,s,count=1,flags=re.S)
 out=re.sub(r'<(?:link|script)\b[^>]*(?:href|src)="/research/approved-design\.[^"]+"[^>]*>(?:</script>)?','',out)
 assert payload_tag in out and len(re.findall('<h1\\b',out))==1
 for pattern in [r'<div class="sy-site-chrome" data-site-chrome="header">.*?</nav>\s*</div>',r'<footer\b.*?</footer>',r'<section[^>]*data-site-chrome="commodity-strip".*?</section>']:
  before=re.search(pattern,s,re.S);after=re.search(pattern,out,re.S);assert (before[0] if before else None)==(after[0] if after else None),(r['id'],pattern,len(before[0]) if before else None,len(after[0]) if after else None)
 return out,len(fields),len(pts)

def apply_instrument_folio(main,release,records):
 css=(A.parent/'lane-folio/chart.css').read_text()+'\n'+(A/'layout.css').read_text();runtime=(A.parent/'analysis-engine.js').read_text()+'\n'+(A/'runtime.js').read_text();assets=[]
 for ext,content in [('css',css),('js',runtime)]:
  name='instrument-folio.'+hashlib.sha256(content.encode()).hexdigest()[:12]+'.'+ext;(main/'assets'/name).write_text(content);assets.append('/assets/'+name)
 related=json.loads(next((main/'research').glob('approved-related.*.json')).read_text());byid={x['id']:x for x in related['instruments']};lanes={r['lane']:r for r in records if 'id' not in r};count=fields=points=0;categories=collections.Counter()
 for r in records:
  if 'id' not in r:continue
  p=release/r['file'];s=p.read_text();out,n,m=render(s,r,related,byid,lanes[r['lane']]);out=out.replace('</head>','<link rel="stylesheet" href="'+assets[0]+'" data-instrument-folio="true"></head>',1).replace('</body>','<script defer src="'+assets[1]+'" data-instrument-folio="true"></script></body>',1);p.write_text(out);count+=1;fields+=n;points+=m;categories[r['category']]+=1
  if count%5000==0:print('Instrument folios:',count,flush=True)
 report={'passed':True,'instruments':count,'categories':dict(categories),'rendered_fields':fields,'observations':points,'assets':assets,'original_payloads_and_chrome_preserved':True,'context_tabs_removed':True,'calculator_adapted_by_category':True,'source_files':{str(p.relative_to(A.parent.parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),*A.glob('*')]}}
 (main.parent/'instrument-folio-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
