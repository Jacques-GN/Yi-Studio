/* Le transcript cliquable du wireframe : un <span> par mot prononcé, avec sa position réelle (mots du dérush servis par
   la régie). Cliquer un mot s'y rend ; Maj+clic sélectionne une plage ; Suppr en fait une coupe envoyée avec la revue. */

import { etat, emettre, sauverBrouillon, sur } from "./etat.js";
import { formatTimecode } from "./format.js";
import { allerA, horlogeVoix } from "./lecteur.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);

export function afficher() {
  const conteneur = $("transcriptContainer");
  conteneur.innerHTML = "";
  if (!etat.mots.length) {
    conteneur.textContent = "Aucun transcript pour cette version.";
    return;
  }
  etat.mots.forEach((mot, index) => {
    const span = document.createElement("span");
    span.textContent = mot.texte;
    span.className = "transcript-word inline-block mr-1";
    span.title = formatTimecode(mot.t);
    if (etat.selection.has(index)) span.classList.add("selected");
    if (etat.coupes.has(index)) span.classList.add("cut");
    if (index === etat.motCourant) span.classList.add("current");
    span.onclick = (evenement) => {
      if (evenement.shiftKey) selectionnerPlage(index);
      else basculerMot(index);
    };
    conteneur.appendChild(span);
  });
  afficherBadge();
}

function afficherBadge() {
  const badge = $("selectedWordsBadge");
  if (etat.selection.size > 0) {
    badge.textContent = `${etat.selection.size} mot(s) sélectionné(s)`;
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

export function basculerMot(index) {
  if (etat.selection.has(index)) etat.selection.delete(index);
  else etat.selection.add(index);
  etat.ancre = index;
  const mot = etat.mots[index];
  if (mot) allerA(mot.t);
  afficher();
}

export function selectionnerPlage(index) {
  if (etat.ancre === null) etat.ancre = index;
  const debut = Math.min(etat.ancre, index);
  const fin = Math.max(etat.ancre, index);
  for (let k = debut; k <= fin; k += 1) etat.selection.add(k);
  const mot = etat.mots[index];
  if (mot) allerA(mot.t);
  afficher();
}

export function viderSelection() {
  etat.selection.clear();
  etat.ancre = null;
  afficher();
}

export function couperSelection() {
  if (etat.reponse || etat.selection.size === 0) return;
  const indices = Array.from(etat.selection).sort((a, b) => a - b);
  const mots = indices.map(i => etat.mots[i]).filter(Boolean);
  if (!mots.length) return;

  const debut = mots[0].t;
  const dernier = mots[mots.length - 1];
  const fin = Math.max(dernier.fin || debut + 0.2, debut + 0.2);
  const extrait = mots.map(m => m.texte).join(" ");

  indices.forEach(i => { etat.coupes.add(i); etat.selection.delete(i); });
  etat.ancre = null;
  emettre("coupe", {
    type: "coupe",
    t_s: Math.round(debut * 100) / 100,
    fin_s: Math.round(fin * 100) / 100,
    note: `Couper le passage : "${extrait}"`,
    portee: "video",
    mots: indices,
  });
  sauverBrouillon();
  afficher();
  showToast("Passage marqué à couper");
}

/* Le mot en cours de lecture suit la voix, comme dans le wireframe (surbrillance discrète). */
export function suivreLecture() {
  const temps = horlogeVoix();
  let trouve = -1;
  for (let k = 0; k < etat.mots.length; k += 1) {
    if (etat.mots[k].t <= temps + 0.01) trouve = k; else break;
  }
  if (trouve === etat.motCourant) return;
  etat.motCourant = trouve;

  const spans = $("transcriptContainer").children;
  for (let k = 0; k < spans.length; k += 1) {
    if (spans[k].classList) spans[k].classList.toggle("current", k === etat.motCourant);
  }
  const courant = spans[etat.motCourant];
  if (courant && !document.getElementById("video").paused) {
    // Ne jamais appeler scrollIntoView ici : il fait aussi défiler la page entière. On ne bouge que l'encadré.
    const conteneur = $("transcriptContainer");
    const position = courant.getBoundingClientRect().top - conteneur.getBoundingClientRect().top;
    if (position < 0) {
      conteneur.scrollTop += position - 8;
    } else if (position + courant.offsetHeight > conteneur.clientHeight) {
      conteneur.scrollTop += position + courant.offsetHeight - conteneur.clientHeight + 8;
    }
  }
}

export function brancher() {
  sur("temps", suivreLecture);
}
