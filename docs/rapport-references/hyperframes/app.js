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
  function countTo(el, from, to, at, dur, suffix, ease) {
    suffix = suffix || '';
    ease = ease || 'power1.inOut';
    el.textContent = fmt(from) + suffix;
    var o = { v: from };
    tl.to(o, {
      v: to, duration: dur, ease: ease,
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
  // 1. CAPTIONS « pages » (track 2)
  // Même découpage que KineticCaption (Remotion) : chaque groupe de mots est
  // découpé en morceaux d'au plus CHUNK_CHARS caractères ; un morceau = un
  // clip HyperFrames, affiché de son 1er mot jusqu'au 1er mot du morceau
  // suivant (ou la fin du groupe). Un seul morceau est visible à la fois.
  // =========================================================================
  var CHUNK_CHARS = 22;
  function chunkWords(words, maxChars) {
    if (maxChars <= 0) return [words];
    var chunks = [], cur = [], len = 0;
    words.forEach(function (w) {
      var add = (cur.length ? 1 : 0) + w.s.length;
      if (cur.length && len + add > maxChars) {
        chunks.push(cur); cur = []; len = 0;
      }
      len += (cur.length ? 1 : 0) + w.s.length;
      cur.push(w);
    });
    if (cur.length) chunks.push(cur);
    return chunks;
  }

  var capsRoot = $('#captions');
  DATA.captions.forEach(function (g) {
    var chunks = chunkWords(g.words, g.chunk === undefined ? CHUNK_CHARS : g.chunk);
    chunks.forEach(function (words, ci) {
      var start = words[0].t;
      var end = ci + 1 < chunks.length ? chunks[ci + 1][0].t : g.end;
      if (end <= start) return;

      var clip = document.createElement('div');
      clip.className = 'cap-clip clip';
      clip.setAttribute('data-start', String(start));
      clip.setAttribute('data-duration', String(Math.max(0.05, end - start)));
      clip.setAttribute('data-track-index', '3');

      var cap = document.createElement('div');
      cap.className = 'cap' + (g.dark ? ' dark' : '');
      if (g.top) cap.style.top = g.top + 'px';

      var spans = words.map(function (w) {
        var sp = document.createElement('span');
        sp.className = 'w' + (w.c ? ' ' + w.c : '');
        sp.textContent = w.s;
        cap.appendChild(sp);
        return sp;
      });
      clip.appendChild(cap);
      capsRoot.appendChild(clip);

      var past = g.dark ? '#6f757e' : '#9a9a9a';
      words.forEach(function (w, i) {
        var el = spans[i];
        tl.set(el, { opacity: 1 }, w.t);
        tl.fromTo(el, { scale: 1.07 }, { scale: 1, duration: 0.16, ease: 'power2.out', transformOrigin: '50% 50%' }, w.t);
        if (i > 0) {
          var prev = words[i - 1];
          if (prev.c !== 'box') {
            var col = prev.c === 'serif' ? (g.dark ? '#8291a8' : '#8fa2c0') : past;
            tl.to(spans[i - 1], { color: col, duration: 0.08, ease: 'none' }, w.t);
          }
        }
      });
    });
  });

  // =========================================================================
  // 2. HOOK (0,00 -> 3,60 s) — track 2, au-dessus de Cara pour le fondu croisé
  // =========================================================================
  // Mascotte géante : fondu, puis rétrécit vers le coin bas-gauche (0,6 -> 1,0 s)
  tl.fromTo('#s1-mascot-big', { opacity: 0, y: -18 }, { opacity: 1, y: 0, duration: 0.2, ease: 'power2.out' }, 0.0);
  tl.to('#s1-mascot-big', {
    x: -258.5, y: 523.5, scale: 0.396, duration: 0.38, ease: 'power3.inOut',
    transformOrigin: '50% 50%'
  }, 0.60);
  tl.to('#s1-mascot-big', { opacity: 0, duration: 0.08 }, 0.93);
  tl.fromTo('#s1-mascot-small', { opacity: 0 }, { opacity: 1, duration: 0.12 }, 0.92);

  // Logo Vercel : scale 1,1 -> 1 (0,72 -> 0,95 s)
  tl.fromTo('#s1-logo', { opacity: 0, scale: 1.1 }, { opacity: 1, scale: 1, duration: 0.23, ease: 'power3.out', transformOrigin: '50% 50%' }, 0.72);

  // Curseurs en orbite autour du logo (1,95 -> 2,95 s)
  var cursors = $('#s1-cursors');
  cursors.style.position = 'absolute';
  cursors.style.left = '0'; cursors.style.top = '0';
  cursors.style.width = '720px'; cursors.style.height = '1280px';
  var orbit = document.createElement('div');
  orbit.style.cssText = 'position:absolute;left:0;top:0;width:720px;height:1280px;transform-origin:360px 462px;';
  cursors.appendChild(orbit);
  for (var ci = 0; ci < 8; ci++) {
    var a = (ci * 45) * Math.PI / 180;
    var cx = 360 + Math.cos(a) * 285;
    var cy = 462 + Math.sin(a) * 95;
    var svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 44 44');
    svg.setAttribute('width', '36'); svg.setAttribute('height', '36');
    svg.style.position = 'absolute';
    svg.style.left = (cx - 18) + 'px'; svg.style.top = (cy - 18) + 'px';
    svg.style.transform = 'rotate(' + ((ci % 2 === 0 ? -1 : 1) * 14) + 'deg)';
    svg.innerHTML = '<path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>';
    orbit.appendChild(svg);
  }
  tl.to('#s1-cursors', { opacity: 1, duration: 0.15, ease: 'power1.out' }, 1.95);
  tl.fromTo(orbit, { rotation: -20 }, { rotation: 120, duration: 1.0, ease: 'none' }, 1.95);
  tl.to('#s1-cursors', { opacity: 0, duration: 0.2, ease: 'power1.in' }, 2.75);

  // Carte Facture + compteur 439$ -> 9 999$
  pop('#s1-invoice', 2.38, 0.22, 24, 1);
  countTo($('#s1-count'), 439, 9999, 2.40, 0.9, '$', 'power2.inOut');

  // Fondu de sortie croise vers Cara : papier blanc -> fond sombre des ~3,33 s
  // (paliers : 0,96 -> 0,89 -> 0,72 -> 0,20 -> 0, mesures sur la reference).
  tl.to('#scene-hook', { opacity: 0.9, duration: 0.04, ease: 'none' }, 3.15);
  tl.to('#scene-hook', { opacity: 0.7, duration: 0.05, ease: 'none' }, 3.19);
  tl.to('#scene-hook', { opacity: 0.2, duration: 0.05, ease: 'none' }, 3.24);
  tl.to('#scene-hook', { opacity: 0, duration: 0.04, ease: 'none' }, 3.29);

  // =========================================================================
  // 3. CARA + FACTURE VERCEL (3,15 -> 8,50 s)
  // =========================================================================
  // Badge 2024 : apparaît à 3,35 -> 3,49 s (déjà blanc à 3,6 s)
  tl.fromTo('#s2-badge', { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.14, ease: 'power2.out' }, 3.35);
  // La carte Cara n'arrive qu'après le badge (réf : ~4,35-4,55 s)
  pop('#s2-cara', 4.36, 0.38, 24, 0.97);
  countTo($('#s2-count'), 40000, 650000, 4.90, 1.10, '', 'power2.inOut');
  tl.fromTo('#s2-cara .pill', { opacity: 0, y: 4 }, { opacity: 1, y: 0, duration: 0.2, ease: 'power2.out' }, 5.52);
  tl.fromTo('#s2-spark-path', { strokeDashoffset: 230 }, { strokeDashoffset: 0, duration: 1.6, ease: 'power1.inOut' }, 4.95);
  pop('#s2-invoice', 6.27, 0.42, 24, 1);
  countTo($('#s2-amount'), 0, 96280, 6.35, 0.95, '$', 'power1.inOut');

  // =========================================================================
  // 4. POURQUOI ? + GRATUIT / PRO (8,20 -> 13,00 s) — track 2, fondu sur Cara
  // =========================================================================
  // Le papier et la mascotte arrivent en fondu rapide sur le plan sombre Cara :
  // quasi blanc dès 8,37 s, opaque à 8,44 s (courbe power3.out mesurée sur la réf).
  tl.fromTo('#scene-why .paper, #scene-why .mascot', { opacity: 0 }, { opacity: 1, duration: 0.24, ease: 'power3.out' }, 8.2);
  // « Pourquoi ? » (72 px) : apparaît 8,37 -> 8,47, tient jusqu'à 8,73, s'efface en flou 8,73 -> 8,83
  tl.fromTo('#s3-why', { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.12, ease: 'power2.out', transformOrigin: '50% 50%' }, 8.37);
  tl.to('#s3-why', { opacity: 0, filter: 'blur(8px)', scale: 1.02, duration: 0.10, ease: 'power2.in' }, 8.73);
  pop('#s3-gratuit', 9.08, 0.45, 24, 0.97);
  tl.fromTo('#s3-perso', { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 10.30);
  pop('#s3-pro', 10.45, 0.45, 24, 0.97);
  tl.set('#s3-price', { opacity: 0 }, 0);
  tl.to('#s3-price', { opacity: 1, duration: 0.18, ease: 'power1.out' }, 11.86);

  // =========================================================================
  // 5. TA FACTURE — 9 barres hachurées (12,95 -> 15,60 s)
  // Réf : 1re barre ~13,45 s, +0,20 s par barre, croissance ~0,40 s.
  // On anime les attributs height/y (pas scaleY) pour garder le contour net.
  // =========================================================================
  pop('#s3b-bars', 13.10, 0.45, 24, 0.97);
  var chart = $('#s3b-chart');
  var H = 146, W = 492, GAP = 12, N = 9;
  var bw = (W - GAP * (N - 1)) / N;
  var vals = [0.164, 0.192, 0.226, 0.288, 0.377, 0.5, 0.658, 0.808, 0.993];
  chart.innerHTML = '<defs><pattern id="hatchD4" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">' +
    '<line x1="0" y1="0" x2="0" y2="10" stroke="#B8BCC4" stroke-width="3"/></pattern></defs>';
  vals.forEach(function (v, i) {
    var h = H * v;
    var r = document.createElementNS(NS, 'rect');
    r.setAttribute('x', String(i * (bw + GAP)));
    r.setAttribute('y', String(H));
    r.setAttribute('width', String(bw));
    r.setAttribute('height', '0');
    r.setAttribute('rx', '10');
    r.setAttribute('fill', 'url(#hatchD4)');
    r.setAttribute('stroke', '#0B0C0E');
    r.setAttribute('stroke-width', '3');
    chart.appendChild(r);
    tl.fromTo(r, { attr: { height: 0, y: H } },
      { attr: { height: h, y: H - h }, duration: 0.4, ease: 'power3.out' }, 13.45 + i * 0.20);
  });
  tl.fromTo('#s3b-pill', { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.2, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, 15.27);

  // =========================================================================
  // 6. CLOUDFLARE (15,60 -> 23,70 s)
  // =========================================================================
  tl.fromTo('#s4-tile', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, 16.80);
  tl.fromTo('#s4-word', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, 16.80);
  // Pilule « Gratuit bien plus longtemps » : absente 17,60-17,80, fantôme 17,90, pleine 18,00
  tl.fromTo('#s4-pill', { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.18, ease: 'back.out(1.5)', transformOrigin: 'left center' }, 17.84);
  pop('#s4-main', 19.05, 0.45, 24, 0.97);
  countTo($('#s4-count'), 0, 100000, 19.15, 0.58, '', 'power2.inOut');
  tl.fromTo('#s4-chip1', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 20.55);
  tl.fromTo('#s4-chip2', { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.25, ease: 'power2.out' }, 20.75);
  tl.fromTo('#s4-unlim', { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(1.7)', transformOrigin: 'left center' }, 21.45);
  pop('#s4-invoice', 22.25, 0.4, 24, 1);
  // « Pas de surprise » : présent dès ~23,05 s dans la référence
  tl.fromTo('#s4-surprise', { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.18, ease: 'back.out(1.7)', transformOrigin: '80% 50%' }, 23.03);
  // Sortie en fondu/flou (réf : net à 23,30 ; ~35 % + flou à 23,40 ; fantômes à 23,50 ; fini à 23,60).
  // Le décor s'efface plus vite que la carte Facture (encore ~70 % à 23,40) ; la pilule « Pas de surprise »
  // (hors carte) reste nette jusqu'à ~23,52 puis s'efface à son tour.
  tl.to(['#s4-tile', '#s4-word', '#s4-pill', '#s4-main', '#s4-chips', '#s4-unlim', '#scene-cloudflare .mascot'],
    { opacity: 0, filter: 'blur(8px)', duration: 0.25, ease: 'power3.out' }, 23.33);
  tl.to('#s4-invoice', { opacity: 0, filter: 'blur(4px)', duration: 0.22, ease: 'power2.out' }, 23.36);
  tl.to('#s4-surprise', { opacity: 0, duration: 0.11, ease: 'power1.in' }, 23.52);

  // =========================================================================
  // 7. UNE SEULE PLATEFORME (23,40 -> 29,00 s) — track 2, par-dessus la sortie Cloudflare
  // =========================================================================
  // Entrée rapide : papier en fondu 23,40 -> 23,55, carte opaque dès ~23,52
  tl.fromTo('#scene-platform .paper', { opacity: 0 }, { opacity: 1, duration: 0.15, ease: 'power1.out' }, 23.4);
  tl.fromTo('#s5-card', { opacity: 0, y: 18, scale: 0.98 }, { opacity: 1, y: 0, scale: 1, duration: 0.14, ease: 'power3.out' }, 23.4);
  // Pilules : apparition sur place (fondu + pop), une à une : 24,93 / 25,45 / 26,25 s
  var rows = $all('#s5-chips .chip');
  var rowTimes = [24.93, 25.45, 26.25];
  rows.forEach(function (row, i) {
    tl.fromTo(row, { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.14, ease: 'power3.out', transformOrigin: 'left center' }, rowTimes[i]);
  });
  // Badge « 1 SEULE PLATEFORME » : pop à 26,93 s (absent à 26,90, en place dès 27,10)
  tl.fromTo('#s5-badge', { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, 26.93);
  // Carte « Ailleurs : 5 comptes » (27,78 s), vignettes (27,84 -> 28,1 s), trait (28,32 -> 28,54 s)
  pop('#s5-comptes', 27.78, 0.25, 20, 1);
  tl.fromTo('.comptes-row i', { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.12, ease: 'back.out(1.6)', stagger: 0.055 }, 27.84);
  tl.fromTo('#s5-strike', { scaleX: 0 }, { scaleX: 1, duration: 0.22, ease: 'power2.out' }, 28.32);

  // =========================================================================
  // 8. CLAUDE + SKILLS CLOUDFLARE (28,90 -> 36,80 s)
  // =========================================================================
  pop('#s6-claude', 29.00, 0.45, 24, 0.97);
  // Pilule « Skills Cloudflare » : absente 30,10, pleine 30,20 -> 30,12
  tl.fromTo('#s6-skill', { opacity: 0, y: -8 }, { opacity: 1, y: 0, duration: 0.22, ease: 'back.out(1.5)' }, 30.12);
  // « Installés » : ~50 % à 31,20, plein 31,30
  tl.fromTo('#s6-installed', { opacity: 0, y: -8 }, { opacity: 1, y: 0, duration: 0.20, ease: 'back.out(1.5)' }, 31.13);
  // frappe du prompt : 32,24 -> 33,84 s (« Mets » à 32,3, texte complet à 33,8-33,9)
  var PROMPT = 'Mets mon projet en ligne, avec une base de données.';
  var typed = $('#s6-typed');
  var oType = { n: 0 };
  tl.set('#s6-prompt', { opacity: 0 }, 0);
  tl.set('#s6-prompt', { opacity: 1 }, 32.0);
  tl.to(oType, {
    n: PROMPT.length, duration: 1.6, ease: 'none',
    onUpdate: function () { typed.textContent = PROMPT.slice(0, Math.round(oType.n)); }
  }, 32.24);
  tl.to('#s6-caret', { opacity: 0.15, duration: 0.22, repeat: 30, yoyo: true, ease: 'steps(1)' }, 29.0);
  // Carte « Claude crée tout » : absente 33,9, titre fantôme 34,0, pleine + check 1 à 34,2
  pop('#s6-create', 33.88, 0.32, 24, 0.97);
  var checkTimes = [34.12, 34.36, 35.30];
  $all('[data-check]').forEach(function (row, i) {
    var at = checkTimes[i];
    tl.fromTo(row.querySelector('svg'), { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.15, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, at);
    tl.fromTo(row.querySelector('span'), { opacity: 0.3 }, { opacity: 1, duration: 0.12 }, at);
  });
  // URL : absente 35,4, floue 35,5, pleine 35,6 ; badge 0$ : absent 35,6, plein 35,7
  tl.fromTo('#s6-link', { opacity: 0 }, { opacity: 1, duration: 0.16, ease: 'power2.out' }, 35.47);
  tl.fromTo('#s6-zero', { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.22, ease: 'back.out(1.7)', transformOrigin: '50% 50%' }, 35.62);
  tl.to(['#s6-claude', '#s6-create'], { opacity: 0, filter: 'blur(8px)', duration: 0.28, ease: 'power2.in' }, 36.28);

  // =========================================================================
  // 9. COMPARATIF VERCEL / CLOUDFLARE (36,60 -> 41,04 s)
  // Mesures ref (images indexees a 30 i/s) : Vercel ~36,6-36,8, sous-titre ~37,15-37,35,
  // Cloudflare 37,89-38,1, titre net 38,1, « Sans stresser » 38,68-38,88,
  // Vercel s'estompe 39,27 -> 39,47 (opacite 0,60), cadre + curseur 39,26 -> 39,50,
  // pilule « Prends Cloudflare » 39,37 -> 39,47.
  // =========================================================================
  tl.fromTo('#s7-vercel', { opacity: 0, x: -26, scale: 0.97 }, { opacity: 1, x: 0, scale: 1, duration: 0.45, ease: 'power3.out' }, 36.65);
  tl.fromTo('#s7-vercel .card-sub', { opacity: 0 }, { opacity: 1, duration: 0.2, ease: 'power1.out' }, 37.15);
  tl.fromTo('#s7-cloudflare', { opacity: 0, x: 26, scale: 0.97 }, { opacity: 1, x: 0, scale: 1, duration: 0.42, ease: 'power3.out' }, 37.89);
  tl.fromTo('#s7-cloudflare .card-sub', { opacity: 0 }, { opacity: 1, duration: 0.20, ease: 'power1.out' }, 38.68);
  tl.to('#s7-vercel', { opacity: 0.60, duration: 0.22, ease: 'power1.out' }, 39.27);
  tl.fromTo('#s7-frame', { opacity: 0, scale: 0.96 }, { opacity: 1, scale: 1, duration: 0.24, ease: 'power2.out', transformOrigin: '50% 50%' }, 39.26);
  tl.fromTo('#s7-pill', { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.10, ease: 'power2.out' }, 39.37);
  tl.fromTo('#s7-cursor', { opacity: 0, x: 14, y: 20 }, { opacity: 1, x: 0, y: 0, duration: 0.30, ease: 'power2.out' }, 39.24);
  // Sortie croisee vers le CTA (40,84 -> 41,04). Le papier du comparatif s'efface tres vite
  // (40,82 -> 40,88) pour ne pas voiler le titre « Commente » du CTA (ref : net des 40,93) ;
  // cartes, cadre, pilule, curseur et mascotte s'effacent et se floutent jusqu'a 41,02.
  tl.to(['#scene-compare .paper'], { opacity: 0, duration: 0.06, ease: 'power1.out' }, 40.82);
  tl.to(['#s7-vercel', '#s7-cloudflare', '#s7-frame', '#s7-pill', '#s7-cursor', '#scene-compare .mascot'], { opacity: 0, filter: 'blur(6px)', duration: 0.18, ease: 'power1.in' }, 40.84);

  // =========================================================================
  // 10. CTA FINAL (40,82 -> 44,10 s ; clip pose a 40,20 mais transparent)
  // Mesures ref : papier blanc ~40,88 ; « Commente » 40,86 -> 40,94 ;
  // degrade bleu 40,96 -> 41,26 ; grande mascotte 40,97 -> 41,23 ;
  // boite CLOUDFLARE 41,10 -> 41,18 ; carte prompt ~42,22.
  // =========================================================================
  tl.set('#s8-paper', { opacity: 0 }, 0);
  tl.set('#s8-grad', { opacity: 0 }, 0);
  tl.to('#s8-paper', { opacity: 1, duration: 0.06, ease: 'power1.out' }, 40.82);
  tl.to('#s8-grad', { opacity: 1, duration: 0.30, ease: 'none' }, 40.96);
  tl.fromTo('#s8-mascot', { opacity: 0, scale: 0.92, y: 20 }, { opacity: 1, scale: 1, y: 0, duration: 0.22, ease: 'power2.out', transformOrigin: '50% 100%' }, 40.96);
  tl.fromTo('#s8-comment', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.08, ease: 'power2.out' }, 40.86);
  tl.fromTo('#s8-word', { opacity: 0, scale: 0.86 }, { opacity: 1, scale: 1, duration: 0.08, ease: 'power2.out', transformOrigin: '50% 50%' }, 41.10);
  tl.fromTo('#s8-prompt', { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.24, ease: 'power3.out' }, 42.22);
  // durée totale explicite (44,1 s) pour que le moteur sache jusqu'où chercher
  tl.to({}, { duration: 0.001 }, DATA.duration - 0.01);

  // ---------- contrat HyperFrames ----------
  window.__timelines = window.__timelines || {};
  window.__timelines[DATA.id] = tl;
})();
