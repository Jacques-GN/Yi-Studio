/* Glisser-déposer d'une image de référence. Le serveur vérifie les octets et choisit le nom ; le navigateur ne garde
   que le chemin du projet dans le brouillon. Le fichier est un média de travail local, jamais une réponse à la carte. */

import { envoyerImage } from "./api.js";
import { etat } from "./etat.js";
import { ajouterRetour } from "./feedback.js";
import { horlogeVoix } from "./lecteur.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);
const MAX = 10_000_000;

function afficherDepot(visible) {
  $("dropOverlay").classList.toggle("hidden", !visible);
  $("dropOverlay").classList.toggle("flex", visible);
}

async function deposer(fichier) {
  if (etat.reponse || !etat.carte) { showToast("Cette revue a déjà une réponse : lecture seule."); return; }
  if (!fichier || fichier.size > MAX || !/^image\/(png|jpeg|webp)$/.test(fichier.type)) {
    showToast("Une image PNG, JPEG ou WebP de 10 Mo au plus");
    return;
  }
  showToast("Ajout de l'image au projet…");
  try {
    const joint = await envoyerImage(etat.carte.id, fichier);
    etat.fichierJoint = joint;
    const zone = $("feedbackInput");
    const note = zone.value.trim() || "[image] référence jointe pour ce plan";
    ajouterRetour({ type: "commentaire", t_s: Math.round(horlogeVoix() * 100) / 100, note, fichier: joint.fichier });
    zone.value = "";
    showToast("Image jointe aux retours");
  } catch (erreur) {
    showToast(`Image refusée : ${erreur.message}`);
  }
}

export function brancher() {
  document.addEventListener("dragover", evenement => {
    evenement.preventDefault();
    if (!etat.reponse) afficherDepot(true);
  });
  document.addEventListener("dragleave", evenement => {
    if (!evenement.relatedTarget) afficherDepot(false);
  });
  document.addEventListener("drop", evenement => {
    evenement.preventDefault();
    afficherDepot(false);
    deposer(evenement.dataTransfer.files[0]);
  });
}
