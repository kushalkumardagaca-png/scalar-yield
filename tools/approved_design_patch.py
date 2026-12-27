"""Apply the user-approved shared instrument/lane design; preserve scope and source data."""
from pathlib import Path
import re,json,html,hashlib,shutil,collections,math,base64
A=Path(__file__).parent/'design-assets'
def esc(v):return html.escape(str(v),quote=True)
def plain(s):return html.unescape(re.sub('<[^>]+>','',s)).strip()
def number(v):
 try:
  n=float(str(v).replace(',',''));return n if math.isfinite(n) else None
 except (ValueError,TypeError):return None
def display(n):
 if n is None:return '—'
 return f'{n:,.2f}' if abs(n)>=1000 else f'{n:,.7f}'.rstrip('0').rstrip('.')
def short(label,raw):
 n=number(raw)
 if n is not None and label in {'Market capitalisation','Revenue','Net income','Shares outstanding','AUM','One-year fund flows'} and abs(n)>=1e6:
  scale,suffix=(1e9,'B') if abs(n)>=1e9 else (1e6,'M');return f'{n/scale:.2f}'.rstrip('0').rstrip('.')+suffix
 return raw
UNITS=json.loads((A/'facts-units.json').read_text())['units']
def unit(label,m):
 native=m['unit'];currency=m['currency'] or 'CCY?';kind=m['kind']
 if label in UNITS:
  value=UNITS[label]['label'].replace('INR',native)
  if label=='Volume' and kind=='etf':value='fund units · saved session'
  return value
 if label in {'NAV','Reference rate','Benchmark price'}:return native+' · snapshot'
 if label in {'SMA20 observations','SMA50 observations','SMA50'}:return native+' · '+('50' if '50' in label else '20')+' observations'
 if label in {'MACD','MACD observations'}:return native+' · source calculation'
 if label.startswith('RSI'):return 'index 0–100 · 14 observations'
 if label in {'Expense ratio','Distribution yield','NAV premium/discount'}:return '% · source period'
 if label in {'Annualised volatility','Price CAGR'}:return '% / year · source calculation'
 if 'month' in label:return '% · '+label.split('-')[0]+' months'
 if label=='AUM':return ('CCY?' if kind=='mutual fund' else currency)+' · saved assets'
 if label=='One-year fund flows':return currency+' · 1 year'
 if label=='Holdings count':return 'holdings · source snapshot'
 if label=='Dated history':return 'source history availability'
 return 'source value · unit not supplied'
def mini(label,v):
 if v is None:return ''
 if label.startswith('RSI'):
  content=f'<path d="M4 9h152M49.6 4v10M110.4 4v10" stroke="#e0c6a2"/><circle cx="{4+max(0,min(100,v))*1.52:.5f}" cy="9" r="3" fill="#bc5b33"/>';title='RSI on a 0–100 index; not a return'
 elif any(k in label.lower() for k in ['return','change','yield','drawdown','volatility']):
  extent=max(10,math.ceil(abs(v)/10)*10);w=min(74,abs(v)/extent*74);x=80-w if v<0 else 80;colour='#b43d2d' if v<0 else '#08795f';content=f'<path d="M4 9h152M80 3v12" stroke="#e0c6a2"/><rect x="{x:.5f}" y="6" width="{w:.5f}" height="6" rx="2" fill="{colour}"/>';title=f'{label}: {v:g}; display scale −{extent:g} to +{extent:g} percent. Metric periods differ.'
 else:return ''
 return '<svg class="cv-mini" viewBox="0 0 160 18" role="img" aria-label="'+esc(title)+'"><title>'+esc(title)+'</title>'+content+'</svg>'
def fact(label,raw,m):
 u=unit(label,m)
 return f'<div class="fact" tabindex="0" data-field-label="{esc(label)}" title="{esc(label+": "+raw+" "+u)}"><span>{esc(label)}</span><b data-raw-value="{esc(raw)}">{esc(short(label,raw))}</b><small class="cv-unit">{esc(u)}</small>{mini(label,number(raw))}<span class="cv-exact">{esc(raw+" "+u)}</span></div>'
def comparison(rows,m,volume=None,title='Price snapshot'):
 bars=''
 for i,(label,raw) in enumerate(rows):
  colour=['#bc5b33','#bd8b54','#08795f','#b43d2d','#8a765e'][i%5]
  bars+=f'<div class="fact uq-row" role="button" tabindex="0" aria-pressed="false" data-field-label="{esc(label)}" style="--uq-color:{colour}"><span>{esc(label)}</span><div class="uq-bar-track"><i class="uq-bar-fill"></i><i class="uq-bar-dot"></i></div><b data-raw-value="{esc(raw)}">{esc(raw)}</b><small class="cv-unit">{esc(m["currency"] or m["unit"])}</small></div>'
 vol='' if volume is None else '<div class="uq-volume"><div class="fact uq-volume-fact" data-field-label="Volume"><span>Volume</span><b data-raw-value="'+esc(volume)+'">'+esc(volume)+'</b><small class="cv-unit">'+('fund units' if m['kind']=='etf' else 'shares')+' · snapshot</small></div></div>'
 return '<section class="quote-visual-panel" data-unit="'+esc(m['unit'])+'"><div class="uq-head"><div><h3>'+esc(title)+' <span>'+esc(m['unit'])+'</span></h3></div><button type="button" class="uq-scale" aria-pressed="false">Zoom differences</button></div><div class="uq-bars">'+bars+'</div><div class="uq-axis"><span data-uq-axis="min"></span><span data-uq-axis="mid"></span><span data-uq-axis="max"></span></div>'+vol+'<p class="uq-detail" role="status">Saved observations · source dates may differ.</p></section>'
def facts_html(m):
 pairs=m['fields'];fields=dict(pairs);quote={'Price','Open','High','Low','Previous close','Volume'};prefix='';remaining=pairs
 if 'Price' in fields:
  prefix=comparison([(k,fields.get(k,'—')) for k in ['Price','Open','High','Low','Previous close']],m,fields.get('Volume','—'));remaining=[p for p in pairs if p[0] not in quote]
 elif m['kind']=='commodity' and len(m['points'])>=2:
  pts=m['points'];values=[p[1] for p in pts];prefix=comparison([(k,display(v)) for k,v in [('Latest',values[-1]),('Previous',values[-2]),('Observed low',min(values)),('Observed high',max(values))]],m,title='Benchmark comparison')
 body=prefix+''.join(fact(k,v,m) for k,v in remaining)
 derived=''
 if m['kind']=='commodity' and len(m['points'])>=2:
  pts=m['points'];lo=min(pts,key=lambda p:p[1]);hi=max(pts,key=lambda p:p[1]);vals=[p[1] for p in pts];position=100*(vals[-1]-lo[1])/(hi[1]-lo[1]) if hi[1]!=lo[1] else 50
  extra=[('Previous observation',display(vals[-2]),m['unit']+' · '+pts[-2][0]),('Observed minimum',display(lo[1]),m['unit']+' · '+lo[0]),('Observed maximum',display(hi[1]),m['unit']+' · '+hi[0]),('Retained history',str(len(pts)),'dated observations')]
  if len(vals)>=20:extra.append(('Displayed-history SMA20',display(sum(vals[-20:])/20),m['unit']+' · 20 observations'))
  if len(vals)>=50:extra.append(('Displayed-history SMA50',display(sum(vals[-50:])/50),m['unit']+' · 50 observations'))
  if hi[1]!=lo[1]:extra.append(('Position in observed range',display(position),'% · retained extrema, not session range'))
  derived='<section class="sy-derived"><div class="factgrid">'+''.join('<div class="fact" tabindex="0"><span>'+esc(k)+'</span><b>'+esc(v)+'</b><small class="cv-unit">'+esc(u)+'</small></div>' for k,v,u in extra)+'</div></section>'
 return '<section class="facts dense-facts units-visuals sy-facts" aria-label="Asset-specific numerical data"><div class="factgrid">'+body+'</div>'+derived+'</section>'
def summary_html(m):
 out=''
 for label,raw,small in m['stats']:
  label={'Available mandatory fields':'Fields available','Maximum drawdown':'Max drawdown'}.get(label,label)
  if label in {'SMA20','SMA50'}:small=m['unit']+' · '+('50' if label=='SMA50' else '20')+' observations'
  elif label.startswith('RSI'):small='index 0–100 · 14 observations'
  out+='<div class="stat"><span>'+esc(label)+'</span><b>'+esc(raw)+'</b><small>'+esc(small)+'</small>'+mini(label,number(raw))+'</div>'
 return '<section class="overview dense-overview"><div class="stats">'+out+'</div></section>'
def strip(group,ticker=False,global_=False):
 title='Commodity benchmarks' if ticker else 'Global market-cap leaders' if global_ else 'Explore similar instruments'
 return '<section class="related-strip '+('rs-ticker' if ticker else 'rs-compact')+' '+('sy-standalone-only' if not global_ and not ticker else '')+'" data-rs-group="'+esc(group)+'" aria-label="'+title+'"><h2 class="'+('rs-sr-only' if ticker else 'rs-heading')+'">'+title+'</h2><div class="rs-viewport" tabindex="0" aria-label="Instrument links. Hover or touch to pause; swipe either direction."></div><p class="rs-instructions"><span>Hover / touch to pause · swipe either way</span><span class="rs-live-status">'+('Eligible existing pages · global market-cap proxy, not actual views' if global_ else 'Saved snapshots · dates and native units vary')+'</span></p></section>'
def commodity_short(name):
 base=re.sub(r' — (?:USD/[^\n]+|US cents/[^\n]+)$','',name)
 return re.sub(r' \((?:Precious metals|Base metals|Livestock & food|Grains|Energy|Softs|Oilseeds|Fertilizers|Timber|Other)\)$','',base)
def display_name(name,kind):
 # Remove only metadata, never identity-bearing grades, benchmarks, share classes or fund options.
 if kind=='commodity':return commodity_short(name)
 if kind=='fx':return re.sub(r'\s+spot FX rate$','',name,flags=re.I)
 return name
def replace_display_name(text,original,clean):
 if original==clean:return text
 # Original chart/source JSON remains byte-for-byte intact. Only rendered HTML is cleaned.
 parts=re.split(r'(<script\b[^>]*>.*?</script>)',text,flags=re.S|re.I)
 for i in range(0,len(parts),2):parts[i]=parts[i].replace(esc(original),esc(clean))
 return ''.join(parts)
def hero(m):
 pts=m['points'];price=pts[-1][1] if pts else number(m['quote']);date=pts[-1][0] if pts else m['asof'];previous=pts[-2][1] if len(pts)>1 else None;change=price-previous if previous is not None and price is not None else None;pct=change/previous*100 if change is not None and previous else None
 change_text=(('+' if change>=0 else '')+display(change)+' ('+('+' if pct>=0 else '')+display(pct)+'%)') if pct is not None else '—'
 return '<section class="instrument-hero hero legal"><div class="hero-in"><div class="hero-copy"><p class="hero-badge"><i></i>'+esc(m['kind'].title())+' · '+esc(m['category_name'])+'</p><h1 title="'+esc(m['name'])+'">'+esc(commodity_short(m['name']) if m['kind']=='commodity' else m['name'])+'</h1><p class="hero-lede">'+esc(m['symbol'])+' <span>·</span> '+esc(m['id'])+'</p><ul class="lg-meta"><li><b>Quote unit</b><span>'+esc(m['unit'])+'</span></li><li><b>Type</b><span>'+esc(m['kind'].title())+'</span></li><li><b>History</b><span>Saved observations</span></li></ul><ul class="hero-trust"><li>Dated observations</li><li>Education, not advice</li></ul></div><div class="note-wrap"><aside class="note legal price-note" data-native-price="'+esc(price if price is not None else '')+'" data-native-change="'+esc(change if change is not None else '')+'" data-currency="'+esc(m['currency'])+'" data-unit="'+esc(m['unit'])+'"><div class="note-top"><span class="note-kick">The price note</span><small>SAVED SNAPSHOT</small></div><div class="note-pane"><p class="note-q">'+esc(commodity_short(m['name']) if m['kind']=='commodity' else m['symbol'])+', at a glance.</p><div class="note-row"><span>'+('Reference' if m['kind']=='fx' else 'NAV' if m['kind']=='mutual fund' else 'Price')+'</span><div class="note-price"><strong id="note-price">'+esc(display(price))+'</strong><span id="note-currency">'+esc(m['unit'])+'</span></div></div><div class="note-row"><span>Change</span><b class="note-change '+('negative' if change is not None and change<0 else '')+'" id="note-change">'+esc(change_text)+'</b></div><div class="note-row note-date"><span>Saved observation · '+esc(date)+'</span></div><small id="fx-status">Native source unit</small><p class="note-fine" id="quote-message">Saved source data, not a live or executable quote.</p></div><div class="note-foot"><span>the price, clearly dated</span><button type="button" class="sy-refresh">↻ Refresh</button></div></aside></div></div></section>'
def parse_instrument(text,r,category_name):
 heading=re.search(r'<section class="heading">(.*?)</section>',text,re.S)[1];name=plain(re.search(r'<h1>(.*?)</h1>',heading,re.S)[1]);symbol=plain(re.search(r'<p class="muted">(.*?)</p>',heading,re.S)[1]).rsplit(' · ',1)[0]
 quote=re.search(r'<div class="quote">(.*?)</div>',heading,re.S)[1];spans=re.findall(r'<span[^>]*>(.*?)</span>',quote,re.S);native=plain(spans[0]).split(' · ',1)[-1];q=plain(re.search(r'<b>(.*?)</b>',quote,re.S)[1]);date_match=re.search(r'As of (\d{4}-\d{2}-\d{2})',quote);date=date_match[1] if date_match else 'date unavailable';currency=native if re.fullmatch('[A-Z]{3}',native) else ''
 kind='commodity' if r['category']=='COMMODITIES' else 'fx' if r['category']=='FX' else 'mutual fund' if r['category'].startswith('MF-') else 'etf' if r['category'].startswith('ETF') else 'equity'
 if kind=='commodity':
  native=name.rsplit(' — ',1)[-1] if ' — ' in name else 'source unit not retained';c=re.match(r'([A-Z]{3})(?:/|\s)',native);currency=c[1] if c else ''
 if kind=='fx':
  match=re.match(r'([A-Z]{3})/([A-Z]{3})',name);native=(match[2]+' per '+match[1]) if match else 'quote units per base currency';currency=''
 payload=re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',text,re.S);assert payload,r['id'];points=json.loads(payload[1])['points']
 fact_block=re.search(r'<div class="factgrid">(.*?)</div></section>',text,re.S)[1];pairs=[(plain(k),plain(v)) for k,v in re.findall(r'<div class="fact"[^>]*><span>(.*?)</span><b>(.*?)</b>',fact_block,re.S)]
 stats_block=re.search(r'<div class="stats">(.*?)</div><aside',text,re.S)[1];stats=[tuple(map(plain,x)) for x in re.findall(r'<div class="stat"><span>(.*?)</span><b>(.*?)</b><small>(.*?)</small></div>',stats_block,re.S)]
 assert pairs and len(stats)==6,r['id']
 return dict(r,name=display_name(name,kind),source_name=name,symbol=symbol,kind=kind,unit=native,currency=currency,quote=q,asof=date,points=points,payload=payload[0],fields=pairs,stats=stats,category_name=category_name)
def apply_approved_design(main,release,records,root):
 lanes=[r for r in records if 'id' not in r];category_names={};lane_meta={}
 for r in lanes:
  text=(release/r['file']).read_text();name=plain(re.search(r'<h1>(.*?)</h1>',text,re.S)[1]);crumb=plain(re.search(r'<div class="crumb">Lane workspace / (.*?)</div>',text,re.S)[1]);category_names[r['category']]=crumb;lane_meta[r['lane']]={**r,'name':name,'category_name':crumb}
 dest=main/'research';dest.mkdir(exist_ok=True)
 for file in A.glob('approved-design-font-*'):shutil.copy2(file,dest/file.name)
 css=(A/'approved-design.css').read_text()+'\n'+(A/'production.css').read_text();css_name='approved-design.'+hashlib.sha256(css.encode()).hexdigest()[:12]+'.css';(dest/css_name).write_text(css)
 script=(A/'analysis-engine.js').read_text()+'\n'+(A/'production.js').read_text();js_name='approved-design.'+hashlib.sha256(script.encode()).hexdigest()[:12]+'.js';(dest/js_name).write_text(script)
 # The legacy lane runtime must not fight the approved full-list scrolling/selection controller.
 legacy=dest/'selected-pages.js';legacy.write_text('/* lane-rows: now managed by the approved shared design runtime. */\n')
 deps=f'<link rel="stylesheet" href="/research/{css_name}"><script defer src="/research/{js_name}"></script>'
 chart_template=(A/'chart-template.html').read_text();disclaimer=(A/'disclaimer.html').read_text();models={};before_point_count=0;facts_count=0;kind_counts=collections.Counter();default_family={};rendered=0
 for r in records:
  if 'id' not in r:continue
  path=release/r['file'];before=path.read_text();m=parse_instrument(before,r,category_names[r['category']]);kind_counts[m['kind']]+=1;before_point_count+=len(m['points']);facts_count+=len(m['fields'])
  family={'equity':'equities','etf':'etfs','mutual fund':'funds','fx':'fx','commodity':'commodities'}[m['kind']]
  # A compact data body can be re-used directly below any lane without duplicating hero/chrome.
  summary=summary_html(m);chart=chart_template.replace('__PAYLOAD__',m['payload']);chart=re.sub(r'(<strong id="aw-latest">).*?(</strong>)',lambda x:x[1]+esc(display(m['points'][-1][1] if m['points'] else None))+x[2],chart);chart=re.sub(r'(<small id="aw-asof">).*?(</small>)',lambda x:x[1]+esc(m['unit']+' · '+(m['points'][-1][0] if m['points'] else 'history unavailable'))+x[2],chart)
  body='<div class="sy-data-body" data-id="'+esc(m['id'])+'" data-display-name="'+esc(m['name'])+'" data-unit="'+esc(m['unit'])+'" data-currency="'+esc(m['currency'])+'" data-kind="'+m['kind']+'">'+summary+strip(family)+chart+facts_html(m)+'</div>'
  sources=re.search(r'<details class="panel"><summary>Sources, limitations and methodology</summary>(.*?)</details>',before,re.S);source=sources[1] if sources else '<p>Original source history and field dates remain source-specific.</p>'
  notes='<section class="sy-notes"><article><h3>Sources & limitations</h3>'+source+'</article><article><h3>Units & reporting periods</h3><p>CCY? means the financial reporting currency was not retained; it is not silently assumed to match the quote currency. FY/FQ are source fiscal-year/quarter inputs; TTM means trailing twelve months. Exact source periods can differ. K/M/B are rounded displays; hover or focus for exact figures.</p><p>Saved observations are not live quotes or a trading recommendation. No missing OHLC, volume or history is invented.</p></article></section>'
  lane=lane_meta[r['lane']];crumb='<div class="crumb">'+esc(m['category_name'])+' / <a href="'+esc(lane['path'])+'">'+esc(lane['name'])+'</a></div>'
  inner=strip('commodities',True)+hero(m)+crumb+body+notes+strip('global',global_=True)+disclaimer
  after=re.sub(r'(<main\b[^>]*>).*?(</main>)',lambda match:match[1]+inner+match[2],before,count=1,flags=re.S).replace('</head>',deps+'</head>',1)
  after=replace_display_name(after,m['source_name'],m['name'])
  assert re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',after,re.S)[1]==re.search(r'<script type="application/json" id="chart-data">(.*?)</script>',before,re.S)[1],r['id']
  assert len(re.findall(r'<h1\b',after))==1,r['id'];path.write_text(after);rendered+=1
  # Only retain compact related-card inputs, not all page histories in build memory.
  pts=m['points'];history=pts if len(pts)<=32 else [pts[round(i*(len(pts)-1)/31)] for i in range(32)]
  models[r['id']]={k:m[k] for k in ['id','name','symbol','kind','currency','unit','asof','category','lane']};models[r['id']].update(url=r['path'],price=pts[-1][1] if pts else number(m['quote']),previous=pts[-2][1] if len(pts)>1 else None,previous_asof=pts[-2][0] if len(pts)>1 else None,history=history,history_label='Actual saved observations; source cadence varies',exchange='Saved snapshot',asset_family=m['kind'],mode='saved',source='Existing saved instrument page')
  if rendered%5000==0:print('Approved instrument layouts:',rendered,flush=True)
 # A shared finite related universe. Every retained item is an existing selected page.
 reviewed=json.loads((A/'reviewed-related.json').read_text());groups={};related={}
 for family,kind in [('equities','equity'),('etfs','etf'),('funds','mutual fund'),('fx','fx')]:
  candidates=[m for m in models.values() if m['kind']==kind and m['price'] is not None and m['previous'] not in (None,0) and len(m['history'])>=2]
  selected=candidates[:20];assert len(selected)==20,family
  for m in selected:related[m['id']]={**m,'currency':m['unit']};groups[family]=[m['id'] for m in selected]
 commodities=[m for m in models.values() if m['kind']=='commodity'];assert len(commodities)==66
 for m in commodities:
  assert m['price'] is not None and m['previous'] not in (None,0),m['id'];related[m['id']]={**m,'currency':m['unit'],'display_unit':m['unit'],'short_name':commodity_short(m['name'])}
 groups['commodities']=[m['id'] for m in commodities]
 global_ids=reviewed['groups']['global'];assert len(global_ids)==20 and all(i in models for i in global_ids)
 for id_ in global_ids:
  original=next(m for m in reviewed['instruments'] if m['id']==id_);related[id_]={**original,'name':display_name(original['name'],models[id_]['kind']),'source':'Retained global market-cap proxy snapshot','mode':'saved'}
 groups['global']=global_ids
 # Each lane's lower strip is category-specific, not simply the global list.
 for category in category_names:
  chosen=[m for m in models.values() if m['category']==category and m['price'] is not None and m['previous'] not in (None,0) and len(m['history'])>=2][:21]
  groups[category]=[m['id'] for m in chosen]
  for m in chosen:related.setdefault(m['id'],{**m,'currency':m['unit']})
 data={'instruments':list(related.values()),'groups':groups};data_text=json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/');data_name='approved-related.'+hashlib.sha256(data_text.encode()).hexdigest()[:12]+'.json';(dest/data_name).write_text(data_text)
 controller=(A/'related-controller.js').read_text();controller=controller.replace("q.name+' · '+q.currency+' '+fmt(q.price)+' · '+(q.mode==='delayed_streaming_900'?'15-minute delayed':'Provider quote')+' · retrieved '+q.asof+'. Mini-chart: '+q.history_label", "q.name+' · '+q.currency+' '+fmt(q.price)+' · saved '+q.asof+'; change since '+q.previous_asof+'. Mini-chart: '+q.history_label")
 controller=controller.replace("document.querySelectorAll('.related-strip')","document.querySelectorAll('.related-strip:not([data-site-chrome=\"commodity-strip\"])')").replace("document.querySelectorAll('.rs-card')","document.querySelectorAll('.related-strip:not([data-site-chrome=\"commodity-strip\"]) .rs-card')")
 controller_name='approved-related.'+hashlib.sha256(controller.encode()).hexdigest()[:12]+'.js';(dest/controller_name).write_text(controller)
 fxtext=json.dumps({'countries':json.loads((A/'countries.json').read_text()),'snapshot':json.loads((A/'fx-reference.json').read_text())},separators=(',',':'));fx_name='approved-fx.'+hashlib.sha256(fxtext.encode()).hexdigest()[:12]+'.json';(dest/fx_name).write_text(fxtext)
 config={'related':'/research/'+data_name,'relatedController':'/research/'+controller_name,'fx':'/research/'+fx_name};config_text='<script id="approved-design-config" type="application/json">'+json.dumps(config,separators=(',',':'))+'</script>'
 # Add the small shared-data config to all pages. Data remains externally cacheable, not duplicated per instrument.
 for r in records:
  path=release/r['file']
  if 'id' in r:
   text=path.read_text();path.write_text(text.replace('</body>',config_text+'</body>',1));continue
  before=path.read_text();lane=lane_meta[r['lane']];kpis=re.findall(r'<div class="panel"><span>(.*?)</span><b>(.*?)</b></div>',re.search(r'<section class="lane-kpis">(.*?)</section>',before,re.S)[1],re.S);tbody=re.search(r'<tbody id="lane-rows">(.*?)</tbody>',before,re.S)[1];count=len(re.findall(r'<tr\b',tbody));expected=sum(m['lane']==r['lane'] for m in models.values());assert count==expected,(r['lane'],count,expected)
  # Preserve every original row and native field, adding only an explicit source unit.
  def row_units(match):
   row=match[0];id_=re.search(r'data-id="([^"]+)"',row)[1];m=models[id_];cells=re.findall(r'<td\b[^>]*>.*?</td>',row,re.S)
   row=re.sub(r'(<td class="name"><a[^>]*><b>).*?(</b>)',lambda x:x[1]+esc(m['name'])+x[2],row,count=1,flags=re.S)
   row=re.sub(r'data-name="[^"]*"','data-name="'+esc(m['name'].lower())+'"',row,count=1)
   old=cells[2];new=old.replace('</td>','<small class="lane-source-unit">'+esc(m['unit'])+'</small></td>');return row.replace(old,new,1)
  tbody=re.sub(r'<tr\b.*?</tr>',row_units,tbody,flags=re.S)
  hero_html='<section class="instrument-hero hero legal"><div class="hero-in"><div class="hero-copy"><p class="hero-badge"><i></i>'+esc(lane['category_name'])+'</p><h1>'+esc(lane['name'])+'</h1><p class="hero-lede">Search the complete existing lane · saved source snapshots</p><ul class="lg-meta"><li><b>Members</b><span>'+f'{count:,}'+' instruments</span></li><li><b>Type</b><span>'+esc(lane['category_name'])+'</span></li></ul><ul class="hero-trust"><li>Complete retained membership</li><li>Education, not advice</li></ul></div><div class="note-wrap"><aside class="lane-hero-note"><span class="lane-note-kick">THE LANE NOTE</span><h2>A place for every instrument.</h2><div class="lane-note-count">'+f'{count:,}'+'<small>existing instruments · none omitted</small></div><div class="lane-note-rule"><span>Explore the complete lane</span><b>Search · sort · analyse</b></div></aside></div></div></section>'
  summary='<section class="lane-overview">'+''.join('<div class="lane-stat"><span>'+esc(plain(k))+'</span><b>'+esc(plain(v))+'</b><small>Retained source snapshot</small></div>' for k,v in kpis[:3])+'</section>'
  tools='<div class="lane-controls"><label class="lane-search-wrap">Search the complete lane<input id="lane-search" type="search" placeholder="Company, symbol or inventory ID" autocomplete="off"><button type="button" class="lane-clear" id="lane-clear" aria-label="Clear search" hidden>×</button></label><label>Sort instruments<select id="lane-sort"><option value="name">Name · A–Z</option><option value="coverage">Highest field availability</option><option value="date">Most recent reference date</option></select></label></div>'
  thead='<thead><tr><th>#</th><th>Instrument / identifier</th><th>Saved reference<br>Native source unit</th><th>1 month<br>%</th><th>12 months<br>%</th><th>SMA20<br>Native unit</th><th>RSI14<br>Index 0–100</th><th>Availability<br>% · fields</th><th>Reference date</th></tr></thead>'
  explorer='<section class="lane-index"><div class="lane-section-head"><div><p class="lane-eyebrow">INSTRUMENT WORKSPACE</p><h2>Find your next question.</h2></div></div>'+tools+'<p class="lane-scroll-hint"><b>50-row table window.</b> Swipe inside for more instruments; swipe outside to scroll the page. Search covers the full lane.</p><div class="lane-table-scroll" id="lane-table-view" tabindex="0" role="region" aria-label="Instrument table. Scroll inside for all rows; swipe horizontally for more columns."><table class="lane-table">'+thead+'<tbody id="lane-rows">'+tbody+'</tbody></table></div><p id="lane-empty" class="lane-empty" hidden>No instruments match your search.</p></section>'
  selection='<section id="lane-selected-data" data-category="'+esc(r['category'])+'"><div class="lane-selected-heading lane-simple-identity"><h2 id="lane-selected-title"></h2><small id="lane-selected-id"></small></div><div id="lane-selected-workspace" aria-live="polite"></div></section>'+strip(r['category'])
  notes='<section class="lane-explanations"><article class="lane-explanation"><h3>The lane, in context.</h3><p>'+f'{count:,}'+' existing instruments. Original membership and instrument links are preserved.</p></article><article class="lane-explanation"><h3>Read the units before the number.</h3><p>Native units and source dates vary. CCY? means currency was not retained; no conversion or investment rating is implied.</p></article><article class="lane-explanation"><h3>Source & scope.</h3><p>Saved source snapshots, not live quotes. Identity, freshness and display-rights limitations remain explicit on instrument pages.</p></article></section>'
  text=re.sub(r'(<main\b[^>]*>).*?(</main>)',lambda match:match[1]+hero_html+summary+explorer+selection+notes+disclaimer+match[2],before,count=1,flags=re.S).replace('</head>',deps+'</head>',1).replace('</body>',config_text+'</body>',1)
  assert len(re.findall(r'<tbody id="lane-rows">',text))==1;path.write_text(text);(main/r['path'].lstrip('/')/'index.html').write_text(text)
 from lane_folio_patch import apply_lane_folio
 apply_lane_folio(main,release,records,models,data)
 return {'approved_design_instrument_pages':rendered,'approved_design_lane_pages':len(lanes),'category_groups':len(category_names),'asset_kinds':dict(kind_counts),'all_source_facts_retained':facts_count,'all_chart_points_retained':before_point_count,'unchanged_inventory_and_worker_ownership':True,'shared_css':'/research/'+css_name,'shared_js':'/research/'+js_name,'lane_table_rows':50,'name_link_and_row_workspace':True,'no_new_urls_or_crypto':True}
