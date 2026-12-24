"""Replace chart renderer only; restore verified source dates while preserving all original prices and non-chart HTML."""
from pathlib import Path
import hashlib,re,shutil,gzip,json,math,html
CHART=re.compile(r'<section class="panel chart-shell"[^>]*>.*?</section>',re.S)
HEAD='<script defer src="/research/selected-pages.js"></script>'
INSERT='<link rel="stylesheet" href="/research/scalar-chart.css"><script defer src="/research/scalar-chart.js"></script>'
def patch_release(release,records):
 assets=Path(__file__).parent/'chart-assets';dest=release/'main/assets/research'
 for name in ['scalar-chart.js','scalar-chart.css']:shutil.copy2(assets/name,dest/name)
 shared=dest/'selected-pages.js';js=shared.read_text();a=js.index("const node=document.querySelector('#chart-data');");b=js.index("const body=document.querySelector('#lane-rows');");shared.write_text(js[:a]+js[b:])
 histories={}
 for source in sorted(assets.glob('*-history.jsonl.gz')):
  with gzip.open(source,'rt') as f:
   for line in f:
    row=json.loads(line);key=row['id'];points=row['points']
    if key not in histories or len(points)>histories[key][0]:histories[key]=(len(points),json.dumps(points,separators=(',',':')),row.get('provider','Saved source observations'))
 count=0;restored=0;restored_points=0;added_points=0
 for r in records:
  if 'id' not in r:continue
  p=release/r['file'];before=p.read_text();match=CHART.search(before);assert match,r['id'];old=match[0]
  title=re.search(r'<h2>(.*?)</h2>',old,re.S)[1]
  payload=re.search(r'<script type="application/json" id="chart-data">.*?</script>',old,re.S)[0]
  original_payload=payload
  foot=re.search(r'<div class="chartfoot">.*?</div>',old,re.S)[0]
  if r['id'] in histories:
   data=json.loads(re.search(r'id="chart-data">(.*?)</script>',payload,re.S)[1]);prior=data['points'];points=json.loads(histories[r['id']][1]);bydate=dict(points)
   assert len(points)>len(prior) and points[0][0]==prior[0][0] and points[-1][0]==prior[-1][0],r['id']
   assert len(bydate)==len(points) and points==sorted(points),r['id']
   assert all(re.fullmatch(r'\d{4}-\d{2}-\d{2}',date) and date<='2026-11-05' and isinstance(value,(float,int)) and math.isfinite(value) and value>0 for date,value in points)
   assert all(date in bydate and abs(bydate[date]-value)<=max(.011,abs(value)*.00001) for date,value in prior),r['id']
   # Preserve original plotted prices exactly; add only verified source dates.
   bydate.update(dict(prior));data['points']=sorted(bydate.items());payload='<script type="application/json" id="chart-data">'+json.dumps(data,separators=(',',':')).replace('</','<'+chr(92)+'/')+'</script>'
   provider=histories[r['id']][2]
   if provider.startswith('AMFI official'):foot=re.sub(r'<span>.*?</span>','<span>AMFI official historical NAVs + retained saved observations</span>',foot,count=1)
   foot=re.sub(r'\d+ plotted samples · [^<]*retained/full observations',str(len(points))+' actual dated observations · saved source history',foot)
   restored+=1;restored_points+=len(points);added_points+=len(points)-len(prior)

  ranges='<div class="ranges" aria-label="Chart period">'+''.join('<button type="button" data-range="'+key+'" aria-pressed="'+str(key=='ALL').lower()+'"><span class="sc-period-label">'+label+'</span><span class="sc-period-return">—</span></button>' for key,label in [('1D','1 day'),('5D','5 days'),('1M','1 month'),('3M','3 months'),('6M','6 months'),('1Y','1 year'),('ALL','All')])+'</div>'
  replacement='<section class="panel chart-shell" data-chart-engine="scalar-native-canvas" data-chart-style="white-teal-overview"><div class="cardhead"><h2>'+title+'</h2><button type="button" class="sc-full-chart" data-sc-expand aria-expanded="false"><span aria-hidden="true">⛶</span><span>Full chart</span></button></div><div class="sc-chart-legend"><span class="sc-chart-name"></span><b class="sc-chart-value"></b><span class="sc-chart-date"></span></div><div class="sc-plot-wrap"><div id="plot" role="region" aria-label="Interactive saved-history chart"><noscript>Enable JavaScript to view the saved chart. Numerical values remain available below.</noscript></div><div class="sc-window-empty" hidden>No eligible saved history in this period. Select a longer range.</div></div>'+ranges+'<div class="sc-chart-tools"><span class="sc-chart-state" aria-live="polite">Loading saved history…</span><details class="sc-options"><summary>Chart options</summary><div class="sc-options-buttons"><button type="button" data-sc-mode="area" aria-pressed="true">Area</button><button type="button" data-sc-mode="line" aria-pressed="false">Line</button><button type="button" data-sc-fit>Reset view</button></div></details></div>'+foot+'<p class="sc-own-note">Scalar Yield Chart · independently built with native Canvas. Saved observations, not a live feed. Period returns require actual observations on both exact calendar boundaries; — means unavailable.</p>'+payload+'</section>'
  after=before[:match.start()]+replacement+before[match.end():];assert after.count(HEAD)==1;after=after.replace(HEAD,INSERT+HEAD)
  assert payload in after and before.count(original_payload)==after.count(payload)==1
  # No numerical facts, sources, titles, summary or other page sections change.
  assert CHART.sub('CHART',after).replace(INSERT,'')==CHART.sub('CHART',before)
  p.write_text(after);count+=1
 assert count==30456
 return {'engine':'Scalar Yield Chart','version':'1.0.0','third_party_chart_runtime':False,'pages_using_renderer':count,'unchanged_chart_payloads':count-restored,'expanded_verified_chart_payloads':restored,'expanded_actual_points':restored_points,'added_actual_observations':added_points,'original_chart_prices_preserved':True,'chart_only_colour_override':True,'appearance':'white background, teal area, right price axis, bottom period/return tabs, full-chart view','live_data_feed':False,'bundle_sha256':hashlib.sha256((dest/'scalar-chart.js').read_bytes()).hexdigest()}

def version_chart_assets(main,release,records):
 """Content-address every chart dependency, including the legacy lane script.
 Existing browsers may cache the old unversioned SVG renderer for four hours.
 New HTML must never ask for that URL, even when the chart itself is new.
 """
 import json
 names=['selected-pages.css','selected-pages.js','scalar-chart.css','scalar-chart.js','site-chrome.css','site-chrome.js']
 mapping={}
 for name in names:
  source=main/'research'/name;digest=hashlib.sha256(source.read_bytes()).hexdigest();path=Path(name);versioned=path.stem+'.'+digest[:12]+path.suffix
  shutil.copy2(source,source.with_name(versioned));mapping['/research/'+name]={'url':'/research/'+versioned,'sha256':digest}
 def rewrite(path):
  before=path.read_text();after=before
  for old,item in mapping.items():
   for attr in ('href','src'):after=after.replace(attr+'="'+old+'"',attr+'="'+item['url']+'"')
  reversed_text=after
  for old,item in mapping.items():reversed_text=reversed_text.replace('="'+item['url']+'"','="'+old+'"')
  assert reversed_text==before,'Only resource URL substitutions permitted'
  path.write_text(after)
 for r in records:
  rewrite(release/r['file'])
  if 'id' not in r:rewrite(main/r['path'].lstrip('/')/'index.html')
 for r in records:
  if 'id' in r:
   text=(release/r['file']).read_text()
   for old,item in mapping.items():assert '="'+old+'"' not in text and '="'+item['url']+'"' in text,r['id']
 # Legacy URLs remain available for old HTML; future revalidation is explicit.
 headers=main/'_headers';text=headers.read_text();text+='\n# Chart resources: HTML uses content-hashed URLs; legacy URLs must revalidate.\n/research/*\n  Cache-Control: public, max-age=0, must-revalidate\n';headers.write_text(text)
 (main/'research/chart-assets-manifest.json').write_text(json.dumps(mapping,indent=2))
 return mapping
