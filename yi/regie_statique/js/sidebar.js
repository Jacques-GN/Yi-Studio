/* La colonne de gauche : les versions du montage et les plans de la version affichée, avec la recherche du wireframe.
   Les deux listes viennent du serveur (`versions` et `revue.scenes`), filtrées ici à la frappe. */

import { etat, sauverBrouillon } from "./etat.js";
import { ACCENTS, escapeHTML, timecourt } from "./format.js";
import { allerA } from "./lecteur.js";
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
  const plans = etat.scenes.filter(s => String(s.libelle).toLowerCase().includes(q));

  $("versionsCountLabel").textContent = versions.length;
  $("clipsCountLabel").textContent = plans.length;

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
            <div class="text-[10px] font-mono text-zinc-500">${timecourt(version.duree_s)} · ${version.clips || 0} clips</div>
          </div>
        </div>
        <span class="px-1.5 py-0.5 rounded text-[10px] font-medium border shrink-0 ${badge}">${statut}</span>
      </button>`;
  }).join("");

  $("clipsList").innerHTML = plans.map(plan => {
    const suivant = etat.scenes[plan.index + 1];
    const duree = suivant ? suivant.t_s - plan.t_s : Math.max(0, etat.dureeVoix - plan.t_s);
    const accent = ACCENTS[plan.index % ACCENTS.length];
    return `
      <button onclick="allerAuPlan(${plan.index})" class="w-full text-left p-2 rounded-xl border transition-all flex items-center gap-2.5 group bg-bgSecondary/30 hover:bg-bgSecondary/80 border-borderSubtle/60">
        <div class="w-11 h-11 rounded-lg bg-bgMain border border-borderSubtle flex items-center justify-center shrink-0 overflow-hidden">
          <div class="w-7 h-11 rounded bg-gradient-to-br ${accent} flex flex-col items-center justify-center relative shadow-inner">
            <svg class="w-3 h-3 text-white/90" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
            <span class="text-[7px] font-mono text-white/80 leading-none mt-0.5">${escapeHTML(etat.revue.format || "9:16")}</span>
          </div>
        </div>
        <div class="flex-1 min-w-0 flex flex-col gap-1">
          <div class="text-xs font-medium text-zinc-200 group-hover:text-white truncate">${escapeHTML(plan.libelle)}</div>
          <div class="flex items-center justify-between gap-1.5">
            <span class="text-[10px] font-mono text-zinc-500">${timecourt(plan.t_s)} · ${timecourt(duree)}</span>
            <span class="px-1.5 py-0.2 rounded text-[9px] font-medium border bg-blue-500/15 text-blue-400 border-blue-500/25">${escapeHTML(etat.revue.format || "9:16")}</span>
          </div>
        </div>
      </button>`;
  }).join("");

  $("sidebarFormat").textContent = `${etat.scenes.length} clips · ${etat.revue.cadre ? `${etat.revue.cadre.largeur}×${etat.revue.cadre.hauteur}` : (etat.revue.format || "—")}`;
}

export function choisirVersion(id) {
  if (id === etat.version) { showToast("Cette version est déjà affichée"); return; }
  sauverBrouillon();
  location.search = `?version=${encodeURIComponent(id)}`;
}

export function allerAuPlan(index) {
  const plan = etat.scenes[index];
  if (plan) allerA(plan.t_s);
}

export function basculerBarreLaterale() {
  etat.barreLaterale = !etat.barreLaterale;
  $("leftSidebar").classList.toggle("hidden", !etat.barreLaterale);
  setTimeout(() => window.dispatchEvent(new Event("resize")), 100);
}
