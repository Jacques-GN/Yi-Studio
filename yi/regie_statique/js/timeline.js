/* La timeline du wireframe. Les quatre pistes (MOTION, LAYOUT, SFX, MUSIC) sont dessinées à partir du vrai
   `scenes.json`, transmis par la régie : chaque élément a son début, sa fin et son type ; une piste sans rien reste
   visible mais vide. Sont réels aussi le playhead, le scrub, le zoom et la durée. La forme d'onde, elle, est décorative
   (le wireframe la simule de la même façon) : elle n'est pas encore calculée sur le son du montage. */

import { etat, sur } from "./etat.js";
import { TYPES_ELEMENT, TYPES_SON, escapeHTML } from "./format.js";
import { allerA, horlogeVoix } from "./lecteur.js";

const $ = (id) => document.getElementById(id);
const COULEURS = {
  motion: "bg-blue-600/90 hover:bg-blue-500 border-blue-400/30 text-white",
  layout: "bg-blue-700/80 hover:bg-blue-600/90 border-blue-400/30 text-blue-100",
  sfx: "bg-orange-600/90 border-orange-400/30 text-white",
  music: "bg-emerald-700/80 hover:bg-emerald-600/90 border-emerald-400/30 text-emerald-100",
};

const dureePistes = () => etat.dureeVoix || Math.max(0, (etat.duree || 0) - etat.ouverture) || 1;
const pourcent = (secondes, duree) => Math.max(0, Math.min(100, (secondes / duree) * 100));

function bloc(debut, fin, libelle, genre, titre) {
  const duree = dureePistes();
  const gauche = pourcent(debut, duree);
  const largeur = Math.max(0.8, pourcent(fin - debut, duree) - 0.35);
  return `<div title="${escapeHTML(titre)}"
    class="absolute inset-y-0 rounded border px-1.5 flex items-center text-[10px] font-medium overflow-hidden whitespace-nowrap ${COULEURS[genre]}"
    style="left:${gauche.toFixed(3)}%;width:${largeur.toFixed(3)}%">${escapeHTML(libelle)}</div>`;
}

function pisteVide() {
  return `<div class="absolute inset-0 flex items-center pl-1 text-[9px] font-mono text-zinc-600">vide</div>`;
}

function remplir(id, blocs, avecVide = true) {
  const conteneur = $(id);
  if (!conteneur) return;
  conteneur.innerHTML = blocs.length ? blocs.join("") : (avecVide ? pisteVide() : "");
}

function elementsParType(types) {
  const elements = etat.revue.elements || [];
  return elements.filter(e => types.includes(e.type));
}

export function afficherPistes() {
  ["pisteMotion", "pisteLayout", "pisteSfx1", "pisteSfx2", "pisteMUSIC"].forEach(id => {
    const el = $(id);
    if (el) el.classList.add("relative");
  });

  const visuels = elementsParType(Object.keys(TYPES_ELEMENT));
  remplir("pisteMotion", visuels.map(e => bloc(e.debut, e.fin,
    TYPES_ELEMENT[e.type] || e.type, "motion", `${e.id} · ${TYPES_ELEMENT[e.type] || e.type} · ${e.debut.toFixed(2)}–${e.fin.toFixed(2)} s`)));

  const duree = dureePistes();
  const mise = etat.revue.nom_format || `${etat.revue.cadre ? etat.revue.cadre.largeur + "×" + etat.revue.cadre.hauteur : etat.revue.format}`;
  remplir("pisteLayout", [bloc(0, duree, mise, "layout", `Mise en page du montage · ${mise}`)]);

  // Deux sous-lignes comme dans le wireframe : les bruitages alternent pour ne pas se chevaucher.
  const bruitages = (etat.revue.son || []).filter(s => s.type === "bruitage");
  const bruitageBloc = (s) => bloc(s.debut, s.fin, TYPES_SON[s.type] || s.type, "sfx",
    `${s.id} · bruitage · ${s.debut.toFixed(2)}–${s.fin.toFixed(2)} s`);
  remplir("pisteSfx1", bruitages.filter((s, i) => i % 2 === 0).map(bruitageBloc));
  remplir("pisteSfx2", bruitages.filter((s, i) => i % 2 === 1).map(bruitageBloc), false);

  remplir("pisteMUSIC", (etat.revue.son || []).filter(s => s.type === "musique").map(s => bloc(s.debut, s.fin,
    TYPES_SON[s.type] || s.type, "music", `${s.id} · musique · ${s.debut.toFixed(2)}–${s.fin.toFixed(2)} s`)));

  dessinerOnde();
  dessinerTete();
}

/* ---------- forme d'onde (décorative, comme dans le wireframe) ---------- */

export function dessinerOnde() {
  const canvas = $("waveformCanvas");
  if (!canvas) return;
  const parent = canvas.parentElement;
  const dpr = window.devicePixelRatio || 1;
  const largeur = Math.max(1, parent.clientWidth - 8);
  const hauteur = 32;

  canvas.width = largeur * dpr;
  canvas.height = hauteur * dpr;
  canvas.style.width = `${largeur}px`;
  canvas.style.height = `${hauteur}px`;

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, largeur, hauteur);

  const barre = 2;
  const ecart = 1.5;
  const total = Math.floor(largeur / (barre + ecart));
  const progression = dureePistes() > 0 ? Math.min(1, Math.max(0, horlogeVoix() / dureePistes())) : 0;

  for (let i = 0; i < total; i += 1) {
    const graine = Math.sin(i * 0.45 * etat.zoom) * Math.cos(i * 0.17) + Math.sin(i * 1.3);
    const pause = (i % 29 === 0 || i % 30 === 0) ? 0.15 : 1;
    const niveau = Math.min(1, Math.max(0.12, Math.abs(graine) * 0.65 * pause));
    const hauteurBarre = Math.max(3, niveau * (hauteur - 4));
    const x = i * (barre + ecart);
    const y = (hauteur - hauteurBarre) / 2;
    ctx.fillStyle = (i / total) <= progression ? "#E4E4E7" : "#52525B";
    ctx.beginPath();
    ctx.roundRect(x, y, barre, hauteurBarre, 1);
    ctx.fill();
  }
  etat.dernierDessin = Date.now();
}

export function dessinerTete() {
  const tete = $("playhead");
  if (!tete) return;
  const ratio = dureePistes() > 0 ? Math.min(1, Math.max(0, horlogeVoix() / dureePistes())) : 0;
  tete.style.left = etat.pistesOuvertes
    ? `calc(68px + (100% - 68px) * ${ratio})`
    : `${ratio * 100}%`;
}

/* ---------- interactions ---------- */

export function basculerPistes() {
  etat.pistesOuvertes = !etat.pistesOuvertes;
  const conteneur = $("multiTracksContainer");
  const chevron = $("editChevron");
  const meta = $("timelineMetaText");
  const espaceAudio = $("audioLabelSpacer");
  const espaceDefilement = $("scrollLabelSpacer");

  if (etat.pistesOuvertes) {
    conteneur.style.maxHeight = "220px";
    conteneur.style.opacity = "1";
    conteneur.style.marginBottom = "0.5rem";
    chevron.classList.add("rotate-90");
    meta.textContent = `${etat.scenes.length} clips · wheel zooms`;
    espaceAudio.classList.remove("hidden");
    espaceDefilement.classList.remove("hidden");
  } else {
    conteneur.style.maxHeight = "0px";
    conteneur.style.opacity = "0";
    conteneur.style.marginBottom = "0px";
    chevron.classList.remove("rotate-90");
    meta.textContent = `${etat.scenes.length} clips hidden · T shows them`;
    espaceAudio.classList.add("hidden");
    espaceDefilement.classList.add("hidden");
  }
  setTimeout(() => { dessinerOnde(); dessinerTete(); }, 260);
}

export function reglerZoom(delta) {
  etat.zoom = Math.max(1.0, Math.min(5.0, +(etat.zoom + delta).toFixed(1)));
  $("zoomLevelText").textContent = `${etat.zoom.toFixed(1)}×`;
  dessinerOnde();
}

export function gratter(evenement) {
  const bande = $("timelineScrubber");
  const rect = bande.getBoundingClientRect();
  const decalage = etat.pistesOuvertes ? 68 : 0;
  const x = Math.max(0, evenement.clientX - rect.left - decalage);
  const largeur = Math.max(1, rect.width - decalage);
  const ratio = Math.min(1, Math.max(0, x / largeur));
  allerA(ratio * dureePistes());
}

export function brancher() {
  sur("temps", () => {
    dessinerTete();
    if (Date.now() - etat.dernierDessin > 50) dessinerOnde();
  });
  sur("duree", () => { afficherPistes(); });
  window.addEventListener("resize", () => { dessinerOnde(); dessinerTete(); });
}
