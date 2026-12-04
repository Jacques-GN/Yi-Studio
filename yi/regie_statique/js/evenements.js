/* Synchronisation SSE avec la régie locale. Une réponse extérieure rouvre la page en lecture seule ; un plan ou un
   rendu modifié est seulement signalé, pour ne jamais remplacer le brouillon en cours de rédaction. */

import { etat, sauverBrouillon } from "./etat.js";
import { showToast } from "./toast.js";

export function brancher() {
  const source = new EventSource(`/api/evenements${location.search}`);
  source.addEventListener("changement", evenement => {
    if (etat.envoiEnCours) return;
    let fichiers = [];
    try { fichiers = JSON.parse(evenement.data).fichiers || []; } catch { return; }
    if (fichiers.includes("reponse")) {
      source.close();
      if (!etat.reponse) {
        sauverBrouillon();
        showToast("Une réponse vient d'être enregistrée : rechargement en lecture seule…");
        setTimeout(() => location.reload(), 1200);
      }
      return;
    }
    if (fichiers.some(nom => ["plan", "rendu", "rapport"].includes(nom))) {
      sauverBrouillon();
      showToast("La version sur disque a changé. Recharge la page pour la voir ; ton brouillon est conservé.");
    } else if (fichiers.includes("versions")) {
      showToast("Les versions du montage ont changé. Recharge la page pour actualiser la liste.");
    }
  });
}
