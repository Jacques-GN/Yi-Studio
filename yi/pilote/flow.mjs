#!/usr/bin/env node
// flow.mjs: Google Flow, driven in the Chrome the creator chose (dev-browser --connect, where he is signed in), for the
// cartoon look (references/dessin-anime.md) and the thumbnail chains (yi flow, skills/miniatures). Never a paid image
// API. By default dev-browser finds his open Chrome; a set address aims at one Chrome instead:
// YI_NAVIGATEUR_CDP=http://127.0.0.1:9333, or navigateur_cdp in the [generation] section of yi.toml (same lookup as
// yi/reglages.py). A creator who drives his browser with another command that reads a dev-browser script on its stdin
// sets it in YI_NAVIGATEUR_COMMANDE or navigateur_commande (ex. "my-browser --profile flow"): it then replaces
// `dev-browser --connect` (its --timeout option is passed on). The variables win over the file.
//
//   node flow.mjs nouveau     "<titre>"                               new project with that title -> prints its address
//   node flow.mjs importer    <projet-flow> <fichier>...              each file becomes an asset named after it (no ext)
//   node flow.mjs generer     <projet-flow> <liste.json> <dossier>    generate, rename, download into <dossier>
//   node flow.mjs telecharger <projet-flow> <nom> <fichier> [1K|2K]   download a renamed image (2K: one retry, then 1K)
//   node flow.mjs lister      <projet-flow>                           names and media ids of the grid, as JSON lines
//   node flow.mjs etat        <projet-flow>                           screenshot of the tab -> prints its path
//
// <projet-flow>: the project URL (https://flow.google.com/project/<id>), kept by the agent in the style's
// bible/flow.txt. liste.json: [{ "lab": "lit", "prompt": "…", "refs": ["ref-createur", "lit-0"], "ratio": "1:1",
// "n": 2, "mode": "image" | "video", "taille": "2K" | "1K" }]. Every result is renamed <lab>-<k> in Flow (so the next
// item can name it in refs: an aligned retouch, or the next step of a thumbnail chain, is an item whose refs start with
// that image) and saved as <dossier>/<lab>-<k>.jpg or .mp4. "taille" (default 2K): 1K reads the image Flow shows in the
// grid (1376 x 768 in 16:9, no download), 2K asks Flow to upscale it (2752 x 1536); a 2K that fails is asked once more,
// then the 1K is kept and the result says so (repli). Results print as JSON lines.
// Exit 0 ok, 3 Chrome unreachable, 4 Flow refused (label missing, no result, credits).
//
// Interface labels live in LIB, by page language; add a language there, never a label in the code. FLOW_LIB='{"…"}'
// overrides labels, FLOW_DOWNLOADS the downloads folder (default ~/Downloads), FLOW_TAB the tab name (yi-flow).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { echecNouveau, tuilesNouvelles } from './lib/flow-tuiles.js';

const LIB = {
  fr: { ingredients: 'Ajouter des ingrédients', rechercher: 'Rechercher', ajouter: 'Ajouter au prompt', effacer: 'Effacer le prompt',
    parametres: 'Déclencheur des paramètres', lancer: 'Lancer la génération', telecharger: 'Télécharger', renommer: 'Renommer',
    image: 'Image', video: 'Vidéo', hd: '2K', hdVideo: '1080p' },
  en: { ingredients: 'Add ingredients', rechercher: 'Search', ajouter: 'Add to prompt', effacer: 'Clear prompt',
    parametres: 'Settings', lancer: 'Generate', telecharger: 'Download', renommer: 'Rename',
    image: 'Image', video: 'Video', hd: '2K', hdVideo: '1080p' },
};
const TAB = process.env.FLOW_TAB || 'yi-flow', DL = process.env.FLOW_DOWNLOADS || path.join(os.homedir(), 'Downloads');
const [cmd, projet, ...rest] = process.argv.slice(2);
const fail = (code, msg) => { console.error(msg); process.exit(code); };
if (cmd !== 'nouveau' && (!cmd || !/^https:\/\/(labs\.google\/fx\/[^ ]*tools\/flow|flow\.google\.com)\/project\//.test(projet || '')))
  fail(2, 'usage: flow.mjs nouveau "<titre>" | importer|generer|telecharger|lister|etat <https://flow.google.com/project/…> …');

// A [generation] setting: the variable, else the key in the yi.toml that applies, else none.
function lireReglage(variable, cle) {
  if (process.env[variable]) return process.env[variable].trim();
  const candidats = [];
  if (process.env.YI_REGLAGES) candidats.push(process.env.YI_REGLAGES.replace(/^~(?=\/)/, os.homedir()));
  else {
    for (let d = path.resolve(process.cwd()); ; d = path.dirname(d)) {
      candidats.push(path.join(d, '.claude', 'youtube', 'yi.toml'));
      if (path.dirname(d) === d) break;
    }
    candidats.push(path.join(os.homedir(), '.config', 'yi', 'yi.toml'));
  }
  const fichier = candidats.find(f => { try { return fs.statSync(f).isFile(); } catch { return false; } });
  if (!fichier) return '';
  let section = '';
  for (const ligne of fs.readFileSync(fichier, 'utf8').split('\n')) {
    const l = ligne.replace(/\s+#.*$/, '').trim(), t = l.match(/^\[([^\]]+)\]$/);
    if (t) { section = t[1].trim(); continue; }
    const m = section === 'generation' && l.match(new RegExp('^' + cle + '\\s*=\\s*["\']([^"\']*)["\']$'));
    if (m) return m[1].trim();
  }
  return '';
}
const CDP = lireReglage('YI_NAVIGATEUR_CDP', 'navigateur_cdp');
const COMMANDE = lireReglage('YI_NAVIGATEUR_COMMANDE', 'navigateur_commande');

// The prelude of every script: the named tab on the project, the labels of the page's language, small helpers.
const prelude = () => `
const page = await browser.getPage(${JSON.stringify(TAB)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
if (!page.url().startsWith(${JSON.stringify(projet)})) {
  try { await page.goto(${JSON.stringify(projet)}); } catch (e) { await sleep(4000); if (!page.url().startsWith(${JSON.stringify(projet)})) await page.goto(${JSON.stringify(projet)}); }
  await sleep(9000); }
const lang = (await page.evaluate(() => document.documentElement.lang || 'fr')).slice(0, 2);
const L = Object.assign({}, ${JSON.stringify(LIB)}[lang] || ${JSON.stringify(LIB.fr)}, ${process.env.FLOW_LIB || '{}'});
const out = o => console.log('@@' + JSON.stringify(o));
const stop = m => { out({ refus: m }); throw new Error(m); };
const tiles = () => page.locator('flow-grid-tile-container');
const count = () => tiles().count();
// the grid is virtualized (its tile count stays flat), so new tiles are told apart by their media source
const srcs = (k = 24) => page.evaluate(k => [...document.querySelectorAll('flow-grid-tile-container')].slice(0, k)
  .map(t => { const m = t.querySelector('video') || t.querySelector('img'); return m ? (m.currentSrc || m.src || m.poster || '') : ''; }), k);
const fresh = async (old, n) => (await srcs(n)).filter(x => x && !old.includes(x)).length >= n;
// the top tiles as { cle, texte }, to tell the tiles that came after a snapshot (lib/flow-tuiles.js)
const releve = (k = 24) => page.evaluate(k => [...document.querySelectorAll('flow-grid-tile-container')].slice(0, k).map(t => {
  const m = t.querySelector('video') || t.querySelector('img'), texte = (t.innerText || '').replace(/\\s+/g, ' ').trim();
  return { cle: [t.getAttribute('aria-label') || '', m ? (m.currentSrc || m.src || m.poster || '') : '', texte].join('|'), texte }; }), k);
const tuilesNouvelles = ${tuilesNouvelles};
const echecNouveau = ${echecNouveau};
const btn = async lab => { const b = page.locator('button[aria-label*="' + lab + '"]').first(); if (!(await b.count())) stop('libellé introuvable : « ' + lab + ' » (interface en ' + lang + ', complète LIB dans flow.mjs)'); return b; };
const shot = async () => out({ etat: await saveScreenshot(await page.screenshot(), 'yi-flow-etat.png') });
// a tile by its name (the aria-label Flow gives it, ours once renamed): the grid is virtualized, so scroll until it shows
const trouver = async nom => {
  const sel = 'flow-grid-tile-container[aria-label=' + JSON.stringify(nom) + ']';
  for (let y = 0, k = 0; k < 120; k++, y += 450) {
    const t = page.locator(sel).first();
    if (await t.count()) { await t.scrollIntoViewIfNeeded(); await sleep(500); return t; }
    const h = await page.evaluate(y => { const e = document.querySelector('.page-container') || document.scrollingElement;
      e.scrollTop = y; return e.scrollHeight; }, y);
    if (y > h + 450) break; await sleep(450); }
  return null; };
// the image a tile shows (1K), read in the page: base64 and its type
const lire1k = t => t.evaluate(async el => { const i = el.querySelector('img'); if (!i || !i.src) return null;
  const b = await (await fetch(i.src)).blob();
  return await new Promise(res => { const fr = new FileReader(); fr.onload = () => res({ b64: fr.result.split(',')[1], type: b.type }); fr.readAsDataURL(b); }); });
// right click on a tile, then Download > 2K (or 1080p for a video)
const demander2k = async (t, video) => {
  await t.click({ button: 'right' }); await sleep(900);
  await page.getByRole('menuitem', { name: new RegExp(L.telecharger) }).hover(); await sleep(900);
  const hd = page.getByRole('menuitem', { name: new RegExp(video ? L.hdVideo : L.hd) }).first();
  if (await hd.count()) await hd.click(); else { const any = page.getByRole('menuitem').last(); await any.click(); }
  await sleep(1500); };
`;

function run(js, timeout = 600) {
  const [exe, ...args] = COMMANDE ? COMMANDE.split(/\s+/) : ['dev-browser', '--connect', ...(CDP ? [CDP] : [])];
  const r = spawnSync(exe, [...args, '--timeout', String(timeout)], { input: prelude() + js, encoding: 'utf8', maxBuffer: 1 << 28 });
  if (r.error) fail(3, `${exe} introuvable (${r.error.message}) : ` + (COMMANDE ? 'corrige navigateur_commande (YI_NAVIGATEUR_COMMANDE)' : 'installe dev-browser (npm install -g dev-browser)') + ', puis relance');
  const text = (r.stdout || '') + (r.stderr || ''), lines = text.split('\n').filter(l => l.startsWith('@@')).map(l => JSON.parse(l.slice(2)));
  if (/connect|ECONNREFUSED|remote debugging|CDP/i.test(text) && !lines.length)
    fail(3, (CDP ? `Chrome injoignable à ${CDP} (réglage YI_NAVIGATEUR_CDP ou navigateur_cdp) : lance ce Chrome-là, puis relance.\n`
      : 'Chrome injoignable : ouvre Chrome, active chrome://inspect/#remote-debugging et accepte la demande de connexion, puis relance.\n') + text.slice(-400));
  const refus = lines.find(l => l.refus); if (refus) fail(4, `Flow : ${refus.refus}\n${lines.find(l => l.etat)?.etat || ''}`);
  if (r.status && !lines.length) fail(4, text.slice(-800));
  return lines;
}

// The file Flow just saved in the downloads folder, moved to dest. Only a file Flow names (<title>_2K_<stamp>.jpg, or <title>_<hash>_2K.jpg, for an
// image, an .mp4 for a video), created after the click: any other file the creator downloads meanwhile is never touched.
const FLOW_IMG = /_(1K|2K|4K)(_\d+)?\.(jpe?g|png|webp)$/i, FLOW_VID = /\.mp4$/i;
function waitDownload(before, dest, video, ms = 120000, anyName = false) {
  const t0 = Date.now(), ok = video ? FLOW_VID : FLOW_IMG, name = path.basename(dest).replace(/\.[^.]+$/, '');
  while (Date.now() - t0 < ms) {
    const f = fs.readdirSync(DL).filter(x => !before.has(x) && ok.test(x) && (video || anyName || x.startsWith(name + '_')) && fs.statSync(path.join(DL, x)).mtimeMs >= t0 - 5000);
    if (f.length) { const src = path.join(DL, f[0]); const s1 = fs.statSync(src).size; spawnSync('sleep', ['1']);
      if (fs.statSync(src).size === s1 && s1 > 0) { dest = dest.replace(/\.[^.]+$/, path.extname(src).toLowerCase().replace('.jpeg', '.jpg') || '.jpg'); fs.copyFileSync(src, dest); fs.unlinkSync(src); return dest; } }
    spawnSync('sleep', ['1']);
  }
  return null;
}

if (cmd === 'nouveau') {
  if (!projet) fail(2, 'usage: flow.mjs nouveau "<titre>"');
  const [exe, ...args] = COMMANDE ? COMMANDE.split(/\s+/) : ['dev-browser', '--connect', ...(CDP ? [CDP] : [])];
  const r = spawnSync(exe, [...args, '--timeout', '120'], { encoding: 'utf8', input: `
const page = await browser.getPage(${JSON.stringify(TAB)});
const sleep = ms => new Promise(r => setTimeout(r, ms));
await page.goto('https://flow.google.com/'); await sleep(6000);
const b = page.locator('button', { hasText: /Nouveau projet|New project/ }).first();
if (!(await b.count())) { console.log('@@' + JSON.stringify({ refus: 'bouton « Nouveau projet » introuvable (compte connecté ?)' })); }
else { await b.click();
  for (let i = 0; i < 30 && !page.url().includes('/project/'); i++) await sleep(1000);
  const titre = page.locator('input.editable-text-input').first();
  if (await titre.count()) { await titre.fill(${JSON.stringify(projet)}); await page.keyboard.press('Enter'); await sleep(1500); }
  console.log('@@' + JSON.stringify({ projet: page.url() })); }` });
  if (r.error) fail(3, `${exe} introuvable (${r.error.message})`);
  const l = (r.stdout || '').split('\n').filter(x => x.startsWith('@@')).map(x => JSON.parse(x.slice(2)));
  const ok = l.find(x => x.projet && /\/project\//.test(x.projet));
  if (!ok) fail(4, 'Flow : ' + (l.find(x => x.refus)?.refus || ((r.stdout || '') + (r.stderr || '')).slice(-600)));
  console.log(ok.projet); process.exit(0);
}

if (cmd === 'etat') { for (const l of run('await shot();', 60)) if (l.etat) console.log(l.etat); process.exit(0); }

// The 1K image of a tile written to dest (its extension follows the type Flow serves).
const ecrire1k = (l, dest) => { const ext = /png/.test(l.type) ? '.png' : /webp/.test(l.type) ? '.webp' : '.jpg';
  dest = dest.replace(/\.[^.]+$/, '') + ext; fs.writeFileSync(dest, Buffer.from(l.b64, 'base64')); return dest; };
const lireTuile = (quoi) => `const t = ${quoi}; if (!t) stop('image introuvable dans la grille'); const l = await lire1k(t);
if (!l) stop('image sans fichier'); out({ image: l });`;
// 2K of a tile, asked twice at most; else its 1K. Returns { fichier, taille, repli? }.
function hd(quoi, dest, video) {
  for (let essai = 0; essai < 2; essai++) {
    const before = new Set(fs.readdirSync(DL));
    run(`const t = ${quoi}; if (!t) stop('image introuvable dans la grille'); await demander2k(t, ${video}); out({ demande: 1 });`, 180);
    const f = waitDownload(before, dest, video, video ? 300000 : 150000, !video);
    if (f) return { fichier: f, taille: video ? '1080p' : '2K' };
  }
  if (video) fail(4, `téléchargement de ${path.basename(dest)} jamais arrivé dans ${DL}`);
  const l = run(lireTuile(quoi), 120).find(x => x.image);
  if (!l) fail(4, `ni 2K ni 1K pour ${path.basename(dest)}`);
  return { fichier: ecrire1k(l.image, dest), taille: '1K', repli: "le 2K a échoué deux fois (« Échec de l'amélioration »), 1K gardé" };
}

if (cmd === 'lister') {
  const lines = run(`const vus = {};
for (let y = 0, k = 0; k < 200; k++, y += 450) {
  for (const x of await page.evaluate(() => [...document.querySelectorAll('flow-grid-tile-container')].map(t => {
    const m = t.querySelector('img'); return { nom: t.getAttribute('aria-label') || '', id: m ? (m.dataset.mediaId || '') : '', largeur: m ? m.naturalWidth : 0 }; })))
    if (x.id && !vus[x.id]) vus[x.id] = x;
  const h = await page.evaluate(y => { const e = document.querySelector('.page-container') || document.scrollingElement; e.scrollTop = y; return e.scrollHeight; }, y);
  if (y > h + 450) break; await sleep(350); }
await page.evaluate(() => { const e = document.querySelector('.page-container') || document.scrollingElement; e.scrollTop = 0; });
for (const x of Object.values(vus)) out({ tuile: x });`, 300);
  for (const l of lines) if (l.tuile) console.log(JSON.stringify(l.tuile));
  process.exit(0);
}

if (cmd === 'telecharger') {
  const [nom, fichier, taille = '2K'] = rest; if (!nom || !fichier) fail(2, 'usage: flow.mjs telecharger <projet> <nom> <fichier> [1K|2K]');
  fs.mkdirSync(path.dirname(path.resolve(fichier)), { recursive: true });
  const quoi = `await trouver(${JSON.stringify(nom)})`;
  if (/^1k$/i.test(taille)) { const l = run(lireTuile(quoi), 300).find(x => x.image);
    console.log(JSON.stringify({ nom, fichier: ecrire1k(l.image, fichier), taille: '1K' })); }
  else console.log(JSON.stringify({ nom, ...hd(quoi, fichier, false) }));
  process.exit(0);
}

if (cmd === 'importer') {
  const refuses = [];
  for (const f of rest) {
    const name = path.basename(f).replace(/\.[^.]+$/, ''), b64 = fs.readFileSync(f).toString('base64'), type = /\.png$/i.test(f) ? 'image/png' : 'image/jpeg';
    const lines = run(`
const old = await srcs();
await page.evaluate(async ([b64, name, type]) => {
  const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  const dt = new DataTransfer(); dt.items.add(new File([u], name + (type === 'image/png' ? '.png' : '.jpg'), { type }));
  const c = document.querySelector('.content-container') || document.body;
  for (const e of ['dragenter', 'dragover', 'drop']) c.dispatchEvent(new DragEvent(e, { bubbles: true, cancelable: true, dataTransfer: dt }));
}, [${JSON.stringify(b64)}, ${JSON.stringify(name)}, ${JSON.stringify(type)}]);
let refus = '';
for (let i = 0; i < 40 && !(await fresh(old, 1)) && !refus; i++) { await sleep(1000);
  if (i > 12) refus = await page.evaluate(() => (document.body.innerText.match(/Échec de l.importation[^\\n]*|Upload failed[^\\n]*/i) || [''])[0]); }
if (!(await fresh(old, 1))) { await shot(); out({ refuse: refus || 'aucune nouvelle tuile' }); }
else { await sleep(3000); out({ importe: ${JSON.stringify(name)} }); }`, 120);
    if (!lines.some(l => l.importe)) { refuses.push(name); console.log(JSON.stringify({ refuse: name })); continue; }
    console.log(JSON.stringify({ importe: name }));
  }
  // one refused image never stops the others: Flow refuses some faces of known people (« Échec de l'importation »)
  if (refuses.length) fail(4, `import refusé : ${refuses.join(', ')} ; importe une copie au visage flouté (yi flow flouter), du même nom`);
  process.exit(0);
}

if (cmd === 'generer') {
  const [liste, dossier] = rest; if (!liste || !dossier) fail(2, 'usage: flow.mjs generer <projet> <liste.json> <dossier>');
  const items = JSON.parse(fs.readFileSync(liste, 'utf8')); fs.mkdirSync(dossier, { recursive: true });
  for (const it of items) {
    if (/\d/.test(it.prompt)) console.error(`attention ${it.lab} : un chiffre dans le prompt finit souvent écrit dans l'image`);
    if (/[«»]/.test(it.prompt)) console.error(`attention ${it.lab} : Flow dessine souvent les guillemets « » dans l'image ; mets le texte à afficher entre guillemets droits "…"`);
    if (/\btuiles?\b/i.test(it.prompt)) console.error(`attention ${it.lab} : « tuile » donne parfois une tuile de toit ; écris « icône d'application »`);
    const n = it.n || 2, video = it.mode === 'video';
    // 1. prepare the prompt: clear, ingredients by exact name, text, settings; then a real click on generate
    const lines = run(`
await page.keyboard.press('Escape'); await sleep(400);
const eff = page.locator('button[aria-label*="' + L.effacer + '"]').first(); if (await eff.count()) { await eff.click(); await sleep(600); }
for (const ref of ${JSON.stringify(it.refs || [])}) {
  await (await btn(L.ingredients)).click(); await sleep(1200);
  const inp = page.locator('input[placeholder*="' + L.rechercher + '"]').first(); await inp.fill(ref);
  let hit = null;
  for (let k = 0; k < 8 && !hit; k++) { await sleep(700);
    const items = page.locator('flow-add-menu-asset-item'); const m = await items.count();
    for (let j = 0; j < m; j++) { const txt = (await items.nth(j).innerText()).split('\\n').map(s => s.trim());
      if (txt.some(s => s === ref || s === ref + '.jpg' || s === ref + '.png')) { hit = items.nth(j); break; } } }
  if (!hit) { await page.keyboard.press('Escape'); stop('référence introuvable dans le projet : ' + ref + ' (importe-la ou génère-la avant)'); }
  await hit.click(); await sleep(500);
  const add = page.locator('button', { hasText: L.ajouter }).first(); if (await add.count()) await add.click(); await sleep(900);
}
const ed = page.locator('div[contenteditable="true"]').first(); await ed.click(); await page.keyboard.insertText(${JSON.stringify(it.prompt)}); await sleep(500);
await (await btn(L.parametres)).click(); await sleep(900);
for (const v of [${video} ? L.video : L.image, ${JSON.stringify(it.ratio || '1:1')}, 'x' + ${n}]) {
  const r = page.locator('[role=radio]', { hasText: v }).first(); if (!(await r.count())) { await page.keyboard.press('Escape'); stop('réglage introuvable : ' + v); }
  await r.click(); await sleep(400); }
await page.keyboard.press('Escape'); await sleep(500);
const old = await srcs(), avant = await releve();
await (await btn(L.lancer)).click();
// 2. wait for n new tiles whose media is loaded (a finished video tile may show only its poster <img>, no <video>)
let ok = false;
for (let s = 0; s < ${video ? 420 : 200} && !ok; s += 3) { await sleep(3000);
  // a failed tile says why; Flow's « activité inhabituelle » refusal stops the whole batch, never retried. Only a tile
  // that came after the click counts: a project keeps the « Échec » tiles of an earlier try
  const echec = echecNouveau(avant, await releve(avant.length + ${n}), ${n});
  if (/inhabituelle|unusual activity/i.test(echec)) { await shot(); stop('activité inhabituelle : Flow refuse les générations pilotées depuis ce navigateur (rien n’a été facturé). Arrête le lot, ne relance pas, et dis-le au créateur'); }
  if (echec && await fresh(old, 1)) { await shot(); stop('échec de génération pour ${it.lab} : ' + echec.replace(/\s+/g, ' ').slice(0, 200)); }
  if (await fresh(old, ${n})) ok = await page.evaluate(n => [...document.querySelectorAll('flow-grid-tile-container')].slice(0, n)
    .every(t => { const m = t.querySelector('video') || t.querySelector('img'); return m && (m.tagName === 'VIDEO' ? !!(m.currentSrc || m.src || m.poster) : m.complete && m.naturalWidth > 0) && !/%/.test(t.innerText); }), ${n}); }
if (!ok) { await shot(); stop('pas de résultat pour ${it.lab} (crédits épuisés, contenu refusé ou génération trop longue) : regarde la capture'); }
await sleep(2000); out({ genere: ${JSON.stringify(it.lab)}, n: ${n} });`, video ? 1500 : 800);
    if (!lines.some(l => l.genere)) fail(4, `${it.lab} : génération non confirmée`);
    // 3. each new tile (newest first: tile n-1 is the first of the batch): rename, then download
    const sd = !video && /^1k$/i.test(it.taille || '');
    for (let k = 0; k < n; k++) {
      const name = `${it.lab}-${k}`, before = new Set(fs.readdirSync(DL));
      const lines = run(`
const t = tiles().nth(${n - 1 - k});
await t.click({ button: 'right' }); await sleep(900);
await page.getByRole('menuitem', { name: new RegExp(L.renommer) }).click(); await sleep(800);
const inp = page.locator('input:focus, textarea:focus').first();
if (await inp.count()) { await inp.fill(${JSON.stringify(name)}); await page.keyboard.press('Enter'); } else { await page.keyboard.press('Meta+A'); await page.keyboard.insertText(${JSON.stringify(name)}); await page.keyboard.press('Enter'); }
await sleep(1200);
if (${sd}) { const l = await lire1k(t); if (!l) stop('image sans fichier : ${name}'); out({ image: l }); }
else { await demander2k(t, ${video}); out({ telecharge: ${JSON.stringify(name)} }); }`, 180);
      const dest0 = path.join(dossier, name + (video ? '.mp4' : '.jpg'));
      if (sd) { const l = lines.find(x => x.image); if (!l) fail(4, `image ${name} non lue`);
        console.log(JSON.stringify({ lab: it.lab, nom: name, fichier: ecrire1k(l.image, dest0), taille: '1K' })); continue; }
      const dest = waitDownload(before, dest0, video, video ? 300000 : 150000);
      if (dest) { console.log(JSON.stringify({ lab: it.lab, nom: name, fichier: dest })); continue; }
      // the 2K that never came (« Échec de l'amélioration ») : asked once more, then the 1K
      console.log(JSON.stringify({ lab: it.lab, nom: name, ...hd(`await trouver(${JSON.stringify(name)})`, dest0, video) }));
    }
  }
  process.exit(0);
}
fail(2, `commande inconnue : ${cmd}`);
