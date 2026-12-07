
(function(){
  var LIST=[['INR','Indian rupee'],['USD','US dollar'],['EUR','Euro'],['GBP','Pound sterling'],
            ['JPY','Japanese yen'],['AED','UAE dirham'],['AUD','Australian dollar'],
            ['CAD','Canadian dollar'],['CHF','Swiss franc'],['CNY','Chinese yuan'],
            ['SGD','Singapore dollar'],['HKD','Hong Kong dollar'],['ZAR','South African rand'],
            ['BRL','Brazilian real'],['SAR','Saudi riyal'],['BDT','Bangladeshi taka'],
            ['LKR','Sri Lankan rupee'],['NPR','Nepalese rupee'],['MYR','Malaysian ringgit'],
            ['IDR','Indonesian rupiah'],['KRW','South Korean won'],['MXN','Mexican peso'],
            ['TRY','Turkish lira'],['RUB','Russian ruble'],['NGN','Nigerian naira'],
            ['KES','Kenyan shilling'],['EGP','Egyptian pound'],['PKR','Pakistani rupee']];
  var CC2C={IN:'INR',US:'USD',GB:'GBP',EU:'EUR',DE:'EUR',FR:'EUR',ES:'EUR',IT:'EUR',NL:'EUR',
    IE:'EUR',PT:'EUR',AT:'EUR',BE:'EUR',FI:'EUR',GR:'EUR',JP:'JPY',AE:'AED',AU:'AUD',CA:'CAD',
    CH:'CHF',CN:'CNY',SG:'SGD',HK:'HKD',ZA:'ZAR',BR:'BRL',SA:'SAR',BD:'BDT',LK:'LKR',NP:'NPR',
    MY:'MYR',ID:'IDR',KR:'KRW',MX:'MXN',TR:'TRY',RU:'RUB',NG:'NGN',KE:'KES',EG:'EGP',PK:'PKR'};
  var KEY='sy_ccy', SRC='sy_ccy_src';
  function store(c,s){ try{ localStorage.setItem(KEY,c); if(s) localStorage.setItem(SRC,s); }catch(e){} }
  function read(){ try{ return localStorage.getItem(KEY); }catch(e){ return null; } }

  var sel=document.getElementById('syCcy');
  if(sel){
    sel.innerHTML=LIST.map(function(p){
      return '<option value="'+p[0]+'">'+p[0]+' · '+p[1]+'</option>'; }).join('');
    var saved=read();
    if(saved) sel.value=saved;
    sel.addEventListener('change',function(){ store(sel.value,'manual'); apply(sel.value); });
  }

  function apply(cur){
    if(!cur) return;
    // every calculator carries <select id="kc*CY"> plus a country <select id="kc*CC">
    var hit=0;
    document.querySelectorAll('select[id$="CY"]').forEach(function(s){
      if(s.value===cur) return;
      for(var i=0;i<s.options.length;i++){
        if(s.options[i].value===cur){ s.selectedIndex=i;
          s.dispatchEvent(new Event('change',{bubbles:true}));
          s.dispatchEvent(new Event('input',{bubbles:true})); hit++; break; }
      }
    });
    var note=document.getElementById('kcGeoNote');
    if(note && hit) note.textContent='showing '+cur+' — change it any time from the header';
  }

  function setBtn(cur,src){
    if(!sel) return;
    sel.value=cur;
    sel.title='Display currency: '+cur+(src==='geo'?' (from your location)':'');
  }

  function applyWhenReady(cur){
    apply(cur);
    [200,700,1500,3000].forEach(function(t){ setTimeout(function(){ apply(cur); },t); });
    window.addEventListener('load',function(){ apply(cur); });
    document.addEventListener('DOMContentLoaded',function(){ apply(cur); });
  }

  var saved=read();
  if(saved){ setBtn(saved,'manual'); applyWhenReady(saved); return; }

  // locate by time zone first (offline, instant), then by IP
  try{
    var tz=Intl.DateTimeFormat().resolvedOptions().timeZone||'';
    var guess={ 'Asia/Kolkata':'INR','Asia/Calcutta':'INR','Asia/Dubai':'AED','Asia/Tokyo':'JPY',
      'Asia/Singapore':'SGD','Asia/Hong_Kong':'HKD','Asia/Shanghai':'CNY','Asia/Seoul':'KRW',
      'Asia/Karachi':'PKR','Asia/Dhaka':'BDT','Asia/Colombo':'LKR','Asia/Kathmandu':'NPR',
      'Asia/Kuala_Lumpur':'MYR','Asia/Jakarta':'IDR','Europe/London':'GBP','Europe/Zurich':'CHF',
      'Europe/Istanbul':'TRY','Europe/Moscow':'RUB','America/New_York':'USD','America/Chicago':'USD',
      'America/Denver':'USD','America/Los_Angeles':'USD','America/Toronto':'CAD','America/Sao_Paulo':'BRL',
      'America/Mexico_City':'MXN','Australia/Sydney':'AUD','Australia/Melbourne':'AUD',
      'Africa/Johannesburg':'ZAR','Africa/Lagos':'NGN','Africa/Nairobi':'KES','Africa/Cairo':'EGP',
      'Asia/Riyadh':'SAR'}[tz];
    if(guess){ store(guess,'geo'); setBtn(guess,'geo'); applyWhenReady(guess); return; }
  }catch(e){}

  fetch('https://ipapi.co/country/',{cache:'no-store'})
    .then(function(r){ return r.text(); })
    .then(function(cc){
      cc=(cc||'').trim().toUpperCase();
      var cur=CC2C[cc]; if(!cur) return;
      if(read()) return;
      store(cur,'geo'); setBtn(cur,'geo'); applyWhenReady(cur);
      var note=document.getElementById('kcGeoNote');
      if(note) note.textContent='currency set to '+cur+' from your location — change it in the header';
    })
    .catch(function(){
      fetch('https://get.geojs.io/v1/ip/country.json',{cache:'no-store'})
        .then(function(r){ return r.json(); })
        .then(function(j){
          var cur=CC2C[(j.country||'').toUpperCase()]; if(!cur||read()) return;
          store(cur,'geo'); setBtn(cur,'geo'); applyWhenReady(cur);
        }).catch(function(){});
    });
})();
