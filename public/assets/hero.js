/* ============================================================================
   HERO — rotating headline word + note deck
   No dependencies. Honours prefers-reduced-motion.
   ========================================================================== */
(function () {
  'use strict';

  /* ---------- 1. the changing word ---------- */
  var words = ['arithmetic', 'evidence', 'numbers', 'maths', 'clarity', 'sources'];
  var flip = document.querySelector('.flip');
  if (flip) {
    flip.innerHTML = '';   /* the static word stays for crawlers until here */
    flip.setAttribute('aria-hidden', 'true');
    words.forEach(function (w) {
      var s = document.createElement('span');
      s.textContent = w;
      flip.appendChild(s);
    });
    var spans = flip.querySelectorAll('span');
    /* size the window to the longest word so nothing is clipped */
    var widest = 0;
    spans.forEach(function (s) {
      var w = s.getBoundingClientRect().width;
      if (w > widest) widest = w;
    });
    if (widest) flip.style.minWidth = Math.ceil(widest) + 6 + 'px';
    window.addEventListener('resize', function () {
      var m = 0;
      spans.forEach(function (s) { if (s.scrollWidth > m) m = s.scrollWidth; });
      if (m) flip.style.minWidth = Math.ceil(m) + 6 + 'px';
    });
    var wi = 0;
    spans[0].classList.add('on');
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!reduce) {
      setInterval(function () {
        spans[wi].classList.remove('on');
        spans[wi].classList.add('out');
        wi = (wi + 1) % spans.length;
        spans[wi].classList.remove('out');
        spans[wi].classList.add('on');
      }, 1900);
    }
  }

  /* ---------- 2. the note deck ---------- */
  var track = document.querySelector('.note-track');
  if (!track) return;
  var panes = track.children;
  var dots = document.querySelectorAll('.note-dots i');
  var prev = document.querySelector('[data-note="prev"]');
  var next = document.querySelector('[data-note="next"]');
  var pause = document.querySelector('[data-note="pause"]');
  var i = 0, timer = null, playing = true;
  var NOTE_MS = 3200;   /* the note changes every 3.2 seconds */
  var prog = document.querySelector('.note-prog i');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function paint() {
    track.style.transform = 'translateX(' + (-100 * i) + '%)';
    for (var d = 0; d < dots.length; d++) {
      dots[d].className = d === i ? 'on' : '';
    }
    /* restart the timer bar and the row-by-row entrance on every change */
    if (prog) {
      prog.classList.remove('run');
      void prog.offsetWidth;
      if (playing && !reduce) prog.classList.add('run');
    }
    for (var p = 0; p < panes.length; p++) {
      panes[p].style.animation = 'none';
      if (p === i) { void panes[p].offsetWidth; panes[p].style.animation = ''; }
    }
  }
  function go(n) {
    i = (n + panes.length) % panes.length;
    paint();
  }
  function start() {
    if (reduce || !playing) return;
    stop();
    timer = setInterval(function () { go(i + 1); }, NOTE_MS);
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }

  if (prev) prev.addEventListener('click', function () { go(i - 1); start(); });
  if (next) next.addEventListener('click', function () { go(i + 1); start(); });
  if (pause) pause.addEventListener('click', function () {
    playing = !playing;
    if (prog) { prog.classList.remove('run'); if (playing) { void prog.offsetWidth; prog.classList.add('run'); } }
    pause.textContent = playing ? '\u2715' : '\u25B6';
    pause.setAttribute('aria-label', playing ? 'Stop the notes rotating' : 'Resume the notes rotating');
    if (playing) start(); else { stop(); if (prog) prog.classList.remove('run'); }
  });

  var wrap = document.querySelector('.note');
  if (wrap) {
    wrap.addEventListener('mouseenter', stop);
    wrap.addEventListener('mouseleave', start);
    wrap.addEventListener('focusin', stop);
    wrap.addEventListener('focusout', start);
  }
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else start();
  });

  paint();
  start();
})();
