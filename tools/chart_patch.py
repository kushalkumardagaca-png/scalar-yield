"""Replace chart renderer only; prove every saved chart payload is unchanged."""
from pathlib import Path
import hashlib,re,shutil
CHART=re.compile(r'<section class="panel chart-shell"[^>]*>.*?</section>',re.S)
HEAD='<script defer src="/research/selected-pages.js"></script>'
INSERT='<link rel="stylesheet" href="/research/tv-charts-v1.css"><script defer src="/research/lightweight-charts-5.0.9.standalone.production.js"></script><script defer src="/research/tv-charts-v1.js"></script>'
def patch_release(release,records):
 assets=Path(__file__).parent/'chart-assets';dest=release/'main/assets/research'
 for p in assets.iterdir():
  if p.is_file():shutil.copy2(p,dest/p.name)
 shared=dest/'selected-pages.js';js=shared.read_text();a=js.index("const node=document.querySelector('#chart-data');");b=js.index("const body=document.querySelector('#lane-rows');");shared.write_text(js[:a]+js[b:])
 count=0
 for r in records:
  if 'id' not in r:continue
  p=release/r['file'];before=p.read_text();match=CHART.search(before);assert match,r['id'];old=match[0]
  title=re.search(r'<h2>(.*?)</h2>',old,re.S)[1]
  payload=re.search(r'<script type="application/json" id="chart-data">.*?</script>',old,re.S)[0]
  foot=re.search(r'<div class="chartfoot">.*?</div>',old,re.S)[0]
  ranges='<div class="ranges" aria-label="Chart period">'+''.join('<button type="button" data-range="'+key+'" aria-pressed="'+str(key=='ALL').lower()+'"><span class="tv-period-label">'+label+'</span><span class="tv-period-return">—</span></button>' for key,label in [('1D','1 day'),('5D','5 days'),('1M','1 month'),('3M','3 months'),('6M','6 months'),('1Y','1 year'),('ALL','All')])+'</div>'
  replacement='<section class="panel chart-shell" data-chart-engine="tradingview-lightweight-charts" data-chart-style="white-teal-overview"><div class="cardhead"><h2>'+title+'</h2><button type="button" class="tv-full-chart" data-tv-expand aria-expanded="false"><span aria-hidden="true">⛶</span><span>Full chart</span></button></div><div class="tv-chart-legend"><span class="tv-chart-name"></span><b class="tv-chart-value"></b><span class="tv-chart-date"></span></div><div class="tv-plot-wrap"><div id="plot" role="region" aria-label="Interactive saved-history chart"><noscript>Enable JavaScript to view the saved chart. Numerical values remain available below.</noscript></div><div class="tv-window-empty" hidden>No eligible saved history in this period. Select a longer range.</div></div>'+ranges+'<div class="tv-chart-tools"><span class="tv-chart-state" aria-live="polite">Loading saved history…</span><details class="tv-options"><summary>Chart options</summary><div class="tv-options-buttons"><button type="button" data-tv-mode="area" aria-pressed="true">Area</button><button type="button" data-tv-mode="line" aria-pressed="false">Line</button><button type="button" data-tv-fit>Reset view</button></div></details></div>'+foot+'<p class="tv-attribution">TradingView Lightweight Charts™ · Copyright (с) 2025 TradingView, Inc. <a href="https://www.tradingview.com/" target="_blank" rel="noopener noreferrer">TradingView</a> · <a href="/research/lightweight-charts-LICENSE.txt">Apache 2.0</a>. Saved data, not a TradingView live feed. Period returns require actual observations on both exact calendar boundaries; — means unavailable.</p>'+payload+'</section>'
  after=before[:match.start()]+replacement+before[match.end():];assert after.count(HEAD)==1;after=after.replace(HEAD,INSERT+HEAD)
  assert payload in after and before.count(payload)==after.count(payload)==1
  # No numerical facts, sources, titles, summary or other page sections change.
  assert CHART.sub('CHART',after).replace(INSERT,'')==CHART.sub('CHART',before)
  p.write_text(after);count+=1
 assert count==30456
 return {'engine':'TradingView Lightweight Charts','version':'5.0.9','pages_using_renderer':count,'unchanged_chart_payloads':count,'chart_only_colour_override':True,'appearance':'white background, teal area, right price axis, bottom period/return tabs, full-chart view','live_tradingview_data':False,'bundle_sha256':hashlib.sha256((dest/'lightweight-charts-5.0.9.standalone.production.js').read_bytes()).hexdigest()}
