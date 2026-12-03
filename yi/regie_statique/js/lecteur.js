/* Le lecteur : la vraie balise <video> de l'aperçu. Toutes les fonctions de temps parlent l'horloge de la voix
   (secondes depuis le début du montage) ; `etat.ouverture` fait la conversion avec l'horloge de l'aperçu. */

import { etat, emettre } from "./etat.js";
import { VITESSES, formatTimecode } from "./format.js";
import { showToast } from "./toast.js";

export const video = document.getElementById("video");

const $ = (id) => document.getElementById(id);

export const horlogeVoix = () => Math.max(0, video.currentTime - etat.ouverture);

export function allerA(secondesVoix) {
  const cible = Math.max(0, Math.min(video.duration || etat.duree, Number(secondesVoix) + etat.ouverture));
  video.currentTime = cible;
  etat.temps = cible;
  publierTemps();
}

export function basculerLecture() {
  if (video.paused) video.play().catch(() => showToast("Lecture impossible pour l'instant"));
  else video.pause();
}

export function sauter(secondes) {
  const duree = video.duration || etat.duree || 0;
  video.currentTime = Math.max(0, Math.min(duree, video.currentTime + secondes));
  etat.temps = video.currentTime;
  publierTemps();
}

export function vitesseSuivante() {
  const rang = VITESSES.indexOf(etat.vitesse);
  etat.vitesse = VITESSES[(rang + 1) % VITESSES.length];
  video.playbackRate = etat.vitesse;
  $("speedBtn").textContent = `${etat.vitesse}×`;
}

export function basculerMuet() {
  etat.muet = !etat.muet;
  video.muted = etat.muet;
  $("volOnIcon").classList.toggle("hidden", etat.muet);
  $("volOffIcon").classList.toggle("hidden", !etat.muet);
}

/* ---------- affichage lié au temps ---------- */

export function afficherTemps() {
  const voix = horlogeVoix();
  $("currentTimeDisplay").textContent = formatTimecode(voix);
  $("inputTimestampText").textContent = formatTimecode(voix);
  const total = etat.duree > 0 ? Math.max(0, etat.duree - etat.ouverture) : (etat.dureeVoix || 0);
  $("totalDurationDisplay").textContent = formatTimecode(total);
}

function publierTemps() {
  afficherTemps();
  emettre("temps", etat.temps);
}

function majBoutonsLecture() {
  const enLecture = !video.paused && !video.ended;
  $("barPlayIcon").classList.toggle("hidden", enLecture);
  $("barPauseIcon").classList.toggle("hidden", !enLecture);
  $("videoOverlayPlayIcon").classList.toggle("hidden", enLecture);
  $("videoOverlayPauseIcon").classList.toggle("hidden", !enLecture);
  $("playingIndicator").classList.toggle("hidden", !enLecture);
}

function boucleLecture() {
  if (video.paused || video.ended) { etat.boucle = false; return; }
  etat.temps = video.currentTime;
  afficherTemps();
  emettre("temps", etat.temps);
  requestAnimationFrame(boucleLecture);
}

export function brancher() {
  video.addEventListener("timeupdate", () => {
    etat.temps = video.currentTime;
    publierTemps();
  });
  video.addEventListener("loadedmetadata", () => {
    etat.duree = video.duration;
    etat.dureeVoix = Math.max(0, video.duration - etat.ouverture);
    emettre("duree", etat.duree);
    afficherTemps();
  });
  video.addEventListener("play", () => {
    majBoutonsLecture();
    if (!etat.boucle) { etat.boucle = true; requestAnimationFrame(boucleLecture); }
  });
  video.addEventListener("pause", majBoutonsLecture);
  video.addEventListener("ended", majBoutonsLecture);
  afficherTemps();
}
