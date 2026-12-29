# Éléments tiers

## Pack `yi` (skills, agents, commande `yi`)
- Origine : pack offert par Yannis Haismann (YouTube Ingénieur), utilisé comme base du projet.
- Licence : MIT (fichier LICENSE à la racine à décider au déploiement).
- Le matériel de tiers qu'il contient (polices, images, bibliothèques, modèles téléchargés) garde sa propre licence.

## Dépôts d'inspiration et dépendances (à compléter quand du code est repris)
| Dépôt | URL | Commit / version | Licence | Fichiers repris / usage | Modifications |
|---|---|---|---|---|---|
| rea-video (dépendance installée par `yi installer`, aucun code dans le dépôt) | https://github.com/JuneYaooo/rea-video | 0.1.0 | Apache-2.0 | Outil d'analyse des références ; adaptateur `yi/reference.py` (lecture de `breakdown.json` et calcul de fiche) | — |
| reverse-engineer-marketing | https://github.com/dansugc/reverse-engineer-marketing | | non vérifiée | | |
| VoiceStudio (programme séparé appelé par API ou CLI, aucun code repris) | https://github.com/debpalash/VoiceStudio | | | | |
| Remotion (candidat ; kit d'annexe exécuté le 29/12/2026) | https://github.com/remotion-dev/remotion | 4.0.552 installé par le kit le 29/12/2026 (npm 4.0.551 observé le 21/12/2026) | Licence commerciale Remotion (gratuite pour un individu ou une société de 3 salariés au plus, payante au-delà) | Aucun (kit `docs/rapport-references/remotion/` seulement, hors `node_modules`) | Évalué comme runtime candidat (`docs/REGISTRE_CAPACITES.md`) ; aucun code repris dans `yi` |
| HyperFrames (candidat ; kit d'annexe exécuté le 29/12/2026) | https://github.com/heygen-com/hyperframes | npm `hyperframes` 0.10.80 utilisé le 29/12/2026 via `npx -y hyperframes@latest` (0.10.58 observé le 21/12/2026) | Apache-2.0 | Aucun (composition `docs/rapport-references/hyperframes/` seulement ; GSAP chargé par CDN) | Évalué comme runtime candidat (`docs/REGISTRE_CAPACITES.md`) ; aucun code repris dans `yi` |
| OpenMontage (inspiration, aucun code repris) | https://github.com/OpenMontageInc/OpenMontage | `4daa0566053be270ee6109dee0b0c940bcce7301` | AGPL-3.0 | Aucun fichier copié ; idées (sélecteur de runtime, extension de capacités, manifeste/checkpoint) réimplémentées dans `yi/runtimes.py` et les contrats | `reference_only` |

## Zip de référence — `kit-short-viral.zip` (analysé le 30/11/2026)
**Contenu** : 204 fichiers dans `references/kit-short-viral/`
- `skills/shorts/engine/` (17 fichiers .mjs + package.json + binaires Mac + assets)
- `skills/shorts/{assets,examples,references}/`
- `styles/{podcast-ia,overthinkers}/` (2 styles visuels complets)
- **Absents** : `skills/shorts/SKILL.md`, `agents/`, `outils/pages/`, `outils/veille/`, `skills/demarrer|reperer|programmer/`

**Ce qui est réutilisable pour nous (Windows-first)** :

| Module | Fichier(s) | Ce qu'il fait | Intérêt pour YI Studio |
|---|---|---|---|
| **Installation Windows** | `setup.mjs` | Télécharge whisper.cpp (ggml-org release), installe npm packages, Chromium headless, modèle whisper, génère musiques/icônes | Remplace l'installateur macOS ; déjà compatible Windows |
| **Transcription whisper.cpp** | `whisper.mjs` | Transcription île par île (gère reprises/faux départs), sortie format Scribe (`words-scribe.json`), DTW pour timestamps précis | Base pour notre transcription locale gratuite ; `yi/transcription.py` attend déjà ce format |
| **Détection visage / recadrage** | `camera.mjs` + `vision-web.mjs` | Apple Vision (Mac) sinon MediaPipe via Playwright+Chrome (Windows) ; crop 10:9 centré sur le visage | Recadrage 9:16 automatique pour Shorts ; notre YuNet fait la détection, mais MediaPipe est plus robuste |
| **Moteur principal** | `short.mjs` | CLI complète : `init|words|prepare|voix|regles|rough|stills|capture|render|audio|final|all` | Pipeline de référence pour notre `yi monter` version Shorts |
| **Dérush (reprises)** | `derush.mjs` | Détection reprises par similarité de tokens (fenêtre 20s), îles de parole, sortie `retraits.json` | Algorithme réutilisable pour notre dérush |
| **Règles (gate qualité)** | `regles.mjs` | 5 défauts (A: redondance voix/écran, B: nombres doublons, C: annotations interdites, D: briques redessinées, E: CTA non dit) | Gate de qualité avant revue ; transposables en Python |
| **Styles visuels** | `styles/podcast-ia/`, `styles/overthinkers/` | `style.json` + `bible.json` (mascotte) + illustrations | Système de thèmes pour nos gabarits motion |
| **Assets** | `assets/music/`, `assets/icons/`, `fonts/` | 8 lits musicaux générés par code, icônes Noto, 20+ polices OFL | Bibliothèque libre pour habillage |

**Ce qu'on NE reprend PAS** (hors scope ou déjà existant) :
- `flow.mjs` (Google Labs piloté par navigateur) → on fera un adaptateur d'API (mission 4)
- `images.mjs` (génération d'images) → idem
- `lib/timeline.js`, `lib/style.js`, `lib/runtime.js` (moteur de rendu HTML/Canvas) → notre motion DOM + Remotion
- `briques/` (composants UI) → nos gabarits
- Exemples et références (documentation seulement)

**Licence** : MIT sur le moteur (`briques/LICENSE-MIT.txt`), polices OFL, assets musicaux générés par code.

## Page de la régie — `yi/regie_statique/tiers/` (03/12/2026)
Servis en local pour que la revue marche hors ligne (aucun CDN au chargement) :
- `tailwind.js` : build « Play CDN » de Tailwind CSS 3.4 (MIT), téléchargé depuis `cdn.tailwindcss.com` et copié tel quel.
- `polices.css` + `polices/*.woff2` : Inter et JetBrains Mono, sous-ensembles latin et latin-ext extraits de Google Fonts.
  Les deux familles sont sous SIL Open Font License 1.1 ; les fichiers ne sont pas modifiés.
- Le reste de la page (`revue.html` et les modules de `yi/regie_statique/js/`) est écrit pour ce projet, à partir du
  wireframe du créateur.

## Whisper local — `references/whisper/` (04/12/2026)
- Binaire : `whisper-bin-x64.zip`, build **b5907** de `ggml-org/whisper.cpp`, téléchargé depuis la release officielle
  https://github.com/ggml-org/whisper.cpp/releases/tag/b5907 (commit `5eaee0cc9024eb9e9a99469199920c8b7f5cb9ec`).
  whisper.cpp est sous licence MIT ; le dossier `references/` est ignoré par git et aucun code n'est copié dans `yi/`.
- Modèles Hugging Face `ggerganov/whisper.cpp` : `ggml-small.bin` (défaut) et `ggml-base.bin` (essai de vitesse, non
  retenu pour le français). Le gros `ggml-large-v3-turbo-q5_0.bin` reste disponible dans le cache local pour une passe
  plus précise. URL de base : https://huggingface.co/ggerganov/whisper.cpp/resolve/main/.
