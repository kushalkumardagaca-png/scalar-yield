/* ============================================================================
   CALC — the arithmetic behind every desk.
   Pure functions, Indian digit grouping, nothing stored, nothing sent.
   ========================================================================== */
(function () {
  'use strict';

  /* ---------- formatting ---------- */
  var CUR = {
    INR: { s: '\u20B9', d: 0 }, USD: { s: '$', d: 0 }, EUR: { s: '\u20AC', d: 0 },
    GBP: { s: '\u00A3', d: 0 }, AED: { s: 'AED ', d: 0 }, SGD: { s: 'S$', d: 0 }
  };
  function inGroup(n) {
    var s = Math.round(Math.abs(n)).toString();
    if (s.length <= 3) return s;
    var last3 = s.slice(-3), rest = s.slice(0, -3);
    rest = rest.replace(/\B(?=(\d{2})+(?!\d))/g, ',');
    return rest + ',' + last3;
  }
  function money(n, cur) {
    if (!isFinite(n)) return '\u2014';
    var c = CUR[cur] || CUR.INR;
    var sign = n < 0 ? '\u2212' : '';
    var v = Math.abs(n);
    if (v >= 1e7) return sign + c.s + (v / 1e7).toFixed(v >= 1e8 ? 0 : 2) + ' crore';
    if (v >= 1e5) return sign + c.s + (v / 1e5).toFixed(v >= 1e6 ? 0 : 2) + ' lakh';
    return sign + c.s + inGroup(v);
  }
  function moneyExact(n, cur) {
    if (!isFinite(n)) return '\u2014';
    var c = CUR[cur] || CUR.INR;
    return (n < 0 ? '\u2212' : '') + c.s + inGroup(n);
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

  function runCard(card, state) {
    var fn = ECO[card.getAttribute('data-calc')];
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

  var ECO = {};

  /* a registry each page fills: data-calc="sip" → window.SYCalc.sip */
  var API = { F: F, money: money, moneyExact: moneyExact, pct: pct, num: num, CUR: CUR,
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
    if (curSel) curSel.addEventListener('change', function () { runCard(card, readState(card)); });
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

  /* formulas the pages print, kept here so each page can ask for its own */
  window.SYFormulas = {};
})();
