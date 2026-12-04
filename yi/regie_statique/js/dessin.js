/* Draw : de vrais traits sur l'image courante, souris comme tactile. Les points sont normalisés sur la vidéo affichée
   (object-contain) pour rester valides à toute taille d'écran ; la carte ne conserve que `traits`, `zone` et `t_s`. */

import { etat, emettre } from "./etat.js";
import { ajouterRetour } from "./feedback.js";
import { basculerLecture, horlogeVoix, video } from "./lecteur.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);
let traits = [];
let pointeur = null;
let tempsFige = 0;

function rectangleImage() {
  const rectangle = $("drawCanvas").getBoundingClientRect();
  const cadre = (etat.revue && etat.revue.cadre) || { largeur: 9, hauteur: 16 };
  const largeurVideo = video.videoWidth || cadre.largeur;
  const hauteurVideo = video.videoHeight || cadre.hauteur;
  const echelle = Math.min(rectangle.width / largeurVideo, rectangle.height / hauteurVideo) || 1;
  const largeur = largeurVideo * echelle;
  const hauteur = hauteurVideo * echelle;
  return { rectangle, x: (rectangle.width - largeur) / 2, y: (rectangle.height - hauteur) / 2, largeur, hauteur };
}

function point(evenement) {
  const image = rectangleImage();
  return [
    Math.max(0, Math.min(1, (evenement.clientX - image.rectangle.left - image.x) / image.largeur)),
    Math.max(0, Math.min(1, (evenement.clientY - image.rectangle.top - image.y) / image.hauteur)),
  ].map(v => Math.round(v * 10000) / 10000);
}

function redessiner() {
  const canvas = $("drawCanvas");
  const { rectangle, x, y, largeur, hauteur } = rectangleImage();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(1, Math.round(rectangle.width * dpr));
  canvas.height = Math.max(1, Math.round(rectangle.height * dpr));
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, rectangle.width, rectangle.height);
  ctx.strokeStyle = "#F87171";
  ctx.lineWidth = 3;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  for (const trait of traits) {
    if (!trait.length) continue;
    ctx.beginPath();
    trait.forEach(([px, py], index) => {
      const cx = x + px * largeur;
      const cy = y + py * hauteur;
      if (index === 0) ctx.moveTo(cx, cy); else ctx.lineTo(cx, cy);
    });
    if (trait.length === 1) ctx.lineTo(x + trait[0][0] * largeur + 0.01, y + trait[0][1] * hauteur + 0.01);
    ctx.stroke();
  }
}

export function effacer() {
  traits = [];
  redessiner();
}

export function desactiver() {
  pointeur = null;
  $("drawCanvas").classList.add("hidden");
  $("drawActions").classList.add("hidden");
  $("drawActions").classList.remove("flex");
}

export function activer() {
  if (etat.reponse) { showToast("Cette revue a déjà une réponse : lecture seule."); return; }
  if (!video.paused) basculerLecture();
  tempsFige = Math.round(horlogeVoix() * 100) / 100;
  $("drawCanvas").classList.remove("hidden");
  $("drawActions").classList.remove("hidden");
  $("drawActions").classList.add("flex");
  redessiner();
  showToast("Dessine sur l'image, puis choisis « Ajouter le dessin »");
}

export function annuler() {
  effacer();
  desactiver();
  emettre("dessinTermine");
}

export function enregistrer() {
  if (!traits.length) { showToast("Dessine d'abord un trait sur l'image"); return; }
  const points = traits.flat();
  const zone = {
    x0: Math.min(...points.map(p => p[0])) * 100, x1: Math.max(...points.map(p => p[0])) * 100,
    y0: Math.min(...points.map(p => p[1])) * 100, y1: Math.max(...points.map(p => p[1])) * 100,
  };
  Object.keys(zone).forEach(cle => { zone[cle] = Math.round(zone[cle] * 100) / 100; });
  const zoneTexte = $("feedbackInput");
  const retour = ajouterRetour({ type: "dessin", t_s: tempsFige, note: zoneTexte.value.trim(), traits, zone });
  if (!retour) return;
  zoneTexte.value = "";
  effacer();
  desactiver();
  emettre("dessinTermine");
  showToast("Dessin ajouté aux retours");
}

export function brancher() {
  const canvas = $("drawCanvas");
  canvas.addEventListener("pointerdown", evenement => {
    if (pointeur !== null || traits.length >= 200) return;
    evenement.preventDefault();
    evenement.stopPropagation();
    pointeur = evenement.pointerId;
    canvas.setPointerCapture(pointeur);
    traits.push([point(evenement)]);
    redessiner();
  });
  canvas.addEventListener("pointermove", evenement => {
    if (evenement.pointerId !== pointeur) return;
    evenement.preventDefault();
    evenement.stopPropagation();
    if (traits.flat().length >= 4000) { pointeur = null; showToast("Limite de 4000 points atteinte"); return; }
    const p = point(evenement);
    const trait = traits[traits.length - 1];
    const precedent = trait[trait.length - 1];
    if (Math.hypot(p[0] - precedent[0], p[1] - precedent[1]) >= 0.002) trait.push(p);
    redessiner();
  });
  const terminer = evenement => {
    if (evenement.pointerId !== pointeur) return;
    evenement.preventDefault();
    evenement.stopPropagation();
    pointeur = null;
  };
  canvas.addEventListener("pointerup", terminer);
  canvas.addEventListener("pointercancel", terminer);
  window.addEventListener("resize", () => { if (etat.outil === "draw") redessiner(); });
}
