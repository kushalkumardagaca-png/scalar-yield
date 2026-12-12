/* ============================================================================
   MOTION — ambient glyphs, scroll reveals, reading progress
   Additive only: every element works without this file.
   ========================================================================== */
(function () {
  'use strict';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- ambient symbol field in the hero ---------- */
  var hero = document.querySelector('.hero');
  if (hero && !hero.querySelector('.glyphs')) {
    var symbols = ['\u20B9', '$', '\u20AC', '%', '\u00A3', '\u00A5', '\u2211', '\u0394', '\u00B7', '\u2044',
                   '\u20B9', '%', '$', '\u221A', '\u00A3', '\u03C0', '\u20B9', '$', '%', '\u0394',
                   '\u00B7', '\u2211', '\u20AC', '%', '\u20B9', '\u221A', '$', '\u00A3', '%', '\u03C0'];
    var field = document.createElement('div');
    field.className = 'glyphs';
    field.setAttribute('aria-hidden', 'true');
    var n = window.innerWidth < 820 ? 24 : 40;
    var html = '';
    for (var i = 0; i < n; i++) html += '<span>' + symbols[i % symbols.length] + '</span>';
    field.innerHTML = html;
    hero.insertBefore(field, hero.firstChild);
  }

  /* ---------- the note card: shine layer + progress bar ---------- */
  var note = document.querySelector('.note');
  if (note && !note.querySelector('.note-clip')) {
    var clip = document.createElement('span');
    clip.className = 'note-clip';
    clip.setAttribute('aria-hidden', 'true');
    clip.innerHTML = '<span class="note-shine"></span>';
    note.insertBefore(clip, note.firstChild);
  }
  var foot = document.querySelector('.note-foot');
  if (foot && !document.querySelector('.note-prog')) {
    var bar = document.createElement('div');
    bar.className = 'note-prog';
    bar.setAttribute('aria-hidden', 'true');
    bar.innerHTML = '<i></i>';
    foot.parentNode.insertBefore(bar, foot.nextSibling);
    var pi = bar.querySelector('i');
    pi.classList.add('run');
  }

  /* ---------- wrap the chip labels so the hover underline has a target ---------- */
  document.querySelectorAll('.kd-r1 a.kd-n1 > span').forEach(function (sp) {
    sp.classList.add('kd-n1-label');
  });
  /* the chips moved: the bullet dots are gone, so re-measure the word window */
  var fl = document.querySelector('.flip');
  if (fl) {
    var mx = 0;
    fl.querySelectorAll('span').forEach(function (s) { if (s.scrollWidth > mx) mx = s.scrollWidth; });
  }

  /* ---------- a soft light that follows the pointer over the note ---------- */
  var h1 = document.querySelector('.hero h1');
  if (h1 && !document.querySelector('.squig')) {
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'squig');
    svg.setAttribute('viewBox', '0 0 300 12');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = '<path d="M2 8.5C46 3.5 96 10.5 148 7.2 198 4.1 246 9.4 298 5.6"/>';
    h1.parentNode.insertBefore(svg, h1.nextSibling);
  }

  var glow = document.querySelector('.note');
  if (glow && !glow.querySelector('.note-glow')) {
    var g = document.createElement('span');
    g.className = 'note-glow';
    g.setAttribute('aria-hidden', 'true');
    glow.insertBefore(g, glow.firstChild);
    glow.addEventListener('mousemove', function (e) {
      var r = glow.getBoundingClientRect();
      g.style.left = (e.clientX - r.left) + 'px';
      g.style.top = (e.clientY - r.top) + 'px';
    });
  }

  /* ---------- numbers count up when the fact strip arrives ---------- */
  function countUp(el) {
    var raw = el.getAttribute('data-count');
    if (!raw) return;
    var target = parseFloat(raw);
    var prefix = el.getAttribute('data-pre') || '';
    var suffix = el.getAttribute('data-suf') || '';
    var dec = (raw.split('.')[1] || '').length;
    var t0 = null, dur = 1400;
    function tick(ts) {
      if (!t0) t0 = ts;
      var p = Math.min(1, (ts - t0) / dur);
      var e = 1 - Math.pow(1 - p, 3);
      var v = target * e;
      var out;
      if (dec) out = v.toFixed(dec);
      else out = Math.round(v).toLocaleString('en-IN');
      el.textContent = prefix + out + suffix;
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
  var facts = document.querySelectorAll('.pg-facts b');
  if (facts.length && !reduce) {
    facts.forEach(function (b, idx) {
      var txt = b.textContent.trim();
      var m = txt.match(/^([^0-9]*)([0-9][0-9,]*\.?[0-9]*)(.*)$/);
      if (!m) return;
      b.setAttribute('data-count', m[2].replace(/,/g, ''));
      b.setAttribute('data-pre', m[1]);
      b.setAttribute('data-suf', m[3]);
    });
    if ('IntersectionObserver' in window) {
      var fio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { countUp(e.target); fio.unobserve(e.target); }
        });
      }, { threshold: .5 });
      facts.forEach(function (b) { fio.observe(b); });
    }
  }

  /* ---------- scroll reveals ---------- */
  var targets = document.querySelectorAll('.pg-sec, .pg-hero, .ft-group, .ft-pub, .ab-sec, .lg-sign');
  /* no IntersectionObserver, or a reader who prefers reduced motion:
     reveal now rather than leave the page at opacity 0 */
  if (!('IntersectionObserver' in window)) {
    targets.forEach(function (t) { t.classList.add('rv', 'in'); });
  }
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('in');
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    targets.forEach(function (t, idx) {
      if (t.closest('.hero')) return;      /* the hero has its own entrance */
      t.classList.add('rv');
      io.observe(t);
    });
    /* cards and every repeated block arrive one after another */
    var kids = document.querySelectorAll(
      '.pg-card, .pmv > li, .who > li, .cover > li, .steps > li, .promi > li, .pg-rules > li, .fs-line > li,' +
      '.lg-card, .lg-step, .lg-box, .lg-myth, .lg-ladder > li, .lg-line, .lg-quote, .lg-meta > li,' +
      '.kd-r1 > li, .ft-page-links > li');
    kids.forEach(function (c, idx) {
      c.classList.add('rv', 'rv-d' + ((idx % 4) + 1));
      io.observe(c);
    });
    /* section headings rise on their own beat */
    document.querySelectorAll('.ab-sec > h2, .lg-doc > section > h2').forEach(function (h, idx) {
      h.classList.add('rv', 'rv-d' + ((idx % 3) + 1));
      io.observe(h);
    });
    /* the certainty bars fill when their row arrives */
    document.querySelectorAll('.lg-ladder li').forEach(function (li) {
      var b = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); b.unobserve(e.target); } });
      }, { threshold: .4 });
      b.observe(li);
    });
  } else {
    targets.forEach(function (t) { t.classList.add('in'); });
  }

  /* ---------- reading progress line ---------- */
  if (!reduce) {
    var rb = document.createElement('div');
    rb.className = 'readbar';
    rb.setAttribute('aria-hidden', 'true');
    rb.innerHTML = '<i></i>';
    document.body.appendChild(rb);
    var fill = rb.querySelector('i');
    var tick = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      var p = h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0;
      fill.style.transform = 'scaleX(' + p + ')';
    };
    window.addEventListener('scroll', tick, { passive: true });
    window.addEventListener('resize', tick);
    tick();
  }
})();

/* ---------- legal pages: contents rail tracking + clause reveals ---------- */
(function () {
  var rail = document.querySelector('.lg-rail ol');
  if (!rail) return;
  var links = [].slice.call(rail.querySelectorAll('a'));
  var secs = links.map(function (a) { return document.querySelector(a.getAttribute('href')); }).filter(Boolean);
  if (!secs.length) return;
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var id = '#' + e.target.id;
        links.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === id); });
      });
    }, { rootMargin: '-20% 0px -62% 0px', threshold: [0, 0.2] });
    secs.forEach(function (s) { io.observe(s); });
  }
  /* copy-link on every clause number */
  document.querySelectorAll('.lg-doc > section').forEach(function (s) {
    var n = s.querySelector('.lg-n');
    if (!n) return;
    n.style.cursor = 'pointer';
    n.title = 'Copy a link to this clause';
    n.addEventListener('click', function () {
      var url = location.origin + location.pathname + '#' + s.id;
      if (navigator.clipboard) navigator.clipboard.writeText(url);
      var old = n.textContent;
      n.textContent = 'copied';
      setTimeout(function () { n.textContent = old; }, 1200);
    });
  });
})();
