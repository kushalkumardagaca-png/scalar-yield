// Currency-driven physical quote units. Mass/volume conversions only; never infer density, tax or contract size.
const COMMODITY_UNITS=__COMMODITY_UNITS__;
const commodityTitles=new Map();
function commodityRestore(){for(const [el,title]of commodityTitles)if(el.isConnected)el.title=title;}
function commodityOwn(){return COMMODITY_UNITS[document.querySelector('.sy-data-body[data-id]')?.dataset.id]||null;}
function commodityMeasure(meta,code=state.currency){
 if(!meta||code===ORIGINAL)return null;let label=meta.basis,mass=1;
 const kg={'kg':1,'tonne':1000,'dry tonne':1000,'troy oz':.0311034768};
 if(meta.basis==='troy oz'){
  label=code==='USD'||code==='GBP'?'troy oz':meta.name==='Gold'?(code==='INR'?'10 g':'g'):meta.name==='Silver'?'kg':'g';
  mass=({'troy oz':.0311034768,'10 g':.01,'g':.001,'kg':1})[label]/kg[meta.basis];
 }else if(kg[meta.basis]){
  if(code==='USD'&&meta.basis==='kg'&&/^(Cotton|Coffee|Sugar)/.test(meta.name)){label='lb';mass=.45359237/kg[meta.basis];}
  else if(code==='USD'&&meta.name==='Cocoa'){label='tonne';mass=1000;}
  else if(code==='INR'&&meta.basis==='tonne'&&!/Coal|Iron ore|Aluminium|Copper|Lead|Nickel|Tin|Zinc|Phosphate|DAP|TSP|Urea|Potassium/.test(meta.name)){label='kg';mass=.001;}
  else if(code==='INR'&&/Aluminium|Copper|Lead|Nickel|Tin|Zinc/.test(meta.name)){label='kg';mass=.001;}
 }else if(meta.basis==='cubic m'&&code==='USD'){label='ft³';mass=.028316846592;}
 return {label,mass,price:mass*meta.scale,scale:meta.scale,unit:code+'/'+label,source:meta};
}
function commodityContext(el){const row=el?.closest?.('tr[data-id]'),tile=el?.closest?.('[data-rs-id]');if(row)return COMMODITY_UNITS[row.dataset.id]||null;if(tile)return COMMODITY_UNITS[tile.dataset.rsId]||null;return commodityOwn()||COMMODITY_UNITS[window.ScalarLaneDesign?.selected]||null;}
function commodityChart(payload){return COMMODITY_UNITS[payload.id]||commodityOwn()||Object.values(COMMODITY_UNITS).find(x=>x.name===payload.name)||null;}
function commodityInputFactor(code,source){
 const fx=convert(1,code),m=commodityMeasure(commodityOwn());if(fx===null)return null;
 if(!m)return fx;if(source.id==='ip-holding-quantity')return 1/m.mass;
 if(['ip-purchase-price','ip-valuation-price'].includes(source.id))return fx*m.price;
 return fx;
}
function commodityNumber(el){if(!el)return null;const own=sourceNodes(el).filter(n=>n.nodeType===3).map(n=>n.data).join('').trim();const n=numeric(own);return n!==null?n:numeric(el.dataset?.rawValue)??numeric(el.textContent);}
function commodityPresentation(seen){
 const own=commodityOwn(),m=commodityMeasure(own),fx=convert(1,'USD');if(fx===null)return;
 const price=(v,measure)=>fmt(v*fx*measure.price,state.currency),money=(v,measure)=>fmt(v*fx*measure.scale,state.currency);
 const quotes=window.ScalarCommodityTicker?.getQuotes?.()||{};
 const showPrice=(el,measure,v,suffix='')=>{if(el&&v!==null&&Number.isFinite(v))present(el,price(v,measure)+suffix,seen);};
 const label=(el,measure)=>{if(el){const text=el.textContent;present(el,text.replace(measure.source.unit,measure.unit).replace('Native quote unit','Display quote unit').replace('Quantity · '+measure.source.basis,'Quantity · '+measure.label),seen);}};
 for(const card of document.querySelectorAll('.rs-card[data-rs-id]')){const cm=commodityMeasure(COMMODITY_UNITS[card.dataset.rsId]);if(!cm)continue;const value=card.querySelector('.rs-value');showPrice(value,cm,commodityNumber(value));label(card.querySelector('.rs-pill-date,.rs-price small'),cm);const delta=card.querySelector('.rs-change'),raw=delta?.textContent.match(/^([+−-]?[\d,.]+)(.*)$/);if(raw)showPrice(delta,cm,numeric(raw[1]),raw[2]);const q=quotes[card.dataset.rsId];if(q&&!commodityTitles.has(card))commodityTitles.set(card,card.title);if(q)card.title=q.name+' · '+price(q.price,cm)+'/'+cm.label+' · saved '+q.asof+' · converted benchmark, not a local retail quote';}
 for(const row of document.querySelectorAll('#lane-rows tr[data-id]')){const cm=commodityMeasure(COMMODITY_UNITS[row.dataset.id]);if(!cm)continue;showPrice(row.cells[2],cm,commodityNumber(row.cells[2]),'/'+cm.label);showPrice(row.cells[5],cm,commodityNumber(row.cells[5]),'/'+cm.label);}
 const selected=commodityMeasure(COMMODITY_UNITS[window.ScalarLaneDesign?.selected]);
 for(const card of document.querySelectorAll('.fact,.lp-field-card')){const cm=card.classList.contains('lp-field-card')?selected:m;if(!cm)continue;const unitEl=card.querySelector('.cv-unit,small');if(!unitEl?.textContent.includes(cm.source.unit))continue;const el=card.querySelector('b[data-raw-value],:scope>strong');const n=numeric(card.getAttribute('data-raw-value')||el?.getAttribute('data-raw-value')||el?.textContent);showPrice(el,cm,n,'/'+cm.label);label(unitEl,cm);const caption=card.querySelector('.ip-exact-caption');if(caption&&n!==null)present(caption,'Value · '+price(n,cm)+'/'+cm.label,seen);}
 if(selected)label(document.querySelector('#lp-selected-id'),selected);
 const picker=document.querySelector('[data-home-commodity]');if(picker?.selectedOptions?.length){const meta=Object.values(COMMODITY_UNITS).find(x=>x.name===picker.selectedOptions[0].textContent),cm=commodityMeasure(meta);if(cm){showPrice(document.querySelector('[data-home-quote-price]'),cm,commodityNumber(document.querySelector('[data-home-quote-price]')));label(document.querySelector('[data-home-quote-unit]'),cm);}}
 if(!m)return;
 for(const [id,caption]of [['ip-holding-quantity','Quantity in '+m.label],['ip-purchase-price','Purchase price in '+m.unit],['ip-valuation-price','Valuation price in '+m.unit]]){const proxy=document.getElementById(id+'-display');if(proxy)proxy.setAttribute('aria-label',caption);}
 const quote=document.querySelector('.ip-quote-number');showPrice(quote,m,commodityNumber(quote),'/'+m.label);
 const change=document.querySelector('.ip-quote-change'),raw=change&&sourceNodes(change).filter(n=>n.nodeType===3).map(n=>n.data).join('').match(/^([+−-]?[\d,.]+)(.*)$/);if(raw)showPrice(change,m,numeric(raw[1]),raw[2]);
 for(const el of document.querySelectorAll('.ip-quote-unit,.ip-identity>span,.ip-workshop label>span'))label(el,m);
 const min=document.querySelector('#ip-axis-min'),max=document.querySelector('#ip-axis-max');showPrice(min,m,commodityNumber(min));if(max){const n=numeric(max.textContent.split(' ')[0]);showPrice(max,m,n,'/'+m.label);}
 const h=window.ScalarInstrumentDraft?.holdings;if(h){
  const q=h.quantity/m.mass,qs=new Intl.NumberFormat('en',{maximumFractionDigits:6}).format(q)+' '+m.label;
  for(const [id,value]of [['ip-invested',h.invested],['ip-holding-value',h.value],['ip-profit',h.profit]]){const el=document.getElementById(id);if(el){present(el,money(value,m),seen);}}
  const rows=[['Purchase cost',qs+' × '+price(h.purchasePrice,m),money(h.invested,m)],['Present value',qs+' × '+price(h.valuationPrice,m),money(h.value,m)],['Profit / loss',money(h.value,m)+' − '+money(h.invested,m),money(h.profit,m)]];
  document.querySelectorAll('#ip-holding-equations>p').forEach((el,i)=>{if(rows[i])present(el,rows[i][0]+' · '+rows[i][1]+' = '+rows[i][2],seen);});
  const basis=document.querySelector('#ip-value-basis');if(basis)present(basis,qs+' × '+price(h.valuationPrice,m)+'/'+m.label,seen);
  let cfg;try{cfg=JSON.parse(document.querySelector('#instrument-folio-config').textContent);}catch(_){}
  const note=document.querySelector('#ip-valuation-note');if(note&&cfg)present(note,'Retained observation: '+price(cfg.saved,m)+'/'+m.label+' · not a live quote. Enter your cost in the displayed price unit. Values exclude local taxes and fees.',seen);
 }
 const panel=document.querySelector('.ip-quote,.lp-register');if(panel&&!panel.querySelector('[data-commodity-measure-note]')){const note=document.createElement('p');note.dataset.commodityMeasureNote='';note.className='sy-pricing-basis';note.textContent='Display units follow currency-based defaults, not detected residence. Only exact mass/volume conversions are applied; grade, density, energy content, taxes and retail premia are not inferred.';panel.append(note);}
}
