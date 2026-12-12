/* ============================================================================
   CALC — the arithmetic behind every desk.
   Pure functions, Indian digit grouping, nothing stored, nothing sent.
   ========================================================================== */
(function () {
  'use strict';

  /* ---------- currencies of the world ----------
     code: [symbol, label, grouping]  ·  grouping: 'in' (lakh/crore) or 'west' (thousand/million)
     Nothing here is a live rate — every desk is a calculator in the reader's own money. */
  var CUR = {
    INR:['\u20B9','Indian rupee','in'], PKR:['\u20A8','Pakistani rupee','in'], NPR:['रू','Nepalese rupee','in'],
    BDT:['\u09F3','Bangladeshi taka','in'], LKR:['Rs','Sri Lankan rupee','in'], AFN:['\u060B','Afghan afghani','west'],
    BTN:['Nu.','Bhutanese ngultrum','in'], MVR:['Rf','Maldivian rufiyaa','west'],
    USD:['$','US dollar','west'], CAD:['C$','Canadian dollar','west'], MXN:['MX$','Mexican peso','west'],
    BRL:['R$','Brazilian real','west'], ARS:['AR$','Argentine peso','west'], CLP:['CLP$','Chilean peso','west'],
    COP:['COL$','Colombian peso','west'], PEN:['S/','Peruvian sol','west'], UYU:['$U','Uruguayan peso','west'],
    BOB:['Bs.','Bolivian boliviano','west'], PYG:['\u20B2','Paraguayan guaran\u00ED','west'], VES:['Bs.S','Venezuelan bol\u00EDvar','west'],
    EUR:['\u20AC','Euro','west'], GBP:['\u00A3','British pound','west'], CHF:['CHF','Swiss franc','west'],
    NOK:['kr','Norwegian krone','west'], SEK:['kr','Swedish krona','west'], DKK:['kr','Danish krone','west'],
    ISK:['kr','Icelandic kr\u00F3na','west'], PLN:['z\u0142','Polish z\u0142oty','west'], CZK:['K\u010D','Czech koruna','west'],
    HUF:['Ft','Hungarian forint','west'], RON:['lei','Romanian leu','west'], BGN:['лв','Bulgarian lev','west'],
    RSD:['дин','Serbian dinar','west'], HRK:['kn','Croatian kuna','west'], UAH:['\u20B4','Ukrainian hryvnia','west'],
    RUB:['\u20BD','Russian rouble','west'], TRY:['\u20BA','Turkish lira','west'], GEL:['\u20BE','Georgian lari','west'],
    AZN:['\u20BC','Azerbaijani manat','west'], AMD:['֏','Armenian dram','west'], BYN:['Br','Belarusian rouble','west'],
    ILS:['\u20AA','Israeli shekel','west'], AED:['AED','UAE dirham','west'], SAR:['SAR','Saudi riyal','west'],
    QAR:['QAR','Qatari riyal','west'], KWD:['KWD','Kuwaiti dinar','west'], BHD:['BHD','Bahraini dinar','west'],
    OMR:['OMR','Omani rial','west'], JOD:['JOD','Jordanian dinar','west'], LBP:['LBP','Lebanese pound','west'],
    IQD:['IQD','Iraqi dinar','west'], IRR:['\uFDFC','Iranian rial','west'], EGP:['E\u00A3','Egyptian pound','west'],
    MAD:['DH','Moroccan dirham','west'], DZD:['DA','Algerian dinar','west'], TND:['DT','Tunisian dinar','west'],
    KES:['KSh','Kenyan shilling','west'], NGN:['\u20A6','Nigerian naira','west'], GHS:['GH\u20B5','Ghanaian cedi','west'],
    ZAR:['R','South African rand','west'], TZS:['TSh','Tanzanian shilling','west'], UGX:['USh','Ugandan shilling','west'],
    ETB:['Br','Ethiopian birr','west'], XOF:['CFA','West African CFA franc','west'], ZMW:['ZK','Zambian kwacha','west'],
    CNY:['\u00A5','Chinese yuan','west'], JPY:['\u00A5','Japanese yen','west'], KRW:['\u20A9','South Korean won','west'],
    HKD:['HK$','Hong Kong dollar','west'], TWD:['NT$','New Taiwan dollar','west'], SGD:['S$','Singapore dollar','west'],
    MYR:['RM','Malaysian ringgit','west'], IDR:['Rp','Indonesian rupiah','west'], PHP:['\u20B1','Philippine peso','west'],
    THB:['\u0E3F','Thai baht','west'], VND:['\u20AB','Vietnamese \u0111\u1ED3ng','west'], KHR:['\u17DB','Cambodian riel','west'],
    MMK:['K','Myanmar kyat','west'], KZT:['\u20B8','Kazakhstani tenge','west'], UZS:['so\u02BCm','Uzbekistani som','west'],
    MNT:['\u20AE','Mongolian t\u00F6gr\u00F6g','west'], AUD:['A$','Australian dollar','west'], NZD:['NZ$','New Zealand dollar','west'],
    FJD:['FJ$','Fijian dollar','west']
  };
  var CUR_ORDER = ['INR','USD','EUR','GBP','AED','SGD','AUD','CAD','JPY','CNY','CHF','HKD','SAR','QAR','KWD',
    'OMR','BHD','MYR','THB','IDR','PHP','VND','KRW','TWD','PKR','BDT','LKR','NPR','MXN','BRL','ZAR','NGN',
    'KES','EGP','TRY','RUB','PLN','SEK','NOK','DKK','CZK','HUF','RON','ILS','ARS','CLP','COP','PEN'  ,'NZD'];

  function curOf(code) { return CUR[code] || CUR.INR; }
  function inGroup(n) {
    var s = Math.round(Math.abs(n)).toString();
    if (s.length <= 3) return s;
    var last3 = s.slice(-3), rest = s.slice(0, -3);
    rest = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ',');
    return rest + ',' + last3;
  }
  function westGroup(n) {
    return Math.round(Math.abs(n)).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }
  /* money, in the reader's own money: lakh/crore where that is how people count,
     thousand/million/billion everywhere else */
  function money(n, cur) {
    if (!isFinite(n)) return '\u2014';
    var c = curOf(cur);
    var sign = n < 0 ? '\u2212' : '';
    var v = Math.abs(n);
    if (c[2] === 'in') {
      if (v >= 1e7) return sign + c[0] + (v / 1e7).toFixed(v >= 1e8 ? 0 : 2) + ' crore';
      if (v >= 1e5) return sign + c[0] + (v / 1e5).toFixed(v >= 1e6 ? 0 : 2) + ' lakh';
      return sign + c[0] + inGroup(v);
    }
    if (v >= 1e9) return sign + c[0] + (v / 1e9).toFixed(v >= 1e10 ? 0 : 2) + ' billion';
    if (v >= 1e6) return sign + c[0] + (v / 1e6).toFixed(v >= 1e7 ? 0 : 2) + ' million';
    return sign + c[0] + westGroup(v);
  }
  function moneyExact(n, cur) {
    if (!isFinite(n)) return '\u2014';
    var c = curOf(cur);
    return (n < 0 ? '\u2212' : '') + c[0] + (c[2] === 'in' ? inGroup(n) : westGroup(n));
  }
  function pct(n, dp) { return (isFinite(n) ? n.toFixed(dp === undefined ? 2 : dp) : '\u2014') + '%'; }
  function num(n, dp) { return isFinite(n) ? n.toFixed(dp === undefined ? 2 : dp) : '\u2014'; }

  /* ---------- formulas ---------- */
  var F = {
    emi: function (P, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return P / n;
      return P * i * Math.pow(1 + i, n) / (Math.pow(1 + i, n) - 1);
    },
    maxLoan: function (emi, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return emi * n;
      return emi * (1 - Math.pow(1 + i, -n)) / i;
    },
    prepay: function (P, rate, years, extra) {
      var i = rate / 1200, base = F.emi(P, rate, years), pay = base + extra;
      var bal = P, months = 0, interest = 0;
      var baseInterest = base * years * 12 - P;
      while (bal > 0 && months < 1200) {
        var int = bal * i;
        interest += int;
        bal = bal + int - pay;
        months++;
        if (bal < 0) bal = 0;
      }
      return { months: months, interest: interest, saved: baseInterest - interest, baseMonths: years * 12 };
    },
    card: function (B, apr, pay) {
      var i = apr / 1200, bal = B, months = 0, interest = 0;
      if (pay <= bal * i) return { months: Infinity, interest: Infinity };
      while (bal > 0 && months < 1200) {
        var int = bal * i; interest += int; bal = bal + int - pay; months++;
      }
      return { months: months, interest: interest };
    },
    sip: function (m, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return m * n;
      return m * ((Math.pow(1 + i, n) - 1) / i) * (1 + i);
    },
    lump: function (P, rate, years) {
      var i = rate / 1200, n = years * 12;
      return P * Math.pow(1 + i, n);
    },
    interest: function (P, rate, years, freq) {
      var m = { monthly: 12, quarterly: 4, half: 2, yearly: 1, simple: 0 }[freq] || 4;
      if (!m) return P * (1 + rate * years / 100);
      return P * Math.pow(1 + rate / 100 / m, m * years);
    },
    retirement: function (age, retAge, exp, infl, preRet, postRet) {
      var yrs = Math.max(0, retAge - age);
      var expAtRet = exp * Math.pow(1 + infl / 100, yrs);
      var corpus = expAtRet * 12 * 25;                    /* the 4% rule */
      var i = preRet / 1200, n = yrs * 12;
      var sip = i > 0 ? corpus / (((Math.pow(1 + i, n) - 1) / i) * (1 + i)) : corpus / Math.max(1, n);
      return { corpus: corpus, sip: sip, years: yrs, expAtRet: expAtRet };
    },
    swp: function (corpus, w, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return corpus - w * n;
      return corpus * Math.pow(1 + i, n) - w * ((Math.pow(1 + i, n) - 1) / i);
    },
    annuity: function (corpus, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return corpus / n;
      return corpus * i / (1 - Math.pow(1 + i, -n));
    },
    inflation: function (c, rate, years) { return c * Math.pow(1 + rate / 100, years); },
    goal: function (target, rate, years) {
      var i = rate / 1200, n = years * 12;
      if (i <= 0) return target / n;
      return target * i / ((Math.pow(1 + i, n) - 1) * (1 + i));
    },
    breakeven: function (fixed, price, varc) { var cm = price - varc; return cm > 0 ? fixed / cm : Infinity; },
    margins: function (rev, cogs, opex, other) {
      var gp = rev - cogs, op = gp - opex, net = op + (other || 0);
      return { gp: gp, op: op, net: net, gm: rev ? gp / rev * 100 : 0, om: rev ? op / rev * 100 : 0, nm: rev ? net / rev * 100 : 0 };
    },
    markup: function (cost, markup) {
      var price = cost * (1 + markup / 100);
      return { price: price, margin: price ? (price - cost) / price * 100 : 0, profit: price - cost };
    },
    runway: function (cash, inflow, outflow) {
      var burn = outflow - inflow;
      return { burn: burn, months: burn > 0 ? cash / burn : Infinity,
               date: burn > 0 ? new Date(Date.now() + (cash / burn) * 30.44 * 864e5) : null };
    },
    eoq: function (D, O, H) { var q = Math.sqrt(2 * D * O / H); return { q: q, orders: q ? D / q : 0, cost: q ? (D / q) * O + (q / 2) * H : 0 }; },
    ltv: function (rev, gm, churn, cac) {
      var life = churn > 0 ? 1 / (churn / 100) : Infinity;
      var ltv = rev * (gm / 100) * life;
      return { ltv: ltv, ratio: cac > 0 ? ltv / cac : Infinity, payback: rev * (gm / 100) > 0 ? cac / (rev * (gm / 100) / 12) : Infinity };
    },
    npv: function (c0, rate, cfs) {
      var r = rate / 100, npv = -c0;
      for (var t = 0; t < cfs.length; t++) npv += cfs[t] / Math.pow(1 + r, t + 1);
      return npv;
    },
    irr: function (c0, cfs) {
      var lo = -0.99, hi = 3;
      function f(r) { var v = -c0; for (var t = 0; t < cfs.length; t++) v += cfs[t] / Math.pow(1 + r, t + 1); return v; }
      if (f(lo) * f(hi) > 0) return NaN;
      for (var k = 0; k < 200; k++) { var m = (lo + hi) / 2; if (f(m) > 0) lo = m; else hi = m; }
      return (lo + hi) / 2 * 100;
    },
    payback: function (c0, cfs) {
      var cum = 0;
      for (var t = 0; t < cfs.length; t++) {
        if (cum + cfs[t] >= c0) return t + (c0 - cum) / cfs[t];
        cum += cfs[t];
      }
      return Infinity;
    },
    cagr: function (b, e, years) { return years > 0 && b > 0 ? (Math.pow(e / b, 1 / years) - 1) * 100 : NaN; },
    ratios: function (ebit, cap, np, eq, assets) {
      return { roce: cap ? ebit / cap * 100 : NaN, roe: eq ? np / eq * 100 : NaN, roa: assets ? np / assets * 100 : NaN };
    },
    valuation: function (ebitda, mult, fcf, g, wacc) {
      var ev = ebitda * mult;
      var tv = wacc > g ? fcf * (1 + g / 100) / ((wacc - g) / 100) : NaN;
      return { ev: ev, tv: tv };
    }
  };

  /* ---------- wiring ---------- */
  var FMT = { money: money, moneyExact: moneyExact, pct: pct, num: num };

  function val(el) { var v = parseFloat(el.value); return isFinite(v) ? v : 0; }

  function paintLabels(card) {
    var cur = (card.querySelector('[data-cur]') || {}).value || 'INR';
    card.querySelectorAll('[data-in]').forEach(function (el) {
      var lab = card.querySelector('[data-for="' + el.getAttribute('data-in') + '"]');
      if (!lab) return;
      var v = val(el);
      if (el.getAttribute('data-fmt') === 'money') lab.textContent = money(v, cur);
      else if (el.getAttribute('data-suffix')) lab.textContent = el.value + el.getAttribute('data-suffix');
      else lab.textContent = el.value;
    });
  }

  function runCard(card, state) {
    var fn = ECO[card.getAttribute('data-calc')];
    paintLabels(card);
    if (!fn) return;
    var out = fn(state, card);
    card.querySelectorAll('[data-out]').forEach(function (el) {
      var k = el.getAttribute('data-out');
      if (!(k in out)) return;
      var v = out[k];
      el.innerHTML = typeof v === 'string' ? v : (FMT.money(v, state.cur));
    });
    card.querySelectorAll('[data-out-pct]').forEach(function (el) {
      var k = el.getAttribute('data-out-pct'); if (k in out) el.textContent = FMT.pct(out[k]);
    });
    card.querySelectorAll('[data-out-num]').forEach(function (el) {
      var k = el.getAttribute('data-out-num'); if (k in out) el.textContent = FMT.num(out[k], el.getAttribute('data-dp') || 1);
    });
    card.querySelectorAll('[data-bar]').forEach(function (el) {
      var k = el.getAttribute('data-bar'); var w = out[k];
      if (isFinite(w)) el.style.width = Math.max(0, Math.min(100, w)) + '%';
    });
  }



  /* ---------- teasers ----------
     A related-desk card shows the number that desk answers with its own defaults,
     so two cards never say the same thing. Computed once, in the reader's money,
     and repainted whenever the currency changes. */
  function paintTeasers() {
    var els = document.querySelectorAll('[data-teaser]');
    if (!els.length) return;
    var cur = 'INR';
    var sel = document.querySelector('[data-cur-sel]') || document.querySelector('[data-cur]');
    if (sel) cur = sel.value || 'INR';
    els.forEach(function (el) {
      var name = el.getAttribute('data-teaser');
      var fn = ECO[name];
      if (!fn) { el.textContent = '\u2014'; return; }
      try {
        var card = document.querySelector('[data-calc="' + name + '"]');
        var st = card ? readState(card) : (window.SY_DEFAULTS && window.SY_DEFAULTS[name]) || DEFAULTS[name] || { cur: cur };
        st = Object.assign({}, st, { cur: cur, __teaser: true });
        var out = fn(st, card || null);
        var keys = Object.keys(out || {}), v = null, loose = null;
        for (var i = 0; i < keys.length; i++) {
          var cand = out[keys[i]];
          if (typeof cand === 'string' && cand.indexOf('NaN') < 0 && cand !== '\u2014') { v = cand; break; }
          if (isFinite(cand) && cand !== 0) { v = cand; break; }
          if (loose === null && (isFinite(cand) || typeof cand === 'string')) loose = cand;
        }
        if (v === null) v = loose;
        var kind = el.getAttribute('data-teaser-kind') || 'money';
        if (typeof v === 'string') el.textContent = v;
        else if (v === null || !isFinite(v)) el.textContent = '\u2014';
        else if (kind === 'pct') el.textContent = pct(v);
        else if (kind === 'num') el.textContent = num(v, 1);
        else el.textContent = money(v, cur);
      } catch (e) { el.textContent = '\u2014'; }
    });
  }

  /* ---------- the reader's own money ----------
     Country is guessed from the IP once per visit, so the desks open in the money the
     reader actually spends. No cookie is set: the choice lives in memory only, so a
     fresh visit asks the network again. Choosing a currency by hand always wins. */
  var CURKEY = 'syCur', LOCK = false, CODES = Object.keys(CUR);

  function byCode(c) { return CODES.indexOf(c) >= 0 ? c : 'INR'; }

  /* browsers ship the market's currency in the locale; no network needed */
  function fromLocale() {
    try {
      var l = (navigator.languages && navigator.languages[0]) || navigator.language || '';
      var m = new Intl.Locale(l).maximize();
      var reg = new Intl.DisplayNames(['en'], { type: 'region' });
      return { cur: byCode(m.currency || 'INR'), region: reg.of(m.region) || m.region };
    } catch (e) { return { cur: 'INR', region: 'India' }; }
  }

  /* one small IP lookup, with a deadline; on any failure the locale answer stands */
  function askIP(cb) {
    var done = false;
    var finish = function (r) { if (!done) { done = true; cb(r); } };
    var t = setTimeout(function () { finish(null); }, 3500);
    var ctl = window.AbortController ? new AbortController() : null;
    if (ctl) setTimeout(function () { try { ctl.abort(); } catch (e) {} }, 3800);
    fetch('https://get.geojs.io/v1/ip/geo.json', ctl ? { signal: ctl.signal } : undefined)
      .then(function (r) { return r.json(); })
      .then(function (j) {
        clearTimeout(t);
        finish({ code: j.country_code || '', name: j.country || '' });
      })
      .catch(function () { clearTimeout(t); finish(null); });
  }

  var GEO = { code: '', country: '', source: 'locale' };

  function applyCur(cur, card) {
    var sel = card.querySelector('[data-cur]');
    if (!sel) return;
    sel.value = byCode(cur);
    runCard(card, readState(card));
  }
  function setAll(cur, opts) {
    opts = opts || {};
    document.querySelectorAll('[data-calc]').forEach(function (card) { applyCur(cur, card); });
    paintTeasers();
    if (opts.sticky) window.scrollTo({ top: opts.sticky, behavior: 'smooth' });
  }

  function paintGeo(cur, geo) {
    document.querySelectorAll('[data-geo-label]').forEach(function (el) {
      el.textContent = geo.country ? geo.country + ' \u00B7 ' + cur : cur;
    });
    document.querySelectorAll('[data-cur-sel]').forEach(function (sel) { sel.value = byCode(cur); });
  }

  function detect() {
    var loc = fromLocale();
    GEO = { code: '', country: loc.region, source: 'locale' };
    setAll(loc.cur);
    paintGeo(loc.cur, GEO);
    askIP(function (r) {
      if (!r) return;
      GEO = { code: r.code, country: r.name || loc.region, source: 'ip' };
      if (!LOCK) {
        var pick = COUNTRY_CUR[r.code];
        if (pick) { setAll(pick); paintGeo(pick, GEO); }
      }
    });
  }

  /* ISO country code -> the money people there actually use */
  var COUNTRY_CUR = {
    IN:'INR', PK:'PKR', NP:'NPR', BD:'BDT', LK:'LKR', AF:'AFN', BT:'BTN', MV:'MVR',
    US:'USD', CA:'CAD', MX:'MXN', BR:'BRL', AR:'ARS', CL:'CLP', CO:'COP', PE:'PEN', UY:'UYU', BO:'BOB', PY:'PYG', VE:'VES', EC:'USD', CR:'USD', PA:'USD', SV:'USD', GT:'USD',
    GB:'GBP', IE:'EUR', FR:'EUR', DE:'EUR', IT:'EUR', ES:'EUR', PT:'EUR', NL:'EUR', BE:'EUR', AT:'EUR', FI:'EUR', GR:'EUR', SK:'EUR', SI:'EUR', EE:'EUR', LV:'EUR', LT:'EUR', LU:'EUR', CY:'EUR', MT:'EUR', MC:'EUR', AD:'EUR', SM:'EUR', VA:'EUR', XK:'EUR',
    CH:'CHF', LI:'CHF', NO:'NOK', SE:'SEK', DK:'DKK', IS:'ISK', PL:'PLN', CZ:'CZK', HU:'HUF', RO:'RON', BG:'BGN', RS:'RSD', HR:'EUR', UA:'UAH', RU:'RUB', TR:'TRY', GE:'GEL', AZ:'AZN', AM:'AMD', BY:'BYN',
    IL:'ILS', AE:'AED', SA:'SAR', QA:'QAR', KW:'KWD', BH:'BHD', OM:'OMR', JO:'JOD', LB:'LBP', IQ:'IQD', IR:'IRR', EG:'EGP', MA:'MAD', DZ:'DZD', TN:'TND', LY:'LYD',
    KE:'KES', NG:'NGN', GH:'GHS', ZA:'ZAR', TZ:'TZS', UG:'UGX', ET:'ETB', SN:'XOF', CI:'XOF', ML:'XOF', BF:'XOF', NE:'XOF', TG:'XOF', BJ:'XOF', CM:'XOF', ZM:'ZMW', MU:'MUR', NG2:'NGN',
    CN:'CNY', JP:'JPY', KR:'KRW', HK:'HKD', TW:'TWD', SG:'SGD', MY:'MYR', ID:'IDR', PH:'PHP', TH:'THB', VN:'VND', KH:'KHR', MM:'MMK', KZ:'KZT', UZ:'UZS', MN:'MNT', BN:'SGD',
    AU:'AUD', NZ:'NZD', FJ:'FJD', PG:'PGK'
  };

  /* the hub-wide picker: one control, every desk on the page */
  function bindGlobalCur() {
    document.querySelectorAll('[data-cur-sel]').forEach(function (sel) {
      var name = sel.getAttribute('data-cur-sel') || 'Currency of every figure on this page';
      sel.setAttribute('aria-label', name);
      sel.addEventListener('change', function () {
        LOCK = true;
        setAll(sel.value);
        paintGeo(sel.value, GEO);
      });
    });
    document.querySelectorAll('[data-geo]').forEach(function (b) {
      b.addEventListener('click', function () {
        LOCK = true;
        var cur = (document.querySelector('[data-cur-sel]') || {}).value || 'INR';
        setAll(cur, { sticky: window.scrollY });
      });
    });
  }

  var ECO = {}, DEFAULTS = {};

  /* a registry each page fills: data-calc="sip" → window.SYCalc.sip */
  window.SYCur = { changed: function (v) { LOCK = true; paintGeo(v, GEO); },
    detect: function () { detect(); }, geo: function () { return GEO; }, apply: setAll };
  var API = { F: F, money: money, moneyExact: moneyExact, pct: pct, num: num, CUR: CUR,
    CUR_ORDER: CUR_ORDER, curOf: curOf, detect: detect, setAll: setAll, geo: function () { return GEO; },
    teasers: paintTeasers,
    def: function (name, fn) { ECO[name] = fn; },
    refreshAll: function () {
      document.querySelectorAll('[data-calc]').forEach(function (c) { runCard(c, readState(c)); });
    } };
  window.SYCalc = API;

  function readState(card) {
    var s = { cur: (card.querySelector('[data-cur]') || {}).value || 'INR' };
    card.querySelectorAll('[data-in]').forEach(function (el) {
      s[el.getAttribute('data-in')] = val(el);
    });
    return s;
  }

  /* mirror range ↔ number pairs, and recompute on any input */
  document.querySelectorAll('[data-calc]').forEach(function (card) {
    var name = card.getAttribute('data-calc');
    card.querySelectorAll('[data-in]').forEach(function (el) {
      var key = el.getAttribute('data-in');
      el.addEventListener('input', function () {
        var twin = card.querySelectorAll('[data-in="' + key + '"]');
        if (twin.length > 1) {
          twin.forEach(function (t) { if (t !== el) t.value = el.value; });
        }
        var lab = card.querySelector('[data-for="' + key + '"]');
        if (lab) lab.textContent = (el.getAttribute('data-fmt') === 'money') ? money(val(el), (card.querySelector('[data-cur]') || {}).value || 'INR') : (el.getAttribute('data-suffix') ? el.value + el.getAttribute('data-suffix') : el.value);
        runCard(card, readState(card));
      });
    });
    var curSel = card.querySelector('[data-cur]');
    if (curSel) curSel.addEventListener('change', function () {
      LOCK = true;
      if (window.SYCur) window.SYCur.changed(curSel.value);
      runCard(card, readState(card));
    });
    /* first paint, with the labels filled */
    card.querySelectorAll('[data-in]').forEach(function (el) {
      var lab = card.querySelector('[data-for="' + el.getAttribute('data-in') + '"]');
      if (lab) lab.textContent = (el.getAttribute('data-fmt') === 'money') ? money(val(el), (card.querySelector('[data-cur]') || {}).value || 'INR') : (el.getAttribute('data-suffix') ? el.value + el.getAttribute('data-suffix') : el.value);
    });
    if (name) runCard(card, readState(card));
  });

  /* copy a receipt */
  document.querySelectorAll('[data-copy-receipt]').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      var card = btn.closest('[data-calc]');
      var lines = [];
      card.querySelectorAll('.cl-row').forEach(function (r) {
        var s = r.querySelector('span'), b = r.querySelector('b');
        if (s && b) lines.push(s.textContent.trim() + ': ' + b.textContent.trim());
      });
      var f = card.querySelector('.cl-formula');
      if (f) lines.push('Formula: ' + f.textContent.replace(/^formula/i, '').trim());
      lines.push('Illustration only — education, not advice. scalaryield.com');
      if (navigator.clipboard) navigator.clipboard.writeText(lines.join('\n'));
      var old = btn.textContent; btn.textContent = 'copied';
      setTimeout(function () { btn.textContent = old; }, 1400);
    });
  });

  /* the whole calculator on a hub page is a link to its page */
  document.querySelectorAll('[data-open]').forEach(function (card) {
    card.addEventListener('click', function (e) {
      /* the controls, and the note beside the receipt, are for using the calculator */
      if (e.target.closest('a, button, input, select, label, summary, [data-nolink]')) return;
      var href = card.getAttribute('data-open');
      if (href) window.location.href = href;
    });
    card.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' || e.target.closest('input, select, button, a, [data-nolink]')) return;
      var href = card.getAttribute('data-open');
      if (href) window.location.href = href;
    });
  });

  /* on a hub the receipt is a real link, but the note beside it and the copy
     button belong to the calculator, so they never leave the page */
  document.querySelectorAll('a.cl-out').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (e.target.closest('[data-nolink], [data-copy-receipt]')) { e.preventDefault(); e.stopPropagation(); }
    });
  });

  bindGlobalCur();
  detect();
  document.querySelectorAll('[data-calc]').forEach(function (card) {
    DEFAULTS[card.getAttribute('data-calc')] = readState(card);
  });
  paintTeasers();

  /* formulas the pages print, kept here so each page can ask for its own */
  window.SYFormulas = {};
})();
