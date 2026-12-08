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

  /* ---------- the hand-drawn underline under the headline ---------- */
  var h1 = document.querySelector('.hero h1');
  if (h1 && !document.querySelector('.squig')) {
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('class', 'squig');
    svg.setAttribute('viewBox', '0 0 300 12');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = '<path d="M2 8.5C46 3.5 96 10.5 148 7.2 198 4.1 246 9.4 298 5.6"/>';
    h1.parentNode.insertBefore(svg, h1.nextSibling);
  }

  /* ---------- scroll reveals ---------- */
  var targets = document.querySelectorAll('.pg-sec, .pg-hero, .hero-copy > *');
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
    /* cards arrive one after another */
    document.querySelectorAll('.pg-card').forEach(function (c, idx) {
      c.classList.add('rv', 'rv-d' + ((idx % 4) + 1));
      io.observe(c);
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
