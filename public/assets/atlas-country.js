/* Scalar Yield — the country page, on the way in.
   Nothing is hidden unless this file runs, so a reader with scripting off gets
   the page exactly as it is written. With scripting on, the blocks rise into
   place as they are reached and the bars fill from their own left edge. */
(function () {
  var d = document, w = window;
  var root = d.documentElement;
  if (!root || !('IntersectionObserver' in w)) { return; }
  if (w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches) { return; }

  root.className += ' cp-anim';

  var SEL = '.cp-figs, .cp-rules > div, .cp-pull, .cp-out > div, .cp-src > div,'
          + ' .cp-big > div, .cp-flow-row, .at-switch, .ab-wrap .ab-sec > h2,'
          + ' .ab-wrap .cp-lede, .ab-wrap .cp-bandhead';
  var nodes = [].slice.call(d.querySelectorAll(SEL));
  nodes.forEach(function (n, i) { n.style.setProperty('--d', (i % 6) * 55 + 'ms'); });

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      e.target.classList.add('cp-in');
      io.unobserve(e.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

  nodes.forEach(function (n) { io.observe(n); });

  /* the two bars: the tax tariff and the pay flow */
  var bars = d.querySelectorAll('.cp-bar, .cp-big, .cp-flow');
  var io2 = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      e.target.classList.add('cp-fill');
      io2.unobserve(e.target);
    });
  }, { threshold: 0.15 });
  [].slice.call(bars).forEach(function (n) { io2.observe(n); });

  /* and a slow fade for every band and ledger row, in reading order */
  [].slice.call(d.querySelectorAll('.cp-bar i, .cp-flow-row, .cp-flow-row .track i')).forEach(function (n, i) {
    n.style.setProperty('--d', (i * 45) + 'ms');
  });
})();
