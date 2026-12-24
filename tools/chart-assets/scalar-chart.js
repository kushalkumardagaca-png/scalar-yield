/* Scalar Yield Chart 1.0 — native Canvas, no third-party chart runtime.
 * Lines join only saved observations. No prices, candles or intraday ticks are generated. */
(() => {
 'use strict';
 const source=document.getElementById('chart-data'),host=document.getElementById('plot');
 if(!source||!host)return;
 const panel=host.closest('.chart-shell'),state=panel.querySelector('.sc-chart-state'),expand=panel.querySelector('[data-sc-expand]'),emptyLayer=panel.querySelector('.sc-window-empty');
 let data=[],view=null,size={w:0,h:0},geometry=null,frame=0,area=true,hover=-1,drag=null,pinch=null,priorOverflow='';
 const pointers=new Map(),DAY=86400000,TEAL='#089981';
 const format=v=>v!==0&&Math.abs(v)<1e-7?Number(v).toExponential(3):Number(v).toLocaleString('en-US',{minimumFractionDigits:Math.abs(v)>=1?2:0,maximumFractionDigits:Math.abs(v)<0.01?7:Math.abs(v)<1?5:2});
 const dateText=ms=>new Date(ms).toISOString().slice(0,10);
 const cssColor=(ctx,color)=>{ctx.fillStyle=color;ctx.strokeStyle=color;};
 function setFull(on){panel.classList.toggle('sc-expanded',on);expand.setAttribute('aria-expanded',String(on));expand.lastElementChild.textContent=on?'Close chart':'Full chart';if(on){priorOverflow=document.body.style.overflow;document.body.style.overflow='hidden';}else{document.body.style.overflow=priorOverflow;expand.focus();}requestDraw();}
 expand.addEventListener('click',()=>setFull(!panel.classList.contains('sc-expanded')));
 document.addEventListener('keydown',event=>{
  if(!panel.classList.contains('sc-expanded'))return;
  if(event.key==='Escape'){event.preventDefault();setFull(false);}
  if(event.key==='Tab'){
   const focus=[...panel.querySelectorAll('button:not(:disabled),a,summary,[tabindex="0"]')].filter(el=>el.getClientRects().length);
   if(event.shiftKey&&document.activeElement===focus[0]){event.preventDefault();focus.at(-1).focus();}
   else if(!event.shiftKey&&document.activeElement===focus.at(-1)){event.preventDefault();focus[0].focus();}
  }
 });
 function unavailable(message){host.replaceChildren();const box=document.createElement('div');box.className='sc-empty';box.textContent=message;host.append(box);panel.dataset.chartState='empty';state.textContent='Saved history unavailable';panel.querySelectorAll('[data-range],[data-sc-mode],[data-sc-fit]').forEach(button=>button.disabled=true);}
 let base,overlay,ctx,over,observer,render=()=>{};
 try{
  const payload=JSON.parse(source.textContent),seen=new Map();
  for(const observation of payload.points||[]){
   const [date,value]=observation;
   if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(value)||value<=0)throw Error('Invalid saved observation');
   if(seen.has(date)&&seen.get(date)!==value)throw Error('Conflicting saved date');
   seen.set(date,value);
  }
  data=[...seen].sort((a,b)=>a[0].localeCompare(b[0])).map(([date,value])=>({date,time:Date.parse(date+'T00:00:00Z'),value}));
  if(data.some(point=>!Number.isFinite(point.time)))throw Error('Invalid saved date');
  if(data.length<2){unavailable('Not enough eligible saved observations to draw a chart. No prices or candles have been invented.');return;}
  base=document.createElement('canvas');overlay=document.createElement('canvas');base.className='sc-base';overlay.className='sc-overlay';base.setAttribute('aria-hidden','true');overlay.setAttribute('aria-hidden','true');host.replaceChildren(base,overlay);
  ctx=base.getContext('2d');over=overlay.getContext('2d');if(!ctx||!over)throw Error('Canvas unavailable');
  host.tabIndex=0;host.setAttribute('aria-label',payload.name+' saved-history chart. Drag to pan; wheel or pinch to zoom. Arrow keys inspect actual saved observations; plus and minus zoom; Home resets.');
  const last=data.at(-1),lastDate=new Date(last.time),previous=data.find(point=>point.time===last.time-DAY),title=panel.querySelector('.cardhead h2').textContent;
  function cutoff(key){
   if(key==='ALL')return data[0].time;
   const result=new Date(lastDate);
   if(key==='1D'||key==='5D')result.setUTCDate(result.getUTCDate()-(key==='1D'?1:5));
   else{const months=({'1M':1,'3M':3,'6M':6,'1Y':12})[key],day=result.getUTCDate();result.setUTCDate(1);result.setUTCMonth(result.getUTCMonth()-months);const maxDay=new Date(Date.UTC(result.getUTCFullYear(),result.getUTCMonth()+1,0)).getUTCDate();result.setUTCDate(Math.min(day,maxDay));}
   return result.getTime();
  }
  let activePeriod='ALL';
  function choosePeriod(key){
   panel.querySelectorAll('[data-range]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.range===key)));
   const start=cutoff(key),samples=data.filter(point=>point.time>=start);hover=-1;
   if(samples.length<2){state.textContent='This period has fewer than two saved observations. Showing the previous supported view; no prices are invented.';panel.querySelectorAll('[data-range]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.range===activePeriod)));return;}
   activePeriod=key;
   if(samples.length<2){view={from:start,to:last.time+DAY*.2,empty:true};emptyLayer.hidden=false;state.textContent='Too few saved observations in this period; select a longer range.';}
   else{const span=Math.max(DAY,samples.at(-1).time-samples[0].time);view={from:samples[0].time-span*.005,to:samples.at(-1).time+span*.25,empty:false};emptyLayer.hidden=true;state.textContent='Saved history · '+(key==='ALL'?'all observations':key)+' · not live';}
   requestDraw();
  }
  for(const button of panel.querySelectorAll('[data-range]')){
   const key=button.dataset.range,boundary=cutoff(key),first=data.find(point=>point.time===boundary),result=button.querySelector('.sc-period-return');
   if(first){const change=100*(last.value/first.value-1);result.textContent=change.toFixed(2)+'%';result.dataset.sign=change>=0?'up':'down';button.title='Actual saved observations: '+first.date+' to '+last.date;}
   else{result.textContent='—';button.title='No saved observation on exact boundary '+dateText(boundary)+'; return unavailable.';}
   const count=data.filter(point=>point.time>=boundary).length;
   if(count<2){button.disabled=true;button.setAttribute('aria-disabled','true');button.title='Unavailable: only '+count+' actual saved observation in this period; at least two are needed. Longer supported periods remain available.';result.textContent='Too few points';}
   button.addEventListener('click',()=>choosePeriod(key));
  }
  const unsupported=[...panel.querySelectorAll('[data-range]:disabled')];
  if(unsupported.length){const notice=document.createElement('p');notice.className='sc-history-notice';notice.textContent='Shorter greyed-out periods lack enough saved observations. This chart contains '+data.length+' dated points; disabled periods cannot show a truthful price line. Supported periods remain selectable.';panel.querySelector('.ranges').after(notice);}
  panel.querySelector('[data-sc-fit]').addEventListener('click',()=>choosePeriod('ALL'));
  for(const button of panel.querySelectorAll('[data-sc-mode]'))button.addEventListener('click',()=>{area=button.dataset.scMode==='area';panel.querySelectorAll('[data-sc-mode]').forEach(item=>item.setAttribute('aria-pressed',String(item===button)));requestDraw();});
  function niceStep(raw){const power=10**Math.floor(Math.log10(Math.max(raw,1e-12))),fraction=raw/power;return (fraction<=1?1:fraction<=2?2:fraction<=2.5?2.5:fraction<=5?5:10)*power;}
  function pill(context,text,x,y,background,foreground,maxWidth){
   context.font='11px Inter, Arial, sans-serif';let width=Math.min(maxWidth||Infinity,context.measureText(text).width+12);const fontSize=Math.max(8,Math.min(11,(width-10)/Math.max(1,text.length)*1.8));context.font=fontSize+'px Inter, Arial, sans-serif';context.fillStyle=background;context.fillRect(x,y-10,width,20);context.fillStyle=foreground;context.textAlign='left';context.textBaseline='middle';context.fillText(text,x+6,y,width-10);
  }
  function draw(){
   if(!view||!ctx)return;
   const w=size.w,h=size.h;ctx.clearRect(0,0,w,h);ctx.fillStyle='#ffffff';ctx.fillRect(0,0,w,h);over.clearRect(0,0,w,h);
   const visible=view.empty?[]:data.filter(point=>point.time>=view.from&&point.time<=view.to),low=visible.length?Math.min(...visible.map(point=>point.value)):last.value,high=visible.length?Math.max(...visible.map(point=>point.value)):last.value;
   const padding=Math.max((high-low)*.10,Math.abs(high)*.004,1e-9),minimum=low-padding,maximum=high+padding,step=niceStep((maximum-minimum)/9),bottom=h-30,top=16,left=5,right=w-Math.max(76,Math.min(126,format(maximum).length*6.6+12));
   const width=Math.max(1,right-left),height=Math.max(1,bottom-top),x=ms=>left+(ms-view.from)/Math.max(1,view.to-view.from)*width,y=value=>bottom-(value-minimum)/(maximum-minimum)*height;
   geometry={left,right,top,bottom,width,height,x,y,minimum,maximum};
   ctx.font='12px Inter, Arial, sans-serif';ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillStyle='#131722';
   for(let tick=Math.ceil(minimum/step)*step,i=0;tick<=maximum&&i<15;tick+=step,i++)ctx.fillText((tick!==0&&Math.abs(tick)<1e-7?tick.toExponential(2):Number(tick.toPrecision(12)).toLocaleString('en-US',{maximumFractionDigits:7})),right+12,y(tick),w-right-15);
   if(!view.empty){
    ctx.save();ctx.beginPath();ctx.rect(left,top,width,height);ctx.clip();
    if(previous&&previous.value>=minimum&&previous.value<=maximum){ctx.strokeStyle='#92969e';ctx.lineWidth=1;ctx.setLineDash([2,3]);ctx.beginPath();ctx.moveTo(left,y(previous.value));ctx.lineTo(right,y(previous.value));ctx.stroke();ctx.setLineDash([]);}
    if(visible.length){
     const line=new Path2D();data.forEach((point,index)=>{if(index===0)line.moveTo(x(point.time),y(point.value));else line.lineTo(x(point.time),y(point.value));});
     if(area){const fill=new Path2D(line);fill.lineTo(x(last.time),bottom);fill.lineTo(x(data[0].time),bottom);fill.closePath();const gradient=ctx.createLinearGradient(0,top,0,bottom);gradient.addColorStop(0,'rgba(8,153,129,.28)');gradient.addColorStop(1,'rgba(8,153,129,0)');ctx.fillStyle=gradient;ctx.fill(fill);}
     ctx.strokeStyle=TEAL;ctx.lineWidth=2;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke(line);
     if(last.time>=view.from&&last.time<=view.to){ctx.fillStyle=TEAL;ctx.beginPath();ctx.arc(x(last.time),y(last.value),3.8,0,Math.PI*2);ctx.fill();ctx.strokeStyle='rgba(8,153,129,.45)';ctx.lineWidth=1;ctx.beginPath();ctx.arc(x(last.time),y(last.value),10,0,Math.PI*2);ctx.stroke();}
    }
    ctx.restore();
    if(previous&&previous.value>=minimum&&previous.value<=maximum)pill(ctx,(title.includes('NAV')?'Prev NAV ':'Prev close ')+format(previous.value),right+2,y(previous.value),'#909090','#fff',w-right-4);
    if(last.time>=view.from&&last.time<=view.to)pill(ctx,format(last.value),right+2,y(last.value),TEAL,'#fff',w-right-4);
   }
   // Axis labels refer to actual saved dates, not fabricated market ticks.
   ctx.fillStyle='#131722';ctx.font='11px Inter, Arial, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';let usedRight=-Infinity;
   if(visible.length){const positions=[0,Math.floor((visible.length-1)/2),visible.length-1];for(const index of [...new Set(positions)]){const point=visible[index],label=new Date(point.time).toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'2-digit',timeZone:'UTC'}),labelWidth=ctx.measureText(label).width,position=Math.max(labelWidth/2+2,Math.min(right-labelWidth/2,x(point.time)));if(position-labelWidth/2>usedRight+10){ctx.fillText(label,position,h-12);usedRight=position+labelWidth/2;}}}
   drawHover();
  }
  function drawHover(){
   if(!over||!geometry)return;over.clearRect(0,0,size.w,size.h);if(hover<0||view.empty)return;
   const point=data[hover],g=geometry;if(point.time<view.from||point.time>view.to)return;const px=g.x(point.time),py=g.y(point.value);
   over.save();over.beginPath();over.rect(g.left,g.top,g.width,g.height);over.clip();over.strokeStyle='#9aa0aa';over.lineWidth=1;over.setLineDash([3,3]);over.beginPath();over.moveTo(px,g.top);over.lineTo(px,g.bottom);over.moveTo(g.left,py);over.lineTo(g.right,py);over.stroke();over.setLineDash([]);over.fillStyle=TEAL;over.beginPath();over.arc(px,py,4,0,Math.PI*2);over.fill();over.restore();
   pill(over,format(point.value),g.right+2,py,'#4b515d','#fff',size.w-g.right-4);pill(over,point.date,Math.max(0,Math.min(g.right-85,px-40)),size.h-13,'#4b515d','#fff',90);
  }
  function resized(){const box=host.getBoundingClientRect(),ratio=Math.min(3,Math.max(1,window.devicePixelRatio||1));size={w:Math.max(1,Math.round(box.width)),h:Math.max(1,Math.round(box.height))};for(const canvas of [base,overlay]){canvas.width=Math.round(size.w*ratio);canvas.height=Math.round(size.h*ratio);canvas.style.width=size.w+'px';canvas.style.height=size.h+'px';canvas.getContext('2d').setTransform(ratio,0,0,ratio,0,0);}requestDraw();}
  function local(event){const box=host.getBoundingClientRect();return {x:event.clientX-box.left,y:event.clientY-box.top};}
  function inspect(x){if(!geometry||view.empty)return;const target=view.from+(x-geometry.left)/geometry.width*(view.to-view.from);let lo=0,hi=data.length-1;while(lo<hi){const mid=Math.floor((lo+hi)/2);if(data[mid].time<target)lo=mid+1;else hi=mid;}hover=lo>0&&Math.abs(data[lo-1].time-target)<Math.abs(data[lo].time-target)?lo-1:lo;drawHover();}
  function changedView(from,to){const full=Math.max(DAY,last.time-data[0].time),span=Math.max(DAY/24,Math.min(full*2,to-from));from=Math.min(last.time-span*.1,Math.max(data[0].time-span*.25,from));view={from,to:from+span,empty:false};emptyLayer.hidden=true;hover=-1;panel.querySelectorAll('[data-range]').forEach(button=>button.setAttribute('aria-pressed','false'));state.textContent='Custom view · actual saved observations · not live';requestDraw();}
  function zoom(factor,anchor){if(!view||view.empty||!geometry)return;const fraction=Math.max(0,Math.min(1,(anchor-geometry.left)/geometry.width)),span=view.to-view.from,center=view.from+span*fraction,newSpan=span*factor;changedView(center-newSpan*fraction,center+newSpan*(1-fraction));}
  host.addEventListener('wheel',event=>{if(view.empty)return;event.preventDefault();zoom(Math.exp(Math.max(-1,Math.min(1,event.deltaY*.002))),local(event).x);},{passive:false});
  host.addEventListener('pointerdown',event=>{if(view.empty)return;const point=local(event);pointers.set(event.pointerId,point);host.setPointerCapture(event.pointerId);if(pointers.size===1)drag={x:point.x,from:view.from,to:view.to};if(pointers.size===2){const [a,b]=[...pointers.values()];pinch={distance:Math.hypot(a.x-b.x,a.y-b.y),from:view.from,to:view.to};drag=null;}});
  host.addEventListener('pointermove',event=>{const point=local(event);if(pointers.has(event.pointerId)){pointers.set(event.pointerId,point);if(pinch&&pointers.size===2){const [a,b]=[...pointers.values()],distance=Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)),span=(pinch.to-pinch.from)*pinch.distance/distance,center=(pinch.to+pinch.from)/2;changedView(center-span/2,center+span/2);}else if(drag&&geometry){const shift=(point.x-drag.x)/geometry.width*(drag.to-drag.from);changedView(drag.from-shift,drag.to-shift);}}else inspect(point.x);});
  function release(event){pointers.delete(event.pointerId);pinch=null;drag=null;}
  host.addEventListener('pointerup',release);host.addEventListener('pointercancel',release);host.addEventListener('pointerleave',()=>{if(!drag&&!pinch){hover=-1;drawHover();}});host.addEventListener('dblclick',()=>choosePeriod('ALL'));
  host.addEventListener('keydown',event=>{if(['ArrowLeft','ArrowRight','+','=','-','Home'].includes(event.key))event.preventDefault();if(event.key==='Home')choosePeriod('ALL');else if(['+','=','-'].includes(event.key))zoom(event.key==='-'?1.25:.8,size.w*.5);else if(event.key==='ArrowLeft'||event.key==='ArrowRight'){hover=Math.max(0,Math.min(data.length-1,(hover<0?data.length-1:hover)+(event.key==='ArrowLeft'?-1:1)));const point=data[hover];state.textContent=point.date+' · '+format(point.value)+' · actual saved observation';drawHover();}});
  render=draw;observer=new ResizeObserver(resized);observer.observe(host);resized();choosePeriod('ALL');panel.dataset.chartState='ready';panel.dataset.chartRuntime='scalar-native-canvas';
  window.addEventListener('pagehide',()=>{observer.disconnect();if(frame)cancelAnimationFrame(frame);if(panel.classList.contains('sc-expanded'))document.body.style.overflow=priorOverflow;},{once:true});
 }catch(error){unavailable('The saved chart could not be displayed safely. Your numerical fields remain available below.');console.error('Scalar Yield Chart:',error.message);}
 function requestDraw(){if(!frame)frame=requestAnimationFrame(()=>{frame=0;if(ctx)drawSafely();});}
 function drawSafely(){try{render();}catch(error){unavailable('Chart display unavailable; saved numerical values are unchanged.');console.error('Scalar Yield Chart:',error.message);}}
})();
