/* Le panneau Options : image, animation, effet, voix, audio et style. Chaque réglage devient un commentaire ciblé au
   timecode courant, relu par l'assistant pour la version suivante ; la revue ne réécrit pas directement scenes.json. */

import { etat, portees } from "./etat.js";
import { ajouterRetour } from "./feedback.js";
import { escapeHTML, formatTimecode } from "./format.js";
import { horlogeVoix } from "./lecteur.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);
const ACTIONS = {
  image: ["remplacer", "ajouter", "retirer"],
  animation: ["glisse", "zoom", "continuite", "burn"],
  effet: ["zoom", "marge", "surligne"],
  voix: ["nivellement", "gain"],
  audio: ["gain", "fondu_entree", "fondu_sortie", "remplacer"],
  style: ["règle à appliquer aux prochaines vidéos"],
};

export function afficherPanneau(nom) {
  const options = nom === "options";
  $("optionsPanel").style.display = options ? "flex" : "none";
  $("feedbackListContainer").style.display = options ? "none" : "flex";
  $("feedbackComposer").style.display = options ? "none" : "flex";
  $("feedbackFilters").style.display = options ? "none" : "flex";
  $("feedbackTab").className = `text-sm font-semibold transition-colors ${options ? "text-zinc-500 hover:text-zinc-200" : "text-zinc-100 hover:text-white"}`;
  $("optionsTab").className = `text-sm font-semibold transition-colors ${options ? "text-zinc-100 hover:text-white" : "text-zinc-500 hover:text-zinc-200"}`;
  if (options) {
    const joint = etat.fichierJoint;
    $("optionAttachment").classList.toggle("hidden", !joint);
    $("optionAttachment").textContent = joint ? `Image jointe : ${joint.fichier}` : "";
  }
}

export function optionKindChanged() {
  const kind = $("optionKind").value;
  $("optionAction").innerHTML = (ACTIONS[kind] || []).map(a => `<option value="${escapeHTML(a)}">${escapeHTML(a)}</option>`).join("");
  if (kind === "style") $("optionScope").value = "style";
}

export function ajouterOption() {
  if (etat.reponse) { showToast("Cette revue a déjà une réponse : lecture seule."); return; }
  const kind = $("optionKind").value;
  const action = $("optionAction").value;
  const valeur = $("optionValue").value.trim();
  const cible = $("optionTarget").value.trim() || `plan à ${formatTimecode(horlogeVoix())}`;
  const joint = kind === "image" && etat.fichierJoint ? etat.fichierJoint : null;
  const note = `[${kind}] ${cible} : ${action}${valeur ? ` — ${valeur}` : ""}${joint ? " (image jointe)" : ""}`;
  const retour = ajouterRetour({ type: "commentaire", t_s: Math.round(horlogeVoix() * 100) / 100, note,
                                 portee: $("optionScope").value, ...(joint ? { fichier: joint.fichier } : {}) });
  if (!retour) return;
  $("optionValue").value = "";
  afficherPanneau("feedback");
  showToast("Réglage ajouté aux retours");
}

export function initialiser() {
  const cibles = [...(etat.revue.motion || []), ...(etat.revue.son || []), ...(etat.revue.sous_titres || [])];
  $("optionTargets").innerHTML = cibles.map(e => `<option value="${escapeHTML(e.id)}">${escapeHTML(e.type || "")}</option>`).join("");
  $("optionScope").innerHTML = portees().map(p => `<option value="${escapeHTML(p.cle)}">${escapeHTML(p.libelle)}</option>`).join("");
  $("optionAddBtn").disabled = Boolean(etat.reponse);
  optionKindChanged();
}
