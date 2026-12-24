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
  ranges='<div class="ranges">'+''.join('<button type="button" data-range="'+key+'" aria-pressed="'+str(key=='ALL').lower()+'">'+key+'</button>' for key in ['1M','6M','1Y','ALL'])+'</div>'
  replacement='<section class="panel chart-shell" data-chart-engine="tradingview-lightweight-charts"><div class="cardhead"><h2>'+title+'</h2>'+ranges+'</div><div class="tv-chart-legend"><span class="tv-chart-name"></span><span class="tv-chart-badge">Saved · not live</span><b class="tv-chart-value"></b><span class="tv-chart-date"></span></div><div id="plot" role="region" aria-label="Interactive saved-history chart"><noscript>Enable JavaScript to view the saved chart. Numerical values remain available below.</noscript></div><div class="tv-chart-tools"><span class="tv-chart-state">Loading saved history…</span><div><button type="button" data-tv-mode="area" aria-pressed="true">Area</button><button type="button" data-tv-mode="line" aria-pressed="false">Line</button><button type="button" data-tv-fit>Reset view</button></div></div>'+foot+'<p class="tv-attribution">TradingView Lightweight Charts™ · Copyright (с) 2025 TradingView, Inc. <a href="https://www.tradingview.com/" target="_blank" rel="noopener noreferrer">TradingView</a> · <a href="/research/lightweight-charts-LICENSE.txt">Apache 2.0</a>. Existing saved observations; not a TradingView market-data feed.</p>'+payload+'</section>'
  after=before[:match.start()]+replacement+before[match.end():];assert after.count(HEAD)==1;after=after.replace(HEAD,INSERT+HEAD)
  assert payload in after and before.count(payload)==after.count(payload)==1
  # No numerical facts, sources, titles, summary or other page sections change.
  assert CHART.sub('CHART',after).replace(INSERT,'')==CHART.sub('CHART',before)
  p.write_text(after);count+=1
 assert count==30456
 return {'engine':'TradingView Lightweight Charts','version':'5.0.9','pages_using_renderer':count,'unchanged_chart_payloads':count,'chart_only_colour_override':True,'live_tradingview_data':False,'bundle_sha256':hashlib.sha256((dest/'lightweight-charts-5.0.9.standalone.production.js').read_bytes()).hexdigest()}
