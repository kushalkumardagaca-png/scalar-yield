/* TradingView-style overview matching the supplied white/teal screenshot.
 * Saved dated observations only; no live sessions, prices or returns invented. */
(() => {
 'use strict';
 const node=document.querySelector('#chart-data'),host=document.querySelector('#plot');if(!node||!host)return;
 const panel=host.closest('.chart-shell'),state=panel.querySelector('.tv-chart-state'),value=panel.querySelector('.tv-chart-value'),dateLabel=panel.querySelector('.tv-chart-date'),overlay=panel.querySelector('.tv-window-empty'),expand=panel.querySelector('[data-tv-expand]');
 let chart,series,points=[],overflowBefore='';
 const format=v=>Number(v).toLocaleString('en-US',{maximumFractionDigits:Math.abs(v)<1?7:2});
 function expanded(on){panel.classList.toggle('tv-expanded',on);expand.setAttribute('aria-expanded',String(on));expand.lastElementChild.textContent=on?'Close chart':'Full chart';if(on){overflowBefore=document.body.style.overflow;document.body.style.overflow='hidden';}else{document.body.style.overflow=overflowBefore;expand.focus();}}
 expand.addEventListener('click',()=>expanded(!panel.classList.contains('tv-expanded')));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.classList.contains('tv-expanded'))expanded(false);});
 function empty(message){host.replaceChildren();const el=document.createElement('div');el.className='tv-empty';el.textContent=message;host.append(el);panel.dataset.chartState='empty';state.textContent='Saved history unavailable';panel.querySelectorAll('[data-range],[data-tv-fit],[data-tv-mode]').forEach(b=>b.disabled=true);}
 try{
  const payload=JSON.parse(node.textContent),seen=new Map();
  for(const p of payload.points||[]){if(!Array.isArray(p)||!/^\d{4}-\d{2}-\d{2}$/.test(p[0])||!Number.isFinite(p[1])||p[1]<=0)throw Error('Invalid retained observation');if(seen.has(p[0])&&seen.get(p[0])!==p[1])throw Error('Conflicting retained date');seen.set(p[0],p[1]);}
  points=[...seen].sort((a,b)=>a[0].localeCompare(b[0])).map(([time,value])=>({time,value}));panel.querySelector('.tv-chart-name').textContent=payload.name;
  if(points.length<2){empty('Not enough eligible saved observations to draw a chart. No prices or candles have been invented.');return;}
  if(!window.LightweightCharts){empty('Chart could not load. Reload to retry; your numerical values are unchanged.');return;}
  host.replaceChildren();const LC=window.LightweightCharts;
  chart=LC.createChart(host,{
   autoSize:true,
   layout:{background:{type:LC.ColorType.Solid,color:'#ffffff'},textColor:'#131722',fontFamily:'Inter, Arial, sans-serif',fontSize:12,attributionLogo:true},
   grid:{vertLines:{visible:false},horzLines:{visible:false}},
   crosshair:{mode:LC.CrosshairMode.Normal,vertLine:{color:'#b2b5be',labelBackgroundColor:'#787b86'},horzLine:{color:'#b2b5be',labelBackgroundColor:'#787b86'}},
   rightPriceScale:{borderVisible:false,minimumWidth:72,scaleMargins:{top:0.09,bottom:0.07}},
   timeScale:{borderVisible:false,timeVisible:false,secondsVisible:false,rightOffset:6,fixLeftEdge:false,fixRightEdge:false},
   localization:{locale:'en-US',priceFormatter:format},
   handleScroll:{mouseWheel:true,pressedMouseMove:true,horzTouchDrag:true,vertTouchDrag:false},
   handleScale:{axisPressedMouseMove:true,mouseWheel:true,pinch:true},kineticScroll:{mouse:true,touch:true}
  });
  const min=Math.min(...points.map(p=>p.value)),precision=min<0.01?7:min<1?5:2;
  series=chart.addSeries(LC.AreaSeries,{lineColor:'#089981',topColor:'rgba(8,153,129,0.28)',bottomColor:'rgba(8,153,129,0)',lineWidth:2,priceLineVisible:false,priceLineColor:'#089981',crosshairMarkerBackgroundColor:'#089981',crosshairMarkerBorderColor:'#ffffff',priceFormat:{type:'price',precision,minMove:Math.pow(10,-precision)}});
  series.setData(points);const latest=points.at(-1),latestDate=new Date(latest.time+'T00:00:00Z');
  if(LC.createSeriesMarkers)LC.createSeriesMarkers(series,[{time:latest.time,position:'inBar',color:'#089981',shape:'circle',size:1}]);
  // Only an actual prior-calendar-day sample from this same series can be a
  // previous-close/NAV reference. Never borrow the differently dated raw quote.
  const previousDate=new Date(latestDate);previousDate.setUTCDate(previousDate.getUTCDate()-1);const previous=points.find(p=>p.time===previousDate.toISOString().slice(0,10));
  if(previous)series.createPriceLine({price:previous.value,color:'#8c8c8c',lineWidth:1,lineStyle:LC.LineStyle.Dotted,axisLabelVisible:true,title:panel.querySelector('.cardhead h2').textContent.includes('NAV')?'Prev NAV':'Prev close'});
  function legend(p){value.textContent=format(p.value);dateLabel.textContent=p.time;}legend(latest);
  function cutoff(key){
   if(key==='ALL')return points[0].time;const d=new Date(latestDate);
   if(key==='1D'||key==='5D')d.setUTCDate(d.getUTCDate()-(key==='1D'?1:5));
   else{const months=({'1M':1,'3M':3,'6M':6,'1Y':12})[key],day=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()-months);const end=new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate();d.setUTCDate(Math.min(day,end));}
   return d.toISOString().slice(0,10);
  }
  for(const button of panel.querySelectorAll('[data-range]')){
   const key=button.dataset.range,cut=cutoff(key),base=points.find(p=>p.time===cut),label=button.querySelector('.tv-period-return');
   if(base){const change=100*(latest.value/base.value-1);label.textContent=(change>0?'+':'')+change.toFixed(2)+'%';label.dataset.sign=change>=0?'up':'down';button.title='Actual saved observations: '+base.time+' to '+latest.time;}
   else{label.textContent='—';button.title='No saved observation on the exact '+cut+' boundary; return unavailable.';}
  }
  function range(key){
   panel.querySelectorAll('[data-range]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.range===key)));const cut=cutoff(key),start=key==='ALL'?0:points.findIndex(p=>p.time>=cut),count=start<0?0:points.length-start;
   overlay.hidden=count>=2;
   if(count<2){series.setData([]);state.textContent='Too few saved observations in this period; choose a longer range.';return;}
   series.setData(points);chart.timeScale().setVisibleLogicalRange({from:start-0.2,to:points.length-1+Math.max(2,count*.25)});state.textContent='Saved history · '+(key==='ALL'?'all observations':key)+' · not live';
  }
  panel.querySelectorAll('[data-range]').forEach(b=>b.addEventListener('click',()=>range(b.dataset.range)));
  panel.querySelector('[data-tv-fit]').addEventListener('click',()=>range('ALL'));
  panel.querySelectorAll('[data-tv-mode]').forEach(b=>b.addEventListener('click',()=>{const area=b.dataset.tvMode==='area';series.applyOptions({topColor:area?'rgba(8,153,129,0.28)':'rgba(8,153,129,0)',bottomColor:'rgba(8,153,129,0)'});panel.querySelectorAll('[data-tv-mode]').forEach(z=>z.setAttribute('aria-pressed',String(z===b)));}));
  chart.subscribeCrosshairMove(param=>{const p=param.seriesData.get(series);if(p&&param.time){const t=typeof param.time==='string'?param.time:typeof param.time==='object'?`${param.time.year}-${String(param.time.month).padStart(2,'0')}-${String(param.time.day).padStart(2,'0')}`:latest.time;legend({time:t,value:p.value});}else legend(latest);});
  host.setAttribute('aria-label','Interactive saved-history chart for '+payload.name+'. Drag to pan, scroll or pinch to zoom. No live data.');panel.dataset.chartState='ready';range('ALL');
  window.addEventListener('pagehide',()=>{if(panel.classList.contains('tv-expanded'))document.body.style.overflow=overflowBefore;chart.remove();},{once:true});
 }catch(error){empty('The saved chart could not be displayed safely. Your numerical fields remain available below.');console.error('Saved-history chart:',error.message);}
})();
