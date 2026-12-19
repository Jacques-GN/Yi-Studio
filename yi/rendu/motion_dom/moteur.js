/* Moteur de motion DOM déterministe (yi, yi/rendu/motion_dom).
   Un module = un passage : HTML et CSS réels (vraie perspective 3D, vraies polices, filtres), posés par une fonction pure du temps.
   Contrat : window.ready (promesse), window.renderAt(t) (t local en secondes, pose l'état exact), window.scenes[0] = {frames, alpha, fps, width, height},
   window.audioEvents() = [{t, role, poids, gesture}]. Aucune horloge, aucune animation CSS : tout l'état dépend de t.
   Hôte : hote.html?m=<id> servi par rendu.cjs. Voir LISEZMOI.md. */
(function () {
  'use strict';
  const E = (window.E = {});
  // identité visuelle de la chaîne (yi/visuel.py, servie par rendu.cjs) : {fond, couleurs: {papier, encre, accent, blanc,
  // gris, filet, grain, ombre, ombre_nette, sur_accent}, polices: {titre: {famille, graisse, interlettre, italique},
  // texte: {famille}}}, aussi en variables CSS --id-* (--id-accent, --id-police-titre…). Le socle d'un module les lit.
  E.identite = window.YI_IDENTITE || null;
  E.clamp =(x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  E.lerp = (a, b, k) => a + (b - a) * k;
  E.prog = (t, a, b) => E.clamp((t - a) / (b - a));
  E.eo = k => 1 - Math.pow(1 - k, 3);
  E.eo5 = k => 1 - Math.pow(1 - k, 5);
  E.ei = k => k * k * k;
  E.eio = k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  E.back = (k, s = 1.4) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2);
  // ressort amorti (pop : dépassement léger puis stabilisation)
  E.spring = (k, f = 4.2, d = 5.5) => (k <= 0 ? 0 : k >= 1.6 ? 1 : 1 - Math.exp(-d * k) * Math.cos(f * Math.PI * k));
  let seed = 7;
  E.rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  E.seed = s => (seed = s);

  // ---- voix : temps local d'un mot (n-ième occurrence après le début du module)
  E.T0 = 0;
  E.mots = liste => (window.WORDS = liste); // mots horodatés {w, t, fin} en secondes sur l'horloge du film (mots.js du projet)
  const norm = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9'-]/g, '').replace(/^['-]+|['-]+$/g, '');
  E.w = (mot, n = 0, fin = false) => {
    const m = norm(mot);
    const hits = (window.WORDS || []).filter(x => x.t >= E.T0 - 0.3 && norm(x.w) === m);
    if (!hits[n]) throw new Error('mot absent : ' + mot + ' #' + n);
    return (fin ? hits[n].fin : hits[n].t) - E.T0;
  };
  E.wf = (mot, n = 0) => E.w(mot, n, true);

  // ---- sons. Le son vient de l'animation : on marque l'élément animé, jamais un instant ni un fichier.
  //   data-son="carte" (et data-poids="secondaire") sur l'élément, ou E.son(element, 'carte', 'secondaire') dans build.
  // À chaque image, le moteur relève l'état de chaque élément marqué (window.etatSons) ; le kit en tire l'instant où il
  // se pose (ou part, selon le rôle) et y joue la prise du rôle dans la palette du créateur (palette.json de la banque).
  // Un son sans élément, rare et signalé : E.son(t, role, poids, geste). Ancienne forme « hors palette » :
  // E.son(t, sample, gainDb, geste).
  E.ROLES = ['carte', 'glisse', 'transition', 'clic', 'trace', 'compteur', 'impact', 'coche', 'mot', 'tampon', 'frappe', 'entree', 'notif'];
  E.POIDS = ['principal', 'secondaire'];
  E.sons = [];
  const verifierSon = (role, poids, ou) => {
    if (!E.ROLES.includes(role)) throw new Error('son' + ou + ' : rôle « ' + role + ' » inconnu (rôles : ' + E.ROLES.join(', ') + ')');
    if (!E.POIDS.includes(poids)) throw new Error('son ' + role + ou + ' : poids « ' + poids + ' » (principal ou secondaire)');
  };
  E.son = (t, a, b = 'principal', c) => {
    if (t instanceof Element) { verifierSon(a, b, ''); t.dataset.son = a; t.dataset.poids = b; if (c) t.dataset.geste = c; return t; }
    if (typeof b === 'number') return E.sons.push({ t: +t.toFixed(3), sample: a, gainDb: b, gesture: c });
    verifierSon(a, b, ' à ' + t + ' s');
    return E.sons.push({ t: +t.toFixed(3), role: a, poids: b, gesture: c });
  };
  const marques = () => [...document.querySelectorAll('[data-son]')];
  window.sonsElements = () => marques().map((el, n) => {
    const role = el.dataset.son, poids = el.dataset.poids || 'principal';
    verifierSon(role, poids, ' (data-son)');
    const cls = (el.getAttribute('class') || el.tagName.toLowerCase()).split(/\s+/)[0];
    return { n, role, poids, nom: el.dataset.geste || el.id || `${cls}#${n}` };
  });
  const hache = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return h; };
  // état propre de chaque élément marqué : [opacité calculée avec ses parents, a, b, c, d, e, f de sa transformation,
  // gauche, haut, largeur, hauteur dans son parent, tracé (stroke-dashoffset), empreinte du texte]
  window.etatSons = () => marques().map(el => {
    let op = 1, vu = true;
    for (let x = el; x && x.nodeType === 1; x = x.parentElement) { const c = getComputedStyle(x); op *= +c.opacity; if (c.display === 'none' || c.visibility === 'hidden') vu = false; }
    const cs = getComputedStyle(el), m = new DOMMatrixReadOnly(cs.transform && cs.transform !== 'none' ? cs.transform : undefined);
    let w = el.offsetWidth, h = el.offsetHeight;
    if (w === undefined && el.getBBox) { try { const b = el.getBBox(); w = b.width; h = b.height; } catch (e) { w = h = 0; } }
    return [vu ? op : 0, m.a, m.b, m.c, m.d, m.e, m.f, el.offsetLeft || 0, el.offsetTop || 0, w || 0, h || 0,
      parseFloat(cs.strokeDashoffset) || 0, hache(el.textContent || '')].map(v => Math.round(v * 1e4) / 1e4);
  });
  window.audioEvents = () => E.sons.filter(e => e.t >= 0);

  // ---- DOM
  E.el = (tag, cls, parent, html) => {
    const d = document.createElement(tag);
    if (cls) d.className = cls;
    if (html != null) d.innerHTML = html;
    (parent || E.stage).appendChild(d);
    return d;
  };
  E.css = (el, o) => { for (const k in o) el.style[k] = o[k]; return el; };
  E.tf = (el, s, o) => { el.style.transform = s; if (o != null) el.style.opacity = o; };
  const imgs = [];
  E.img = (src, cls, parent) => { const i = E.el('img', cls, parent); i.src = src; i.decoding = 'sync'; imgs.push(i); return i; };

  // papier déchiré : polygone à bords irréguliers (graine fixe), fond tramé optionnel
  E.dechire = (w, h, s = 3, amp = 9) => {
    E.seed(s * 97 + 13);
    const pts = [], step = 22;
    for (let x = 0; x <= w; x += step) pts.push([x, (E.rand() - 0.2) * amp]);
    for (let y = 0; y <= h; y += step) pts.push([w + (E.rand() - 0.8) * amp * 0.6, y]);
    for (let x = w; x >= 0; x -= step) pts.push([x, h + (E.rand() - 0.8) * amp]);
    for (let y = h; y >= 0; y -= step) pts.push([(E.rand() - 0.2) * amp * 0.6, y]);
    return 'polygon(' + pts.map(p => `${(p[0] / w * 100).toFixed(2)}% ${(p[1] / h * 100).toFixed(2)}%`).join(',') + ')';
  };
  E.papier = (parent, x, y, w, h, couleur, s, rot = 0, trame = true) => {
    const d = E.el('div', 'abs', parent);
    E.css(d, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', background: couleur, clipPath: E.dechire(w, h, s),
      transform: `rotate(${rot}deg)`, filter: 'drop-shadow(0 10px 18px rgba(30,20,12,.3))' });
    if (trame) E.el('div', 'trame', d);
    return d;
  };
  E.scotch = (parent, x, y, w, rot) => E.css(E.el('div', 'scotch', parent), { left: x + 'px', top: y + 'px', width: w + 'px', height: '38px', transform: `rotate(${rot}deg)` });

  // cercle tracé à la main : path svg, révélé par dashoffset (k de 0 à 1)
  E.cercle = (parent, cx, cy, rx, ry, couleur, ep = 6) => {
    couleur = couleur || getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#e07a5f';
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('width', 10); svg.setAttribute('height', 10);
    svg.style.left = '0px'; svg.style.top = '0px';
    const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    let d = '';
    for (let i = 0; i <= 64; i++) {
      const a = -2.2 + (i / 64) * Math.PI * 2.25, r = 1 + 0.045 * Math.sin(i * 0.7);
      const X = cx + Math.cos(a) * rx * r, Y = cy + Math.sin(a) * ry * r + i * 0.35;
      d += (i ? 'L' : 'M') + X.toFixed(1) + ' ' + Y.toFixed(1);
    }
    p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', couleur);
    p.setAttribute('stroke-width', ep); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round');
    svg.appendChild(p); (parent || E.stage).appendChild(svg);
    const L = p.getTotalLength(); p.style.strokeDasharray = L;
    return k => { p.style.strokeDashoffset = L * (1 - k); };
  };

  // groupe de mots centré : mots posés à leur place finale, mot d'accent dans la police et la couleur d'accent du thème
  // opts.entree : 'monte' (montée de 20 px en 0,4 s, défaut), 'franche' (hard in : le mot paraît à son instant, sans
  // fondu ni glissement) ou 'machine' (type-on : le mot s'écrit de gauche à droite en ~0,045 s par lettre)
  E.groupe = (parent, mots, opts = {}) => {
    const g = E.el('div', 'coop abs', parent);
    E.css(g, { left: '0', width: E.W + 'px', textAlign: 'center', top: (opts.y ?? Math.round(E.H * 0.833)) + 'px', fontSize: (opts.size ?? 66) + 'px' });
    if (opts.color) g.style.color = opts.color;
    const spans = mots.map(([txt, acc], i) => {
      const s = E.el('span', 'mot' + (acc ? ' acc' : ''), g, txt);
      if (acc) s.style.fontSize = '1.12em';
      if (i < mots.length - 1) g.appendChild(document.createTextNode(' '));
      return s;
    });
    return { g, spans, entree: opts.entree || 'monte' };
  };
  // mots posés au fil de la voix ; la ligne reste centrée sur les mots déjà dits (glissement doux, pas de saut)
  E.montrerMots = (grp, temps, t, fin, centrer = true) => {
    if (!grp.mes) grp.mes = grp.spans.map(s => [s.offsetLeft, s.offsetWidth]);
    const entree = grp.entree || 'monte';
    let cx = null;
    grp.spans.forEach((s, i) => {
      const out = fin != null ? 1 - E.eo(E.prog(t, fin, fin + 0.22)) : 1;
      if (entree === 'franche') {
        s.style.opacity = (t >= temps[i] ? 1 : 0) * out;
        s.style.transform = `translateY(${-(1 - out) * 10}px)`;
      } else if (entree === 'machine') {
        const duree = Math.max(0.12, 0.045 * (s.textContent || '').length);
        const k = E.prog(t, temps[i], temps[i] + duree);
        s.style.opacity = (t >= temps[i] ? 1 : 0) * out;
        s.style.clipPath = k >= 1 ? 'none' : `inset(0 ${(1 - k) * 100}% 0 0)`;
        s.style.transform = `translateY(${-(1 - out) * 10}px)`;
      } else {
        const k = E.eo(E.prog(t, temps[i] - 0.12, temps[i] + 0.28));
        s.style.opacity = k * out;
        s.style.transform = `translateY(${(1 - k) * 20 - (1 - out) * 10}px)`;
      }
    });
    if (centrer) {
      const m = grp.mes, L = m[0][0];
      // bord droit des mots dits, interpolé pendant l'apparition du dernier mot
      let R = m[0][0] + m[0][1];
      for (let i = 1; i < m.length; i++) { const k = E.eio(E.prog(t, temps[i] - 0.14, temps[i] + 0.22)); R = E.lerp(R, m[i][0] + m[i][1], k); }
      const full = (m[0][0] + m[m.length - 1][0] + m[m.length - 1][1]) / 2;
      grp.g.style.transform = `translateX(${full - (L + R) / 2}px)`;
    }
  };
  // séquence d'images réelles (rush) : set(i) pose l'image i et attend son décodage
  E.seq = (dir, n, cls, parent, ext = 'jpg', prefixe = '') => {
    const i = E.el('img', cls, parent); let cur = -1;
    const src = k => `${dir}/${prefixe}${String(k).padStart(4, '0')}.${ext}`;
    return { img: i, n, set: async k => { k = Math.max(0, Math.min(n - 1, Math.round(k))); if (k === cur) return; cur = k; i.src = src(k); await i.decode().catch(() => {}); } };
  };
  // ---- module
  // def = {id, t0 (début du passage sur l'horloge du film, s), dur (s), alpha (calque transparent sur la caméra), fps (défaut 60),
  //        format ('1920x1080' par défaut ; '1080x1920' pour un short vertical, avec fps: 30 pour s'aligner sur Remotion),
  //        titre, build(stage), sons(), render(t)}
  E.W = 1920; E.H = 1080;
  // le rendu peut imposer la cadence, le nombre d'images, le format et le départ de l'horloge (hote.html?ips=&images=&format=&t0=)
  E.module = def => {
    const q = new URLSearchParams(location.search);
    if (q.get('ips')) def.fps = +q.get('ips');
    if (q.get('images')) def.dur = +q.get('images') / (def.fps || 60);
    if (q.get('format')) def.format = q.get('format');
    if (q.get('t0')) def.t0 = +q.get('t0');
    E.def = def; E.T0 = def.t0 || 0;
    const m = /^(\d{3,4})x(\d{3,4})$/.exec(def.format || '1920x1080');
    if (!m) throw new Error('format invalide : ' + def.format);
    E.W = +m[1]; E.H = +m[2];
  };
  window.ready = (async () => {
    await new Promise(r => (document.readyState === 'complete' ? r() : window.addEventListener('load', r)));
    E.stage = document.getElementById('stage');
    for (const el of [document.documentElement, document.body]) { el.style.width = E.W + 'px'; el.style.height = E.H + 'px'; }
    const def = E.def;
    if (!def.alpha) document.body.classList.add('opaque');
    await def.build(E.stage);
    await document.fonts.ready;
    const cs = getComputedStyle(document.documentElement), pt = cs.getPropertyValue('--police-titre').trim(), pa = cs.getPropertyValue('--police-accent').trim();
    await Promise.all([`700 40px ${pt}`, `500 40px ${pt}`, `400 40px ${pt}`, `italic 600 40px ${pa}`].map(f => document.fonts.load(f).catch(() => {})));
    if (E.identite) { const P = E.identite.polices, g = P.titre.graisse;
      await Promise.all([`${g} 40px ${P.titre.famille}`, `italic ${g} 40px ${P.titre.famille}`, `700 40px ${P.titre.famille}`,
        `400 40px ${P.texte.famille}`, `600 40px ${P.texte.famille}`, `700 40px ${P.texte.famille}`].map(f => document.fonts.load(f).catch(() => {}))); }
    await Promise.all(imgs.map(i => (i.complete && i.naturalWidth ? i.decode().catch(() => {}) : new Promise(r => { i.onload = () => i.decode().then(r, r); i.onerror = () => { console.error('image ' + i.src); r(); }; }))));
    const fps = def.fps || 60;
    window.scenes = [{ frames: Math.round(def.dur * fps), alpha: !!def.alpha, fps, title: def.titre, width: E.W, height: E.H, t0: E.T0 }];
    if (def.sons) def.sons();
    window.sonsElements();                    // un rôle ou un poids faux arrête la carte ici
    await def.render(0);
  })();
  window.renderAt = async t => { await E.def.render(t); };
})();
