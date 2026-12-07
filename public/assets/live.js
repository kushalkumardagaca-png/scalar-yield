
(function(){
  var el=document.getElementById('syCounters'); if(!el) return;
  function fmt(n){
    if(typeof n==='string' && /[,\s]/.test(n)) return n;      // already formatted (Indian grouping)
    try{ return Number(n).toLocaleString('en-IN'); }catch(e){ return String(n); }
  }
  function paint(d){
    var map={syInstruments:'instruments',syPages:'pages',syEconomies:'economies',
             syClasses:'classes',syCalcs:'calculators',syCommodities:'commodities',
             syPlanned:'planned',syUpdated:'updated'};
    for(var id in map){
      var node=document.getElementById(id); if(!node) continue;
      var v=d[map[id]]; if(v===undefined) continue;
      node.textContent = (id==='syUpdated') ? v : fmt(v);
    }
    el.setAttribute('data-live','1');
  }
  fetch('/data/counters.json?t='+Date.now(),{cache:'no-store'})
    .then(function(r){return r.json()}).then(paint).catch(function(){});
  setInterval(function(){
    fetch('/data/counters.json?t='+Date.now(),{cache:'no-store'})
      .then(function(r){return r.json()}).then(paint).catch(function(){});
  },300000);
})();
