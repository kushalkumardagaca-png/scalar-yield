
(function(){
  var b=document.getElementById('bg'), m=document.getElementById('ms');
  if(b&&m){b.addEventListener('click',function(){m.classList.toggle('on');});
    m.addEventListener('click',function(e){if(e.target.tagName==='A')m.classList.remove('on');});}
  function d(id){return document.getElementById(id);}
  function v(id){var e=d(id);return e?parseFloat(e.value)||0:0;}
  function f(n){try{return n.toLocaleString('en-IN',{maximumFractionDigits:0,minimumFractionDigits:0});}catch(e){return String(Math.round(n));}}
  var box=document.querySelector('[data-calc]');
  if(box){
    var mode=box.getAttribute('data-calc');
    function run(){
      var a=v('cA'),b2=v('cB'),c=v('cC'),o=d('cOut'),s=d('cSub');
      if(mode==='compound'){
        var i=c/12/100,n=b2*12;
        var fv=i>0?a*((Math.pow(1+i,n)-1)/i)*(1+i):a*n;
        if(o)o.textContent=f(fv);
        if(s)s.textContent=f(a*n)+' contributed over '+b2+' years';
      }else if(mode==='emi'){
        var r=c/12/100,m=b2*12;
        var pay=r>0?a*r*Math.pow(1+r,m)/(Math.pow(1+r,m)-1):(m>0?a/m:0);
        if(o)o.textContent=f(pay)+' / month';
        if(s)s.textContent='total paid '+f(pay*m)+' \u00b7 interest '+f(pay*m-a);
      }else{
        var pp=a,yy=b2,rr=c/100;
        if(o)o.textContent=f(pp*Math.pow(1+rr,yy));
        if(s)s.textContent=f(pp)+' put in over '+yy+' years';
      }
    }
    ['cA','cB','cC'].forEach(function(id){var e=d(id);if(e)e.addEventListener('input',run);});
    run();
  }
})();
