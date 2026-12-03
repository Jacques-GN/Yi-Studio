/* La revue d'un montage, dans la mise en page du wireframe du créateur.
   Tout vient de la régie locale (`GET /api/revue`) : la vidéo, les mots, les scènes, les versions et la réponse
   éventuelle. Aucun exemple, aucun CDN. Le brouillon reste dans ce navigateur (`localStorage`) ; rien n'est envoyé
   avant « Valider » ou « Retoucher », et une carte n'accepte qu'une réponse (le serveur refuse la seconde). */
"use strict";

const $ = (id) => document.getElementById(id);
const video = $("video");
const PORTEES_DEFAUT = [{ cle: "video", libelle: "Cette vidéo" }, { cle: "style", libelle: "Le style" }];
const ACCENTS = ["from-blue-600 to-indigo-800", "from-amber-600 to-orange-800",
                 "from-emerald-600 to-teal-800", "from-purple-600 to-pink-800"];
const VITESSES = [1, 1.25, 1.5, 2];

const state = {
  carte: null,
  revue: null,
  mots: [],
  scenes: [],
  versions: [],
  ouverture: 0,
  dureeVoix: 0,
  reponse: null,
  projetTitre: "",
  version: "",
  feedbacks: [],
  compteur: 0,
  filter: "open",
  selectedWordIndices: new Set(),
  cutWordIndices: new Set(),
  ancre: null,
  motCourant: -2,
  currentTime: 0,
  duration: 0,
  playbackSpeed: 1,
  isMuted: false,
  tracksExpanded: true,
  zoomLevel: 2.8,
  activeTool: "inspect",
  inputMode: "comment",
  searchQuery: "",
  sidebarVisible: true,
  dernierDessin: 0,
  boucle: false,
};

const cleBrouillon = () => `yi-revue-${state.carte.id}`;
const portees = () => (state.revue && state.revue.portees && state.revue.portees.length
  ? state.revue.portees : PORTEES_DEFAUT);
const horlogeVoix = () => Math.max(0, video.currentTime - state.ouverture);

// ---------- utilitaires ----------

function formatTimecode(totalSeconds) {
  const total = Number.isFinite(totalSeconds) ? Math.max(0, totalSeconds) : 0;
  const mins = Math.floor(total / 60);
  const secs = Math.floor(total % 60);
  const frames = Math.floor((total % 1) * 100);
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}.${String(frames).padStart(2, "0")}`;
}

function timecourt(totalSeconds) {
  return formatTimecode(totalSeconds).slice(0, 5);
}

function escapeHTML(str) {
  return String(str == null ? "" : str).replace(/[&<>'"]/g, tag => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
  }[tag]));
}

function showToast(message) {
  const container = $("toastContainer");
  const toast = document.createElement("div");
  toast.className = "px-3.5 py-2 bg-bgTertiary border border-borderHover text-zinc-100 text-xs font-medium rounded-lg shadow-xl transition-all duration-300 transform translate-y-2 opacity-0";
  toast.textContent = message;
  container.appendChild(toast);
  requestAnimationFrame(() => toast.classList.remove("translate-y-2", "opacity-0"));
  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-y-2");
    setTimeout(() => toast.remove(), 300);
  }, 2200);
}

function setStatut(texte, sorte) {
  const el = $("headerStatus");
  const ok = sorte === "ok";
  el.className = `hidden xl:inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-medium border shrink-0 ml-1 ${
    ok ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/25" : "bg-amber-500/10 text-amber-400 border-amber-500/25"}`;
  el.innerHTML = `<span class="w-1.5 h-1.5 rounded-full ${ok ? "bg-emerald-400" : "bg-amber-400"}"></span> ${escapeHTML(texte)}`;
}

// ---------- brouillon, gardé dans le navigateur ----------

function sauver() {
  if (!state.carte || state.reponse) return;
  try {
    localStorage.setItem(cleBrouillon(), JSON.stringify({
      feedbacks: state.feedbacks,
      cutWordIndices: Array.from(state.cutWordIndices),
      compteur: state.compteur,
    }));
  } catch (erreur) { /* quota plein : la revue marche sans brouillon */ }
}

function restaurer() {
  let brouillon = null;
  try { brouillon = JSON.parse(localStorage.getItem(cleBrouillon()) || "null"); } catch (erreur) { brouillon = null; }
  if (!brouillon) return;
  const connues = new Set(portees().map(p => p.cle));
  state.feedbacks = (Array.isArray(brouillon.feedbacks) ? brouillon.feedbacks : []).map(f => ({
    ...f, resolved: Boolean(f.resolved), portee: connues.has(f.portee) ? f.portee : "video",
  }));
  state.cutWordIndices = new Set(Array.isArray(brouillon.cutWordIndices) ? brouillon.cutWordIndices : []);
  state.compteur = Number(brouillon.compteur) || state.feedbacks.length;
}

// ---------- chargement ----------

async function charger() {
  let donnees;
  try {
    const reponse = await fetch("/api/revue" + location.search, { cache: "no-store" });
    donnees = await reponse.json();
    if (!reponse.ok) throw new Error(donnees.erreur || `erreur ${reponse.status}`);
  } catch (erreur) {
    showToast(`La revue ne peut pas s'afficher : ${erreur.message}`);
    verrouiller();
    $("transcriptContainer").textContent = "La revue ne peut pas s'afficher.";
    return;
  }

  Object.assign(state, {
    carte: donnees.carte,
    revue: donnees.carte.revue,
    mots: donnees.mots || [],
    scenes: (donnees.carte.revue.scenes || []).map((scene, index) => ({ ...scene, index })),
    versions: donnees.versions || [],
    ouverture: donnees.ouverture_s || 0,
    dureeVoix: donnees.carte.revue.duree_s || 0,
    reponse: donnees.reponse,
    projetTitre: donnees.titre || "",
    version: donnees.version || "",
  });

  $("projectTitle").textContent = state.projetTitre || "Projet";
  $("projectTitle").onclick = () => showToast(`Projet : ${state.projetTitre}`);
  $("headerActiveTitle").textContent = `${state.version} - Montage final`;
  $("totalDurationDisplay").textContent = formatTimecode(state.dureeVoix);
  $("timelineMetaText").textContent = `${state.scenes.length} clips · wheel zooms`;
  $("sidebarFormat").textContent = `${state.scenes.length} clips · ${state.revue.format || "—"}`;
  const titreVide = document.querySelector("#emptyFeedbackState h3");
  if (titreVide) titreVide.textContent = `No feedback on this version (${state.version})`;

  video.src = donnees.medias.video;
  if (donnees.medias.affiche) video.poster = donnees.medias.affiche;

  const libelle = (valeur) => (state.carte.options.find(o => o.valeur === valeur) || {}).libelle || valeur;
  $("validateBtn").querySelector("span").textContent = libelle(state.revue.valider || "valider");
  $("reviseBtn").querySelector("span").textContent = libelle(state.revue.envoyer || "retoucher");

  if (state.reponse) {
    state.feedbacks = (state.reponse.retours || []).map((r, i) => ({
      ...r, id: r.id || `reponse-${i}`, resolved: false,
      portee: r.portee || "video", note: r.note || "",
    }));
    verrouiller();
    setStatut(state.reponse.valeur === (state.revue.valider || "valider") ? "Validé" : "À retoucher", "ok");
    showToast("Cette revue a déjà une réponse : elle est affichée en lecture seule.");
  } else {
    restaurer();
    setStatut("En cours", "attente");
  }

  renderSidebar();
  renderTranscript();
  renderFeedbackList();
  updateTimeUI();
}

// ---------- barre latérale : versions et scènes ----------

function statutVersion(v) {
  if (v.id === state.version) return "Actuelle";
  if (v.statut === "repondue") return "Validée";
  return "Ouverte";
}

function renderSidebar() {
  const q = state.searchQuery.toLowerCase().trim();
  const versions = state.versions.filter(v =>
    `${v.id} ${statutVersion(v)}`.toLowerCase().includes(q));
  const scenes = state.scenes.filter(s => String(s.libelle).toLowerCase().includes(q));

  $("versionsCountLabel").textContent = versions.length;
  $("clipsCountLabel").textContent = scenes.length;

  $("versionsList").innerHTML = versions.map(v => {
    const active = v.id === state.version;
    const statut = statutVersion(v);
    const badge = statut === "Ouverte"
      ? "bg-amber-500/15 text-amber-400 border-amber-500/30"
      : "bg-emerald-500/15 text-emerald-400 border-emerald-500/30";
    return `
      <button onclick="selectVersion('${escapeHTML(v.id)}')" class="w-full text-left px-2.5 py-2 rounded-xl border transition-all flex items-center justify-between gap-2 ${active ? "bg-bgSecondary border-blue-500/50 shadow-sm" : "bg-transparent hover:bg-bgSecondary/60 border-transparent"}">
        <div class="flex items-center gap-2 min-w-0">
          <span class="px-1.5 py-0.5 rounded text-[10px] font-mono font-semibold ${active ? "bg-blue-600 text-white" : "bg-bgTertiary text-zinc-400"}">${escapeHTML(v.id)}</span>
          <div class="truncate">
            <div class="text-xs font-medium ${active ? "text-white" : "text-zinc-300"} truncate">${escapeHTML(v.id)} - Montage final</div>
            <div class="text-[10px] font-mono text-zinc-500">${timecourt(v.duree_s)} · ${v.clips || 0} clips</div>
          </div>
        </div>
        <span class="px-1.5 py-0.5 rounded text-[10px] font-medium border shrink-0 ${badge}">${statut}</span>
      </button>`;
  }).join("");

  $("clipsList").innerHTML = scenes.map((scene, i) => {
    const suivant = state.scenes[scene.index + 1];
    const duree = suivant ? suivant.t_s - scene.t_s : Math.max(0, state.dureeVoix - scene.t_s);
    const accent = ACCENTS[scene.index % ACCENTS.length];
    return `
      <button onclick="seekScene(${scene.index})" class="w-full text-left p-2 rounded-xl border transition-all flex items-center gap-2.5 group bg-bgSecondary/30 hover:bg-bgSecondary/80 border-borderSubtle/60">
        <div class="w-11 h-11 rounded-lg bg-bgMain border border-borderSubtle flex items-center justify-center shrink-0 overflow-hidden">
          <div class="w-7 h-11 rounded bg-gradient-to-br ${accent} flex flex-col items-center justify-center relative shadow-inner">
            <svg class="w-3 h-3 text-white/90" fill="currentColor" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z"/>
            </svg>
            <span class="text-[7px] font-mono text-white/80 leading-none mt-0.5">${escapeHTML(state.revue.format || "9:16")}</span>
          </div>
        </div>
        <div class="flex-1 min-w-0 flex flex-col gap-1">
          <div class="text-xs font-medium text-zinc-200 group-hover:text-white truncate">${escapeHTML(scene.libelle)}</div>
          <div class="flex items-center justify-between gap-1.5">
            <span class="text-[10px] font-mono text-zinc-500">${timecourt(scene.t_s)} · ${timecourt(duree)}</span>
            <span class="px-1.5 py-0.2 rounded text-[9px] font-medium border bg-blue-500/15 text-blue-400 border-blue-500/25">${escapeHTML(state.revue.format || "9:16")}</span>
          </div>
        </div>
      </button>`;
  }).join("");
}

function filterSidebarItems(query) {
  state.searchQuery = query;
  renderSidebar();
}

function selectVersion(id) {
  if (id === state.version) { showToast("Cette version est déjà affichée"); return; }
  sauver();
  location.search = `?version=${encodeURIComponent(id)}`;
}

function seekScene(index) {
  const scene = state.scenes[index];
  if (!scene) return;
  video.currentTime = scene.t_s + state.ouverture;
  state.currentTime = video.currentTime;
  updateTimeUI();
}

function toggleSidebar() {
  state.sidebarVisible = !state.sidebarVisible;
  $("leftSidebar").classList.toggle("hidden", !state.sidebarVisible);
  setTimeout(drawWaveform, 100);
}

// ---------- lecteur ----------

function togglePlay() {
  if (video.paused) video.play().catch(() => showToast("Lecture impossible pour l'instant"));
  else video.pause();
}

function lancerBoucle() {
  if (state.boucle) return;
  state.boucle = true;
  requestAnimationFrame(boucleLecture);
}

function boucleLecture() {
  if (video.paused || video.ended) { state.boucle = false; return; }
  state.currentTime = video.currentTime;
  updateTimeUI();
  requestAnimationFrame(boucleLecture);
}

function updatePlayIcons() {
  const enLecture = !video.paused && !video.ended;
  $("barPlayIcon").classList.toggle("hidden", enLecture);
  $("barPauseIcon").classList.toggle("hidden", !enLecture);
  $("videoOverlayPlayIcon").classList.toggle("hidden", enLecture);
  $("videoOverlayPauseIcon").classList.toggle("hidden", !enLecture);
  $("playingIndicator").classList.toggle("hidden", !enLecture);
}

function skipTime(seconds) {
  video.currentTime = Math.min(video.duration || state.duration, Math.max(0, video.currentTime + seconds));
  state.currentTime = video.currentTime;
  updateTimeUI();
}

function cycleSpeed() {
  const index = VITESSES.indexOf(state.playbackSpeed);
  state.playbackSpeed = VITESSES[(index + 1) % VITESSES.length];
  video.playbackRate = state.playbackSpeed;
  $("speedBtn").textContent = `${state.playbackSpeed}×`;
}

function toggleMute() {
  state.isMuted = !state.isMuted;
  video.muted = state.isMuted;
  $("volOnIcon").classList.toggle("hidden", state.isMuted);
  $("volOffIcon").classList.toggle("hidden", !state.isMuted);
}

function updateTimeUI() {
  const t = horlogeVoix();
  $("currentTimeDisplay").textContent = formatTimecode(t);
  $("inputTimestampText").textContent = formatTimecode(t);
  $("totalDurationDisplay").textContent = formatTimecode(Math.max(0, (state.duration || state.dureeVoix) - state.ouverture));

  const ratio = state.duration > 0 ? Math.min(1, Math.max(0, state.currentTime / state.duration)) : 0;
  const playhead = $("playhead");
  if (state.tracksExpanded) playhead.style.left = `calc(68px + (100% - 68px) * ${ratio})`;
  else playhead.style.left = `${ratio * 100}%`;

  let i = -1;
  for (let k = 0; k < state.mots.length; k += 1) {
    if (state.mots[k].t <= t + 0.01) i = k; else break;
  }
  if (i !== state.motCourant) {
    state.motCourant = i;
    appliquerMotCourant();
  }
  if (Date.now() - state.dernierDessin > 50) drawWaveform();
}

function appliquerMotCourant() {
  const spans = $("transcriptContainer").children;
  for (let k = 0; k < spans.length; k += 1) {
    if (spans[k].classList) spans[k].classList.toggle("current", k === state.motCourant);
  }
  if (state.motCourant >= 0 && spans[state.motCourant] && !video.paused) {
    spans[state.motCourant].scrollIntoView({ block: "nearest" });
  }
}

// ---------- timeline ----------

function toggleTracks() {
  state.tracksExpanded = !state.tracksExpanded;
  const container = $("multiTracksContainer");
  const chevron = $("editChevron");
  const metaText = $("timelineMetaText");
  const audioSpacer = $("audioLabelSpacer");
  const scrollSpacer = $("scrollLabelSpacer");

  if (state.tracksExpanded) {
    container.style.maxHeight = "220px";
    container.style.opacity = "1";
    container.style.marginBottom = "0.5rem";
    chevron.classList.add("rotate-90");
    metaText.textContent = `${state.scenes.length} clips · wheel zooms`;
    audioSpacer.classList.remove("hidden");
    scrollSpacer.classList.remove("hidden");
  } else {
    container.style.maxHeight = "0px";
    container.style.opacity = "0";
    container.style.marginBottom = "0px";
    chevron.classList.remove("rotate-90");
    metaText.textContent = `${state.scenes.length} clips hidden · T shows them`;
    audioSpacer.classList.add("hidden");
    scrollSpacer.classList.add("hidden");
  }
  setTimeout(drawWaveform, 260);
}

function adjustZoom(delta) {
  state.zoomLevel = Math.max(1.0, Math.min(5.0, +(state.zoomLevel + delta).toFixed(1)));
  $("zoomLevelText").textContent = `${state.zoomLevel.toFixed(1)}×`;
  drawWaveform();
}

function drawWaveform() {
  const canvas = $("waveformCanvas");
  if (!canvas) return;
  const parent = canvas.parentElement;
  const dpr = window.devicePixelRatio || 1;
  const width = Math.max(1, parent.clientWidth - 8);
  const height = 32;

  canvas.width = width * dpr;
  canvas.height = height * dpr;
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  const barWidth = 2;
  const gap = 1.5;
  const totalBars = Math.floor(width / (barWidth + gap));
  const progressRatio = state.duration > 0 ? state.currentTime / state.duration : 0;

  for (let i = 0; i < totalBars; i++) {
    const seed = Math.sin(i * 0.45 * state.zoomLevel) * Math.cos(i * 0.17) + Math.sin(i * 1.3);
    const pauseMask = (i % 29 === 0 || i % 30 === 0) ? 0.15 : 1;
    const normalized = Math.min(1, Math.max(0.12, Math.abs(seed) * 0.65 * pauseMask));
    const barHeight = Math.max(3, normalized * (height - 4));
    const x = i * (barWidth + gap);
    const y = (height - barHeight) / 2;
    const isPlayed = (i / totalBars) <= progressRatio;
    ctx.fillStyle = isPlayed ? "#E4E4E7" : "#52525B";
    ctx.beginPath();
    ctx.roundRect(x, y, barWidth, barHeight, 1);
    ctx.fill();
  }
  state.dernierDessin = Date.now();
}

function scrubTimeline(event) {
  const scrubber = $("timelineScrubber");
  const rect = scrubber.getBoundingClientRect();
  const leftOffset = state.tracksExpanded ? 68 : 0;
  const clickX = Math.max(0, event.clientX - rect.left - leftOffset);
  const trackWidth = Math.max(1, rect.width - leftOffset);
  const ratio = Math.min(1, Math.max(0, clickX / trackWidth));
  video.currentTime = ratio * (video.duration || state.duration || 0);
  state.currentTime = video.currentTime;
  updateTimeUI();
}

// ---------- transcript ----------

function renderTranscript() {
  const container = $("transcriptContainer");
  container.innerHTML = "";
  if (!state.mots.length) {
    container.textContent = "No transcript for this version.";
    return;
  }
  state.mots.forEach((mot, index) => {
    const span = document.createElement("span");
    span.textContent = mot.texte;
    span.className = "transcript-word inline-block mr-1";
    span.title = formatTimecode(mot.t);
    if (state.selectedWordIndices.has(index)) span.classList.add("selected");
    if (state.cutWordIndices.has(index)) span.classList.add("cut");
    if (index === state.motCourant) span.classList.add("current");
    span.onclick = (evenement) => {
      if (evenement.shiftKey) selectionnerPlage(index);
      else toggleWordSelection(index);
    };
    container.appendChild(span);
  });
  const badge = $("selectedWordsBadge");
  if (state.selectedWordIndices.size > 0) {
    badge.textContent = `${state.selectedWordIndices.size} mot(s) sélectionné(s)`;
    badge.classList.remove("hidden");
  } else {
    badge.classList.add("hidden");
  }
}

function toggleWordSelection(index) {
  if (state.selectedWordIndices.has(index)) state.selectedWordIndices.delete(index);
  else state.selectedWordIndices.add(index);
  state.ancre = index;
  video.currentTime = state.mots[index].t + state.ouverture;
  state.currentTime = video.currentTime;
  renderTranscript();
  updateTimeUI();
}

function selectionnerPlage(index) {
  if (state.ancre === null) state.ancre = index;
  const a = Math.min(state.ancre, index);
  const b = Math.max(state.ancre, index);
  for (let k = a; k <= b; k += 1) state.selectedWordIndices.add(k);
  video.currentTime = state.mots[index].t + state.ouverture;
  state.currentTime = video.currentTime;
  renderTranscript();
  updateTimeUI();
}

function cutSelectedWords() {
  if (state.reponse || state.selectedWordIndices.size === 0) return;
  const sorted = Array.from(state.selectedWordIndices).sort((a, b) => a - b);
  const mots = sorted.map(i => state.mots[i]).filter(Boolean);
  if (!mots.length) return;
  const debut = mots[0].t;
  const fin = Math.max(mots[mots.length - 1].fin || debut + 0.2, debut + 0.2);
  const snippet = mots.map(m => m.texte).join(" ");
  state.feedbacks.unshift({
    id: `r${Date.now()}-${state.compteur++}`,
    type: "coupe",
    t_s: Math.round(debut * 100) / 100,
    fin_s: Math.round(fin * 100) / 100,
    note: `Couper le passage : "${snippet}"`,
    portee: "video",
    resolved: false,
    mots: sorted,
  });
  sorted.forEach(i => { state.cutWordIndices.add(i); state.selectedWordIndices.delete(i); });
  state.ancre = null;
  renderTranscript();
  renderFeedbackList();
  sauver();
  showToast("Passage marqué à couper");
}

// ---------- retours ----------

function setInputMode(mode) {
  if (state.reponse) return;
  state.inputMode = mode;
  const commentBtn = $("modeCommentBtn");
  const cutBtn = $("modeCutBtn");
  const textarea = $("feedbackInput");
  if (mode === "comment") {
    commentBtn.className = "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-blue-500/15 text-blue-400 border border-blue-500/30 transition-colors";
    cutBtn.className = "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium text-zinc-400 hover:text-zinc-200 hover:bg-bgSecondary border border-transparent transition-colors";
    textarea.placeholder = "Describe what you want to change...";
  } else {
    cutBtn.className = "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30 transition-colors";
    commentBtn.className = "flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-medium text-zinc-400 hover:text-zinc-200 hover:bg-bgSecondary border border-transparent transition-colors";
    textarea.placeholder = "Specify what segment to cut...";
  }
}

function ajouterRetour(partiel) {
  if (state.reponse) return null;
  const retour = {
    id: `r${Date.now()}-${state.compteur++}`,
    type: "commentaire",
    t_s: Math.round(horlogeVoix() * 100) / 100,
    note: "",
    portee: portees()[0].cle,
    resolved: false,
    ...partiel,
  };
  state.feedbacks.unshift(retour);
  state.filter = "open";
  renderFeedbackList();
  sauver();
  return retour;
}

function submitFeedback() {
  if (state.reponse) return;
  const textarea = $("feedbackInput");
  const text = textarea.value.trim();
  if (state.inputMode === "cut") {
    if (state.selectedWordIndices.size === 0) {
      showToast("Sélectionne d'abord les mots à couper dans le transcript");
      return;
    }
    cutSelectedWords();
    textarea.value = "";
    return;
  }
  if (!text) { textarea.focus(); return; }
  ajouterRetour({ note: text });
  textarea.value = "";
  showToast("Retour ajouté à la liste");
}

function setPortee(id, valeur) {
  const item = state.feedbacks.find(f => f.id === id);
  if (!item || state.reponse) return;
  item.portee = valeur;
  sauver();
}

function toggleResolveFeedback(id) {
  if (state.reponse) return;
  const item = state.feedbacks.find(f => f.id === id);
  if (!item) return;
  item.resolved = !item.resolved;
  renderFeedbackList();
  sauver();
}

function deleteFeedback(id) {
  if (state.reponse) return;
  const item = state.feedbacks.find(f => f.id === id);
  if (item && Array.isArray(item.mots)) item.mots.forEach(i => state.cutWordIndices.delete(i));
  state.feedbacks = state.feedbacks.filter(f => f.id !== id);
  renderTranscript();
  renderFeedbackList();
  sauver();
}

function setFilter(filter) {
  state.filter = filter;
  const tabs = { open: $("tabOpen"), resolved: $("tabResolved"), all: $("tabAll") };
  Object.keys(tabs).forEach(key => {
    tabs[key].className = key === filter
      ? "px-2 py-0.5 text-xs font-medium rounded-md bg-bgTertiary text-zinc-100 shadow-sm transition-colors"
      : "px-2 py-0.5 text-xs font-medium rounded-md text-zinc-400 hover:text-zinc-200 transition-colors";
  });
  renderFeedbackList();
}

function libelleType(type) {
  return type === "coupe" ? "CUT" : type === "dessin" ? "DRAW" : "COMMENT";
}

function renderFeedbackList() {
  const openCount = state.feedbacks.filter(f => !f.resolved).length;
  const resolvedCount = state.feedbacks.filter(f => f.resolved).length;
  const allCount = state.feedbacks.length;
  $("countOpen").textContent = openCount;
  $("countResolved").textContent = resolvedCount;
  $("countAll").textContent = allCount;
  $("copyCountBadge").textContent = openCount;

  const filtered = state.feedbacks.filter(f => {
    if (state.filter === "open") return !f.resolved;
    if (state.filter === "resolved") return f.resolved;
    return true;
  });

  const emptyState = $("emptyFeedbackState");
  const listEl = $("feedbackItemsList");
  if (filtered.length === 0) {
    emptyState.classList.remove("hidden");
    listEl.classList.add("hidden");
    listEl.classList.remove("flex");
    listEl.innerHTML = "";
    return;
  }
  emptyState.classList.add("hidden");
  listEl.classList.remove("hidden");
  listEl.classList.add("flex");
  listEl.innerHTML = "";

  filtered.forEach(item => {
    const card = document.createElement("div");
    card.className = `p-3 rounded-xl bg-bgSecondary border ${item.resolved ? "border-borderSubtle/50 opacity-60" : "border-borderSubtle"} flex flex-col gap-2 transition-all`;
    const badgeColor = item.type === "coupe"
      ? "bg-rose-500/15 text-rose-400 border-rose-500/30"
      : "bg-blue-500/15 text-blue-400 border-blue-500/30";
    const tc = item.type === "coupe" && item.fin_s != null
      ? `${formatTimecode(item.t_s)} → ${formatTimecode(item.fin_s)}`
      : formatTimecode(item.t_s);
    const options = portees().map(p =>
      `<option value="${escapeHTML(p.cle)}" ${p.cle === item.portee ? "selected" : ""}>${escapeHTML(p.libelle)}</option>`).join("");
    const scope = state.reponse ? "" : `
      <select onchange="setPortee('${item.id}', this.value)" title="Portée du retour" class="px-1.5 py-0.5 rounded text-[10px] bg-bgTertiary text-zinc-300 border border-borderSubtle focus:outline-none">
        ${options}
      </select>`;
    const outils = state.reponse ? "" : `
      <div class="flex items-center gap-1">
        <button onclick="toggleResolveFeedback('${item.id}')" title="${item.resolved ? "Rouvrir" : "Marquer comme résolu"}" class="p-1 text-zinc-400 hover:text-emerald-400 rounded transition-colors">
          <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" />
          </svg>
        </button>
        <button onclick="deleteFeedback('${item.id}')" title="Supprimer" class="p-1 text-zinc-500 hover:text-rose-400 rounded transition-colors">
          <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>`;
    card.innerHTML = `
      <div class="flex items-center justify-between gap-1">
        <div class="flex items-center gap-2 min-w-0">
          <span onclick="seekTo(${item.t_s})" title="Revenir à cet instant" class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-bgTertiary text-zinc-200 border border-borderSubtle cursor-pointer whitespace-nowrap">${tc}</span>
          <span class="px-1.5 py-0.5 rounded text-[10px] font-medium border ${badgeColor} uppercase">${libelleType(item.type)}</span>
          ${scope}
        </div>
        ${outils}
      </div>
      <p class="text-xs text-zinc-200 leading-relaxed ${item.resolved ? "line-through text-zinc-500" : ""}">${escapeHTML(item.note || (item.type === "dessin" ? "Dessin sur l'image" : ""))}</p>`;
    listEl.appendChild(card);
  });
}

function seekTo(t_s) {
  video.currentTime = t_s + state.ouverture;
  state.currentTime = video.currentTime;
  updateTimeUI();
}

// ---------- copie et décision ----------

async function copyAllFeedback() {
  const items = state.feedbacks.filter(f => !f.resolved);
  if (items.length === 0) { showToast("Aucun retour ouvert à copier"); return; }
  const texte = items.map(f => {
    const tc = f.type === "coupe" && f.fin_s != null
      ? `${formatTimecode(f.t_s)} → ${formatTimecode(f.fin_s)}` : formatTimecode(f.t_s);
    return `[${tc}] (${libelleType(f.type)}) ${f.note || ""}`;
  }).join("\n");
  try {
    await navigator.clipboard.writeText(texte);
    showToast(`${items.length} retour(s) copié(s) dans le presse-papiers`);
  } catch (erreur) {
    const zone = document.createElement("textarea");
    zone.value = texte;
    document.body.appendChild(zone);
    zone.select();
    document.execCommand("copy");
    zone.remove();
    showToast(`${items.length} retour(s) copié(s) dans le presse-papiers`);
  }
}

function retoursPourLeContrat() {
  return state.feedbacks.map(f => {
    const retour = { id: f.id, type: f.type, t_s: f.t_s, note: f.note, portee: f.portee };
    if (f.fin_s != null) retour.fin_s = f.fin_s;
    if (f.type === "dessin" && f.traits) retour.traits = f.traits;
    if (f.zone) retour.zone = f.zone;
    return retour;
  });
}

async function submitDecision(role) {
  if (state.reponse || !state.carte) return;
  const valider = state.revue.valider || "valider";
  const valeur = role === "valider" ? valider : (state.revue.envoyer || "retoucher");
  if (valeur !== valider && state.feedbacks.length === 0) {
    showToast("Rien à envoyer : ajoute un retour (touche C) ou choisis « Valider ».");
    $("feedbackInput").focus();
    return;
  }
  const vides = state.feedbacks.filter(f => f.type === "commentaire" && !String(f.note || "").trim());
  if (vides.length) {
    state.filter = "all";
    setFilter("all");
    showToast(`${vides.length} commentaire(s) sans texte : écris-les ou supprime-les avant d'envoyer.`);
    return;
  }
  const verbe = valeur === valider ? "Valider ce montage" : "Envoyer ces retours pour retoucher le montage";
  if (!window.confirm(`${verbe} (${state.feedbacks.length} retour(s)) ?`)) return;

  for (const id of ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn"]) {
    const el = $(id);
    if (el) el.disabled = true;
  }
  showToast("Envoi…");
  try {
    const reponse = await fetch("/api/repondre", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ carte: state.carte.id, valeur, texte: "", retours: retoursPourLeContrat() }),
    });
    const donnees = await reponse.json();
    if (!reponse.ok) throw new Error(donnees.erreur || `erreur ${reponse.status}`);
    localStorage.removeItem(cleBrouillon());
    state.reponse = donnees.reponse;
    verrouiller();
    setStatut(valeur === valider ? "Validé" : "À retoucher", "ok");
    showToast("Réponse enregistrée. Tu peux fermer cette page et reprendre la conversation avec l'assistant.");
  } catch (erreur) {
    for (const id of ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn"]) {
      const el = $(id);
      if (el) el.disabled = false;
    }
    showToast(`Rien n'a été enregistré : ${erreur.message}`);
  }
}

function verrouiller() {
  for (const id of ["validateBtn", "reviseBtn", "feedbackInput", "feedbackSubmitBtn", "modeCommentBtn", "modeCutBtn"]) {
    const el = $(id);
    if (el) el.disabled = true;
  }
  const textarea = $("feedbackInput");
  if (textarea) textarea.placeholder = "Cette revue a déjà une réponse.";
  renderFeedbackList();
}

// ---------- outils ----------

function toggleTool(tool) {
  state.activeTool = tool;
  const drawBtn = $("drawToolBtn");
  const inspectBtn = $("inspectToolBtn");
  if (tool === "draw") {
    drawBtn.classList.add("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    inspectBtn.classList.remove("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    showToast("Outil Annotation (Draw) activé");
  } else {
    inspectBtn.classList.add("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
    drawBtn.classList.remove("border-blue-500/60", "bg-blue-500/10", "text-blue-300");
  }
}

// ---------- démarrage ----------

window.addEventListener("DOMContentLoaded", () => {
  charger();
  window.addEventListener("resize", drawWaveform);

  $("feedbackInput").addEventListener("keydown", (evenement) => {
    if (evenement.key === "Enter" && !evenement.shiftKey) {
      evenement.preventDefault();
      submitFeedback();
    }
  });

  video.addEventListener("timeupdate", () => {
    state.currentTime = video.currentTime;
    updateTimeUI();
  });
  video.addEventListener("loadedmetadata", () => {
    state.duration = video.duration;
    state.dureeVoix = Math.max(0, video.duration - state.ouverture);
    renderSidebar();
    updateTimeUI();
  });
  video.addEventListener("play", () => { updatePlayIcons(); lancerBoucle(); });
  video.addEventListener("pause", updatePlayIcons);
  video.addEventListener("ended", updatePlayIcons);

  $("timelineScrubber").addEventListener("wheel", (evenement) => {
    evenement.preventDefault();
    adjustZoom(evenement.deltaY < 0 ? 0.2 : -0.2);
  }, { passive: false });

  document.addEventListener("keydown", (evenement) => {
    const champ = ["TEXTAREA", "INPUT", "SELECT"].includes(document.activeElement.tagName);
    if (champ) {
      if (evenement.key === "Escape") document.activeElement.blur();
      return;
    }
    if (evenement.ctrlKey || evenement.metaKey || evenement.altKey) return;
    if (evenement.code === "Space") { evenement.preventDefault(); togglePlay(); }
    else if (evenement.key.toLowerCase() === "t") { evenement.preventDefault(); toggleTracks(); }
    else if (evenement.key.toLowerCase() === "c") {
      evenement.preventDefault();
      setInputMode("comment");
      $("feedbackInput").focus();
    } else if (evenement.key.toLowerCase() === "p") toggleTool("draw");
    else if (evenement.key.toLowerCase() === "v") toggleTool("inspect");
    else if (evenement.key === "Backspace" || evenement.key === "Delete") {
      if (state.selectedWordIndices.size > 0) { evenement.preventDefault(); cutSelectedWords(); }
    } else if (evenement.key === "Escape") {
      state.selectedWordIndices.clear();
      state.ancre = null;
      renderTranscript();
    } else if (evenement.key === "ArrowLeft") {
      evenement.preventDefault();
      skipTime(evenement.shiftKey ? -10 : -2);
    } else if (evenement.key === "ArrowRight") {
      evenement.preventDefault();
      skipTime(evenement.shiftKey ? 10 : 2);
    }
  });
});
