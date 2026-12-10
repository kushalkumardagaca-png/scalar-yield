/* ============================================================================
   HEADER SHEETS — the search sheet and the menu drawer behind the two round
   buttons in the standing header. One behaviour, on every page of the site.

   Nothing here is required to read a page: both buttons are wired from this
   file, so a reader with scripting off sees the same page as before and no
   dead control anywhere.

   Loaded last of all the scripts. If calc.js or atlas-desk.js published a
   site index on `window.SY_INDEX`, the search reads it too; otherwise the
   search reads the pages this site actually publishes.
   ========================================================================== */
(function () {
  'use strict';

  var d = document, w = window;

  /* ---------- the pages of this site, in one list ---------- */
  var DESKS = [
    ['/calculators/loan-emi/', 'Loan EMI', 'Borrow & repay'],
    ['/calculators/loan-affordability/', 'How much can I borrow', 'Borrow & repay'],
    ['/calculators/prepayment/', 'Prepayment', 'Borrow & repay'],
    ['/calculators/credit-card-payoff/', 'Credit-card payoff', 'Borrow & repay'],
    ['/calculators/budget-planner/', 'Budget 50/30/20', 'Budget & safety net'],
    ['/calculators/emergency-fund/', 'Emergency fund', 'Budget & safety net'],
    ['/calculators/savings-goal/', 'Savings goal', 'Budget & safety net'],
    ['/calculators/sip/', 'SIP', 'Save & invest'],
    ['/calculators/lump-sum/', 'Lump sum', 'Save & invest'],
    ['/calculators/interest-income/', 'Interest & FD income', 'Save & invest'],
    ['/calculators/retirement/', 'Retirement corpus', 'Plan future income'],
    ['/calculators/swp/', 'SWP', 'Plan future income'],
    ['/calculators/annuity/', 'Annuity', 'Plan future income'],
    ['/calculators/inflation/', 'Inflation & real return', 'Plan future income'],
    ['/calculators/country-rates/', 'World desk', 'Country reference'],
    ['/corporate-calculators/break-even/', 'Break-even', 'For corporates'],
    ['/corporate-calculators/burn-runway/', 'Burn and runway', 'For corporates'],
    ['/corporate-calculators/business-loan-emi/', 'Business loan EMI', 'For corporates'],
    ['/corporate-calculators/cagr/', 'CAGR', 'For corporates'],
    ['/corporate-calculators/inventory-eoq/', 'Inventory EOQ', 'For corporates'],
    ['/corporate-calculators/ltv-cac/', 'LTV to CAC', 'For corporates'],
    ['/corporate-calculators/markup-margin/', 'Markup and margin', 'For corporates'],
    ['/corporate-calculators/npv-irr/', 'NPV and IRR', 'For corporates'],
    ['/corporate-calculators/profit-margins/', 'Profit margins', 'For corporates'],
    ['/corporate-calculators/roce-roe-roa/', 'ROCE, ROE, ROA', 'For corporates'],
    ['/corporate-calculators/valuation/', 'Valuation', 'For corporates'],
    ['/corporate-calculators/formula-shelf/', 'Formula shelf', 'For corporates']
  ];

  var PAGES = [
    ['/', 'Home', 'Sections'],
    ['/news/', 'Daily News', 'Sections'],
    ['/articles/', 'Daily Articles', 'Sections'],
    ['/calculators/', 'Personal Calculator', 'Sections'],
    ['/commodities/', 'Commodities', 'Sections'],
    ['/instruments/', 'Instruments', 'Sections'],
    ['/money-atlas/', 'Money Atlas', 'Sections'],
    ['/corporate-calculators/', 'For Corporates', 'Sections'],
    ['/about/', 'About Us', 'The desk'],
    ['/contact/', 'Write to the desk', 'The desk'],
    ['/disclaimer/', 'Financial Disclaimer', 'The desk'],
    ['/privacy/', 'Privacy Policy', 'The desk'],
    ['/terms/', 'Terms & Conditions', 'The desk'],
    ['/sitemap/', 'Sitemap', 'The desk']
  ];

  var ATLAS = [
    ['/money-atlas/united-states/', 'United States'],
    ['/money-atlas/china/', 'China'],
    ['/money-atlas/germany/', 'Germany'],
    ['/money-atlas/japan/', 'Japan'],
    ['/money-atlas/united-kingdom/', 'United Kingdom'],
    ['/money-atlas/india/', 'India'],
    ['/money-atlas/france/', 'France'],
    ['/money-atlas/russia/', 'Russia'],
    ['/money-atlas/italy/', 'Italy'],
    ['/money-atlas/brazil/', 'Brazil']
  ];

  var INDEX = PAGES.concat(DESKS)
    .map(function (r) { return { href: r[0], label: r[1], group: r[2] }; })
    .concat(ATLAS.map(function (r) { return { href: r[0], label: r[1] + ' — Money Atlas', group: 'Money Atlas' }; }));

  function norm(s) {
    return String(s || '').toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }

  function search(q) {
    var n = norm(q);
    var pool = INDEX;
    if (Array.isArray(w.SY_INDEX) && w.SY_INDEX.length) { pool = w.SY_INDEX.concat(INDEX); }
    if (!n) { return pool.slice(0, 8); }
    var words = n.split(' ');
    var hits = pool.filter(function (r) {
      var hay = norm(r.label + ' ' + (r.group || '') + ' ' + r.href);
      return words.every(function (word) { return hay.indexOf(word) > -1; });
    });
    var seen = {}, out = [];
    hits.forEach(function (r) { if (!seen[r.href]) { seen[r.href] = 1; out.push(r); } });
    return out.slice(0, 12);
  }

  /* ---------- the sheet ---------- */
  var sheet = null, lastFocus = null, mode = '';

  function el(tag, cls, parent) {
    var e = d.createElement(tag);
    if (cls) { e.className = cls; }
    if (parent) { parent.appendChild(e); }
    return e;
  }

  function build() {
    if (sheet) { return sheet; }
    sheet = el('div', 'tb-sheet');
    sheet.id = 'tbSheet';
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-labelledby', 'tb-sheet-title');
    sheet.hidden = true;

    var scrim = el('div', 'tb-sheet-scrim', sheet);
    scrim.setAttribute('data-tb-close', '');

    var panel = el('div', 'tb-sheet-panel', sheet);
    var head = el('div', 'tb-sheet-head', panel);
    var ttl = el('h2', 'tb-sheet-title', head);
    ttl.id = 'tb-sheet-title';
    ttl.textContent = 'Search the site';
    var close = el('button', 'tb-sheet-x', head);
    close.type = 'button';
    close.setAttribute('data-tb-close', '');
    close.setAttribute('aria-label', 'Close');
    close.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';

    var body = el('div', 'tb-sheet-body', panel);

    var sPane = el('div', 'tb-sheet-search', body);
    var wrap = el('div', 'tb-sheet-field', sPane);
    var icon = el('span', 'tb-sheet-ico', wrap);
    icon.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m16.6 16.6 4 4"/></svg>';
    var input = el('input', 'tb-sheet-input', wrap);
    input.type = 'search';
    input.id = 'tb-sheet-input';
    input.autocomplete = 'off';
    input.spellcheck = false;
    input.placeholder = 'A calculator, a country, a policy page';
    input.setAttribute('aria-label', 'Search this site');
    var results = el('div', 'tb-sheet-results', sPane);
    results.setAttribute('role', 'listbox');
    results.setAttribute('aria-live', 'polite');
    var foot = el('p', 'tb-sheet-foot', sPane);
    foot.textContent = 'Esc closes this. Nothing you type here is stored or sent anywhere.';

    var mPane = el('div', 'tb-sheet-menu', body);

    sheet.addEventListener('click', function (e) {
      var t = e.target;
      if (t && t.closest && t.closest('[data-tb-close]')) { closeSheet(); }
    });
    input.addEventListener('input', function () { paintResults(input.value); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        var first = results.querySelector('a');
        if (first) { w.location.href = first.getAttribute('href'); }
      }
    });
    d.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sheet && !sheet.hidden) { closeSheet(); }
    });

    function paintResults(q) {
      results.innerHTML = '';
      var rows = search(q);
      if (!rows.length) {
        var p = el('p', 'tb-sheet-empty', results);
        p.textContent = 'Nothing matches that. Try “SIP”, “inflation”, “privacy” or a country name.';
        return;
      }
      rows.forEach(function (r) {
        var a = el('a', 'tb-sheet-row', results);
        a.href = r.href;
        var b = el('b', null, a);
        b.textContent = r.label;
        var s = el('span', null, a);
        s.textContent = r.group || '';
      });
    }

    function paintMenu() {
      if (mPane.childElementCount) { return; }
      var groups = {};
      PAGES.forEach(function (r) { (groups[r[2]] = groups[r[2]] || []).push(r); });
      Object.keys(groups).forEach(function (g) {
        var sec = el('section', 'tb-sheet-group', mPane);
        var h = el('h3', null, sec);
        h.textContent = g;
        var ul = el('ul', null, sec);
        groups[g].forEach(function (r) {
          var li = el('li', null, ul);
          var a = el('a', null, li);
          a.href = r[0];
          a.textContent = r[1];
        });
      });
      var sec = el('section', 'tb-sheet-group', mPane);
      var h = el('h3', null, sec);
      h.textContent = 'Money Atlas — ten economies in full';
      var ul = el('ul', 'tb-sheet-cols', sec);
      ATLAS.forEach(function (r) {
        var li = el('li', null, ul);
        var a = el('a', null, li);
        a.href = r[0];
        a.textContent = r[1];
      });
      var sec2 = el('section', 'tb-sheet-group', mPane);
      var h2 = el('h3', null, sec2);
      h2.textContent = 'Every calculator desk';
      var ul2 = el('ul', 'tb-sheet-cols', sec2);
      DESKS.forEach(function (r) {
        var li = el('li', null, ul2);
        var a = el('a', null, li);
        a.href = r[0];
        a.textContent = r[1];
      });
    }

    sheet.__paintMenu = paintMenu;
    sheet.__paintResults = paintResults;
    sheet.__input = input;
    d.body.appendChild(sheet);
    return sheet;
  }

  function setExpanded(which, open) {
    var s = d.getElementById('searchToggle'), m = d.getElementById('drawerToggle');
    if (s) {
      s.setAttribute('aria-controls', 'tbSheet');
      s.setAttribute('aria-expanded', open && which === 'search' ? 'true' : 'false');
    }
    if (m) {
      m.setAttribute('aria-controls', 'tbSheet');
      m.setAttribute('aria-expanded', open && which === 'menu' ? 'true' : 'false');
    }
  }

  function openSheet(which, trigger) {
    build();
    lastFocus = trigger || d.activeElement;
    mode = which;
    sheet.hidden = false;
    d.documentElement.classList.add('tb-sheet-open');
    var isSearch = which === 'search';
    sheet.querySelector('.tb-sheet-search').hidden = !isSearch;
    sheet.querySelector('.tb-sheet-menu').hidden = isSearch;
    sheet.querySelector('.tb-sheet-title').textContent = isSearch ? 'Search the site' : 'Every page on the site';
    if (isSearch) {
      sheet.__paintResults(sheet.__input.value);
      setTimeout(function () { try { sheet.__input.focus(); } catch (e) {} }, 40);
    } else {
      sheet.__paintMenu();
      setTimeout(function () {
        var a = sheet.querySelector('.tb-sheet-menu a');
        if (a) { try { a.focus(); } catch (e) {} }
      }, 40);
    }
    setExpanded(which, true);
  }

  function closeSheet() {
    if (!sheet || sheet.hidden) { return; }
    sheet.hidden = true;
    d.documentElement.classList.remove('tb-sheet-open');
    setExpanded('', false);
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus(); } catch (e) {} }
  }

  function wire() {
    var s = d.getElementById('searchToggle'), m = d.getElementById('drawerToggle');
    if (s) {
      s.addEventListener('click', function () {
        if (mode === 'search' && sheet && !sheet.hidden) { closeSheet(); } else { openSheet('search', s); }
      });
    }
    if (m) {
      m.addEventListener('click', function () {
        if (mode === 'menu' && sheet && !sheet.hidden) { closeSheet(); } else { openSheet('menu', m); }
      });
    }
  }

  if (d.readyState === 'loading') { d.addEventListener('DOMContentLoaded', wire); } else { wire(); }
})();
