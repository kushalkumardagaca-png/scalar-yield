/* Category lessons are hypothetical exercises, never replacements for source data. */
(()=>{'use strict';
const number=n=>new Intl.NumberFormat('en-IN',{maximumFractionDigits:2}).format(n);
function solve(model,p,r,t){
 let value,a,b,kind='cu',ratio=0,equation;
 const n=number;
 switch(model){
 case 'votes':{const held=p*r;if(held>t)throw Error('Votes held cannot exceed the assumed total outstanding votes.');value=held/t*100;a=held;b=t-held;kind='percent';ratio=value;equation=`(${n(p)} × ${n(r)}) ÷ ${n(t)} × 100`;break;}
 case 'cost':a=p*r;b=t;value=a+b;ratio=value?100*b/value:0;equation=`${n(p)} × ${n(r)} + ${n(t)}`;break;
 case 'preferred':a=p*r/100;b=t;value=a/b*100;kind='percent';ratio=value;equation=`(${n(p)} × ${n(r)}%) ÷ ${n(t)} × 100`;break;
 case 'receipt':a=p;b=r;value=p*r*t;ratio=t/(1+t)*100;equation=`${n(p)} × ${n(r)} × ${n(t)}`;break;
 case 'warrant':a=Math.max(p-r,0);b=t;value=a*t;ratio=p?100*a/p:0;equation=`max(${n(p)} − ${n(r)}, 0) × ${n(t)}`;break;
 case 'unit':a=p;b=r+t;value=a+b;ratio=value?100*b/value:0;equation=`${n(p)} + ${n(r)} + ${n(t)}`;break;
 case 'dilution':a=p*r;b=t*r;value=a+b;ratio=value?100*b/value:0;equation=`(${n(p)} + ${n(t)}) × ${n(r)}`;break;
 case 'reference':case 'premium':a=p*t;b=r*t;value=(p/r-1)*100;kind='percent';ratio=Math.abs(value);equation=`(${n(p)} ÷ ${n(r)} − 1) × 100`;break;
 case 'leverage':value=p*(1+2*r/100)*(1+2*t/100);a=p*(1+r/100)*(1+t/100);b=value-p;ratio=100*Math.abs(b)/p;equation=`${n(p)} × (1 + 2 × ${n(r)}%) × (1 + 2 × ${n(t)}%)`;break;
 case 'growth':value=p*Math.pow(1+r/100,t);a=p;b=value-p;kind='inr';ratio=value?100*b/value:0;equation=`₹${n(p)} × (1 + ${n(r)}%)^${n(t)}`;break;
 case 'distribution':if(r>p)throw Error('Payout per unit cannot exceed the assumed pre-payout NAV.');a=p*t;b=r*t;value=(p-r)*t;kind='inr';ratio=a?100*b/a:0;equation=`(₹${n(p)} − ₹${n(r)}) × ${n(t)}`;break;
 case 'fee':a=p*(1+r/100);b=p*t/100;value=a-b;kind='inr';ratio=a?100*b/a:0;equation=`₹${n(p)} × [1 + (${n(r)}% − ${n(t)}%)]`;break;
 case 'reconcile':if(r>p)throw Error('Distribution cannot exceed the assumed NAV before payout.');a=(p-r)*t;b=r*t;value=a+b;kind='inr';ratio=value?100*b/value:0;equation=`(₹${n(p)} − ₹${n(r)}) × ${n(t)} + ₹${n(r)} × ${n(t)}`;break;
 case 'recovery':a=p*(1-r/100);value=a*(1+t/100);b=value-p;kind='inr';ratio=100*Math.abs(b)/p;equation=`₹${n(p)} × (1 − ${n(r)}%) × (1 + ${n(t)}%)`;break;
 case 'allocation':if(r+t>100)throw Error('Non-overlapping allocations A and B must add up to 100% or less.');a=p*r/100;b=p*t/100;value=p-a-b;kind='inr';ratio=100-r-t;equation=`₹${n(p)} × [1 − (${n(r)}% + ${n(t)}%)]`;break;
 case 'fx':a=p*r;b=a*t/100;value=a-b;kind='quote';ratio=t;equation=`${n(p)} × ${n(r)} × (1 − ${n(t)}%)`;break;
 case 'landed':a=p*r;b=p*t;value=a+b;ratio=value?100*b/value:0;equation=`${n(p)} × (${n(r)} + ${n(t)})`;break;
 default:throw Error('Unrecognised teaching model.');
 }
 if(![value,a,b].every(Number.isFinite))throw Error('Choose finite inputs within the stated ranges.');
 return {value,a,b,kind,ratio:Math.max(0,Math.min(100,ratio)),equation};
}
function init(config){
 const $=s=>document.querySelector(s),buttons=[...document.querySelectorAll('[data-lens]')];
 buttons.forEach(button=>button.addEventListener('click',()=>{const item=config.lenses[button.dataset.lens];$('#lp-dial-label').textContent=item[0];$('#lp-dial-title').textContent=item[1];$('#lp-dial-description').textContent=item[2];buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===button)))}));
 const ids=['lp-principal','lp-rate','lp-years'],inputs=ids.map(id=>document.getElementById(id));
 const format=(n,kind,compact=false)=>{const abs=Math.abs(n),s=compact&&abs>=1000000?new Intl.NumberFormat('en-IN',{notation:'compact',maximumFractionDigits:2}).format(n):number(n);return kind==='inr'?'₹'+s:kind==='percent'?s+'%':kind==='cu'?s+' CU':s};
 function calculate(){
  try{
   const values=inputs.map((input,i)=>{const v=Number(input.value),[min,max]=config.inputs[i];if(!input.value||!Number.isFinite(v)||v<min||v>max){input.setAttribute('aria-invalid','true');throw Error('Enter '+min+' to '+max+' for '+config.labels?.[i]+'.')}input.removeAttribute('aria-invalid');return v});
   const [p,r,t]=values;$('#lp-rate-label').textContent=number(r);$('#lp-years-label').textContent=number(t);
   const result=solve(config.model,...values);
   $('#lp-future').textContent=format(result.value,result.kind,true);$('#lp-future').title=format(result.value,result.kind);
   const subkind=config.model==='votes'||config.model==='receipt'||config.model==='warrant'?'number':result.kind==='percent'?'cu':result.kind;
   $('#lp-start').textContent=format(result.a,subkind);$('#lp-earned').textContent=format(result.b,subkind);
   $('#lp-result-arc').setAttribute('stroke-dasharray',result.ratio.toFixed(2)+' 100');
   const strong=document.createElement('b');strong.textContent=format(result.value,result.kind);$('#lp-equation').replaceChildren(document.createTextNode(result.equation+' = '),strong);
   window.ScalarLaneLearning.last={model:config.model,inputs:values,...result};document.documentElement.dataset.laneLearningReady='true';
  }catch(error){$('#lp-future').textContent='—';$('#lp-start').textContent='—';$('#lp-earned').textContent='—';$('#lp-result-arc').setAttribute('stroke-dasharray','0 100');$('#lp-equation').textContent=error.message;document.documentElement.dataset.laneLearningReady='invalid';window.ScalarLaneLearning.last=null;}
 }
 inputs.forEach(input=>input.addEventListener('input',calculate));calculate();
}
window.ScalarLaneLearning={solve,init,last:null};
})();
