/* Independent, local-only illustration of the tariff already printed on the page. */
(function(){'use strict';
const palette=['#f1dcc0','#ddb386','#c58a58','#a66035','#874322','#69331f','#4c281b'];
function calculate(amount,bands){
 const rows=bands.map(b=>{const portion=Math.max(0,Math.min(amount,b.upper===null?amount:b.upper)-b.lower);return {portion,tax:Math.round((portion*b.rate/100+Number.EPSILON)*100)/100,rate:b.rate,label:b.label};});
 const tax=Math.round(rows.reduce((s,r)=>s+r.tax,0)*100)/100;
 return {rows,tax,effective:amount>0?tax/amount*100:0};
}
function boot(root){
 const config=JSON.parse(root.dataset.taxExample),form=root.querySelector('form'),input=form.elements.amount,error=root.querySelector('#cx-tax-error'),results=root.querySelector('.cx-tax-results'),summary=root.querySelector('.cx-tax-summary'),lines=root.querySelector('.cx-tax-lines');
 form.hidden=false;root.querySelector('.cx-js-fallback').hidden=true;
 const currency=new Intl.NumberFormat(config.currency==='INR'?'en-IN':'en-GB',{style:'currency',currency:config.currency,minimumFractionDigits:2,maximumFractionDigits:2});
 const money=n=>currency.format(n);const make=(tag,txt)=>{const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;return n;};
 function render(){
  const amount=input.valueAsNumber;
  if(input.value.trim()===''||!Number.isFinite(amount)||amount<0||amount>1e12){error.textContent='Enter a taxable annual amount between 0 and 1,000,000,000,000.';input.setAttribute('aria-invalid','true');results.hidden=true;return false;}
  error.textContent='';input.removeAttribute('aria-invalid');const data=calculate(amount,config.bands);summary.replaceChildren();lines.replaceChildren();
  [['Income tax · displayed bands only',money(data.tax)],['Effective rate · taxable income',data.effective.toFixed(2)+'%']].forEach(([label,value])=>{const block=make('div');block.append(make('small',label),make('b',value));summary.append(block);});
  data.rows.forEach((r,i)=>{const row=make('div');row.className='cx-tax-line'+(r.portion===0?' is-unused':'');row.style.setProperty('--band',palette[i%palette.length]);const swatch=make('i');swatch.setAttribute('aria-hidden','true');const detail=make('div');detail.append(make('b',r.label+' · '+r.rate+'%'),make('small',r.portion>0?money(r.portion)+' × '+r.rate+'%':'No taxable income in this band'));row.append(swatch,detail,make('b',money(r.tax)));lines.append(row);});
  results.hidden=false;return true;
 }
 form.noValidate=true;form.addEventListener('submit',e=>{e.preventDefault();render();});input.addEventListener('input',render);root.querySelector('[data-tax-reset]').addEventListener('click',()=>{input.value=String(config.sample);render();input.focus();});render();
}
function start(){document.querySelectorAll('[data-tax-example]').forEach(boot);}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
