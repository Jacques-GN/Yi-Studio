---

## name: yi-motion-3d description: Conçoit et génère des scènes de motion design graphique et 3D (Three.js/WebGL) pour Yi-Studio à partir des rapports rea-video, des tokens design-tokens.json, des kits HyperFrames/Remotion et des règles de direction artistique motionmaxxing / scenes.design. Compatible avec le pipeline cloud gratuit (edge-tts local, Kaggle faster-whisper, rendu MP4 sur GitHub Actions). À utiliser pour « crée une animation 3D », « ajoute un plan motion design », « adapte cette scène scenes.design », « reproduis un style de référence avec du rendu 3D », ou /yi:motion-3d.

# /yi:motion-3d · Motion Design Graphique & 3D

Skill dédiée à la création de vidéos et de plans de motion design (2D + 3D Three.js) dans **Yi-Studio**, pensée pour un poste local léger (**8 Go RAM, sans GPU**) appuyé par le pipeline cloud gratuit (**Kaggle + GitHub Actions**).

## 1. Sources de vérité à consulter avant de coder

Toujours partir de l'existant dans le dépôt avant d'inventer un style ou une animation :

1. **Analyse des références (`rea-video`)** :
   * Rapport principal : `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md`
   * Fiches détaillées par vidéo : `docs/rapport-references/notes/download-<N>.md`
   * Tokens visuels (couleurs, grilles, rayons, safe areas) : `docs/rapport-references/design-tokens.json`
2. **Kits prêts à réutiliser** :
   * **HyperFrames** (HTML/CSS/GSAP, défaut rapide) : `docs/rapport-references/hyperframes/` (`index.html`, `styles.css`, `data.js`, `app.js`)
   * **Remotion 4.0.552** (composants React) : `docs/rapport-references/remotion/src/components/` (`PaperGrid`, `KineticCaption`, `Card`, `Pill`, `MascotLineArt`, `CountUp`, `DataViz`, `BrandLogos`) et `src/theme.ts`
3. **Direction artistique & 3D** :
   * Règles **`Tejashmakwana/motionmaxxing`** : courbes nommées (`softLand`, `snapSettle`), zéro image figée, coupes sur le mouvement, grain/textures subtils et objets **Three.js** intégrés de manière déterministe.
   * Blocs de référence **`scenes.design`** (`index.html` + `hyperframes.json` + GSAP + Three.js).
4. **Contrôle qualité obligatoire** : `docs/rapport-references/CHECKLIST_QA.md`.

> Si une nouvelle vidéo de référence est ajoutée hors des 9 existantes, demander son passage dans **`JuneYaooo/rea-video`** (PC ODC ou worker Kaggle) pour produire sa fiche `notes/` et ses tokens avant d'intégrer de nouveaux composants.

---

## 2. Choisir le bon moteur (2D vs 3D)

| Besoin du plan | Moteur recommandé | Base à réutiliser |
| :--- | :--- | :--- |
| Scène 2D rapide (comparatif, chiffres, UI, captions, timeline) | **HyperFrames** | `docs/rapport-references/hyperframes/` + `data.js` |
| Composition modulaire avec composants React existants | **Remotion** | `docs/rapport-references/remotion/` + `src/components/` |
| Scène avec **objet / décor 3D** (carte flottante, mockups en perspective, logo extrudé, grille spatiale) | **HyperFrames + Three.js** (`motionmaxxing` / `scenes.design`) | `index.html` + timeline GSAP `paused: true` + `renderer.render(scene, camera)` piloté par le temps |

---

## 3. Règles strictes d'animation & de rendu 3D (Seek-Safety)

Toute animation (2D ou 3D) doit pouvoir être sautée à n'importe quelle milliseconde exacte (`seek`) pour un rendu image par image propre sur GitHub Actions :

1. **Zéro horloge temps réel** : interdire `requestAnimationFrame` libre, `Date.now()`, `performance.now()`, `setTimeout`, et les animations CSS `@keyframes` autonomes.
2. **Pilotage 100 % déterministe** :
   * **HyperFrames** : tout passe par `gsap.timeline({ paused: true })` exposée sur `window.__timelines['<composition-id>']`.
   * **Three.js dans HyperFrames** : appeler `renderer.render(scene, camera)` à l'intérieur du callback `onUpdate` de la timeline GSAP (fonction pure du temps `t` / `progress`).
3. **Scènes 3D importées depuis `scenes.design`** :
   * **Ne modifier que les textes, les chiffres, les couleurs et les labels.**
   * Ne jamais réécrire la trajectoire caméra ni le setup de rendu existant sans revérifier le seek avant/arrière.
4. **Compatibilité rendu Linux sans GPU (GitHub Actions)** :
   * Configurer WebGL sobrement (peu de lumières dynamiques, pas de post-processing lourd, `preserveDrawingBuffer: true` si nécessaire).
   * Prévoir le rendu logiciel headless (SwiftShader / ANGLE) dans la commande de rendu Chromium / HyperFrames.
   * Toujours rester sur **30 i/s**, **720×1280** (ou **1080×1920** en facteur `×1.5` exact), H.264 `yuv420p`, AAC 44,1 kHz.

---

## 4. Règles visuelles et rythme (`design-tokens.json` + `motionmaxxing`)

* **Safe areas** : rien d'essentiel au-dessus de `y = 90` ni en dessous de `y = 1160` (sur canvas 720×1280).
* **Palette & grilles** : reprendre strictement `design-tokens.json` → `couleurs.<famille>` (V2 papier quadrillé 48 px, V3 Motion IDE nuit `#0C0F18` / vert `#4EAE66`, V4 sombre néon, V5 éditorial crème `#E5E1D8` / jaune `#E6EE2A`, V6 workflow, V7 tutoriel beige `#EFE9DF` / orange `#F45C10`).
* **Entrées & sorties** :
  * Carte standard : `opacity: 0 → 1`, `y: +24px → 0`, `scale: 0.96 → 1` en `0.40–0.55 s` (`power3.out` ou courbe `softLand`).
  * Micro-interactions : courbe `snapSettle` rapide, sans rebond mou générique.
  * Aucune image figée sans micro-mouvement (dérive lente, compteur `onUpdate`, barre de progression ou mot-clé actif).
* **Sous-titres mot à mot** :
  * 1 ligne à l'écran (2 max), groupes de 1 à 4 mots (≤ 22 caractères), jamais de phrase entière.
  * Synchronisés sur `transcript.json` (mots chronométrés produits par le worker Kaggle) avec relecture orthographique française obligatoire.
  * Mettre en boîte / surligner uniquement les 5 à 10 mots-clés forts (noms propres, chiffres, promesses).
* **Audio** :
  * Voix générée gratuitement sur le PC Windows avec `edge-tts` (`fr-FR-DeniseNeural`, `.mp3`).
  * Mix cible : global ≈ `-17 dBFS` RMS, crête `-1` à `-3 dBFS`, musique discrète (`0.15–0.20`).

---

## 5. Workflow complet (PC léger → Kaggle → GitHub Actions)

1. **Brief & choix de famille** (PC) :
   * Sélectionner la famille (V1 à V7) dans `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md`.
   * Déterminer si un ou plusieurs plans nécessitent de la 3D (`motionmaxxing` / `scenes.design`).
2. **Voix off** (PC Windows, 0 GPU) :

   ```powershell
   python -m edge_tts --voice fr-FR-DeniseNeural --text "<script>" --write-media jobs/<nom>/audio.mp3
   ```
3. **Transcription mot à mot** (Kaggle `jeangnoumou/yi-studio-whisper-worker`) :
   * Envoyer `audio.mp3` en dataset privé et récupérer `transcript.json` (avec le décodage `ffmpeg` → `numpy` float32 16 kHz pour éviter le bug PyAV `metadata_errors`).
4. **Assemblage de la scène** (PC Windows) :
   * Injecter les mots et timestamps dans `data.js` (HyperFrames) ou `src/data/` (Remotion).
   * Ajouter les blocs graphiques / 3D en respectant la section 3 (seek-safety).
   * **Aperçu léger dans le navigateur** (`npx hyperframes preview` ou `npm run studio`) — **ne pas lancer de rendu MP4 lourd sur le PC**.
5. **Contrôle QA** :
   * Lancer `npx -y hyperframes@latest lint .` (0 erreur exigée) ou `npm run typecheck`.
   * Vérifier les points mesurables de `docs/rapport-references/CHECKLIST_QA.md`.
6. **Rendu MP4 final** (GitHub Actions) :
   * Déclencher `.github/workflows/yi-render.yml` en choisissant le moteur (`hyperframes`, `remotion-download4`, `remotion-showcase` ou le nouveau job cible).
   * Télécharger le MP4 final dans **Actions → Artifacts**.

---

## 6. Interdictions absolues

* Ne jamais installer de dépendances macOS-only (ex. Apple Vision / scripts Swift de `reels-edit`) pour bloquer le flux Windows/Linux.
* Ne jamais commiter de clés API (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `kaggle.json`) ni de caches temporaires (`.hyperframes/`, `node_modules/`, `out/`).
* Ne jamais lancer un rendu Whisper `large` ou un encodage 1080p multi-cœurs en local sur le PC 8 Go.
* Ne jamais laisser de scène 3D dépendre d'une boucle d'animation asynchrone non reproductible.
