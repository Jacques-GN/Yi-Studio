/* Point d'entrée de la revue. Charge `/api/revue`, remplit l'état partagé, branche les cinq zones du wireframe
   (colonne de gauche, lecteur, timeline, transcript, feedback) puis tient les raccourcis clavier. Les gestionnaires
   utilisés par les `onclick` du HTML sont exposés à la fin, sur `window` : la page reste du HTML simple. */

import { chargerOnde, chargerRevue } from "./api.js";
import { etat, restaurerBrouillon, sur } from "./etat.js";
import { brancher as brancherEvenements } from "./evenements.js";
import { activer as activerDessin, annuler as annulerDessin, brancher as brancherDessin, desactiver as desactiverDessin, effacer as effacerDessin, enregistrer as enregistrerDessin } from "./dessin.js";
import { afficher as afficherBarreLaterale, basculerBarreLaterale, chercher, choisirVersion } from "./sidebar.js";
import { afficherTemps, basculerLecture, basculerMuet, brancher as brancherLecteur, sauter, vitesseSuivante, video } from "./lecteur.js";
import { afficherPistes, basculerPistes, brancher as brancherTimeline, choisirSousTitre, dessinerOnde, gratter, reglerZoom } from "./timeline.js";
import { afficher as afficherTranscript, brancher as brancherTranscript, couperSelection, viderSelection } from "./transcript.js";
import { afficher as afficherRetours, annulerDecision, brancher as brancherRetours, chercherTemps, changerPortee, clearSousTitre, confirmerDecision, copier, decider, filtrer, mode, reprendreReponse, resoudreRetour, supprimerRetour, soumettre } from "./feedback.js";
import { brancher as brancherFichiers } from "./fichiers.js";
import { afficherPanneau, ajouterOption, initialiser as initialiserOptions, optionKindChanged } from "./options.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);

function statut(texte, ok) {
  const el = $("headerStatus");
  el.className = `hidden xl:inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-medium border shrink-0 ml-1 ${
    ok ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/25" : "bg-amber-500/10 text-amber-400 border-amber-500/25"}`;
  el.innerHTML = `<span class="w-1.5 h-1.5 rounded-full ${ok ? "bg-emerald-400" : "bg-amber-400"}"></span> ${texte}`;
}

function libelleOption(valeur, defaut) {
  const option = (etat.carte.options || []).find(o => o.valeur === valeur);
  return (option && option.libelle) || defaut;
}

async function charger() {
  let donnees;
  $("transcriptContainer").textContent = "Chargement de la revue…";
  $("timelineMetaText").textContent = "Chargement…";
  statut("Chargement", false);
  ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn", "modeSubtitleBtn"]
    .map($).filter(Boolean).forEach(bouton => { bouton.disabled = true; });
  try {
    donnees = await chargerRevue(new URLSearchParams(location.search).get("version"));
  } catch (erreur) {
    showToast(`La revue ne peut pas s'afficher : ${erreur.message}`);
    $("transcriptContainer").textContent = "La revue ne peut pas s'afficher.";
    statut("Indisponible", false);
    return;
  }

  ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn", "modeSubtitleBtn"]
    .map($).filter(Boolean).forEach(bouton => { bouton.disabled = false; });
  etat.carte = donnees.carte;
  etat.revue = donnees.carte.revue;
  etat.mots = donnees.mots || [];
  etat.scenes = (etat.revue.scenes || []).map((scene, index) => ({ ...scene, index }));
  etat.versions = donnees.versions || [];
  etat.ouverture = donnees.ouverture_s || 0;
  etat.dureeVoix = etat.revue.duree_s || 0;
  etat.reponse = donnees.reponse || null;
  etat.projetTitre = donnees.titre || "";
  etat.version = donnees.version || "";

  $("projectTitle").textContent = etat.projetTitre || "Projet";
  $("projectTitle").onclick = () => showToast(`Projet : ${etat.projetTitre}`);
  $("headerActiveTitle").textContent = `${etat.version} - Montage Final`;
  $("timelineMetaText").textContent = `${etat.scenes.length} plans · wheel zooms`;
  const titreVide = document.querySelector("#emptyFeedbackState h3");
  if (titreVide) titreVide.textContent = `Aucun retour sur cette version (${etat.version})`;

  const cadre = etat.revue.cadre || { largeur: 9, hauteur: 16 };
  const conteneurVideo = $("videoContainer");
  conteneurVideo.style.aspectRatio = `${cadre.largeur} / ${cadre.hauteur}`;
  conteneurVideo.style.width = cadre.largeur >= cadre.hauteur ? "min(100%, 640px)" : "";
  video.src = donnees.medias.video;
  if (donnees.medias.affiche) video.poster = donnees.medias.affiche;

  $("validateBtn").querySelector("span").textContent = libelleOption(etat.revue.valider, "Valider");
  $("reviseBtn").querySelector("span").textContent = libelleOption(etat.revue.envoyer, "Retoucher");

  if (etat.reponse) {
    statut(etat.reponse.valeur === (etat.revue.valider || "valider") ? "Validé" : "À retoucher", true);
    showToast("Cette revue a déjà une réponse : elle est affichée en lecture seule.");
  } else {
    restaurerBrouillon();
    statut("En cours", false);
  }

  afficherBarreLaterale();
  initialiserOptions();
  afficherPistes();
  chargerOnde(etat.version).then(onde => {
    etat.onde = onde;
    dessinerOnde();
  }).catch(erreur => {
    etat.onde = { duree_s: 0, niveaux: [] };
    dessinerOnde();
    showToast(`Forme d'onde indisponible : ${erreur.message}`);
  });
  afficherTranscript();
  if (etat.reponse) {
    reprendreReponse(etat.reponse);   // lecture seule : les retours de la réponse remplacent le brouillon
  } else {
    afficherRetours();
  }
  afficherTemps();
  brancherEvenements();
}

/* ---------- outils du lecteur (Draw / Inspect), comme dans le wireframe ---------- */

function outil(nom) {
  etat.outil = nom;
  const dessin = $("drawToolBtn");
  const inspection = $("inspectToolBtn");
  if (nom === "draw") {
    dessin.classList.add("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    inspection.classList.remove("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    activerDessin();
  } else {
    inspection.classList.add("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    dessin.classList.remove("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    desactiverDessin();
  }
}

/* Les trois actions de l'aide vide sont cliquables : elles font la même chose que les boutons du bas, avec le geste
   suivant expliqué, plutôt que de laisser un simple texte inerte. */
function aideMode(nom) {
  if (etat.reponse) { showToast("Cette revue a déjà une réponse : lecture seule."); return; }
  if (nom === "sous_titre" && (etat.revue.sous_titres || []).length && !etat.sousTitre) {
    choisirSousTitre(0);
    return;
  }
  mode(nom);
  if (nom === "cut") {
    showToast("Clique les mots à couper dans le transcript ; Maj+clic sélectionne une plage, puis Suppr");
    $("transcriptContainer").setAttribute("tabindex", "-1");
    $("transcriptContainer").focus({ preventScroll: true });
  } else {
    $("feedbackInput").focus({ preventScroll: true });
  }
}

/* ---------- raccourcis clavier ---------- */

function surTouche(evenement) {
  const actif = document.activeElement ? document.activeElement.tagName : "";
  if (["TEXTAREA", "INPUT", "SELECT"].includes(actif)) {
    if (evenement.key === "Escape") document.activeElement.blur();
    return;
  }
  if (evenement.ctrlKey || evenement.metaKey || evenement.altKey) return;

  if (evenement.code === "Space") {
    evenement.preventDefault();
    basculerLecture();
  } else if (evenement.key.toLowerCase() === "t") {
    evenement.preventDefault();
    basculerPistes();
  } else if (evenement.key.toLowerCase() === "c") {
    evenement.preventDefault();
    mode("comment");
    $("feedbackInput").focus();
  } else if (evenement.key.toLowerCase() === "s") {
    evenement.preventDefault();
    mode("sous_titre");
    $("feedbackInput").focus();
  } else if (evenement.key.toLowerCase() === "p") {
    outil("draw");
  } else if (evenement.key.toLowerCase() === "v") {
    outil("inspect");
  } else if (evenement.key === "Backspace" || evenement.key === "Delete") {
    if (etat.selection.size > 0) {
      evenement.preventDefault();
      couperSelection();
    }
  } else if (evenement.key === "Escape") {
    viderSelection();
  } else if (evenement.key === "ArrowLeft") {
    evenement.preventDefault();
    sauter(evenement.shiftKey ? -10 : -2);
  } else if (evenement.key === "ArrowRight") {
    evenement.preventDefault();
    sauter(evenement.shiftKey ? 10 : 2);
  }
}

/* ---------- démarrage ---------- */

function demarrer() {
  brancherLecteur();
  brancherTimeline();
  brancherTranscript();
  brancherRetours();
  brancherDessin();
  brancherFichiers();

  sur("dessinTermine", () => outil("inspect"));
  sur("decision", ({ valeur }) => {
    statut(valeur === (etat.revue.valider || "valider") ? "Validé" : "À retoucher", true);
  });

  $("timelineScrubber").addEventListener("wheel", (evenement) => {
    evenement.preventDefault();
    reglerZoom(evenement.deltaY < 0 ? 0.2 : -0.2);
  }, { passive: false });

  document.addEventListener("keydown", surTouche);

  // La page est prête avant la vidéo : les pistes se redessinent quand sa durée arrive.
  charger();
}

demarrer();

/* Les gestionnaires appelés par les attributs `onclick` de la page. */
Object.assign(window, {
  showToast,
  toggleSidebar: basculerBarreLaterale,
  filterSidebarItems: chercher,
  choisirVersion,
  choisirSousTitre,
  clearSousTitre,
  togglePlay: basculerLecture,
  skipTime: sauter,
  cycleSpeed: vitesseSuivante,
  toggleMute: basculerMuet,
  toggleTracks: basculerPistes,
  adjustZoom: reglerZoom,
  scrubTimeline: gratter,
  toggleTool: outil,
  saveDrawing: enregistrerDessin,
  clearDrawing: effacerDessin,
  cancelDrawing: annulerDessin,
  showReviewPanel: afficherPanneau,
  optionKindChanged,
  addOptionFeedback: ajouterOption,
  helpFeedbackMode: aideMode,
  setInputMode: mode,
  submitFeedback: soumettre,
  setFilter: filtrer,
  resoudreRetour,
  supprimerRetour,
  changerPortee,
  chercherTemps,
  copyAllFeedback: copier,
  submitDecision: decider,
  cancelDecision: annulerDecision,
  confirmDecision: confirmerDecision,
});
