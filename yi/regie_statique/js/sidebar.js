/* La colonne de gauche : les versions du montage, avec la recherche du wireframe. La liste vient du serveur
   (`versions`), filtrée ici à la frappe ; le format du montage est rappelé en bas de colonne. */

import { etat, sauverBrouillon } from "./etat.js";
import { escapeHTML, timecourt } from "./format.js";
import { showToast } from "./toast.js";

const $ = (id) => document.getElementById(id);

function statutVersion(version) {
  if (version.id === etat.version) return "Actuelle";
  if (version.valeur === "valider") return "Validée";
  if (version.valeur) return "À retoucher";
  return "Ouverte";
}

function couleurStatut(statut) {
  if (statut === "Validée" || statut === "Actuelle") return "bg-emerald-500/15 text-emerald-400 border-emerald-500/30";
  if (statut === "À retoucher") return "bg-amber-500/15 text-amber-400 border-amber-500/30";
  return "bg-blue-500/15 text-blue-400 border-blue-500/30";
}

export function chercher(query) {
  etat.recherche = String(query || "").toLowerCase().trim();
  afficher();
}

export function afficher() {
  const q = etat.recherche;
  const versions = etat.versions.filter(v => `${v.id} ${statutVersion(v)}`.toLowerCase().includes(q));
  $("versionsCountLabel").textContent = versions.length;

  $("versionsList").innerHTML = versions.map(version => {
    const active = version.id === etat.version;
    const statut = statutVersion(version);
    const badge = couleurStatut(statut);
    return `
      <button onclick="choisirVersion('${escapeHTML(version.id)}')" class="w-full text-left px-2.5 py-2 rounded-xl border transition-all flex items-center justify-between gap-2 ${active ? "bg-bgSecondary border-blue-500/50 shadow-sm" : "bg-transparent hover:bg-bgSecondary/60 border-transparent"}">
        <div class="flex items-center gap-2 min-w-0">
          <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold ${active ? "bg-blue-600 text-white" : "bg-bgTertiary text-zinc-400"}">${escapeHTML(version.id)}</span>
          <div class="truncate">
            <div class="text-xs font-medium ${active ? "text-white" : "text-zinc-300"} truncate">${escapeHTML(version.id)} - Montage Final</div>
            <div class="text-[10px] font-mono text-zinc-500">${timecourt(version.duree_s)} · ${version.clips || 0} plans</div>
          </div>
        </div>
        <span class="px-1.5 py-0.5 rounded text-[10px] font-medium border shrink-0 ${badge}">${statut}</span>
      </button>`;
  }).join("");

  $("sidebarFormat").textContent = etat.revue.cadre
    ? `${etat.revue.cadre.largeur}×${etat.revue.cadre.hauteur}` : (etat.revue.format || "—");
}

export function choisirVersion(id) {
  if (id === etat.version) { showToast("Cette version est déjà affichée"); return; }
  sauverBrouillon();
  location.search = `?version=${encodeURIComponent(id)}`;
}

export function basculerBarreLaterale() {
  etat.barreLaterale = !etat.barreLaterale;
  $("leftSidebar").classList.toggle("hidden", !etat.barreLaterale);
  setTimeout(() => window.dispatchEvent(new Event("resize")), 100);
}
