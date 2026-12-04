/* L'état de la revue, en un seul endroit : la carte et sa réponse, les mots du transcript, les plans, les versions, les
   retours en cours de rédaction et les réglages d'affichage. Les modules lisent `etat` et n'écrivent que leur partie ;
   `sur`/`emettre` sert aux deux signaux qui traversent plusieurs zones (le temps de lecture, une coupe demandée). */

import { formatTimecode } from "./format.js";

export const PORTEES_DEFAUT = [
  { cle: "video", libelle: "Cette vidéo" },
  { cle: "style", libelle: "Le style" },
];

export const etat = {
  // données du serveur
  carte: null,
  revue: null,
  mots: [],
  scenes: [],
  versions: [],
  ouverture: 0,          // décalage entre l'horloge de l'aperçu et celle de la voix
  dureeVoix: 0,
  onde: null,            // niveaux RMS réels du mix, chargés par /api/onde
  reponse: null,
  envoiEnCours: false,
  projetTitre: "",
  version: "",
  // retours en cours de rédaction
  retours: [],
  compteur: 0,
  filtre: "open",
  selection: new Set(),
  coupes: new Set(),
  ancre: null,
  // lecture et affichage
  temps: 0,              // horloge de l'aperçu (secondes)
  duree: 0,
  motCourant: -2,
  vitesse: 1,
  muet: false,
  pistesOuvertes: true,
  zoom: 1,
  debutVue: 0,           // fenêtre visible de la timeline, partagée par pistes, onde et playhead
  outil: "inspect",
  modeSaisie: "comment",
  sousTitre: null,       // le bloc de la piste SUBS choisi pour une correction manuelle
  fichierJoint: null,    // dernière image de référence téléversée dans le projet
  recherche: "",
  barreLaterale: true,
  // interne
  dernierDessin: 0,
  boucle: false,
};

const abonnes = new Map();

export function sur(nom, fn) {
  if (!abonnes.has(nom)) abonnes.set(nom, new Set());
  abonnes.get(nom).add(fn);
}

export function emettre(nom, donnees) {
  (abonnes.get(nom) || []).forEach(fn => fn(donnees));
}

export const portees = () => (etat.revue && etat.revue.portees && etat.revue.portees.length
  ? etat.revue.portees : PORTEES_DEFAUT);

export const cleBrouillon = () => `yi-revue-${etat.carte ? etat.carte.id : "sans-carte"}`;

export const formatDepuis = (secondes) => formatTimecode(secondes);

/* ---------- brouillon : il reste dans ce navigateur, jamais une réponse ---------- */

export function sauverBrouillon() {
  if (!etat.carte || etat.reponse) return;
  try {
    localStorage.setItem(cleBrouillon(), JSON.stringify({
      retours: etat.retours,
      coupes: Array.from(etat.coupes),
      compteur: etat.compteur,
    }));
  } catch (erreur) { /* quota plein : la revue marche sans brouillon */ }
}

export function restaurerBrouillon() {
  let brouillon = null;
  try { brouillon = JSON.parse(localStorage.getItem(cleBrouillon()) || "null"); } catch (erreur) { brouillon = null; }
  if (!brouillon) return;
  const connues = new Set(portees().map(p => p.cle));
  etat.retours = (Array.isArray(brouillon.retours) ? brouillon.retours : []).map(retour => ({
    ...retour,
    resolved: Boolean(retour.resolved),
    portee: connues.has(retour.portee) ? retour.portee : "video",
  }));
  etat.coupes = new Set(Array.isArray(brouillon.coupes) ? brouillon.coupes : []);
  etat.compteur = Number(brouillon.compteur) || etat.retours.length;
}

export function viderBrouillon() {
  try { localStorage.removeItem(cleBrouillon()); } catch (erreur) { /* rien à faire */ }
}
