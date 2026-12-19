#!/usr/bin/env node
// Rendu d'un module de motion DOM, image par image, par capture d'écran de Chrome sans interface (yi/rendu/motion_dom).
// Sert lui-même les fichiers : /moteur/* depuis ce dossier, le reste depuis la racine du projet de motion
// (theme.css, mots.js, commun.js, modules/<id>.js, assets/…). Écrit <racine>/renders/<id>.mp4 (H.264, BT.709)
// ou <id>.mov (ProRes 4444 avec transparence si le module déclare alpha), <id>.webm avec --webm (VP9 avec alpha),
// <racine>/audio/<id>.wav (sons internes) et <racine>/qa/logs/<id>.json. Écritures atomiques.
// Ce script est appelé par yi (yi motion …), qui pose la priorité basse et le verrou des rendus lourds.
//
// Usage :
//   node rendu.cjs <racine> <id> [--sons <banque>] [--clic <clic.wav>] [--sons-bruts] [--sous-images N] [--webm]
//                  [--capture jpeg|png] [--affichage N] [--encodeur x264|videotoolbox] [--fils N]
//                  [--ips N] [--images N] [--format LxH] [--t0 s]   (imposés au module, sinon ceux de E.module)
//   node rendu.cjs <racine> <id> --controle t1,t2,…  [--dossier qa/<id>]   (images PNG de contrôle, pas de vidéo)
//   node rendu.cjs <racine> <id> --determinisme t1,t2                     (deux rendus du même instant comparés)
//   node rendu.cjs <racine> <id> --mesurer N                              (window.mesure() une image sur N, sans capture)
//   node rendu.cjs --verifier                                             (Playwright et Chromium démarrent-ils ?)
// --sons : dossier de bruitages avec catalogue.json (dans le dossier ou son parent) ({assets: [{id, peak_time_seconds}]}) et <id>.wav à 48 kHz ;
//          sans banque, aucun WAV n'est écrit et le journal le dit. --clic : son du « word_click » des mots animés.
// --sons-bruts : aucun son mixé ici, les événements bruts vont au journal (la palette du kit fait le son).
// --capture jpeg (défaut, qualité 95) ou png ; un module alpha capture toujours en PNG (transparence).
// --affichage N : images d'affichage attendues après renderAt(t) avant la capture (2 par défaut, vérifié par --determinisme).
// --encodeur : videotoolbox (matériel, défaut sur macOS) ou x264 (défaut ailleurs).
// --sous-images N : flou de mouvement par N sous-images moyennées (obturateur 180°), N fois plus long.
// YI_RENDU_CHARGEMENT_MS : délai de chargement de hote.html (120 s par défaut, au lieu des 30 s de Playwright).
// Playwright, dans cet ordre : PLAYWRIGHT_PATH (chemin du paquet), require('playwright') ou 'playwright-core',
// puis <YI_RUNTIME_RENDU>/node_modules/playwright (dossier réglé dans yi.toml, [montage] runtime_rendu).
const fs = require('fs'), path = require('path'), http = require('http'), crypto = require('crypto');
const { spawn } = require('child_process'), { once } = require('events');
const RUNTIME = process.env.YI_RUNTIME_RENDU || '';
const INSTALLER = `mkdir -p "${RUNTIME || '<runtime_rendu>'}" && cd "${RUNTIME || '<runtime_rendu>'}" && npm init -y >/dev/null && npm i playwright && npx playwright install chromium`;
let chromium, PW = null;
for (const c of [process.env.PLAYWRIGHT_PATH, 'playwright', 'playwright-core', RUNTIME && path.join(RUNTIME, 'node_modules', 'playwright')].filter(Boolean)) {
  try { ({ chromium } = require(c)); PW = c; break; } catch (e) { /* candidat suivant */ }
}
if (!chromium) { console.error(`Playwright introuvable (PLAYWRIGHT_PATH, playwright, playwright-core, ${RUNTIME || 'runtime_rendu non réglé'}).\nInstaller le runtime, une fois :\n  ${INSTALLER}`); process.exit(5); }

const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const LANCEMENT = ['--force-color-profile=srgb', '--disable-lcd-text', '--font-render-hinting=none'];

if (args[0] === '--verifier') {
  chromium.launch({ headless: true, args: LANCEMENT }).then(async b => { const v = b.version(); await b.close(); console.log(JSON.stringify({ playwright: PW, chromium: v })); })
    .catch(e => { console.error(`Chromium de Playwright ne démarre pas (paquet : ${PW}) : ${String(e.message || e).split('\n')[0]}\n  ${INSTALLER}`); process.exit(5); });
} else {
  principal().catch(e => { console.error(e); process.exit(1); });
}

function principal() {
const RACINE = path.resolve(args[0] || ''), ID = args[1];
if (!ID || !fs.existsSync(path.join(RACINE, 'modules', ID + '.js'))) { console.error('module introuvable : ' + path.join(RACINE, 'modules', ID + '.js')); process.exit(2); }
const MOTEUR = __dirname, SUB = +(opt('--sous-images') || 1), SR = 48000;
const CAPTURE = opt('--capture') || 'jpeg';
const AFFICHAGE = Math.max(1, +(opt('--affichage') || 2));
const ENCODEUR = opt('--encodeur') || (process.platform === 'darwin' ? 'videotoolbox' : 'x264');
const FILS = String(Math.max(1, +(opt('--fils') || 2)));
if (!['jpeg', 'png'].includes(CAPTURE)) { console.error('--capture : jpeg ou png'); process.exit(2); }
if (!['videotoolbox', 'x264'].includes(ENCODEUR)) { console.error('--encodeur : videotoolbox ou x264'); process.exit(2); }
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.otf': 'font/otf', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.json': 'application/json',
  '.mp4': 'video/mp4', '.webm': 'video/webm' };

// ---- serveur statique local (127.0.0.1, port libre), confiné au moteur et à la racine du projet
const IDENTITE_JSON = process.env.YI_IDENTITE_JSON || 'null', IDENTITE_CSS = process.env.YI_IDENTITE_CSS || '', POLICES = process.env.YI_POLICES || '';
function servir() {
  const srv = http.createServer((q, r) => {
    let u = decodeURIComponent(q.url.split('?')[0]);
    // l'identité visuelle de la chaîne, donnée par yi (yi/visuel.py) : valeurs, variables --id-* et polices du duo
    if (u === '/moteur/identite.js') { r.writeHead(200, { 'Content-Type': 'text/javascript' }); return r.end(`window.YI_IDENTITE=${IDENTITE_JSON};\n`); }
    if (u === '/moteur/identite.css') { r.writeHead(200, { 'Content-Type': 'text/css' }); return r.end(IDENTITE_CSS); }
    if (u.startsWith('/moteur/polices/')) {
      const nom = path.basename(u), fp = POLICES && path.join(POLICES, nom);
      if (!fp || !/^[\w.-]+\.(ttf|otf|woff2)$/.test(nom)) { r.writeHead(404); return r.end(); }
      return fs.readFile(fp, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[path.extname(nom).toLowerCase()] }); r.end(d); });
    }
    const base = u.startsWith('/moteur/') ? MOTEUR : RACINE; if (u.startsWith('/moteur/')) u = u.slice(7);
    const f = path.normalize(path.join(u === '/hote.html' ? MOTEUR : base, u));
    if (!(f === MOTEUR || f.startsWith(MOTEUR + path.sep) || f.startsWith(RACINE + path.sep))) { r.writeHead(403); return r.end(); }
    fs.readFile(f, (e, d) => {
      if (e) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'Content-Type': TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream' }); r.end(d);
    });
  });
  return new Promise(ok => srv.listen(0, '127.0.0.1', () => ok(srv)));
}

// ---- son (sans palette) : un son au plus toutes les 0,25 s, le clic de mot l'emporte, pic du son posé sur l'instant
function lireWav(f) {
  const b = fs.readFileSync(f); let o = 12, fmt = null, data = null;
  while (o < b.length - 8) { const id = b.toString('ascii', o, o + 4), sz = b.readUInt32LE(o + 4);
    if (id === 'fmt ') fmt = { ch: b.readUInt16LE(o + 10), sr: b.readUInt32LE(o + 12), bits: b.readUInt16LE(o + 22) }; else if (id === 'data') data = b.subarray(o + 8, o + 8 + sz); o += 8 + sz + (sz % 2); }
  if (fmt.sr !== SR) throw Error('fréquence ' + fmt.sr + ' : ' + f);
  const bps = fmt.bits / 8, n = Math.floor(data.length / (bps * fmt.ch)), L = new Float32Array(n), R = new Float32Array(n);
  for (let i = 0; i < n; i++) for (let c = 0; c < fmt.ch; c++) { const p = (i * fmt.ch + c) * bps;
    const v = fmt.bits === 16 ? data.readInt16LE(p) / 32768 : fmt.bits === 24 ? data.readIntLE(p, 3) / 8388608 : data.readFloatLE(p);
    if (c === 0) { L[i] = v; if (fmt.ch === 1) R[i] = v; } else if (c === 1) R[i] = v; }
  return { L, R };
}
function ecrireWav24(f, L, R) {
  const n = L.length, b = Buffer.alloc(44 + n * 6); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 6, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16);
  b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 6, 28); b.writeUInt16LE(6, 32); b.writeUInt16LE(24, 34); b.write('data', 36); b.writeUInt32LE(n * 6, 40);
  for (let i = 0; i < n; i++) { b.writeIntLE(Math.max(-8388608, Math.min(8388607, Math.round(L[i] * 8388607))), 44 + i * 6, 3); b.writeIntLE(Math.max(-8388608, Math.min(8388607, Math.round(R[i] * 8388607))), 47 + i * 6, 3); }
  fs.writeFileSync(f + '.tmp', b); fs.renameSync(f + '.tmp', f);
}
// Ancien comportement, sans palette.json dans la banque : `sample` nommé par la carte, gain de la carte. Avec une palette,
// --sons-bruts : les événements partent tels quels au journal et le kit (yi/rendu/motion_dom/palette.py) fait le son.
function nettoyer(ev) {
  ev = ev.slice().sort((a, b) => a.t - b.t); const out = [], clic = e => e.sample === 'word_click';
  for (const e of ev) { const d = out[out.length - 1]; if (d && e.t - d.t < 0.25) { if (clic(e) && !clic(d)) out[out.length - 1] = e; continue; } out.push(e); }
  const alertes = []; let prec = null;
  for (const e of out) if (!clic(e) && e.sample) { if (prec && prec.sample === e.sample) alertes.push(`${e.sample} répété à ${e.t.toFixed(2)} s`); prec = e; }
  if (out.some(e => !e.sample)) alertes.push('sons par rôle sans palette.json dans la banque : muets');
  return { out, alertes };
}
function mixer(ev, secondes, sortie, banque, clic) {
  const fc = [path.join(banque, 'catalogue.json'), path.join(banque, '..', 'catalogue.json')].find(f => fs.existsSync(f));
  const cat = fc ? JSON.parse(fs.readFileSync(fc)).assets : [], pic = Object.fromEntries(cat.map(a => [a.id, a.peak_time_seconds || 0]));
  pic.word_click = 0.007; const cache = {}, manquants = new Set(), n = Math.round(secondes * SR), L = new Float32Array(n), R = new Float32Array(n);
  for (const e of ev) {
    if (!e.sample) { manquants.add(`rôle ${e.role} (palette.json absente de la banque)`); continue; }
    const f = e.sample === 'word_click' ? clic : path.join(banque, e.sample + '.wav'); if (!f || !fs.existsSync(f)) { manquants.add(e.sample); continue; }
    const s = cache[f] || (cache[f] = lireWav(f)), g = Math.pow(10, e.gainDb / 20), st = Math.round((e.t - (pic[e.sample] || 0)) * SR);
    for (let i = 0; i < s.L.length && st + i < n; i++) if (st + i >= 0) { L[st + i] += s.L[i] * g; R[st + i] += s.R[i] * g; }
  }
  let pk = 0; for (let i = 0; i < n; i++) pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i]));
  if (pk > 0.89) { const k = 0.89 / pk; for (let i = 0; i < n; i++) { L[i] *= k; R[i] *= k; } pk = 0.89; }
  ecrireWav24(sortie, L, R); return { crete: pk > 0 ? +(20 * Math.log10(pk)).toFixed(2) : null, manquants: [...manquants] };
}

return (async () => {
  const srv = await servir(), port = srv.address().port;
  let b;
  try { b = await chromium.launch({ headless: true, args: LANCEMENT }); }
  catch (e) { srv.close(); console.error(`Chromium de Playwright ne démarre pas (paquet : ${PW}) : ${String(e.message || e).split('\n')[0]}\n  ${INSTALLER}`); process.exit(5); }
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  // chargement de hote.html : le défaut de Playwright (30 s) est trop court sur un PC lent (modules ES, mots.js) ;
  // YI_RENDU_CHARGEMENT_MS l'allonge encore, jamais en dessous de 5 s
  p.setDefaultNavigationTimeout(Math.max(5000, Number(process.env.YI_RENDU_CHARGEMENT_MS) || 120000));
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('response', r => { const u = r.url(); if (r.status() >= 400 && !/favicon|\/theme\.css|\/mots\.js|\/commun\.js/.test(u)) errs.push('HTTP ' + r.status() + ' ' + u); });
  const imposes = ['ips', 'images', 'format', 't0'].filter(k => opt('--' + k) != null).map(k => `&${k}=${encodeURIComponent(opt('--' + k))}`).join('');
  await p.goto(`http://127.0.0.1:${port}/hote.html?m=${encodeURIComponent(ID)}${imposes}`);
  await p.evaluate(() => window.ready);
  const sc = await p.evaluate(() => window.scenes[0]), fps = sc.fps || 60, frames = sc.frames, alpha = !!sc.alpha;
  // format du module (E.module({format: '1080x1920'})) : la fenêtre prend ses dimensions avant toute capture
  if ((sc.width || 1920) !== 1920 || (sc.height || 1080) !== 1080) { await p.setViewportSize({ width: sc.width, height: sc.height }); await p.evaluate(() => window.renderAt(0)); }
  // AFFICHAGE images d'affichage après la pose : la capture ne part jamais avant que le compositeur ait appliqué l'état
  const capture = alpha ? 'png' : CAPTURE;
  const prendre = () => capture === 'jpeg' ? p.screenshot({ type: 'jpeg', quality: 95, animations: 'disabled', caret: 'hide' })
    : p.screenshot({ type: 'png', omitBackground: alpha, animations: 'disabled', caret: 'hide' });
  const shot = async t => { await p.evaluate(async ([t, n]) => { await window.renderAt(t); for (let i = 0; i < n; i++) await new Promise(r => requestAnimationFrame(r)); }, [t, AFFICHAGE]); return prendre(); };
  const shotPng = async t => { await p.evaluate(async ([t, n]) => { await window.renderAt(t); for (let i = 0; i < n; i++) await new Promise(r => requestAnimationFrame(r)); }, [t, AFFICHAGE]);
    return p.screenshot({ type: 'png', omitBackground: alpha, animations: 'disabled', caret: 'hide' }); };
  const fin = async code => { await b.close(); srv.close(); process.exitCode = code; };
  const ecrireJson = (f, d) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + '.tmp', JSON.stringify(d, null, 1)); fs.renameSync(f + '.tmp', f); return f; };
  if (opt('--controle')) {
    const dir = path.resolve(RACINE, opt('--dossier') || path.join('qa', ID)); fs.mkdirSync(dir, { recursive: true });
    // un instant au-delà de la durée du module est ramené à la dernière image, et signalé
    const horsDuree = [], vues = new Set(), images = [];
    for (const t of opt('--controle').split(',').map(Number)) {
      if (Math.round(t * fps) > frames - 1) horsDuree.push(t);
      const f = Math.min(frames - 1, Math.max(0, Math.round(t * fps))); if (vues.has(f)) continue; vues.add(f);
      const nom = path.join(dir, `${ID}-f${String(f).padStart(4, '0')}.png`); fs.writeFileSync(nom, await shotPng(f / fps)); images.push(nom); }
    console.log(JSON.stringify({ id: ID, t0: sc.t0 || 0, frames, fps, alpha, duree_s: +(frames / fps).toFixed(3), controle: dir, images, hors_duree: horsDuree, erreurs: errs })); return fin(errs.length ? 2 : 0);
  }
  if (opt('--mesurer')) {
    const pas = Math.max(1, +opt('--mesurer') || 3), m = [];
    for (let f = 0; f < frames; f += pas) m.push({ t: +(f / fps).toFixed(3), ...(await p.evaluate(async t => { await window.renderAt(t); return window.mesure ? window.mesure() : null; }, f / fps)) });
    const fm = ecrireJson(path.join(RACINE, 'qa', ID + '-mesures.json'), { id: ID, fps, pas, images: m });
    console.log(JSON.stringify({ id: ID, mesures: fm, images: m.length, erreurs: errs })); return fin(errs.length ? 2 : 0);
  }
  if (opt('--determinisme')) {
    // deux rendus du même instant, séparés par la première et la dernière image
    const dir = path.join(RACINE, 'qa', ID, 'determinisme'); fs.mkdirSync(dir, { recursive: true }); const res = [];
    for (const t of opt('--determinisme').split(',').map(Number)) { const f = Math.min(frames - 1, Math.max(0, Math.round(t * fps))); const a = await shotPng(f / fps); await shotPng(0); await shotPng((frames - 1) / fps); const b2 = await shotPng(f / fps);
      const n = String(f).padStart(4, '0'); fs.writeFileSync(path.join(dir, n + '-1.png'), a); fs.writeFileSync(path.join(dir, n + '-2.png'), b2);
      res.push({ image: f, egal: crypto.createHash('sha256').update(a).digest('hex') === crypto.createHash('sha256').update(b2).digest('hex') }); }
    console.log(JSON.stringify({ id: ID, determinisme: res, paires: dir, erreurs: errs })); return fin(res.every(r => r.egal) && !errs.length ? 0 : 1);
  }
  for (const d of ['renders', 'audio', 'qa/logs']) fs.mkdirSync(path.join(RACINE, d), { recursive: true });
  const webm = alpha && args.includes('--webm');
  const ext = webm ? '.webm' : alpha ? '.mov' : '.mp4', out = path.join(RACINE, 'renders', ID + ext), tmp = path.join(RACINE, 'renders', ID + '.part' + ext);
  const venc = webm ? ['-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-auto-alt-ref', '0', '-b:v', '0', '-crf', '28', '-row-mt', '1']
    : alpha ? ['-c:v', 'prores_ks', '-profile:v', '4', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', '-vendor', 'apl0']
    : ENCODEUR === 'videotoolbox'
      ? ['-c:v', 'h264_videotoolbox', '-allow_sw', '1', '-profile:v', 'high', '-b:v', '40M', '-maxrate', '60M', '-bufsize', '80M', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
      : ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];
  const vf = (SUB > 1 ? `tmix=frames=${SUB},select='not(mod(n\\,${SUB}))',setpts=N/${fps}/TB,` : '') + 'scale=out_color_matrix=bt709:out_range=tv';
  const t0 = Date.now();
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-nostdin', '-f', 'image2pipe', '-vcodec', capture === 'jpeg' ? 'mjpeg' : 'png', '-framerate', String(fps * SUB), '-i', 'pipe:0', '-an', '-vf', vf, ...venc,
    '-threads', FILS, '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-r', String(fps), tmp]);
  let err = ''; ff.stderr.on('data', d => (err += d)); const done = once(ff, 'close');
  // éléments sonores (data-son) : leur état relevé à chaque image, d'où le kit tire l'instant de leur son
  const elements = await p.evaluate(() => window.sonsElements ? window.sonsElements() : []), etats = [];
  const mes = [];
  for (let f = 0; f < frames; f++) for (let s = 0; s < SUB; s++) { const t = (f + (s - (SUB - 1) / 2) / SUB * 0.5) / fps; if (!ff.stdin.write(await shot(Math.max(0, t)))) await once(ff.stdin, 'drain');
    if (s === 0) { const r = await p.evaluate(() => ({ m: window.mesure ? window.mesure() : null, e: window.etatSons ? window.etatSons() : [] }));
      if (r.m) mes.push({ t: +(f / fps).toFixed(3), ...r.m });
      if (r.e.length !== elements.length) { errs.push(`éléments sonores : ${elements.length} marqués dans build, ${r.e.length} à l'image ${f} (marque-les dans build)`); r.e = elements.map(() => null); }
      etats.push(r.e); } }
  ff.stdin.end(); const [code] = await done; if (code !== 0) { console.error(err); return fin(1); }
  if (mes.length) ecrireJson(path.join(RACINE, 'qa', ID + '-mesures.json'), { id: ID, fps, pas: 1, images: mes });
  const fEtats = elements.length ? ecrireJson(path.join(RACINE, 'qa', ID + '-etats-sons.json'), { id: ID, fps, elements, images: etats }) : null;
  fs.renameSync(tmp, out);
  const bruts = args.includes('--sons-bruts'), brutes = await p.evaluate(() => window.audioEvents());
  const { out: ev, alertes } = bruts ? { out: brutes, alertes: [] } : nettoyer(brutes);
  const banque = bruts ? null : opt('--sons'); let son = { crete: null, manquants: [] }, wav = null;
  if (banque) { wav = path.join(RACINE, 'audio', ID + '.wav'); son = mixer(ev, frames / fps, wav, banque, opt('--clic')); }
  const journal = { id: ID, t0: sc.t0 || 0, frames, fps, alpha, largeur: sc.width || 1920, hauteur: sc.height || 1080, duree_s: +(frames / fps).toFixed(3),
    fichier: out, audio: wav, audio_crete_dbfs: son.crete, sons_manquants: son.manquants, sans_banque_de_sons: !banque && !bruts, sons_bruts: bruts, events: ev, etats_sons: fEtats, elements_sonores: elements, alertes_son: alertes,
    erreurs_js: errs, secondes: (Date.now() - t0) / 1000, reglages: { capture, affichage: AFFICHAGE, encodeur: alpha ? null : ENCODEUR } };
  ecrireJson(path.join(RACINE, 'qa/logs', ID + '.json'), journal);
  console.log(JSON.stringify({ id: ID, fichier: out, audio: wav, images: frames, secondes: journal.secondes, erreurs: errs, alertes_son: alertes }));
  return fin(errs.length ? 2 : 0);
})();
}
