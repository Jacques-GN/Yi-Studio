/* ==========================================================================
   Download 4 — timeline GSAP seekable pour HyperFrames (44,1 s @ 30 i/s)
   Contrat HyperFrames : la timeline est en pause et exposée sur
   window.__timelines['download4'] ; le moteur la "seek" image par image.
   ========================================================================== */
(function () {
  'use strict';

  var DATA = window.DOWNLOAD4_DATA;
  var NS = 'http://www.w3.org/2000/svg';
  var tl = gsap.timeline({ paused: true });

  // ---------- utilitaires ----------
  function fmt(n) {
    var s = String(Math.round(n));
    return s.replace(/\B(?=(\d{3})+(?!\d))/g, '\u202F');
  }
  function $(sel) { return document.querySelector(sel); }
  function $all(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }

  /** Compteur animé : anime un objet {v} et écrit le texte formaté + suffixe. */
  function countTo(el, from, to, at, dur, suffix) {
    suffix = suffix || '';
    el.textContent = fmt(from) + suffix;
    var o = { v: from };
    tl.to(o, {
      v: to, duration: dur, ease: 'power1.inOut',
      onUpdate: function () { el.textContent = fmt(o.v) + suffix; }
    }, at);
  }
  /** Apparition standard d'une carte / d'un bloc (opacity + y + scale). */
  function pop(el, at, dur, y, scaleFrom) {
    y = y === undefined ? 24 : y;
    scaleFrom = scaleFrom === undefined ? 0.97 : scaleFrom;
    tl.fromTo(el, { opacity: 0, y: y, scale: scaleFrom },
      { opacity: 1, y: 0, scale: 1, duration: dur || 0.45, ease: 'power3.out' }, at);
  }

  // =========================================================================
  // 1. CAPTIONS MOT À MOT (track 2)
  // =========================================================================
  var capsRoot = $('#captions');
  DATA.captions.forEach(function (g) {
    var clip = document.createElement('div');
    clip.className = 'cap-clip clip';
    clip.setAttribute('data-start', String(g.start));
    clip.setAttribute('data-duration', String(Math.max(0.05, g.end - g.start)));
    clip.setAttribute('data-track-index', '2');

    var cap = document.createElement('div');
    cap.className = 'cap' + (g.dark ? ' dark' : '');
    if (g.top) cap.style.top = g.top + 'px';

    g.words.forEach(function (w) {
      var sp = document.createElement('span');
      sp.className = 'w' + (w.c ? ' ' + w.c : '');
      sp.textContent = w.s;
      cap.appendChild(sp);
    });
    clip.appendChild(cap);
    capsRoot.appendChild(clip);

    var spans = cap.querySelectorAll('.w');
    var past = g.dark ? '#6f757e' : '#9a9a9a';
    g.words.forEach(function (w, i) {
      var el = spans[i];
      tl.set(el, { opacity: 1 }, w.t);
      tl.fromTo(el, { scale: 1.06 }, { scale: 1, duration: 0.16, ease: 'power2.out' }, w.t);
      if (i > 0 && !g.words[i - 1].c) {
        tl.to(spans[i - 1], { color: past, duration: 0.08, ease: 'none' }, w.t);
      }
    });
  });

  // =========================================================================
  // 2. HOOK (0,00 -> 3,30 s)
  // =========================================================================
  // Mascotte géante : fondu, puis rétrécit vers le coin bas-gauche (0,6 -> 0,95 s)
  tl.fromTo('#s1-mascot-big', { opacity: 0, y: -18 }, { opacity: 1, y: 0, duration: 0.2, ease: 'power2.out' }, 0.0);
  tl.to('#s1-mascot-big', {
    x: -180, y: 618, scale: 0.396, duration: 0.38, ease: 'power3.inOut',
    transformOrigin: '50% 50%'
  }, 0.60);
  tl.to('#s1-mascot-big', { opacity: 0, duration: 0.08 }, 0.93);
  tl.fromTo('#s1-mascot-small', { opacity: 0 }, { opacity: 1, duration: 0.12 }, 0.92);

  // Logo Vercel : scale 1,1 -> 1 (0,72 -> 0,95 s)
  tl.fromTo('#s1-logo', { opacity: 0, scale: 1.1 }, { opacity: 1, scale: 1, duration: 0.23, ease: 'power3.out', transformOrigin: '50% 50%' }, 0.72);

  // Curseurs en orbite autour du logo (1,95 -> 2,8 s)
  var cursors = $('#s1-cursors');
  cursors.style.position = 'absolute';
  cursors.style.left = '0'; cursors.style.top = '0';
  cursors.style.width = '720px'; cursors.style.height = '1280px';
  var orbit = document.createElement('div');
  orbit.style.cssText = 'position:absolute;left:0;top:0;width:720px;height:1280px;transform-origin:360px 390px;';
  cursors.appendChild(orbit);
  for (var ci = 0; ci < 6; ci++) {
    var a = (ci * 60 + 15) * Math.PI / 180;
    var cx = 360 + Math.cos(a) * 250;
    var cy = 390 + Math.sin(a) * 165;
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 44 44');
    svg.setAttribute('width', '44'); svg.setAttribute('height', '44');
    svg.style.position = 'absolute';
    svg.style.left = (cx - 22) + 'px'; svg.style.top = (cy - 22) + 'px';
    svg.innerHTML = '<path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>';
    orbit.appendChild(svg);
  }
  tl.to('#s1-cursors', { opacity: 1, duration: 0.15, ease: 'power1.out' }, 1.95);
  tl.fromTo(orbit, { rotation: -18 }, { rotation: 42, duration: 0.85, ease: 'none' }, 1.95);
  tl.to('#s1-cursors', { opacity: 0, duration: 0.2, ease: 'power1.in' }, 2.72);

  // Carte Facture + compteur 439$ -> 9 999$
  pop('#s1-invoice', 2.38, 0.22, 24, 1);
  countTo($('#s1-count'), 439, 9999, 2.40, 0.85, '$');

  // =========================================================================
  // 3. CARA + FACTURE VERCEL (3,15 -> 8,45 s)
  // =========================================================================
  tl.fromTo('#s2-badge', { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 3.22);
  pop('#s2-cara', 3.28, 0.45, 24, 0.97);
  countTo($('#s2-count'), 40000, 160000, 4.40, 1.15, '');
  countTo($('#s2-count'), 160000, 650000, 5.55, 1.25, '');
  tl.fromTo('#s2-spark-path', { strokeDashoffset: 230 }, { strokeDashoffset: 0, duration: 2.1, ease: 'power1.inOut' }, 4.2);
  pop('#s2-invoice', 5.95, 0.42, 24, 1);
  countTo($('#s2-amount'), 0, 15435, 6.10, 0.32, '$');
  countTo($('#s2-amount'), 15435, 96280, 6.42, 0.30, '$');

  // =========================================================================
  // 4. POURQUOI ? + GRATUIT / PRO (8,20 -> 13,00 s)
  // =========================================================================
  tl.fromTo('#s3-why', { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'power3.out', transformOrigin: '50% 50%' }, 8.25);
  tl.to('#s3-why', { opacity: 0, filter: 'blur(10px)', scale: 1.04, duration: 0.16, ease: 'power2.in' }, 8.84);
  pop('#s3-gratuit', 8.95, 0.45, 24, 0.97);
  tl.fromTo('#s3-perso', { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.2 }, 10.35);
  tl.fromTo('#s3-pro', { opacity: 0, x: 26, scale: 0.97 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: 'power3.out' }, 10.45);

  // =========================================================================
  // 5. TA FACTURE — barres hachurées (12,95 -> 15,60 s)
  // =========================================================================
  pop('#s3b-bars', 13.10, 0.45, 24, 0.97);
  var chart = $('#s3b-chart');
  var H = 170, W = 470, GAP = 14, N = 8;
  var bw = (W - GAP * (N - 1)) / N;
  var vals = [0.22, 0.30, 0.26, 0.42, 0.50, 0.64, 0.80, 1.0];
  chart.innerHTML = '<defs><pattern id="hatchD4" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
    '<line x1="0" y1="0" x2="0" y2="10" stroke="#B8BCC4" stroke-width="3"/></pattern></defs>';
  var bars = [];
  vals.forEach(function (v, i) {
    var h = H * v;
    var r = document.createElementNS(NS, 'rect');
    r.setAttribute('x', String(i * (bw + GAP)));
    r.setAttribute('y', String(H - h));
    r.setAttribute('width', String(bw));
    r.setAttribute('height', String(h));
    r.setAttribute('rx', String(bw / 2));
    r.setAttribute('fill', 'url(#hatchD4)');
    r.setAttribute('stroke', '#0B0C0E');
    r.setAttribute('stroke-width', '3');
    chart.appendChild(r);
    bars.push(r);
  });
  tl.fromTo(bars, { scaleY: 0 }, { scaleY: 1, duration: 0.42, ease: 'back.out(1.4)', stagger: 0.07, transformOrigin: '50% 100%' }, 13.10);
  tl.fromTo('#s3b-pill', { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(1.7)' }, 13.55);

  // =========================================================================
  // 6. CLOUDFLARE (15,40 -> 24,00 s)
  // =========================================================================
  tl.fromTo('#s4-head', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 15.55);
  tl.fromTo('#s4-pill', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.3, ease: 'back.out(1.5)' }, 16.90);
  pop('#s4-main', 17.90, 0.45, 24, 0.97);
  countTo($('#s4-count'), 0, 100000, 18.00, 1.1, '');
  tl.fromTo('#s4-badge-inf', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 20.10);
  tl.fromTo('#s4-badge-ill', { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(1.7)' }, 20.75);
  tl.fromTo('#s4-badge-inf2', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 20.90);
  tl.fromTo('#s4-badge-ill2', { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(1.7)' }, 21.25);
  pop('#s4-invoice', 20.80, 0.35, 20, 1);
  // sortie en fondu/flou avant la scène suivante
  tl.to(['#s4-head', '#s4-main', '#s4-invoice'], { opacity: 0, filter: 'blur(8px)', duration: 0.28, ease: 'power2.in' }, 23.22);

  // =========================================================================
  // 7. UNE SEULE PLATEFORME (23,70 -> 29,00 s)
  // =========================================================================
  tl.fromTo('#s5-head', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 23.75);
  var rows = $all('#s5-chips .chip-row');
  rows.forEach(function (row, i) {
    tl.fromTo(row, { opacity: 0, x: -480 }, { opacity: 1, x: 0, duration: 0.4, ease: 'power3.out' }, 23.85 + i * 0.42);
  });
  pop('#s5-comptes', 26.80, 0.3, 20, 1);
  tl.fromTo('#s5-badge', { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.27, ease: 'back.out(1.7)' }, 27.00);
  tl.fromTo('#s5-bar', { width: '0%' }, { width: '100%', duration: 0.8, ease: 'power2.out' }, 27.20);
  tl.fromTo('#s5-strike', { width: '0%' }, { width: '100%', duration: 0.18, ease: 'power2.out' }, 27.95);
  tl.to('#s5-one', { opacity: 1, duration: 0.2 }, 28.02);

  // =========================================================================
  // 8. CLAUDE + SKILLS CLOUDFLARE (28,90 -> 36,80 s)
  // =========================================================================
  tl.set('#s6-claude', { transformOrigin: '50% 0%' }, 0);
  pop('#s6-claude', 29.00, 0.45, 24, 0.97);
  tl.to('#s6-claude', { height: 150, duration: 0.35, ease: 'power2.inOut' }, 31.95);
  tl.fromTo('#s6-skill', { opacity: 0, y: -8 }, { opacity: 1, y: 0, duration: 0.25, ease: 'back.out(1.5)' }, 30.00);
  tl.fromTo('#s6-installed', { opacity: 0, y: -8 }, { opacity: 1, y: 0, duration: 0.25, ease: 'back.out(1.5)' }, 30.70);
  // frappe du prompt (32,4 -> 34,0 s)
  var PROMPT = 'Mets mon projet en ligne, avec une base de données.';
  var typed = $('#s6-typed');
  var oType = { n: 0 };
  tl.to(oType, {
    n: PROMPT.length, duration: 1.6, ease: 'none',
    onUpdate: function () { typed.textContent = PROMPT.slice(0, Math.round(oType.n)); }
  }, 32.40);
  tl.to('#s4-caret', { opacity: 0.15, duration: 0.22, repeat: 30, yoyo: true, ease: 'steps(1)' }, 29.0);
  pop('#s6-create', 33.50, 0.45, 24, 0.97);
  $all('[data-check]').forEach(function (row, i) {
    var at = 33.72 + i * 0.28;
    tl.fromTo(row.querySelector('svg'), { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, at);
    tl.fromTo(row.querySelector('span'), { opacity: 0.35 }, { opacity: 1, duration: 0.15 }, at);
  });
  tl.fromTo('#s6-zero', { opacity: 0, scale: 0.6, rotation: -24 }, { opacity: 1, scale: 1, rotation: -5, duration: 0.26, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, 34.70);
  tl.to(['#s6-claude', '#s6-create'], { opacity: 0, filter: 'blur(8px)', duration: 0.28, ease: 'power2.in' }, 36.28);

  // =========================================================================
  // 9. COMPARATIF VERCEL / CLOUDFLARE (36,60 -> 41,00 s)
  // =========================================================================
  tl.fromTo('#s7-vercel', { opacity: 0, x: -26, scale: 0.97 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: 'power3.out' }, 36.65);
  tl.fromTo('#s7-cloudflare', { opacity: 0, x: 26, scale: 0.97 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: 'power3.out' }, 37.05);
  tl.fromTo('#s7-frame', { opacity: 0, scale: 0.96 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'power2.out', transformOrigin: '50% 50%' }, 38.40);
  tl.fromTo('#s7-pill', { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.25, ease: 'back.out(1.6)' }, 38.60);
  tl.fromTo('#s7-cursor', { opacity: 0, x: 14, y: 20 }, { opacity: 1, x: 0, y: 0, duration: 0.3, ease: 'power2.out' }, 38.40);
  tl.to(['#s7-vercel', '#s7-cloudflare', '#s7-frame', '#s7-pill', '#s7-cursor'], { opacity: 0, filter: 'blur(8px)', duration: 0.28, ease: 'power2.in' }, 40.02);

  // =========================================================================
  // 10. CTA FINAL (40,20 -> 44,10 s)
  // =========================================================================
  tl.fromTo('#s8-mascot', { opacity: 0, scale: 0.92, y: 20 }, { opacity: 1, scale: 1, y: 0, duration: 0.4, ease: 'back.out(1.5)', transformOrigin: '50% 100%' }, 40.75);
  tl.fromTo('#s8-comment', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power3.out' }, 40.95);
  tl.fromTo('#s8-word', { opacity: 0, scale: 0.86 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(1.6)', transformOrigin: '50% 50%' }, 41.05);
  tl.fromTo('#s8-prompt', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, 41.70);
  tl.fromTo('#s8-sign', { opacity: 0 }, { opacity: 1, duration: 0.3 }, 42.70);
  // durée totale explicite (44,1 s) pour que le moteur sache jusqu'où chercher
  tl.to({}, { duration: 0.001 }, DATA.duration - 0.01);

  // ---------- contrat HyperFrames ----------
  window.__timelines = window.__timelines || {};
  window.__timelines[DATA.id] = tl;
})();
