/* Le panneau Feedback du wireframe : Open / Resolved / All, les retours au timecode avec leur portée, la saisie rapide
   (Comment / Cut, raccourci C, Entrée) et les deux décisions de la carte (Valider / Retoucher). Les retours restent un
   brouillon dans le navigateur jusqu'à la décision ; là, ils partent en une fois par `POST /api/repondre`. */

import { etat, emettre, portees, sauverBrouillon, sur, viderBrouillon } from "./etat.js";
import { envoyerReponse } from "./api.js";
import { escapeHTML, formatTimecode, libelleType, mediaUrl } from "./format.js";
import { allerA, horlogeVoix } from "./lecteur.js";
import { afficher as afficherTranscript, couperSelection } from "./transcript.js";
import { afficherPistes } from "./timeline.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);

export function libellePortee(cle) {
  const trouvee = portees().find(p => p.cle === cle);
  return trouvee ? trouvee.libelle : cle;
}

/* ---------- filtres ---------- */

export function filtrer(filtre) {
  etat.filtre = filtre;
  const onglets = { open: $("tabOpen"), resolved: $("tabResolved"), all: $("tabAll") };
  Object.keys(onglets).forEach(cle => {
    onglets[cle].className = cle === filtre
      ? "px-2 py-0.5 text-xs font-medium rounded-md bg-bgTertiary text-zinc-100 shadow-sm transition-colors"
      : "px-2 py-0.5 text-xs font-medium rounded-md text-zinc-400 hover:text-zinc-200 transition-colors";
  });
  afficher();
}

/* ---------- affichage ---------- */

function apercuDessin(item) {
  if (item.type !== "dessin" || !Array.isArray(item.traits)) return "";
  const lignes = item.traits.map(trait => {
    const points = trait.map(p => `${Number(p[0]) * 100},${Number(p[1]) * 100}`).join(" ");
    return `<polyline points="${points}" fill="none" stroke="#F87171" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`;
  }).join("");
  return `<svg viewBox="0 0 100 100" class="w-full h-28 rounded-lg bg-black/50 border border-borderSubtle" aria-label="Annotation de l'image">${lignes}</svg>`;
}

function carteRetour(item) {
  const carte = document.createElement("div");
  carte.className = `p-3 rounded-xl bg-bgSecondary border ${item.resolved ? "border-borderSubtle/50 opacity-60" : "border-borderSubtle"} flex flex-col gap-2 transition-all`;

  const couleurs = {
    coupe: "bg-rose-500/15 text-rose-400 border-rose-500/30",
    sous_titre: "bg-violet-500/15 text-violet-300 border-violet-500/30",
  };
  const couleur = couleurs[item.type] || "bg-blue-500/15 text-blue-400 border-blue-500/30";
  const timecode = (item.type === "coupe" || item.type === "sous_titre") && item.fin_s != null
    ? `${formatTimecode(item.t_s)} → ${formatTimecode(item.fin_s)}`
    : formatTimecode(item.t_s);

  const options = portees().map(p =>
    `<option value="${escapeHTML(p.cle)}" ${p.cle === item.portee ? "selected" : ""}>${escapeHTML(p.libelle)}</option>`).join("");
  const portee = etat.reponse ? "" : `
      <select onchange="changerPortee('${item.id}', this.value)" title="Portée du retour" class="px-1.5 py-0.5 rounded text-[10px] bg-bgTertiary text-zinc-300 border border-borderSubtle focus:outline-none">
        ${options}
      </select>`;
  const outils = etat.reponse ? "" : `
      <div class="flex items-center gap-1">
        <button onclick="resoudreRetour('${item.id}')" title="${item.resolved ? "Rouvrir" : "Marquer comme résolu"}" class="p-1 text-zinc-400 hover:text-emerald-400 rounded transition-colors">
          <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
          </svg>
        </button>
        <button onclick="supprimerRetour('${item.id}')" title="Supprimer" class="p-1 text-zinc-500 hover:text-rose-400 rounded transition-colors">
          <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>`;

  carte.innerHTML = `
      <div class="flex items-center justify-between gap-1">
        <div class="flex items-center gap-2 min-w-0">
          <span onclick="chercherTemps(${item.t_s})" title="Revenir à cet instant" class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-bgTertiary text-zinc-200 border border-borderSubtle cursor-pointer whitespace-nowrap">${timecode}</span>
          <span class="px-1.5 py-0.5 rounded text-[10px] font-medium border ${couleur} uppercase">${libelleType(item.type)}</span>
          ${portee}
        </div>
        ${outils}
      </div>
      ${item.type === "sous_titre" && item.citation ? `<p class="text-[11px] text-zinc-500 leading-relaxed line-through break-words">${escapeHTML(item.citation)}</p>` : ""}
      ${apercuDessin(item)}
      ${item.fichier ? `<img src="${escapeHTML(mediaUrl(item.fichier))}" alt="Image de référence jointe" class="max-h-40 w-auto max-w-full rounded-lg border border-borderSubtle object-contain bg-black/40">` : ""}
      <p class="text-xs text-zinc-200 leading-relaxed break-words ${item.resolved ? "line-through text-zinc-500" : ""}">${escapeHTML(item.note || (item.type === "dessin" ? "Dessin sur l'image" : ""))}</p>`;
  return carte;
}

export function afficher() {
  const ouverts = etat.retours.filter(r => !r.resolved).length;
  const resolus = etat.retours.filter(r => r.resolved).length;
  $("countOpen").textContent = ouverts;
  $("countResolved").textContent = resolus;
  $("countAll").textContent = etat.retours.length;
  $("copyCountBadge").textContent = ouverts;

  const vus = etat.retours.filter(r => {
    if (etat.filtre === "open") return !r.resolved;
    if (etat.filtre === "resolved") return r.resolved;
    return true;
  });

  const vide = $("emptyFeedbackState");
  const liste = $("feedbackItemsList");
  if (!vus.length) {
    vide.classList.remove("hidden");
    liste.classList.add("hidden");
    liste.classList.remove("flex");
    liste.innerHTML = "";
    return;
  }
  vide.classList.add("hidden");
  liste.classList.remove("hidden");
  liste.classList.add("flex");
  liste.innerHTML = "";
  vus.forEach(item => liste.appendChild(carteRetour(item)));
}

/* ---------- saisie ---------- */

const INACTIF = "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium text-zinc-400 hover:text-zinc-200 hover:bg-bgSecondary border border-transparent transition-colors";
const MODES = {
  comment: {
    bouton: "modeCommentBtn",
    actif: "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-blue-500/15 text-blue-400 border border-blue-500/30 transition-colors",
    placeholder: "Décris ce que tu veux changer…",
    aide: "Comment : une remarque libre à l’instant affiché. Raccourci C, puis Entrée pour l’ajouter aux retours.",
  },
  cut: {
    bouton: "modeCutBtn",
    actif: "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30 transition-colors",
    placeholder: "Sélectionne d’abord les mots à couper dans le transcript…",
    aide: "Cut : sélectionne les mots à retirer dans le transcript (Maj+clic pour une plage), puis Suppr ou Entrée.",
  },
  sous_titre: {
    bouton: "modeSubtitleBtn",
    actif: "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-violet-500/15 text-violet-300 border border-violet-500/30 transition-colors",
    placeholder: "Corrige le sous-titre choisi dans la piste SUBS…",
    aide: "Sous-titre : clique un bloc SUBS dans la timeline, corrige le texte prérempli, puis Entrée. L’ancien et le nouveau texte sont conservés.",
  },
};

function majSousTitre() {
  const ligne = $("subtitleSelectionRow");
  if (!ligne) return;
  const visible = etat.modeSaisie === "sous_titre" && Boolean(etat.sousTitre);
  ligne.classList.toggle("hidden", !visible);
  ligne.classList.toggle("flex", visible);
  if (visible) {
    $("subtitleSelectionText").textContent =
      `${formatTimecode(etat.sousTitre.debut)} → ${formatTimecode(etat.sousTitre.fin)}`;
  }
}

export function clearSousTitre() {
  etat.sousTitre = null;
  majSousTitre();
  afficherPistes();
}

export function mode(modeVoulu) {
  if (etat.reponse || !MODES[modeVoulu]) return;
  etat.modeSaisie = modeVoulu;
  Object.entries(MODES).forEach(([cle, config]) => {
    const bouton = $(config.bouton);
    if (bouton) bouton.className = cle === modeVoulu ? config.actif : INACTIF;
  });
  $("feedbackInput").placeholder = MODES[modeVoulu].placeholder;
  $("modeHelp").textContent = MODES[modeVoulu].aide;
  majSousTitre();
  if (modeVoulu === "sous_titre" && !etat.sousTitre) {
    showToast("Clique un sous-titre dans la piste SUBS, puis corrige son texte ici");
  }
}

export function ajouterRetour(partiel) {
  if (etat.reponse) return null;
  const retour = {
    id: `r${Date.now()}-${etat.compteur++}`,
    type: "commentaire",
    t_s: Math.round(horlogeVoix() * 100) / 100,
    note: "",
    portee: portees()[0].cle,
    resolved: false,
    ...partiel,
  };
  etat.retours.unshift(retour);
  if (etat.filtre === "resolved") etat.filtre = "open";
  filtrer(etat.filtre);
  sauverBrouillon();
  return retour;
}

export function soumettre() {
  if (etat.reponse) return;
  const zone = $("feedbackInput");
  const texte = zone.value.trim();

  if (etat.modeSaisie === "cut") {
    if (etat.selection.size === 0) {
      showToast("Sélectionne d'abord les mots à couper dans le transcript");
      return;
    }
    couperSelection();
    zone.value = "";
    return;
  }
  if (etat.modeSaisie === "sous_titre") {
    const cible = etat.sousTitre;
    if (!cible) {
      showToast("Clique d'abord un sous-titre dans la piste SUBS");
      return;
    }
    if (!texte) { zone.focus(); return; }
    // Une seule correction par sous-titre dans le brouillon : la nouvelle remplace l'ancienne.
    const existante = etat.retours.find(r => r.type === "sous_titre" && r.t_s === cible.debut && r.fin_s === cible.fin);
    if (existante) {
      existante.note = texte;
      existante.citation = cible.texte || "";
      existante.resolved = false;
      filtrer(etat.filtre);
      sauverBrouillon();
    } else {
      ajouterRetour({ type: "sous_titre", t_s: cible.debut, fin_s: cible.fin, note: texte,
                      citation: cible.texte || "" });
    }
    zone.value = "";
    clearSousTitre();
    showToast("Correction de sous-titre ajoutée aux retours");
    return;
  }
  if (!texte) { zone.focus(); return; }
  ajouterRetour({ note: texte });
  zone.value = "";
  showToast("Retour ajouté à la liste");
}

/* ---------- retours ---------- */

export function changerPortee(id, valeur) {
  const item = etat.retours.find(r => r.id === id);
  if (!item || etat.reponse) return;
  item.portee = valeur;
  sauverBrouillon();
}

export function resoudreRetour(id) {
  const item = etat.retours.find(r => r.id === id);
  if (!item || etat.reponse) return;
  item.resolved = !item.resolved;
  afficher();
  sauverBrouillon();
}

export function supprimerRetour(id) {
  if (etat.reponse) return;
  const item = etat.retours.find(r => r.id === id);
  if (item && Array.isArray(item.mots)) {
    item.mots.forEach(i => etat.coupes.delete(i));
    afficherTranscript();
  }
  etat.retours = etat.retours.filter(r => r.id !== id);
  afficher();
  sauverBrouillon();
}

export function chercherTemps(t_s) {
  allerA(t_s);
}

export async function copier() {
  const ouverts = etat.retours.filter(r => !r.resolved);
  if (!ouverts.length) { showToast("Aucun retour ouvert à copier"); return; }
  const texte = ouverts.map(r => {
    const timecode = (r.type === "coupe" || r.type === "sous_titre") && r.fin_s != null
      ? `${formatTimecode(r.t_s)} → ${formatTimecode(r.fin_s)}`
      : formatTimecode(r.t_s);
    const avant = r.type === "sous_titre" && r.citation ? ` (avant : ${r.citation})` : "";
    return `[${timecode}] (${libelleType(r.type)}) ${r.note || ""}${avant}`;
  }).join("\n");
  try {
    await navigator.clipboard.writeText(texte);
  } catch (erreur) {
    const zone = document.createElement("textarea");
    zone.value = texte;
    document.body.appendChild(zone);
    zone.select();
    document.execCommand("copy");
    zone.remove();
  }
  showToast(`${ouverts.length} retour(s) copié(s) dans le presse-papiers`);
}

/* ---------- décision : la seule écriture dans le dossier vidéo ---------- */

function retoursPourLeContrat() {
  return etat.retours.map(r => {
    const retour = { id: r.id, type: r.type, t_s: r.t_s, note: r.note, portee: r.portee };
    if (r.fin_s != null) retour.fin_s = r.fin_s;
    if (r.citation) retour.citation = r.citation;
    if (r.fichier) retour.fichier = r.fichier;
    if (r.type === "dessin" && r.traits) retour.traits = r.traits;
    if (r.zone) retour.zone = r.zone;
    return retour;
  });
}

function boutons() {
  return ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn", "modeSubtitleBtn"]
    .map($).filter(Boolean);
}

export function verrouiller() {
  boutons().forEach(bouton => { bouton.disabled = true; });
  const zone = $("feedbackInput");
  if (zone) zone.placeholder = "Cette revue a déjà une réponse.";
  afficher();
}

let decisionEnAttente = null;
let minuterieNotification = null;

function fermerConfirmation() {
  $("confirmOverlay").classList.add("hidden");
  $("confirmOverlay").classList.remove("flex");
}

export function annulerDecision() {
  decisionEnAttente = null;
  fermerConfirmation();
}

function notificationEnvoi(donnees, valeur) {
  const notification = donnees.notification || {};
  const valider = valeur === (etat.revue.valider || "valider");
  $("sendNoticeTitle").textContent = valider ? "Montage validé" : `${etat.retours.length} retouche(s) envoyée(s)`;
  $("sendNoticeText").textContent = notification.envoye
    ? "L'assistant les a bien reçues et peut les traiter maintenant."
    : `Elles sont enregistrées dans le projet, mais l'assistant n'a pas pu être prévenu : ${notification.raison || "canal indisponible"}.`;
  const panneau = $("sendNotice");
  panneau.classList.remove("hidden");
  panneau.classList.add("flex");
  clearTimeout(minuterieNotification);
  minuterieNotification = setTimeout(() => {
    panneau.classList.add("hidden");
    panneau.classList.remove("flex");
  }, 10000);
}

export function decider(role) {
  if (etat.reponse || !etat.carte) return;
  const valider = etat.revue.valider || "valider";
  const valeur = role === "valider" ? valider : (etat.revue.envoyer || "retoucher");

  if (valeur !== valider && etat.retours.length === 0) {
    showToast("Rien à envoyer : ajoute un retour (touche C) ou choisis « Valider ».");
    $("feedbackInput").focus();
    return;
  }
  const vides = etat.retours.filter(r => ["commentaire", "sous_titre"].includes(r.type) && !String(r.note || "").trim());
  if (vides.length) {
    filtrer("all");
    showToast(`${vides.length} retour(s) sans texte : écris-les ou supprime-les avant d'envoyer.`);
    return;
  }
  decisionEnAttente = { valeur };
  $("confirmTitle").textContent = valeur === valider ? "Valider ce montage ?" : "Envoyer les retouches ?";
  $("confirmText").textContent = valeur === valider
    ? "Le montage sera marqué comme validé et l'assistant sera prévenu. Cette action est définitive pour cette version."
    : `${etat.retours.length} retour(s) seront enregistrés et transmis immédiatement à l'assistant. Vérifie-les avant de confirmer.`;
  $("confirmSendBtn").textContent = valeur === valider ? "Valider le montage" : "Confirmer l'envoi";
  $("confirmOverlay").classList.remove("hidden");
  $("confirmOverlay").classList.add("flex");
  $("confirmCancelBtn").focus();
}

export async function confirmerDecision() {
  if (!decisionEnAttente || etat.reponse) { fermerConfirmation(); return; }
  const { valeur } = decisionEnAttente;
  decisionEnAttente = null;
  fermerConfirmation();
  boutons().forEach(bouton => { bouton.disabled = true; });
  etat.envoiEnCours = true;
  showToast("Envoi…");
  try {
    const donnees = await envoyerReponse({
      carte: etat.carte.id,
      valeur,
      texte: "",
      retours: retoursPourLeContrat(),
    });
    const nombre = etat.retours.length;
    viderBrouillon();
    etat.reponse = donnees.reponse || { valeur, retours: retoursPourLeContrat() };
    verrouiller();
    emettre("decision", { valeur });
    notificationEnvoi(donnees, valeur);
    showToast(`${nombre} retour(s) enregistré(s).`);
  } catch (erreur) {
    boutons().forEach(bouton => { bouton.disabled = false; });
    showToast(`Rien n'a été enregistré : ${erreur.message}`);
  } finally {
    etat.envoiEnCours = false;
  }
}

/* ---------- réponse déjà donnée : lecture seule ---------- */

export function reprendreReponse(reponse) {
  etat.retours = (reponse.retours || []).map((retour, i) => ({
    ...retour,
    id: retour.id || `reponse-${i}`,
    resolved: false,
    portee: retour.portee || "video",
    note: retour.note || "",
  }));
  verrouiller();
}

export function brancher() {
  sur("coupe", payload => { ajouterRetour(payload); });
  sur("sousTitre", st => {
    if (etat.reponse) { showToast("Cette revue a déjà une réponse : lecture seule."); return; }
    mode("sous_titre");
    const zone = $("feedbackInput");
    zone.value = st.texte || "";
    majSousTitre();
    zone.focus();
  });
  const zone = $("feedbackInput");
  if (zone) {
    zone.addEventListener("keydown", (evenement) => {
      if (evenement.key === "Enter" && !evenement.shiftKey) {
        evenement.preventDefault();
        soumettre();
      }
    });
  }
}
