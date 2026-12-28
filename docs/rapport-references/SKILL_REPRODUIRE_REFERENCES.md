---
name: reproduire-references
description: Crée une nouvelle vidéo verticale 720x1280 (30 i/s) dans le style exact de l'une des 9 vidéos de référence Yi-Studio (papier quadrillé, Motion IDE, face caméra + PiP, sombre néon + mascotte, éditorial crème/jaune, canvas n8n, tutoriel clair orange) avec HyperFrames ou Remotion, sans refaire d'analyse sur les fichiers d'origine. À utiliser pour « fais une vidéo comme Download 4 », « même style que la vidéo Vercel/Cloudflare », « reprends le style papier quadrillé », ou /reproduire-references.
---

# Skill — Reproduire les styles des 9 références Yi-Studio

Ce skill suppose que le rapport `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` et
ses annexes `docs/rapport-references/` sont présents dans le dépôt. Aucune
vidéo de référence n'est nécessaire : tout le savoir (palettes, grilles,
typo, minutages, composants, code) est dans ces fichiers.

## 1. Choisir la famille de style (entrée par le brief)

| Si la nouvelle vidéo est… | Famille | Référence modèle | Fond / accents | Moteur conseillé |
|---|---|---|---|---|
| un comparatif de prix / produit avec chiffres et factures | **V2** | Download 4 | papier blanc quadrillé 48 px, bleu `#3283FE`, mascotte line-art | Remotion (`Download4.tsx`) ou HyperFrames (`hyperframes/index.html`) |
| une démo d'outil/dev avec timeline et code | **V3** | Download 2 | nuit `#0C0F18`, orange `#D7775D`, vert `#4EAE66` | HyperFrames ou Remotion |
| une revue incarnée par le créateur (PiP + maquettes) | **V1** | Download 3 / 5 / 9 | 3 : fonds par chapitre ; 5 : noir + bleu `#2E8BE6` ; 9 : beige `#EFE9DF` + orange `#F45C10` | Remotion (PiP vidéo + overlays) |
| une annonce d'outil IA / liste de features punchy | **V4** | Download 1 (rouge) / Download 8 (violet) | sombre + néon, mascotte cartoon en bas, gros chiffres | Remotion |
| un spot de marque B2B posé | **V5** | Download 7 | crème `#E5E1D8`, noir, jaune fluo `#E6EE2A`, photos N&B, 16:9 letterboxé | HyperFrames ou Remotion |
| l'explication d'une automatisation / pipeline | **V6** | Download 6 | noir brun, canvas bleu nuit, nœuds + horloge + étiquettes blanches | HyperFrames (HTML/SVG) |
| un tutoriel clair sur une app (Claude, etc.) | **V7** | Download 9 | beige + mockups blancs + PiP photo + surlignage orange | Remotion / HyperFrames |

Détail complet de chaque famille : `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` §3 et §5,
tokens : `docs/rapport-references/design-tokens.json`, notes : `docs/rapport-references/notes/<id>.md`.

## 2. Rassembler les entrées de la nouvelle vidéo

1. **Sujet et script** : rédiger le script en français, phrases courtes, 1 idée
   toutes les 2–3 s (≈ 34–55 s pour un Short ; 70–76 s pour un tutoriel long).
2. **Structure imposée** (toutes les références la suivent) :
   - Hook 0–3 s : promesse + visuel fort + caption d'accroche ;
   - Contexte / preuve 3–8 s : chiffre, fait, contraste ;
   - Corps : 2 à 5 blocs numérotés ou étapes, un composant visuel par bloc ;
   - CTA commentaire dans les 5–8 dernières secondes : « Commente <MOT> »,
     avec maquette de champ de commentaire / DM ;
   - Signature ou abonnement 1–3 s.
3. **Voix off** : générer la voix (ou enregistrer le créateur), puis passer
   whisper.cpp pour les timestamps mots (`small`, `-l fr`, sortie JSON full).
4. **Découper les captions** : groupes de 1 à 4 mots, jamais de phrase complète,
   premier mot ≈ 0,02–0,1 s après le début de la phrase.
5. **Choisir les 5 à 10 mots-clés** à mettre en boîte / surligner : ce sont les
   noms propres, chiffres et promesses (ex. « Vercel », « 96 000 », « gratuit »).

## 3. Poser les tokens

- Canvas `720×1280 @ 30 i/s`, H.264, AAC. Safe area haute/basse : 120 px.
- Reprendre les couleurs de `design-tokens.json` → `couleurs.<famille>`.
- Polices : `Inter` (ou Manrope) pour le sans, `Playfair Display` italique pour
  les emphases serif, `JetBrains Mono` pour le code/terminal, `Anton` pour les
  bandeaux condensés.
- Toutes les tailles du rapport sont en px pour 720×1280 ; à 1080×1920,
  multiplier par 1,5.

## 4. Construire la vidéo

### Option A — Remotion (React/TSX)

```powershell
cd docs\rapport-references\remotion
npm install
npm run studio
```

- Copier `src/scenes/Download4.tsx` en `src/scenes/<NouvelleVideo>.tsx`.
- Réutiliser les composants `src/components/` :
  `PaperGrid`, `KineticCaption`, `Card`, `MascotLineArt`, `CountUp`, `Pill`/`Stamp`,
  `BrandLogos`, `DataViz` (`LineChart`, `BarChart`, `Gauge`, `HBar`, `CheckPop`).
- Remplacer les tableaux `words` par le texte et les timestamps de la nouvelle
  voix ; remplacer les scènes par les blocs du script.
- Ajouter la composition dans `src/Root.tsx` :
  `durationInFrames = arrondi(durée_s × 30)`, `fps=30`, `width=720`, `height=1280`.
- Rendu : `npx remotion render src/index.ts <Id> out/<id>.mp4`.

### Option B — HyperFrames (HTML/CSS/GSAP)

```powershell
cd docs\rapport-references\hyperframes
npx hyperframes preview
npx hyperframes render --output download4.mp4
```

- Réutiliser `index.html` (scènes `.clip` sur `data-track-index="1"`),
  `styles.css` (tokens), `app.js` (moteur : `buildCaptions` + timeline GSAP
  en pause exposée sur `window.__timelines['download4']`).
- Réécrire `data.js` : un objet `{start, end, top, words:[{t,s,c}]}` par groupe
  de captions (`c: 'box' | 'serif'`).
- Dans `app.js`, remplacer les blocs numérotés `// 2.` à `// 10.` par les
  animations de la nouvelle vidéo. Règle d'or : **aucune animation CSS ni
  `setTimeout`**, tout via la timeline GSAP en pause ; `tl.to({}, {duration: 0.001}, durée - 0.01)`
  pour fixer la durée totale.

## 5. Audio

- Mix global ≈ −17 dBFS RMS, crête ≈ −1 à −3 dBFS, aucun silence.
- Musique instrumentale continue : 120–145 BPM (électronique corporate/tech)
  pour V1–V4/V6/V7 ; ~83 BPM posé pour V5. Volume 0,15–0,2 sous la voix.
- SFX : `pop` / `click` sur chaque apparition de carte, icône ou mot-clé (calés
  sur l'événement visuel), `whoosh` sur les transitions, `ding` rare sur les
  validations. 6 à 40 effets selon la durée et la densité (voir §5 du rapport).
- Les ratios rea sont dans `data/<id>.json` → `audio.sfx_events` (timestamps).

## 6. Contrôler avant de livrer

Suivre `docs/rapport-references/CHECKLIST_QA.md` :

- 720×1280@30, H.264 + AAC, durée conforme, loudness −16 à −17.5 dBFS ;
- caption ≤ 2 lignes, lisible, jamais dans une zone coupée par les UI de la
  plateforme ;
- CTA commentaire explicite dans les 8 dernières secondes ;
- mot-clé surligné au moment où il est prononcé (vérifier 3 timestamps au hasard) ;
- palette conforme aux tokens, aucune couleur hors charte ;
- audio désynchronisé ≤ 2 images.

## 7. Erreurs à ne pas refaire

1. **Ne pas se fier au verdict de production de rea-video sans VLM** : il classe
   « 3D/AI » des vidéos qui sont du tournage + maquettes (Download 3, 5, 9) et
   « screen recording » du motion code (Download 8). La classification humaine
   est dans `data/<id>.json` → `lecture_critique`.
2. **Ne pas utiliser l'ASR intégré de rea-video pour le français** : utiliser
   whisper.cpp (`-l fr`). Les SRT fournis dans `transcripts/` sont corrigés.
3. **Ne pas copier les captures d'écran floues** des références : reconstruire
   les maquettes UI en HTML/CSS (texte net, nets de marque d'origine), comme
   le font les références elles-mêmes.
4. **Ne pas versionner les vidéos de référence** ni les envoyer à un tiers.

## 8. Livrable attendu

- Le fichier source (projet Remotion ou dossier HyperFrames) de la nouvelle
  vidéo, dans un dossier de travail dédié.
- Le MP4 rendu 720×1280 @ 30 i/s, duré et mixé selon §5.
- Une ligne dans le journal de production indiquant la famille, la référence
  modèle et les écarts assumés.
