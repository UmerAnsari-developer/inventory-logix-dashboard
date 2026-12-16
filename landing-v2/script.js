// Theme toggle only. No scroll hijacking, no animation libraries.
(function () {
  var root = document.documentElement;
  var btn = document.getElementById('theme-toggle');
  if (!btn) return;

  // Follow system preference until the user picks explicitly.
  if (!localStorage.getItem('theme')) {
    var prefersLight = window.matchMedia('(prefers-color-scheme: light)').matches;
    root.setAttribute('data-theme', prefersLight ? 'light' : 'dark');
  }

  btn.addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.classList.add('theme-anim'); // crossfade instead of a hard swap
    root.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    setTimeout(function () { root.classList.remove('theme-anim'); }, 500);
  });
  // Reveal-on-scroll: one IntersectionObserver, unobserves after firing.
  // No scroll listeners (banned pattern), no per-frame work.
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var targets = document.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    targets.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('in');
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.1 });
    targets.forEach(function (el) { io.observe(el); });

    // Pause decorative background loops while their band is offscreen.
    var loopHosts = document.querySelectorAll('.hero, .section-alt, .cta-section');
    var pause = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        e.target.classList.toggle('is-paused', !e.isIntersecting);
      });
    }, { threshold: 0 });
    loopHosts.forEach(function (el) { pause.observe(el); });
  }

  // Pause everything while the tab is hidden (autoplay/perf preference).
  document.addEventListener('visibilitychange', function () {
    document.documentElement.classList.toggle('tab-hidden', document.hidden);
  });

  // Scrolled header: a 1px sentinel at the top of the page leaves the
  // viewport when the page moves, so no scroll listener is needed.
  var sentinel = document.querySelector('.scroll-sentinel');
  if (sentinel && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      root.classList.toggle('scrolled', !entries[0].isIntersecting);
    }).observe(sentinel);
  }

  // Count-up: numbers roll to their value the first time they appear.
  // Reduced motion keeps the final text untouched (never observed).
  function countUp(el) {
    var m = /^([^\d]*)(\d[\d,]*)([\s\S]*)$/.exec(el.textContent);
    if (!m) return;
    var target = parseInt(m[2].replace(/,/g, ''), 10);
    if (!isFinite(target)) return;
    var t0 = performance.now();
    var dur = 1200;
    (function step(now) {
      var p = Math.min((now - t0) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3); // easeOutCubic
      el.textContent = m[1] + Math.round(target * eased).toLocaleString('en-US') + m[3];
      if (p < 1) requestAnimationFrame(step);
    })(t0);
  }

  var counters = document.querySelectorAll('.hero-panel dd, .stat-num, .card-stat strong');
  if (!reduce && 'IntersectionObserver' in window) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          countUp(e.target);
          cio.unobserve(e.target);
        }
      });
    }, { threshold: 0.5 });
    counters.forEach(function (el) { cio.observe(el); });
  }

  // Hero spotlight + panel tilt: pointer drives a soft accent glow and a
  // shallow lean on the snapshot panel. rAF-throttled, fine pointers only,
  // and neither runs without actual pointer movement.
  var heroEl = document.querySelector('.hero');
  var panelEl = document.querySelector('.hero-panel');
  if (heroEl && !reduce && window.matchMedia('(pointer: fine)').matches) {
    var spotQueued = false, spotX = 0, spotY = 0, tiltX = 0, tiltY = 0;
    heroEl.addEventListener('pointermove', function (e) {
      var r = heroEl.getBoundingClientRect();
      spotX = e.clientX - r.left;
      spotY = e.clientY - r.top;
      tiltY = (spotX / r.width - 0.5) * 7; // rotateY deg
      tiltX = (0.5 - spotY / r.height) * 5; // rotateX deg
      if (!spotQueued) {
        spotQueued = true;
        requestAnimationFrame(function () {
          heroEl.style.setProperty('--spot-x', spotX + 'px');
          heroEl.style.setProperty('--spot-y', spotY + 'px');
          if (panelEl) {
            panelEl.style.setProperty('--tilt-x', tiltX.toFixed(2) + 'deg');
            panelEl.style.setProperty('--tilt-y', tiltY.toFixed(2) + 'deg');
          }
          spotQueued = false;
        });
      }
    });
    heroEl.addEventListener('pointerleave', function () {
      if (panelEl) {
        panelEl.style.setProperty('--tilt-x', '0deg');
        panelEl.style.setProperty('--tilt-y', '0deg');
      }
    });
  }
})();
