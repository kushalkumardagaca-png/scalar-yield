"""User-authorized country removals, editable tariff examples and source evidence cards."""
from pathlib import Path
import collections,hashlib,html,json,re
A=Path(__file__).parent/'design-assets/atlas'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def text(s):return html.unescape(re.sub('<[^>]*>','',s)).strip()
def number(s):return float(re.sub(r'[^0-9.]','',text(s)))
def section(s,name):
 m=re.search(r'<section\b[^>]*data-composition="'+name+r'"[^>]*>.*?</section>',s,re.S)
 assert m,(name,'missing section');return m

def example_config(s,slug):
 tax=section(s,'tax').group();table=re.search(r'<table class="at-bands".*?</table>',tax,re.S).group()
 bands=[]
 for row in re.findall(r'<tr[^>]*>(.*?)</tr>',table,re.S)[1:]:
  cells=re.findall(r'<td\b[^>]*>(.*?)</td>',row,re.S);label=text(cells[0]);bounds=label.split('–');assert len(bounds)==2,label
  bands.append({'lower':number(bounds[0]),'upper':None if 'above' in bounds[1] else number(bounds[1]),'rate':number(cells[1]),'label':label})
 assert all(bands[i]['upper']==bands[i+1]['lower'] for i in range(len(bands)-1))
 assert bands[0]['lower']==0 and bands[-1]['upper'] is None
 flow=section(s,'payslip').group();sample=re.search(r'<div class="lab">Taxable income</div>.*?<div class="amt">(.*?)</div>',flow,re.S)
 assert sample,slug
 currency=re.search(r'<li><b>Currency</b><span>(.*?)</span>',s)[1]
 return {'country':slug,'currency':currency,'sample':number(sample[1]),'bands':bands}

def example_markup(config):
 raw=html.escape(json.dumps(config,separators=(',',':')),quote=True)
 return '''<div class="cx-example" data-tax-example="'''+raw+'''">
<div class="cx-example-head"><div><span class="cx-eyebrow">Your amount · the displayed tariff</span><h3>Walk an income through the bands</h3></div><span class="cx-example-seal">Taxable income<br>not gross pay</span></div>
<p class="cx-example-intro">Choose an annual taxable amount, after allowances. Only the portion inside each band takes that band’s rate—not the whole income.</p>
<form class="cx-tax-form" hidden><div class="cx-input-group"><label for="cx-tax-amount">Annual taxable income ('''+html.escape(config['currency'])+''')</label><input id="cx-tax-amount" name="amount" type="number" inputmode="decimal" min="0" max="1000000000000" step="0.01" value="'''+str(config['sample'])+'''" aria-describedby="cx-tax-help cx-tax-error" required></div><button type="submit">Show the breakdown <span aria-hidden="true">↗</span></button><button type="button" data-tax-reset>Use page example</button></form>
<p id="cx-tax-help" class="cx-small">Enter 0 to 1,000,000,000,000 in the local currency. This example is separate from the fixed salary illustration below.</p><p id="cx-tax-error" class="cx-input-error" role="alert"></p>
<div class="cx-tax-results" hidden><div class="cx-tax-summary" role="status" aria-live="polite" aria-atomic="true"></div><div class="cx-tax-lines" aria-label="Tax by income band"></div></div>
<p class="cx-js-fallback">The editable example requires JavaScript. The original band table and fixed worked salary below remain available.</p>
<p class="cx-tax-caution"><strong>Illustration, not a tax bill.</strong> Uses only the displayed band limits and fixed rates, which are not certified as a current tariff. No allowance is calculated automatically. Credits, rebates, tapers, cess, local or regional surcharges, and employee or employer contributions are not applied. It does not estimate net pay. Read the allowance, country notes and source-status cards.</p></div>'''

def evidence_markup(old):
 items=re.findall(r'<li>(.*?)</li>',old,re.S);assert len(items)==14,len(items)
 paragraphs=re.findall(r'<p>(.*?)</p>',old,re.S);assert len(paragraphs)==2
 cards=[];counts=collections.Counter()
 for inner in items:
  m=re.match(r'<b>(.*?)</b>\s*:\s*(.*)',inner,re.S);assert m
  label,detail=m.groups();plain=text(detail)
  if 'regional stand-in' in plain:kind,status='standin','Regional stand-in'
  elif 'Value matches WDI annual observation' in plain:kind,status='annual','Annual-series match'
  elif 'matches BIS-reported' in plain:kind,status='dated','Dated policy match'
  elif 'requires definition/period review' in plain:kind,status='review','Definition / period review'
  else:kind,status='missing','Evidence needed'
  counts[kind]+=1
  date=re.search(r'\b\d{4}-\d{2}-\d{2}\b',plain)
  year=re.search(r'observation for (\d{4})',plain)
  period=date[0] if date else year[1]+' · annual' if year else 'Period not verified'
  cards.append('<article class="cx-source-card" data-source-status="'+kind+'"><div class="cx-card-top"><span class="cx-status">'+status+'</span><span class="cx-period">'+period+'</span></div><h3>'+label+'</h3><p>'+detail+'</p></article>')
 header='<div class="cx-evidence-lead"><div><span class="cx-eyebrow">The evidence ledger</span><p>Read the measure, then its period. A source match is not a live quote.</p></div><div class="cx-audit-count"><b>14</b><span>measures<br>reviewed individually</span></div></div>'
 summary='<div class="cx-audit-summary" aria-label="Source-status summary">'+''.join('<div><b>'+str(counts[k])+'</b><span>'+label+'</span></div>' for k,label in [('annual','Annual-series matches'),('dated','Dated policy matches'),('standin','Regional stand-ins'),('review','Definition / period reviews'),('missing','Evidence needed')])+'</div>'
 return '<section class="ab-sec sy-scene sy-module-sources" data-composition="sources" id="source-verification"><div class="sy-scene-heading"><h2>Source and period verification</h2></div><div class="sy-scene-content cx-evidence">'+header+summary+'<div class="cx-audit-notice"><span class="cx-eyebrow">Before using these figures</span><p>'+paragraphs[0]+'</p></div><div class="cx-source-grid">'+''.join(cards)+'</div><div class="cx-method-note"><span class="cx-eyebrow">Two different real-rate measures</span><p>'+paragraphs[1]+'</p></div></div></section>'

def refresh_country(s,slug):
 original=s
 # Remove ornamental indices and only the short trust/authority labels requested.
 s=re.sub(r'<span class="cp-no">.*?</span>','',s,flags=re.S)
 s=re.sub(r'<ul class="hero-trust">.*?</ul>','',s,count=1,flags=re.S)
 s=re.sub(r'<u>set by .*?</u>','',s,flags=re.S|re.I)
 macro=section(s,'macro');changed=re.sub(r'<p class="cp-lede">.*?</p>','',macro.group(),count=1,flags=re.S);s=s[:macro.start()]+changed+s[macro.end():]
 limits=section(s,'limitations');s=s[:limits.start()]+s[limits.end():]
 config=None
 if 'data-composition="tax"' in s:
  config=example_config(s,slug);tax=section(s,'tax');changed=re.sub(r'<p class="cp-lede">.*?</p>',lambda _:example_markup(config),tax.group(),count=1,flags=re.S);s=s[:tax.start()]+changed+s[tax.end():]
 source=section(s,'sources');new=evidence_markup(source.group())
 # Retain every primary link and all original evidence statements verbatim.
 assert re.findall(r'<a\b[^>]*>.*?</a>',source.group(),re.S)==re.findall(r'<a\b[^>]*>.*?</a>',new,re.S)
 s=s[:source.start()]+new+s[source.end():]
 assert re.findall(r'<script\b.*?</script>',s,re.S)==re.findall(r'<script\b.*?</script>',original,re.S)
 assert re.findall(r'<table\b.*?</table>',s,re.S)==re.findall(r'<table\b.*?</table>',original,re.S)
 for name in ['payslip','regional-directory']:
  a=re.sub(r'<span class="cp-no">.*?</span>','',section(original,name).group(),flags=re.S)
  assert section(s,name).group()==a,(slug,name)
 return s,config

def apply_country_refresh(main,root):
 countries={x['slug'] for x in json.loads((root/'public/assets/atlas-countries.json').read_text())};out=main.parent;assets=[]
 for ext in ['css','js']:
  p=A/('country-refresh.'+ext);url='/assets/atlas-country-refresh.'+sha(p)[:12]+'.'+ext;(main/url.lstrip('/')).write_bytes(p.read_bytes());assets.append(url)
 dep='<link rel="stylesheet" href="'+assets[0]+'" data-country-refresh="true"><script defer src="'+assets[1]+'" data-country-refresh="true"></script>'
 pages=[];examples={}
 for slug in sorted(countries):
  p=main/'money-atlas'/slug/'index.html';before=p.read_text();assert 'data-country-refresh=' not in before
  baseline=out/'atlas-before-country-refresh'/'money-atlas'/slug/'index.html';baseline.parent.mkdir(parents=True,exist_ok=True);baseline.write_text(before)
  after,config=refresh_country(before,slug);after=after.replace('</head>',dep+'</head>',1);p.write_text(after)
  if config:examples[slug]=config
  pages.append({'path':'/money-atlas/'+slug+'/','sha256':sha(p),'before_sha256':sha(baseline)})
 assert len(pages)==186 and len(examples)==10
 report_path=out/'site-design-validation.json';theme=json.loads(report_path.read_text())
 for item in theme['pages']:
  if item['file'].startswith('money-atlas/') and item['file'].split('/')[1] in countries:
   s=(main/item['file']).read_text();comps=re.findall(r'data-composition="([^"]+)"',s);item.update(sections=len(comps),content_compositions=dict(collections.Counter(comps)),content_and_functions_unchanged=False,authorized_country_refresh=True)
 theme['content_led_compositions']=sum(i['sections'] for i in theme['pages']);report_path.write_text(json.dumps(theme,indent=2)+'\n')
 report={'passed':True,'country_pages':186,'tax_examples':examples,'pages':pages,'assets':assets,'all_original_tables_and_financial_values_unchanged':True,'all_original_scripts_unchanged':True,'source_evidence_and_links_preserved':True,'source_files':{str(p.relative_to(root/'tools')):sha(p) for p in [Path(__file__),A/'country-refresh.css',A/'country-refresh.js']}}
 (out/'atlas-country-refresh-validation.json').write_text(json.dumps(report,indent=2)+'\n');return report
