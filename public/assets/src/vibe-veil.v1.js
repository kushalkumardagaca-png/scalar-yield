/* ============================================================================
   VIBE · VEIL — the "Money in motion" page transition
   Runs first thing in <body> so the wall is up before the page paints.
   Built only by script: with scripting off, nothing here ever covers a page.
   Never shown to a reader who asked for reduced motion.
   ========================================================================== */
(function () {
  'use strict';
  var d = document, w = window, H = d.documentElement;
  if (location.pathname === '/' || location.pathname === '/index.html') H.classList.add('vb-home');
  if (w.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  function get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
  function put(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }

  var SYM = ['\u20B9', '\u2197', 'EPS', '24H', '\u00A3', '%', 'CASH', '\u20B9', '\u2197', 'IPO', '+', '\u00A5', 'ROI', 'FUND',
             '$', '\u2198', 'TAX', '\u2212', '\u20BF', 'P/E', 'DIV', '\u20AC', '=', '\u03A3'];
  /* text, left %, top %, tilt, tone — tone: r terracotta, g sage, y amber */
  var STK = [
    ['\uD83D\uDCC8 MARKET UP', 9, 10, -8, 'r'], ['\u25A3 PORTFOLIO', 27, 7, 5, 'r'], ['BUY LOW \u00B7 HOLD LONG', 51, 4, -3, 'r'],
    ['\u20B9 RUPEE', 76, 7, 9, 'y'], ['\uD83D\uDCB3 CREDIT', 93, 11, -5, 'r'], ['IPO', 6, 26, 5, 'g'],
    ['$ CASH FLOW', 21, 29, -6, 'r'], ['P/E 18.4', 79, 27, 7, 'y'], ['\uD83E\uDDEE CALCULATE', 92, 31, -4, 'r'],
    ['DIVIDENDS', 6, 45, -7, 'g'], ['\u2733 COMPOUND', 19, 56, 7, 'r'], ['\u2197 GROWTH', 83, 53, -6, 'y'],
    ['% YIELD', 94, 48, -7, 'r'], ['BULL \u2197', 5, 69, 8, 'r'], ['\uD83E\uDE99 SAVINGS', 21, 84, -5, 'g'],
    ['EMERGENCY FUND', 42, 93, 4, 'y'], ['\uD83C\uDFE6 INVEST', 6, 93, 6, 'r'], ['INDEX FUNDS', 58, 94, -5, 'r'],
    ['TAX \u2193', 79, 85, 6, 'g'], ['\uD83D\uDCB9 YIELD', 94, 93, -8, 'y'], ['BEAR \u2198', 94, 70, 5, 'r'],
    ['ASSET MIX', 43, 20, -5, 'r'], ['LOW FEES', 58, 20, 4, 'r'], ['BUILD WEALTH', 48, 80, -3, 'y']
  ];

  var veil, copy, up = false, t0 = 0, failsafe = 0;

  function build() {
    if (veil) return;
    var h = '<div class="vb-sym">', i;
    for (i = 0; i < 108; i++) h += '<span>' + SYM[(i * 5 + Math.floor(i / 12) * 3) % SYM.length] + '</span>';
    h += '</div><div class="vb-stk">';
    for (i = 0; i < STK.length; i++) {
      var s = STK[i], dx = (s[1] - 50) * 1.1, dy = (s[2] - 50) * 1.1;
      h += '<span class="vb-s vb-' + s[4] + '" style="left:' + s[1] + '%;top:' + s[2] + '%;--r:' + s[3] + 'deg;--dx:' +
           dx.toFixed(1) + 'vw;--dy:' + dy.toFixed(1) + 'vh;--i:' + (i % 8) + '">' + s[0] + '</span>';
    }
    h += '</div><div class="vb-coin"><b class="vb-k">Scalar Yield</b><span class="vb-ring"><img src="/brand/icon-192.webp" alt="" width="70" height="70"></span>' +
         '<b class="vb-t">Money in motion.</b><span class="vb-c"></span></div>';
    veil = d.createElement('div');
    veil.id = 'vbVeil';
    veil.className = 'vb-veil';
    veil.setAttribute('aria-hidden', 'true');
    veil.innerHTML = h;
    copy = veil.querySelector('.vb-c');
    d.body.insertBefore(veil, d.body.firstChild);
  }

  function show(text, instant) {
    build();
    clearTimeout(failsafe);
    copy.textContent = text;
    veil.classList.remove('off');
    veil.classList.toggle('now', !!instant);
    void veil.offsetWidth;
    veil.classList.add('on');
    up = true;
    t0 = Date.now();
    /* whatever goes wrong, the page is never left behind the wall */
    failsafe = setTimeout(hide, instant ? 3500 : 7000);
  }

  function hide() {
    if (!up) return;
    up = false;
    clearTimeout(failsafe);
    veil.classList.add('off');
    veil.classList.remove('on', 'now');
    H.classList.add('vb-in');
  }

  function line(p) {
    if (p === '/') return 'Returning to Scalar Yield';
    if (/^\/corporate-calculators/.test(p)) return 'Opening the corporate desk';
    if (/^\/calculators/.test(p)) return 'Opening the calculators';
    if (/^\/money-atlas/.test(p)) return 'Unfolding the atlas';
    if (/^\/commodities/.test(p)) return 'Weighing the metals';
    if (/^\/(instruments|categories)/.test(p)) return 'Opening the market desk';
    if (/^\/(news|articles)/.test(p)) return 'Loading the next analysis';
    return 'Turning the page';
  }

  /* ---------- arriving ---------- */
  var first = !get('vb_seen');
  put('vb_seen', '1');
  var hold = first ? 1150 : 380;
  show(first ? 'Preparing your finance desk' : line(location.pathname), true);
  function ready() { setTimeout(hide, Math.max(0, hold - (Date.now() - t0))); }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', ready, { once: true });
  else ready();
  /* back / forward: the page comes out of memory exactly as it was left */
  w.addEventListener('pageshow', function (e) { if (e.persisted) hide(); });

  /* ---------- leaving ---------- */
  d.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || a.hasAttribute('download') || (a.target && a.target !== '_self')) return;
    var u;
    try { u = new URL(a.href, location.href); } catch (x) { return; }
    if (u.origin !== location.origin) return;
    if (/\.[a-z0-9]{2,5}$/i.test(u.pathname) && !/\.html$/i.test(u.pathname)) return;   /* rss, txt, xml, images */
    if (u.pathname === location.pathname && u.search === location.search) return;        /* in-page jumps */
    e.preventDefault();
    show(line(u.pathname), false);
    setTimeout(function () { location.assign(u.href); }, 300);
  });
})();
