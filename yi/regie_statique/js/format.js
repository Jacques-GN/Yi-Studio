/* Formats partagés par la page de revue : timecode du wireframe, échappement HTML, libellés des types. */

export const ACCENTS = ["from-blue-600 to-indigo-800", "from-amber-600 to-orange-800",
                        "from-emerald-600 to-teal-800", "from-purple-600 to-pink-800"];
export const VITESSES = [1, 1.25, 1.5, 2];

export function formatTimecode(totalSeconds) {
  const total = Number.isFinite(totalSeconds) ? Math.max(0, totalSeconds) : 0;
  const mins = Math.floor(total / 60);
  const secs = Math.floor(total % 60);
  const frames = Math.floor((total % 1) * 100);
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}.${String(frames).padStart(2, "0")}`;
}

export function timecourt(totalSeconds) {
  return formatTimecode(totalSeconds).slice(0, 5);
}

export function escapeHTML(str) {
  return String(str == null ? "" : str).replace(/[&<>'"]/g, tag => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;",
  }[tag]));
}

export function mediaUrl(fichier) {
  return `/media/${String(fichier || "").split("/").map(encodeURIComponent).join("/")}`;
}

export function libelleType(type) {
  if (type === "coupe") return "CUT";
  if (type === "dessin") return "DRAW";
  if (type === "sous_titre") return "SUB";
  return "COMMENT";
}

/* Les types d'éléments de `scenes.json` (voir yi/montage/scenes.py) et les deux types de son. */
export const TYPES_ELEMENT = {
  motion: "Mouvement", texte: "Texte", carton: "Carton", calque: "Calque",
  insert: "Insert", vignette: "Vignette", plan: "Plan",
};

export const TYPES_SON = { musique: "Musique", bruitage: "Bruitage" };
