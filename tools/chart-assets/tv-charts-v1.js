/* TradingView Lightweight Charts renderer. Saved observations only; no data feed. */
(() => {
  'use strict';
  const node=document.querySelector('#chart-data'),host=document.querySelector('#plot');
  if(!node||!host)return;
  const panel=host.closest('.chart-shell'),state=panel.querySelector('.tv-chart-state'),value=panel.querySelector('.tv-chart-value'),dateLabel=panel.querySelector('.tv-chart-date');
  let chart,series,points=[];
  const format=(v)=>Number(v).toLocaleString('en-US',{maximumFractionDigits:Math.abs(v)<1?7:2});
  function empty(message){host.replaceChildren();const el=document.createElement('div');el.className='tv-empty';el.textContent=message;host.append(el);panel.dataset.chartState='empty';state.textContent='Saved history unavailable';panel.querySelectorAll('[data-range],[data-tv-fit],[data-tv-mode]').forEach(b=>b.disabled=true);}
  try {
    const payload=JSON.parse(node.textContent),seen=new Map();
    for(const p of payload.points||[]){
      if(!Array.isArray(p)||!/^\d{4}-\d{2}-\d{2}$/.test(p[0])||!Number.isFinite(p[1])||p[1]<=0)throw Error('Invalid retained observation');
      if(seen.has(p[0])&&seen.get(p[0])!==p[1])throw Error('Conflicting retained date');
      seen.set(p[0],p[1]);
    }
    points=[...seen].sort((a,b)=>a[0].localeCompare(b[0])).map(([time,value])=>({time,value}));
    panel.querySelector('.tv-chart-name').textContent=payload.name;
    if(points.length<2){empty('Not enough eligible saved observations to draw a chart. No prices or candles have been invented.');return;}
    if(!window.LightweightCharts){empty('Chart could not load. Reload to retry; your saved values below are unchanged.');return;}
    host.replaceChildren();
    const LC=window.LightweightCharts;
    chart=LC.createChart(host,{
      autoSize:true,
      layout:{background:{type:LC.ColorType.Solid,color:'#131722'},textColor:'#b2b5be',fontFamily:'Inter, Arial, sans-serif',fontSize:11,attributionLogo:true},
      grid:{vertLines:{color:'#20242f'},horzLines:{color:'#20242f'}},
      crosshair:{mode:LC.CrosshairMode.Normal,vertLine:{color:'#758696',labelBackgroundColor:'#363a45'},horzLine:{color:'#758696',labelBackgroundColor:'#363a45'}},
      rightPriceScale:{borderColor:'#2a2e39',scaleMargins:{top:0.15,bottom:0.1}},
      timeScale:{borderColor:'#2a2e39',timeVisible:false,secondsVisible:false,rightOffset:3,fixLeftEdge:true,fixRightEdge:true},
      localization:{locale:'en-US',priceFormatter:format},
      handleScroll:{mouseWheel:true,pressedMouseMove:true,horzTouchDrag:true,vertTouchDrag:false},
      handleScale:{axisPressedMouseMove:true,mouseWheel:true,pinch:true},
      kineticScroll:{mouse:true,touch:true}
    });
    const min=Math.min(...points.map(p=>p.value)),precision=min<0.01?7:min<1?5:2;
    series=chart.addSeries(LC.AreaSeries,{lineColor:'#2962ff',topColor:'rgba(41,98,255,0.28)',bottomColor:'rgba(41,98,255,0.01)',lineWidth:2,priceLineColor:'#2962ff',crosshairMarkerBackgroundColor:'#2962ff',crosshairMarkerBorderColor:'#d1d4dc',priceFormat:{type:'price',precision,minMove:Math.pow(10,-precision)}});
    series.setData(points);
    const latest=points.at(-1);
    function legend(p){value.textContent=format(p.value);dateLabel.textContent=p.time;}
    legend(latest);
    function range(key){
      panel.querySelectorAll('[data-range]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.range===key)));
      if(key==='ALL'){chart.timeScale().fitContent();state.textContent='Saved history · '+points.length+' plotted samples';return;}
      const days=({'1M':31,'6M':184,'1Y':366})[key],end=Date.parse(latest.time+'T00:00:00Z'),cut=new Date(end-days*86400000).toISOString().slice(0,10),within=points.filter(p=>p.time>=cut);
      if(within.length<2){chart.timeScale().fitContent();state.textContent='Too few samples in '+key+' · showing all saved history';return;}
      chart.timeScale().setVisibleRange({from:within[0].time,to:latest.time});state.textContent='Saved history · '+key+' window';
    }
    panel.querySelectorAll('[data-range]').forEach(b=>b.addEventListener('click',()=>range(b.dataset.range)));
    panel.querySelector('[data-tv-fit]').addEventListener('click',()=>range('ALL'));
    panel.querySelectorAll('[data-tv-mode]').forEach(b=>b.addEventListener('click',()=>{
      const area=b.dataset.tvMode==='area';series.applyOptions({topColor:area?'rgba(41,98,255,0.28)':'rgba(41,98,255,0)',bottomColor:area?'rgba(41,98,255,0.01)':'rgba(41,98,255,0)'});
      panel.querySelectorAll('[data-tv-mode]').forEach(z=>z.setAttribute('aria-pressed',String(z===b)));
    }));
    chart.subscribeCrosshairMove(param=>{const p=param.seriesData.get(series);if(p&&param.time){const t=typeof param.time==='string'?param.time:typeof param.time==='object'?`${param.time.year}-${String(param.time.month).padStart(2,'0')}-${String(param.time.day).padStart(2,'0')}`:latest.time;legend({time:t,value:p.value});}else legend(latest);});
    host.setAttribute('aria-label','Interactive saved-history chart for '+payload.name+'. Drag to pan, scroll or pinch to zoom. No live data.');
    panel.dataset.chartState='ready';range('ALL');
    window.addEventListener('pagehide',()=>chart.remove(),{once:true});
  }catch(error){empty('The saved chart could not be displayed safely. Your numerical fields remain available below.');console.error('Saved-history chart:',error.message);}
})();
