"""Publish the approved compact folio on the existing 69 lanes only.
Membership, native table values/links, source facts and chart payloads remain authoritative.
"""
from pathlib import Path
import hashlib,html,json,re
from bespoke_design import plain
from service_artwork import heading_frame
from lane_editorial import apply_editorial,validate_topics
A=Path(__file__).parent/'design-assets'/'lane-folio'
CATEGORIES={
'EQ-CLASS':('Class-designated shares','Class-designated<br><em>shares.</em>','These are common or ordinary equity shares with a recorded class designation. A share is an ownership interest, not a guaranteed claim on a fixed return. Voting rights, distributions and other terms can differ by class. Verify the exact share class, issuer, market, currency and corporate actions before comparing records.'),
'EQ-UNSTATED':('Class-unstated shares','Ordinary shares.<br><em>Read the detail.</em>','These are common or ordinary equity-share records whose class is unstated in the retained source. An unstated class must not be read as proof that all rights are identical. Verify issuer identity, voting and distribution rights, market, currency and corporate actions with the issuer or exchange.'),
'EQ-PREF':('Preferred shares','Preferred shares.<br><em>Read the terms.</em>','Preferred shares can carry distribution or capital-priority terms different from ordinary shares. The name alone does not establish a guaranteed dividend, redemption right or seniority. Read the issue terms, cumulative or non-cumulative provisions, conversion rights, issuer risk and currency.'),
'EQ-DR':('Depositary receipts','Depositary receipts.<br><em>A clearer view.</em>','A depositary receipt represents an interest linked to underlying securities through a depositary arrangement. Receipt ratios, fees, currencies and investor rights may differ from those of the underlying share. Verify the specific programme and its documents; a recorded price does not resolve these differences.'),
'EQ-WR':('Warrants & rights','Warrants & rights.<br><em>Terms come first.</em>','Warrants and rights are instruments with contract-specific exercise or subscription terms. They are not interchangeable with ordinary shares. Exercise price, expiry, conversion ratio, eligibility and issuer terms matter; an instrument may expire or lose substantial value. Check the original issue documents.'),
'EQ-UNIT':('Equity units','Equity units.<br><em>Look inside.</em>','A unit may bundle more than one security or contractual component. The word unit does not establish what an investor owns. Verify the constituents, separation or conversion terms, rights, currency and issuer documents before comparing it with a single equity share.'),
'EQ-SOURCE-STOCK':('Source-labelled stocks','Recorded stocks.<br><em>Read the identity.</em>','These equity records retain the source stock label. That label is not an independent verification of instrument type, listing status, currency or investor rights. Read the precise identifier, issuer documents and exchange disclosures rather than inferring a product structure from its name.'),
'EQ-SOURCE-FUND-DR':('Recorded funds & depositaries','Funds &amp;<br><em>depositaries.</em>','These records retain source labels for funds or depositary securities. They do not all represent the same legal or economic structure. Verify whether a record is a fund interest, receipt or another security, then check its underlying exposure, fees, currency and rights.'),
'ETF-LEVERAGED':('Leveraged & inverse ETFs','Leveraged &amp;<br><em>inverse ETFs.</em>','These ETF records carry leveraged or inverse strategy labels. Many such products target a specified multiple over a defined reset period; longer holding-period results can differ substantially from that multiple because of path dependence, compounding and costs. Verify the actual prospectus, reset period and risks.'),
'ETF-OTHER':('Other recorded ETF strategies','ETF strategies.<br><em>Look underneath.</em>','An exchange-traded fund provides exposure through a fund structure traded on a market. The retained strategy label does not establish its holdings, liquidity, tracking method or risk. Check the underlying assets, expenses, market price versus NAV, tracking differences, currency and prospectus.'),
'MF-DIRECT-GROWTH':('Direct-labelled growth mutual funds','Direct growth.<br><em>A clearer view.</em>','This lane contains direct-labelled mutual fund growth options. A mutual fund pools money into a portfolio managed under its scheme mandate. “Direct” describes the plan’s distribution route; “growth” generally means returns stay invested rather than being paid out as distributions. Neither label identifies the asset mix or guarantees growth. Read each scheme’s mandate, expenses, exit load, tax treatment and risks before making comparisons.'),
'MF-DIRECT-OTHER':('Direct distribution & other fund options','Direct fund options.<br><em>Read the choice.</em>','These are direct-labelled mutual fund records with distribution or other recorded option labels. A distribution is not an additional free return and may reduce the value remaining invested. Verify the precise option, scheme mandate, expenses, exit load, distribution policy, tax treatment and risks.'),
'MF-REGULAR-GROWTH':('Regular-labelled growth mutual funds','Regular growth.<br><em>A clearer view.</em>','These mutual fund records have regular-plan and growth-option labels. A regular plan generally includes distribution arrangements; growth generally retains returns in the investment rather than paying distributions. Compare the exact scheme and option, expense ratio, exit load, tax treatment and asset risks. Growth is not guaranteed.'),
'MF-REGULAR-OTHER':('Regular distribution & other fund options','Regular options.<br><em>Read the detail.</em>','These regular-labelled mutual fund records carry distribution or other option labels. Read the specific plan and option rather than assuming the same cost or cash-flow treatment across records. Distributions may reduce the amount remaining invested. Check mandate, expenses, exit load, taxes and risks.'),
'MF-TERM':('Fixed-term & infrastructure-debt-labelled funds','Fixed-term funds.<br><em>Read the mandate.</em>','These records retain fixed-term or infrastructure-debt scheme labels and do not establish the distribution plan. A term label is not a guarantee of capital or return. Verify maturity and liquidity provisions, portfolio exposures, credit and interest-rate risks, expenses, tax treatment and the scheme documents.'),
'MF-OTHER-SCHEMES':('Other recorded mutual fund schemes','Recorded schemes.<br><em>Read the mandate.</em>','These mutual fund records retain other scheme labels, with the distribution plan unstated. Do not infer a direct or regular plan, growth or distribution option, or asset allocation from an incomplete name. Verify the exact scheme identity, mandate, option, expenses, exit load, taxes and risks.'),
'FX':('Foreign exchange pairs','Foreign exchange.<br><em>A clearer view.</em>','A foreign-exchange pair expresses the value of one currency in another. Base and quote currencies, direction, timestamp and provider convention are essential: reversing a pair changes the meaning of the number. Saved references are not executable trading rates; spreads, costs and provider differences can matter.'),
'COMMODITIES':('Commodity benchmarks','Commodity prices.<br><em>Read the unit.</em>','These are retained commodity benchmark observations, not interchangeable physical products or executable trade offers. Grades, delivery locations, contract conventions, currencies, units and observation dates can differ. Read each benchmark definition and native unit before comparing prices; a saved change is not necessarily a daily move.')}

def script_json(value):return json.dumps(value,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def initial_detail(source,id):
 facts=[]
 for m in re.finditer(r'<div class="fact[^\"]*"[^>]*data-field-label="([^"]+)"[^>]*>(.*?)</div>',source,re.S):
  block=m[2];b=re.search(r'<b([^>]*)>(.*?)</b>',block,re.S);unit=re.search(r'<small[^>]*class="[^"]*cv-unit[^"]*"[^>]*>(.*?)</small>',block,re.S)
  if not b:continue
  mini=re.search(r'<svg\b.*?</svg>',block,re.S);raw=re.search(r'data-raw-value="([^"]*)"',b[1]);facts.append(dict(label=html.unescape(m[1]),value=plain(b[2]),unit=plain(unit[1]) if unit else '',mini=mini[0] if mini else '',raw=html.unescape(raw[1]) if raw else ''))
 stats=[]
 for m in re.finditer(r'<div class="stat"><span>(.*?)</span><b>(.*?)</b><small>(.*?)</small>(.*?)</div>',source,re.S):
  mini=re.search(r'<svg\b.*?</svg>',m[4],re.S);stats.append(dict(label=plain(m[1]),value=plain(m[2]),unit=plain(m[3]),mini=mini[0] if mini else ''))
 chart=re.search(r'<script[^>]*id="chart-data"[^>]*>(.*?)</script>',source,re.S);payload=json.loads(chart[1]) if chart else {'points':[]};payload['id']=id
 assert facts and len(stats)==6,(id,len(facts),len(stats))
 return {'facts':facts,'stats':stats,'chart':payload}

def parse_rows(text,models):
 records=[];block=re.search(r'<tbody id="lane-rows">(.*?)</tbody>',text,re.S)[1]
 for row in re.finditer(r'<tr([^>]*)>(.*?)</tr>',block,re.S):
  attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',row[1]));cells=re.findall(r'<td\b[^>]*>(.*?)</td>',row[2],re.S);assert len(cells)==9
  a=re.search(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>',cells[1],re.S);unit=re.search(r'<small class="lane-source-unit">(.*?)</small>',cells[2],re.S);identity=re.search(r'<small[^>]*>(.*?)</small>',cells[1],re.S)
  id=attrs['data-id'];records.append(dict(id=id,name=plain(a[2]),url=html.unescape(a[1]),identifier=plain(identity[1]),reference=plain(cells[2].split('<small',1)[0]),unit=plain(unit[1]),m1=plain(cells[3]),m12=plain(cells[4]),sma=plain(cells[5]),rsi=plain(cells[6]),coverage=float(attrs['data-coverage']),availability=plain(cells[7]),date=plain(cells[8]),spark=models[id]['history']))
 return records

def apply_lane_folio(main,release,records,models,related):
 validate_topics(records);category_offsets={}
 lanes=[r for r in records if 'id' not in r];byid={r['id']:r for r in records if 'id' in r};look={r['id']:r for r in related['instruments']};meta={}
 for r in lanes:
  text=(main/r['path'].strip('/')/'index.html').read_text();meta[r['lane']]={'title':plain(re.search(r'<h1>(.*?)</h1>',text,re.S)[1]),'record':r}
 assets=[]
 for ext,content in [('css',(A/'chart.css').read_text()+'\n'+(A/'layout.css').read_text()),('js',(A.parent/'analysis-engine.js').read_text()+'\n'+(A/'learning.js').read_text()+'\n'+(A/'runtime.js').read_text())]:
  name='lane-folio.'+hashlib.sha256(content.encode()).hexdigest()[:12]+'.'+ext;(main/'assets'/name).write_text(content);assets.append('/assets/'+name)
 results=[]
 for r in lanes:
  path=main/r['path'].strip('/')/'index.html';before=path.read_text();assert 'data-lane-design="folio"' not in before
  rows=parse_rows(before,models);assert rows and len({x['id'] for x in rows})==len(rows)
  title=meta[r['lane']]['title'];label,hero,description=CATEGORIES[r['category']];kind='Mutual funds' if r['category'].startswith('MF-') else 'ETFs' if r['category'].startswith('ETF-') else 'Equity instruments' if r['category'].startswith('EQ-') else label
  inner=(A/'template.html').read_text();inner=inner.replace('DIRECT GROWTH — ATLAS',html.escape(title.upper())).replace('Search all 432 instruments','Search all '+f'{len(rows):,}'+' instruments').replace('A quieter workspace for a detailed question. Explore <strong>432 direct-labelled growth instruments</strong>, with the dates, units and missing fields still in view.','Explore <strong>'+f'{len(rows):,}'+' '+html.escape(label.lower())+'</strong>. Read each saved record with its native units, reference date and source limitations in view.')
  inner=re.sub(r'<div class="lp-crumb">.*?</div>','<div class="lp-crumb"><a href="/">Home</a><span>／</span><span>'+html.escape(kind)+'</span><span>／</span><b>'+html.escape(title)+'</b></div>',inner,count=1,flags=re.S)
  inner=inner.replace('THE MUTUAL FUND REGISTER',html.escape(kind.upper())+' REGISTER').replace('This lane contains direct-labelled mutual fund growth options. A mutual fund pools money into a portfolio managed under its scheme mandate. “Direct” describes the plan’s distribution route; “growth” generally means returns stay invested rather than being paid out as distributions. Neither label identifies the asset mix or guarantees growth. Read each scheme’s mandate, expenses, exit load, tax treatment and risks before making comparisons.',html.escape(description))
  ordinal=category_offsets.get(r['category'],0);category_offsets[r['category']]=ordinal+1
  inner,learning,topic=apply_editorial(inner,r['category'],ordinal)
  for marker,text,design,tag in [('HERO',hero,'ink','h1'),('DIRECTORY',html.escape(label)+'.','corners','h2'),('SIMILAR','Other records.<br>Keep exploring.','flourish','h2'),('READ','A number is only<br>part of the story.','orbit','h2'),('LAB','Let the maths<br>do the talking.','ribbon','h2'),('RELATED','Same family.<br>Another shelf.','flourish','h2')]:inner=inner.replace('@@'+marker+'@@',heading_frame('<'+tag+'>'+text+'</'+tag+'>',design))
  inner=inner.replace('Direct ≠ risk-free','Illustration ≠ forecast').replace('Check expenses, exit loads, taxes and the scheme’s actual asset mix.','Read the unit, date, costs, taxes and relevant risks.').replace('Other records from the existing direct-growth category strip.','Other records from the existing '+html.escape(label.lower())+' category strip.').replace('Verify scheme identity, mandate and current disclosures with the issuer.','Verify instrument identity, terms and current source disclosures.').replace('Fund names, NAVs and source fields','Instrument names and source fields').replace('Search by fund name','Search by instrument name').replace('Fund name, symbol or inventory ID','Name, symbol or inventory ID').replace('Select a fund in the register','Select an instrument in the register')
  siblings=[v for v in meta.values() if v['record']['category']==r['category'] and v['record']['lane']!=r['lane']][:3]
  if not siblings:
   siblings=[v for v in meta.values() if v['record']['category'].split('-')[0]==r['category'].split('-')[0] and v['record']['lane']!=r['lane']][:3];inner=inner.replace('These neighbouring shelves belong to the same recorded category.','These neighbouring shelves belong to the same broad instrument family.')
  old_paths=['mf-direct-growth-beacon','mf-direct-growth-crest','mf-direct-growth-delta']
  for old,sib in zip(old_paths,siblings):
   name=sib['title'];oldname={'mf-direct-growth-beacon':'Beacon','mf-direct-growth-crest':'Crest','mf-direct-growth-delta':'Delta'}[old];inner=inner.replace('https://scalaryield.com/lanes/'+old+'/',sib['record']['path']).replace('<h3>'+oldname+'</h3>','<h3>'+html.escape(name.split(' — ')[-1])+'</h3>')
  # Categories with fewer siblings retain only real linked portals.
  if len(siblings)<3:
   for old in old_paths[len(siblings):]:inner=re.sub(r'<a href="https://scalaryield.com/lanes/'+old+r'/".*?</a>','',inner,flags=re.S)
  if not siblings:inner=re.sub(r'<section class="lp-related".*?</section>','',inner,flags=re.S)
  for sib in siblings:
   target=re.escape(sib['record']['path']);actual_label=CATEGORIES[sib['record']['category']][0]
   inner=re.sub(r'(<a href="'+target+r'".*?<span class="lp-kicker">)DIRECT GROWTH(</span>)',lambda m:m[1]+html.escape(actual_label.upper())+m[2],inner,flags=re.S)
  inner=inner.replace('<span class="lp-kicker">DIRECT GROWTH</span>','<span class="lp-kicker">'+html.escape(label.upper())+'</span>').replace('Atlas is one retained lane—not a ranking.','This is one retained lane—not a ranking.')
  inner=inner.replace('https://scalaryield.com/lanes/mf-direct-growth-atlas/',r['path']).replace('https://scalaryield.com/instruments/fund-083136/',rows[0]['url']).replace('what any fund will earn','what an investment will earn')
  rowhtml=[]
  for i,x in enumerate(rows):
   cells=['<td>'+str(i+1)+'</td>','<td class="lp-fund"><a href="'+html.escape(x['url'],quote=True)+'" target="_blank" rel="noopener">'+html.escape(x['name'])+'</a><small>'+html.escape(x['identifier'])+'</small></td>','<td>'+html.escape(x['reference'])+'<small>'+html.escape(x['unit'])+'</small></td>']+['<td>'+html.escape(x[k])+'</td>' for k in ['m1','m12','sma','rsi','availability']]
   rowhtml.append('<tr tabindex="0" data-id="'+x['id']+'" aria-selected="false" aria-controls="lane-selected-data">'+''.join(cells)+'</tr>')
  inner=inner.replace('@@ROWS@@',''.join(rowhtml)).replace('id="lp-rows"','id="lane-rows"').replace('data-lane-design="folio"','data-lane-design="folio" data-category-label="'+html.escape(label.upper(),quote=True)+'"')
  first=rows[0]['id'];detail=initial_detail((release/byid[first]['file']).read_text(),first);sample=[look[id] for id in related['groups'][r['category']]]
  data=''.join('<script type="application/json" id="'+id+'">'+script_json(value)+'</script>' for id,value in [('lp-records',rows),('lp-detail-payload',{first:detail}),('lp-similar-payload',sample),('lp-learning-payload',learning)])+'<template id="lp-chart-template">'+(A.parent/'chart-template.html').read_text()+'</template>'
  inner+=data;after=re.sub(r'<main\b.*?</main>',lambda m:inner,before,count=1,flags=re.S)
  after=re.sub(r'<(?:link|script)\b[^>]*(?:href|src)="/research/approved-design\.[^"]+"[^>]*>(?:</script>)?','',after)
  after=after.replace('<body>','<body class="lp-lane">',1)
  for url in assets:after=after.replace('</head>','<link rel="stylesheet" href="'+url+'" data-lane-folio="true"></head>',1) if url.endswith('.css') else after.replace('</body>','<script defer src="'+url+'" data-lane-folio="true"></script></body>',1)
  for pattern in [r'<div class="sy-site-chrome" data-site-chrome="header">.*?</nav>\s*</div>',r'<footer\b.*?</footer>']:
   assert re.search(pattern,before,re.S)[0]==re.search(pattern,after,re.S)[0],(r['path'],'Shared chrome changed')
  assert len(re.findall(r'<h1\b',after))==1 and len(re.findall(r'data-id=',re.search(r'<tbody id="lane-rows">(.*?)</tbody>',after,re.S)[1]))==len(rows)
  path.write_text(after);(release/r['file']).write_text(after)
  results.append({'path':r['path'],'category':r['category'],'lane':r['lane'],'rows':len(rows),'record_ids_sha256':hashlib.sha256(script_json([x['id'] for x in rows]).encode()).hexdigest(),'first_id':first,'source_facts':len(detail['facts']),'source_points':len(detail['chart']['points']),'editorial_index':ordinal,'hero_message':topic['hero'],'note_message':topic['note'],'learning_model':learning['model']})
 report={'passed':True,'lanes':len(results),'rows':sum(x['rows'] for x in results),'categories':len(CATEGORIES),'pages':results,'assets':assets,'source_files':{str(p.relative_to(Path(__file__).parent)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),Path(__file__).parent/'lane_editorial.py',*sorted(A.iterdir()),A.parent/'analysis-engine.js',A.parent/'chart-template.html'] if p.is_file()}}
 assert report['lanes']==69 and report['rows']==30456
 (main.parent/'lane-folio-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
