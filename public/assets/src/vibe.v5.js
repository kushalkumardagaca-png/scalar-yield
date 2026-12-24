/* ============================================================================
   VIBE — the look-and-motion layer. Decoration and feedback only:
   no text, figure, link, form or formula on the page is changed by this file.
   ========================================================================== */
(function () {
  'use strict';
  var d = document, w = window, H = d.documentElement;
  var reduce = w.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = w.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  function all(s, r) { return [].slice.call((r || d).querySelectorAll(s)); }

  setTimeout(function () { H.classList.add('vb-ready'); }, 500);   /* transitions switch on once the page is standing */

  /* ---------- currency glyphs drifting behind the page ---------- */
  var g = d.createElement('div');
  g.className = 'vb-glyphs';
  g.setAttribute('aria-hidden', 'true');
  g.innerHTML = '<span style="left:3%;top:18%">\u20B9</span><span style="left:93%;top:22%">$</span><span style="left:6%;top:66%">\u20AC</span>' +
                '<span style="left:91%;top:76%">\u00A3</span><span style="left:48%;top:9%">\u00A5</span>';
  d.body.insertBefore(g, d.body.firstChild);

  /* ---------- the round-button dock on the right edge ---------- */
  function ico(p) { return '<svg viewBox="0 0 24 24" aria-hidden="true">' + p + '</svg>'; }
  var dock = d.createElement('nav');
  dock.className = 'vb-dock';
  dock.setAttribute('aria-label', 'Quick actions');
  dock.innerHTML =
    '<a href="/" aria-label="Home" data-tip="Home">' + ico('<path d="M3.5 11 12 4l8.5 7"/><path d="M5.5 9.5V20h13V9.5"/>') + '</a>' +
    '<a href="/calculators/" aria-label="Calculators" data-tip="Calculators">' + ico('<rect height="17" rx="2" width="13" x="5.5" y="3.5"/><path d="M9 7.5h6"/><path d="M9 11.5h.01M12 11.5h.01M15 11.5h.01M9 15h.01M12 15h.01M15 15h.01"/>') + '</a>' +
    '<a href="/contact/" aria-label="Contact" data-tip="Contact">' + ico('<path d="M4 5h16v12H8l-4 4Z"/><path d="M7 9h10M7 13h7"/>') + '</a>' +
    '<button type="button" aria-label="Share this page" data-tip="Share">' + ico('<circle cx="18" cy="5" r="2.6"/><circle cx="6" cy="12" r="2.6"/><circle cx="18" cy="19" r="2.6"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>') + '</button>' +
    '<button type="button" class="vb-top" aria-label="Back to top" data-tip="Back to top">' + ico('<path d="M12 19V5M5 12l7-7 7 7"/>') + '</button>';
  d.body.appendChild(dock);
  var btn = dock.querySelectorAll('button');
  btn[0].addEventListener('click', function () {
    var b = btn[0];
    if (navigator.share) { navigator.share({ title: d.title, url: location.href }).catch(function () {}); return; }
    if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(function () {
      b.setAttribute('data-tip', 'Link copied');
      b.classList.add('say');
      setTimeout(function () { b.classList.remove('say'); b.setAttribute('data-tip', 'Share'); }, 1500);
    }).catch(function () {});
  });
  btn[1].addEventListener('click', function () { w.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });

  /* ---------- the two menu rows: on small screens each one swipes by itself ---------- */
  if (!d.querySelector('.kd-nav a[aria-current], .kd-nav a.on, .kd-nav a.active'))
    all('.kd-nav a').forEach(function (a) { if (a.pathname === location.pathname) a.setAttribute('aria-current', 'page'); });
  all('.kd-nav .kd-r1, .kd-nav .kd-r2').forEach(function (row) {
    function edges() {
      var x = row.scrollLeft, max = row.scrollWidth - row.clientWidth;
      row.classList.toggle('vb-more-l', x > 3);
      row.classList.toggle('vb-more-r', x < max - 3);
    }
    function settle() {
      var cur = row.querySelector('a[aria-current], a.on, a.active');
      if (cur && row.scrollWidth > row.clientWidth) {   /* open with the current page's tab in view */
        var a = row.getBoundingClientRect(), b = cur.getBoundingClientRect();
        row.scrollLeft += b.left - a.left - (a.width - b.width) / 2;
      }
      edges();
    }
    row.addEventListener('scroll', edges, { passive: true });
    w.addEventListener('resize', edges, { passive: true });
    settle();
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(edges);
  });

  /* ---------- scroll state: compact header, dock arrow ---------- */
  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = w.scrollY;
    H.classList.toggle('vb-scrolled', y > 24);
    H.classList.toggle('vb-deep', y > 620);
  }
  w.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* ---------- sliders: the travelled part of the track fills in ---------- */
  function fill(r) {
    var lo = +r.min || 0, hi = r.max === '' ? 100 : +r.max;
    r.style.setProperty('--vb-p', (hi > lo ? Math.max(0, Math.min(100, (r.value - lo) / (hi - lo) * 100)) : 0) + '%');
  }
  function fillAll() { all('.cl input[type=range]').forEach(fill); }
  if (d.querySelector('.cl input[type=range]')) {
    fillAll();
    ['input', 'change'].forEach(function (ev) {
      d.addEventListener(ev, function (e) { if (e.target.closest && e.target.closest('.cl, .cl-curbar')) requestAnimationFrame(fillAll); });
    });
    setTimeout(fillAll, 800);
  }

  if (reduce || !('IntersectionObserver' in w)) { H.classList.add('vb-still'); return; }

  /* ---------- whatever is on the first screen is simply there; reveals start below it ---------- */
  var first = all('.rv').filter(function (el) { return el.getBoundingClientRect().top < w.innerHeight + 40; });
  first.forEach(function (el) { el.classList.add('vb-now', 'in'); });
  setTimeout(function () { first.forEach(function (el) { el.classList.remove('vb-now'); }); }, 1200);

  /* ---------- a receipt figure gives a small beat when it changes ---------- */
  if ('MutationObserver' in w) {
    var mo = new MutationObserver(function (ms) {
      ms.forEach(function (m) {
        var el = m.target.nodeType === 3 ? m.target.parentElement : m.target;
        var row = el && el.closest('.cl-row');
        if (!row || row._vb) return;
        row._vb = 1;
        row.classList.remove('vb-beat');
        requestAnimationFrame(function () { row.classList.add('vb-beat'); });
        setTimeout(function () { row._vb = 0; }, 160);
      });
    });
    setTimeout(function () {
      all('.cl-out').forEach(function (o) { mo.observe(o, { childList: true, characterData: true, subtree: true }); });
    }, 2600);
  }

  /* ---------- things that arrive: stamps land, tiles deal in, numerals rise ---------- */
  var arrive = all('.cl, .at-card, .dk-plate, .cp-figs, .cp-pull, .cl-plate, .cl-dx, .ct-heading, .ct-searchbar, .lg-quote, .dk-note, .cl-kn, .kb-step, .at-region, .cp-rules > div, .dk-col, .site-footer .fd-soc a');
  var io = new IntersectionObserver(function (es) {
    var n = 0;
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      e.target.style.setProperty('--vb-d', Math.min(n++, 7) * 70 + 'ms');
      e.target.classList.add('vb-go');
      setTimeout(function () { e.target.classList.remove('vb-wait', 'vb-go'); }, 1500);
    });
  }, { rootMargin: '0px 0px -6% 0px', threshold: 0.04 });
  arrive.forEach(function (el) {
    if (el.getBoundingClientRect().top < w.innerHeight) return;   /* already on screen: leave it be */
    el.classList.add('vb-wait');
    io.observe(el);
  });

  /* ---------- headline figures count up, then the original text is put back ---------- */
  function count(el) {
    var node = null;
    for (var c = el.firstChild; c; c = c.nextSibling) if (c.nodeType === 3 && /\d/.test(c.nodeValue)) { node = c; break; }
    if (!node) return;
    var raw = node.nodeValue, m = raw.match(/^(\D*)(\d[\d,]*)(\.\d+)?(.*)$/);
    if (!m || /\d/.test(m[4])) return;
    var target = parseFloat(m[2].replace(/,/g, '') + (m[3] || '')), dec = m[3] ? m[3].length - 1 : 0, comma = m[2].indexOf(',') > -1, a = null;
    el.style.minWidth = el.getBoundingClientRect().width + 'px';
    (function step(ts) {
      if (ts && a === null) a = ts;
      var p = ts ? Math.min(1, (ts - a) / 1100) : 0, v = target * (1 - Math.pow(1 - p, 4));
      if (p >= 1) { node.nodeValue = raw; el.style.minWidth = ''; return; }
      node.nodeValue = m[1] + (comma ? Math.round(v).toLocaleString('en-US') : v.toFixed(dec)) + m[4];
      requestAnimationFrame(step);
    })(0);
  }
  var figs = all('.cp-fig > b, .kp-num, .ct-count-number');
  if (figs.length) {
    var fo = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { fo.unobserve(e.target); count(e.target); } });
    }, { threshold: 0.6 });
    figs.forEach(function (f) { fo.observe(f); });
  }

  if (!fine) return;

  /* ---------- the taped note leans toward the pointer; glyphs lean away ---------- */
  var hero = d.querySelector('.hero'), nw = d.querySelector('.note-wrap');
  if (hero && nw) {
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      hero.style.setProperty('--vb-x', x.toFixed(3));
      hero.style.setProperty('--vb-y', y.toFixed(3));
    });
    hero.addEventListener('pointerleave', function () { hero.style.setProperty('--vb-x', 0); hero.style.setProperty('--vb-y', 0); });
  }

  /* ---------- cards tilt a little and carry a warm light under the pointer ---------- */
  d.addEventListener('pointermove', function (e) {
    var c = e.target.closest && e.target.closest('.lg-card, .cl-relc, .ct-soc, .ct-route, .dk-col');
    if (!c) return;
    var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
    c.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
    c.style.setProperty('--my', (y * 100).toFixed(1) + '%');
    c.style.setProperty('--ry', ((x - 0.5) * 5).toFixed(2) + 'deg');
    c.style.setProperty('--rx', ((0.5 - y) * 5).toFixed(2) + 'deg');
  }, { passive: true });

  /* ---------- a coin-ring ripple wherever something is pressed ---------- */
  d.addEventListener('pointerdown', function (e) {
    var b = e.target.closest && e.target.closest('a.kd-n1, .kd-r2 a, .lg-btn, .vb-dock a, .vb-dock button, .cl-copy, .cl-open, .cl-out-cta, .ct-act, .tb-act');
    if (!b) return;
    var s = d.createElement('i');
    s.className = 'vb-rip';
    s.style.left = e.clientX + 'px';
    s.style.top = e.clientY + 'px';
    d.body.appendChild(s);
    setTimeout(function () { s.remove(); }, 650);
  }, { passive: true });
})();
