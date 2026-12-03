/* La timeline du wireframe, allégée pour la retouche : MOTION contient les motion designs et les images ajoutés à la
   vidéo (`revue.motion`, calculé depuis `scenes.json`), SUBS les sous-titres (`revue.sous_titres`). Un clic sur un
   sous-titre ouvre sa correction manuelle dans le panneau Feedback. Sont réels aussi le playhead, le scrub, le zoom
   et la durée. La forme d'onde, elle, est décorative : elle n'est pas encore calculée sur le son du montage. */

import { etat, emettre, sur } from "./etat.js";
import { TYPES_ELEMENT, escapeHTML } from "./format.js";
import { allerA, horlogeVoix } from "./lecteur.js";

const $ = (id) => document.getElementById(id);
const COULEURS = {
  motion: "bg-blue-600/90 hover:bg-blue-500 border-blue-400/30 text-white",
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

function blocSousTitre(st, index) {
  const duree = dureePistes();
  const gauche = pourcent(st.debut, duree);
  const largeur = Math.max(1.2, pourcent(st.fin - st.debut, duree) - 0.2);
  const actif = etat.sousTitre && etat.sousTitre.id === st.id;
  const texte = String(st.texte || "").trim() || `Sous-titre ${index + 1}`;
  const titre = `${texte} · ${st.debut.toFixed(2)}–${st.fin.toFixed(2)} s · cliquer pour corriger`;
  const couleurs = actif
    ? "bg-violet-500 border-white/70 text-white ring-1 ring-white/60"
    : "bg-violet-600/80 hover:bg-violet-500 border-violet-400/30 text-white";
  return `<button type="button" onclick="event.stopPropagation(); choisirSousTitre(${index})" title="${escapeHTML(titre)}"
    class="absolute inset-y-0 rounded border px-1.5 flex items-center text-left text-[10px] font-medium overflow-hidden whitespace-nowrap cursor-pointer ${couleurs}"
    style="left:${gauche.toFixed(3)}%;width:${largeur.toFixed(3)}%">${escapeHTML(texte)}</button>`;
}

function pisteVide(texte = "vide") {
  return `<div class="absolute inset-0 flex items-center pl-1 text-[9px] font-mono text-zinc-600">${escapeHTML(texte)}</div>`;
}

function remplir(id, blocs, vide = "vide") {
  const conteneur = $(id);
  if (!conteneur) return;
  conteneur.innerHTML = blocs.length ? blocs.join("") : pisteVide(vide);
}

export function afficherPistes() {
  ["pisteMotion", "pisteSousTitre"].forEach(id => {
    const el = $(id);
    if (el) el.classList.add("relative");
  });

  // Motion design et images : la piste se remplira au fur et à mesure que le montage en ajoute.
  const motion = etat.revue.motion || [];
  remplir("pisteMotion", motion.map(e => bloc(e.debut, e.fin,
    TYPES_ELEMENT[e.type] || e.type, "motion", `${e.id} · ${TYPES_ELEMENT[e.type] || e.type} · ${e.debut.toFixed(2)}–${e.fin.toFixed(2)} s`)),
    "aucun motion design ni image");

  const sousTitres = etat.revue.sous_titres || [];
  remplir("pisteSousTitre", sousTitres.map(blocSousTitre), "aucun sous-titre");

  dessinerOnde();
  dessinerTete();
}

/* ---------- correction manuelle d'un sous-titre ---------- */

export function choisirSousTitre(index) {
  const st = (etat.revue.sous_titres || [])[index];
  if (!st) return;
  etat.sousTitre = st;
  afficherPistes();
  allerA(st.debut);
  emettre("sousTitre", st);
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
    meta.textContent = `${etat.scenes.length} plans · wheel zooms`;
    espaceAudio.classList.remove("hidden");
    espaceDefilement.classList.remove("hidden");
  } else {
    conteneur.style.maxHeight = "0px";
    conteneur.style.opacity = "0";
    conteneur.style.marginBottom = "0px";
    chevron.classList.remove("rotate-90");
    meta.textContent = `${etat.scenes.length} plans hidden · T shows them`;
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
