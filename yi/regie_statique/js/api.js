/* Les deux routes de la régie (`yi/regie.py`). Toute erreur remonte avec le message du serveur : la page affiche ce
   message tel quel, jamais une erreur muette. */

async function reponseJSON(reponse) {
  let donnees = null;
  try {
    donnees = await reponse.json();
  } catch (erreur) {
    if (!reponse.ok) throw new Error(`erreur ${reponse.status}`);
    throw new Error("réponse illisible du serveur de revue");
  }
  if (!reponse.ok) throw new Error((donnees && donnees.erreur) || `erreur ${reponse.status}`);
  return donnees;
}

export async function chargerRevue(version) {
  const recherche = version ? `?version=${encodeURIComponent(version)}` : location.search;
  const reponse = await fetch(`/api/revue${recherche}`, { cache: "no-store" });
  return reponseJSON(reponse);
}

export async function chargerOnde(version) {
  const recherche = version ? `?version=${encodeURIComponent(version)}` : location.search;
  const reponse = await fetch(`/api/onde${recherche}`, { cache: "no-store" });
  return reponseJSON(reponse);
}

export async function envoyerImage(carte, fichier) {
  const reponse = await fetch(`/api/image?carte=${encodeURIComponent(carte)}`, {
    method: "POST",
    headers: { "Content-Type": "application/octet-stream" },
    body: fichier,
  });
  return reponseJSON(reponse);
}

export async function envoyerReponse(corps) {
  const reponse = await fetch("/api/repondre", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corps),
  });
  return reponseJSON(reponse);
}
