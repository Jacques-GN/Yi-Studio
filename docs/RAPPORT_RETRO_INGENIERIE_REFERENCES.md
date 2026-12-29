# Rapport de rétro-ingénierie des 9 vidéos de référence Yi-Studio

**Version** : 1.1 — 29 décembre 2026 (version 1.0 du 28 décembre 2026 ; ajout des rendus réels et des correctifs des kits, voir §7.1)
**Périmètre** : `references/Reference/Download.mp4`, `Download 2.mp4` … `Download 9.mp4` (9 fichiers, 720×1280, 30 i/s, H.264/AAC).
**But** : permettre à un collaborateur qui **n'a pas accès à rea-video ni aux fichiers d'origine** de recréer des vidéos au même style (visuel, typographie, motion design, audio, packaging) avec **HyperFrames** ou **Remotion**, à partir des seuls documents de ce dépôt.

**Ce que contient ce livrable**

| Fichier | Contenu |
|---|---|
| `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` | Ce rapport : méthode, design system, 9 fiches détaillées, guides HyperFrames et Remotion, limites. |
| `docs/rapport-references/design-tokens.json` | Tous les tokens (couleurs mesurées, typo, grilles, composants, motion, audio, packaging) exploitables par un script. |
| `docs/rapport-references/data/<id>.json` | Données structurées par vidéo : métadonnées, plans rea, audio (voix, musique, SFX horodatés), cues texte OCR, lecture critique corrigée. |
| `docs/rapport-references/notes/<id>.md` | Notes d'analyse visuelle (revue humaine image par image) par vidéo. |
| `docs/rapport-references/extraits-rea/<id>.md` | Extraits lisibles des sorties rea-video (plans, OCR, audio, palette, narration). |
| `docs/rapport-references/transcripts/<id>.srt` / `.txt` | Transcripts français horodatés (whisper.cpp, à corriger légèrement) et texte brut. |
| `docs/rapport-references/remotion/` | Projet Remotion TypeScript complet : thème, 8 fichiers de composants (19 briques, voir §6.3), exemple complet Download 4 (44,1 s), planche de démo. |
| `docs/rapport-references/hyperframes/` | Composition HyperFrames autonome (HTML/CSS/GSAP) reproduisant Download 4. |
| `docs/rapport-references/SKILL_REPRODUIRE_REFERENCES.md` | Skill copiable (procédure complète pour produire une nouvelle vidéo dans un de ces styles). |
| `docs/rapport-references/CHECKLIST_QA.md` | Checklist de contrôle avant livraison. |
| `skills/monter/bibliotheque/<id>/` | Fiches de style Yi-Studio (format court, lues par `yi reference`) pour les 9 vidéos. |

---

## Table des matières

0. [Résumé exécutif et mode d'emploi](#0-résumé-exécutif-et-mode-demploi)
1. [Méthode, outils et limites](#1-méthode-outils-et-limites)
2. [Synthèse transverse des 9 références](#2-synthèse-transverse-des-9-références)
3. [Design system transverse](#3-design-system-transverse)
4. [Fiches détaillées par vidéo](#4-fiches-détaillées-par-vidéo)
   - [4.1 Download (1) — Craft Anything](#41-download-1--craft-anything-4067-s)
   - [4.2 Download 2 — 5 repos pour Claude motion designer](#42-download-2--5-repos-pour-claude-motion-designer-4067-s)
   - [4.3 Download 3 — T3 Code](#43-download-3--t3-code-7513-s)
   - [4.4 Download 4 — Vercel vs Cloudflare](#44-download-4--vercel-vs-cloudflare-441-s)
   - [4.5 Download 5 — 10 dépôts GitHub pour monter ses vidéos](#45-download-5--10-dépôts-github-pour-monter-ses-vidéos-512-s)
   - [4.6 Download 6 — Équipe d'agents IA SEO](#46-download-6--équipe-dagents-ia-seo-5523-s)
   - [4.7 Download 7 — Spot Blink (16:9)](#47-download-7--spot-blink-b2b-5317-s)
   - [4.8 Download 8 — NVIDIA Nemotron 3 Ultra](#48-download-8--nvidia-nemotron-3-ultra-343-s)
   - [4.9 Download 9 — Configurer Claude comme un pro](#49-download-9--configurer-claude-comme-un-pro-7397-s)
5. [Guide HyperFrames](#5-guide-hyperframes)
6. [Guide Remotion](#6-guide-remotion)
7. [HyperFrames ou Remotion : que choisir ?](#7-hyperframes-ou-remotion--que-choisir-)
   - [7.1 Retour d'expérience des rendus réels (Download 4)](#71-retour-dexpérience-des-rendus-réels-download-4)
8. [Checklist QA et contrôle final](#8-checklist-qa-et-contrôle-final)
9. [Limites, incertitudes et erreurs de rea-video corrigées](#9-limites-incertitudes-et-erreurs-de-rea-video-corrigées)
10. [Annexes : index des fichiers et correspondances](#10-annexes--index-des-fichiers-et-correspondances)

---

# 0. Résumé exécutif et mode d'emploi

## 0.1 Ce qu'on a découvert en une page

Les 9 vidéos sont des **Shorts français verticaux de 34 à 75 secondes**, tous en **720×1280 à 30 i/s**, construits sur un même squelette éditorial :

1. **Hook 0–3 s** : une promesse forte + un visuel immédiat (carte, logo, chiffre, mascotte).
2. **Preuve 3–8 s** : un chiffre ou un contraste frappant (facture 96 280 $, 650 000 utilisateurs, 1 000 000 de tokens, 43,2k étoiles…).
3. **Corps** : 2 à 5 blocs (outils numérotés, étapes, arguments) ; chaque bloc a **son propre composant visuel** (carte, maquette UI, graphique, nœud, capture).
4. **CTA commentaire dans les 5–8 dernières secondes** : « Commente <MOT> » (CLONE, MONTAGE, SEO, GUIDE, CLOUDFLARE) avec maquette de champ de commentaire ou de DM.
5. **Signature / abonnement** dans les dernières secondes (« abonne-toi », « à demain », prénom du créateur).

Les styles se répartissent en **7 familles visuelles** (détaillées au §2.3) :

| Famille | Référence(s) | Signature visuelle | Moteur idéal |
|---|---|---|---|
| **V1** Face caméra + maquettes UI | Download 3, 5, 9 | PiP du créateur (ou plein cadre) + scène de motion design au-dessus | Remotion |
| **V2** Papier quadrillé + cartes + mascotte | Download 4 | fond blanc quadrillé 48 px (ou nuit), cartes blanches, bleu `#3283FE`, mascotte line-art | Remotion ou HyperFrames |
| **V3** Motion IDE | Download 2 | fond nuit, fausse interface de motion design, timeline 6 pistes, orange Claude + vert | HyperFrames ou Remotion |
| **V4** Sombre néon + mascotte cartoon | Download 1 (rouge), 8 (violet) | fond sombre, accent néon, mascotte cartoon en bas, cartes data, gros chiffres | Remotion |
| **V5** Éditorial crème / noir / jaune fluo | Download 7 | 16:9 letterboxé, serif italique + sans black, photos N&B, surlignage jaune | HyperFrames ou Remotion |
| **V6** Canvas de workflow n8n | Download 6 | canvas bleu nuit, nœuds reliés, badge horloge, captions sur étiquette blanche | HyperFrames |
| **V7** Tutoriel UI clair à surlignage orange | Download 9 | fond beige, mockups macOS, PiP photo, captions noires sur blocs orange | Remotion |

**Ce qui est universel** (à respecter dans toute nouvelle vidéo) :

- **720×1280 @ 30 i/s**, H.264 + AAC, durée 34–55 s (Short) ou ~74 s (tutoriel).
- **Sous-titres français mot à mot** : 1 à 4 mots par groupe, mot-clé coloré / encadré / surligné au moment où il est prononcé, mots déjà dits grisés.
- **Voix off française rapide** (2,8–3,4 mots/s), **musique instrumentale continue** (120–145 BPM, ou 83 BPM pour le ton posé de Download 7), **SFX de clic / pop / whoosh** calés sur les apparitions de texte et de cartes.
- **Loudness ≈ −17 dBFS RMS**, crête ≤ −1 dBFS.
- **Preuves chiffrées** à l'écran, **outils réels nommés** (Claude, Codex, n8n, FFmpeg, HyperFrames…), **CTA commentaire** avec un mot-clic en majuscules.

## 0.2 Mode d'emploi pour un collaborateur sans rea-video

1. **Comprendre le style cible** : lire le §2 (synthèse) et le §3 (design system), puis la fiche de la vidéo modèle au §4.
2. **Prendre les tokens** : `docs/rapport-references/design-tokens.json` (couleurs, tailles, durées, easings).
3. **Choisir le kit** :
   - **Remotion** : `docs/rapport-references/remotion/` — `npm install`, `npm run studio`, puis dupliquer `src/scenes/Download4.tsx`.
   - **HyperFrames** : `docs/rapport-references/hyperframes/` — `npx hyperframes preview`, `npx hyperframes render`.
4. **Écrire le script** de la nouvelle vidéo avec le squelette du §0.1 (hook, preuve, blocs, CTA, signature).
5. **Générer la voix**, passer whisper.cpp pour les timestamps mots, remplir les tableaux `words` / `data.js`.
6. **Dérouler la checklist QA** (`docs/rapport-references/CHECKLIST_QA.md`).
7. Pour un nouveau projet de A à Z, suivre la procédure copiable : `docs/rapport-references/SKILL_REPRODUIRE_REFERENCES.md`.

Aucune étape ne nécessite les fichiers vidéo d'origine ni rea-video : tout le nécessaire est dans ce rapport et ses annexes.

---

# 1. Méthode, outils et limites

## 1.1 Corpus analysé

| # | Fichier | Id | Durée ffprobe | Durée rea | Sujet | Transcript |
|---|---|---|---|---|---|---|
| 1 | `Download.mp4` | `download` | 40,67 s | 41,9 s | Craft Anything (reverse engineering gratuit, CTA CLONE) | `transcripts/download.srt` |
| 2 | `Download 2.mp4` | `download-2` | 40,67 s | 40,67 s | 5 repos GitHub pour Claude motion designer | `transcripts/download-2.srt` |
| 3 | `Download 3.mp4` | `download-3` | 75,13 s | 75,13 s | T3 Code (Claude Code + Codex + Antigravity réunis) | `transcripts/download-3.srt` |
| 4 | `Download 4.mp4` | `download-4` | 44,10 s | 44,10 s | Vercel vs Cloudflare (facture 96 280 $) | `transcripts/download-4.srt` |
| 5 | `Download 5.mp4` | `download-5` | 51,20 s | 51,20 s | 10 dépôts GitHub pour monter ses vidéos | `transcripts/download-5.srt` |
| 6 | `Download 6.mp4` | `download-6` | 55,23 s | 55,23 s | Équipe d'agents IA SEO (workflow n8n, 2h → 7h, CTA SEO) | `transcripts/download-6.srt` |
| 7 | `Download 7.mp4` | `download-7` | 53,17 s | 53,17 s | Spot B2B Blink (IA en entreprise, « Prenez de l'avance ») | `transcripts/download-7.srt` |
| 8 | `Download 8.mp4` | `download-8` | 34,30 s | 34,30 s | NVIDIA Nemotron 3 Ultra gratuit vs Claude Code / Codex | `transcripts/download-8.srt` |
| 9 | `Download 9.mp4` | `download-9` | 73,97 s | 73,97 s | Configurer Claude comme un pro en 5 étapes (guide) | `transcripts/download-9.srt` |

Toutes : 720×1280, 30 i/s, H.264 (`AVC Coding`), conteneur `mov,mp4,m4a,3gp,3g2,mj2`, aucun métadata de création ni indicateur AIGC dans les conteneurs. Download 7 est un **16:9 (720×405) letterboxé** dans le cadre vertical.

## 1.2 Chaîne d'analyse réellement utilisée

1. **Sondage ffprobe** de chaque vidéo (résolution, fps, codec, durée, audio).
2. **Décomposition rea-video** (sans VLM, sans correction humaine) :
   ```powershell
   rea-video decompose "<vidéo>" -o "<out>" --lang en --ocr-lang en --asr-lang auto
   ```
   Sorties conservées dans le runtime local (`%USERPROFILE%\.local\share\yi-runtime\rea-video\out\<id>\`), jamais dans git. Durée de calcul : 5–12 min par vidéo sur ce poste (i5-1145G7, 4 cœurs, 16 Go, sans GPU).
3. **Transcription française** avec whisper.cpp b5907 (`ggml-small.bin`, `-l fr`), en complément de l'ASR rea (inutilisable en français, cf. §1.4). Les SRT sont dans `transcripts/`.
4. **Extraction structurée** maison (`extract.py`) depuis `breakdown.json` : plans, transitions, palettes par plan, OCR dédupliqué par plan, pistes de texte par bande, minutage des sous-titres/étiquettes/titres, voix/musique/SFX horodatés.
5. **Revue visuelle humaine** (par l'agent) : planches contact 1 i/s (grille 4×4, 1440×2560), extraction d'images PNG à des timestamps clés, mesures de couleurs et de géométrie au pixel (numpy/PIL), lecture image par image des débuts/fins de plans.
6. **Fiches Yi-Studio** générées par `yi reference analyser … --analyse <out>` dans `skills/monter/bibliotheque/<id>/` pour les 9 vidéos.
7. **Mesures de palette** : échantillonnage PNG après décodage H.264, quantification par pas de 4 ou 8, sélection des familles saturées. Les couleurs mesurées sont dans `design-tokens.json` (`mesure`) et les couleurs recommandées pour la reproduction dans `reco`.
8. **Rédaction** : notes par vidéo (`notes/<id>.md`), puis ce rapport.

## 1.3 Ce que rea-video mesure de fiable — et ce qui ne l'est pas

**Fiable et réutilisé tel quel** :
- les **bornes de plans** et les **transitions** (cut, jump, dissolve, wipe, flash, fade, blur, slide) ;
- l'**OCR** des textes à l'écran (sous-titres, étiquettes, titres) avec timestamps, bande verticale, animation d'entrée/sortie, couleur de remplissage ;
- les **événements audio** : niveau RMS/crête, tempo et tonalité estimés de la musique, famille et timestamps des SFX, alignement SFX ↔ texte/coupe ;
- les **palettes par plan**.

**Non fiable sans VLM (à ne jamais citer comme vérité)** :
- la **classification de production** (`ai_video`, `cg_3d`, `live_action`, `screen_capture`, `code_render`). Sans lecture d'images, rea-video se trompe lourdement sur ces vidéos :
  - Download 3 : annoncé « 60 % 3D + 36 % IA » → en réalité **tournage réel + maquettes UI animées**, zéro 3D, zéro IA générative ;
  - Download 5 : annoncé « 68 % 3D + 32 % IA » → en réalité **tournage + motion design** ;
  - Download 9 : annoncé « 71 % 3D + 26 % screen » → en réalité **maquettes UI + photo du créateur en PiP** (+ un livre 3D final) ;
  - Download 8 : annoncé « 85 % screen recording » → en réalité **maquettes/cartes dessinées + mascotte cartoon** ;
  - Download 1 : annoncé « 67 % live action ou IA » → en réalité **100 % motion code** (HTML/CSS/SVG + captures stylisées).
- la **détection de voix / genre / F0** : contaminée par la musique (ex. Download 5 « voix : présente = False » alors qu'il y a une voix off continue ; Download 2 « female, f0 298 Hz » douteux). À ne pas utiliser pour choisir une voix.
- le **découpage en plans** des vidéos à plan continu (Download 6 : 2 plans, Download 8 : 2 plans) : ce sont des **états visuels successifs dans une même scène animée**, pas 2 plans de 27 s.
- les **durées** divergent parfois de ffprobe (Download 1 : 41,9 s annoncé contre 40,67 s mesuré) : se fier à ffprobe / aux bornes SRT.
- l'**OCR des sous-titres** est incomplet pour certaines vidéos (Download 9 : 5–6 lignes reconnues seulement, alors que les captions sont présentes tout du long) et redondant pour d'autres (nombre de « text labels » gonflé par le texte des maquettes : 411 étiquettes dans Download 9, 297 dans Download 1).

Chaque `data/<id>.json` contient un bloc **`lecture_critique`** (famille, production réelle, note sur les plans) qui corrige ces verdicts.

## 1.4 Limites de l'ASR rea-video en français

L'ASR embarqué (SenseVoice) est entraîné principalement pour le chinois et l'anglais : sur ces vidéos françaises, il produit des transcriptions inexploitables (mots inventés, phrases absurdes). **Tous les scripts de ce rapport viennent de whisper.cpp `small` avec `-l fr`**, relus et corrigés manuellement pour les noms propres (Vercel, Claude Code, Claude, Codex, Antigravity, T3 Code, Craft Anything, Nemotron 3 Ultra, OpenCode, Blender, n8n, Blink, Yannis Haismann…). Les SRT fournis conservent quelques erreurs de whisper (par exemple « Versel », « Cloud Code », « JETGPT » pour ChatGPT, « Treg » pour Treq, « promes » pour prompts, « les charges » pour télécharges) : **relire le SRT avant de s'en servir tel quel**.

## 1.5 Éthique et conservation

- Les 9 vidéos de référence restent **locales** (`references/Reference/`, hors git) : elles n'ont été envoyées à aucun service tiers, et aucun extrait vidéo/audio n'est versionné dans ce dépôt.
- Les transcripts et les notes sont des données textuelles dérivées, conservées dans `docs/rapport-references/`.
- Les fiches `skills/monter/bibliotheque/<id>/` sont versionnables (format Yi-Studio, courtes, sans contenu multimédia).

---

# 2. Synthèse transverse des 9 références

## 2.1 Tableau comparatif

| Critère | D1 Craft Anything | D2 5 repos motion | D3 T3 Code | D4 Vercel / Cloudflare | D5 10 dépôts | D6 Agents SEO | D7 Blink | D8 Nemotron 3 | D9 Configurer Claude |
|---|---|---|---|---|---|---|---|---|---|
| Durée | 40,67 s | 40,67 s | 75,13 s | 44,10 s | 51,20 s | 55,23 s | 53,17 s | 34,30 s | 73,97 s |
| Famille | V4 rouge | V3 Motion IDE | V1 PiP | V2 papier quadrillé | V1 PiP | V6 canvas n8n | V5 éditorial | V4 violet | V7 / V1 clair |
| Cadre | 9:16 plein | 9:16 plein | 9:16 plein | 9:16 plein | 9:16 plein | 9:16 plein | **16:9 letterboxé** | 9:16 plein | 9:16 plein |
| Fond | `#141414` + halo bordeaux | `#0C0F18` + grille | crème / sombre / gris / bleus | blanc quadrillé ↔ `#0E0F12` | noir `#050608` + halo bleu | noir brun `#100F10` + canvas `#141C30` | crème `#E5E1D8` + photos N&B | `#0C0712` + halo violet | beige `#EFE9DF` |
| Accent | rouge `#C01824` / `#F61206` | orange `#D7775D` + vert `#4EAE66` | orange-rouge `#C63A18`, bleu roi `#1838C3` | bleu `#3283FE` | bleu `#2E8BE6` | rose-rouge `#E8395A`, vert `#3EB963` | jaune fluo `#E6EE2A` | violet `#8B5CF6` / `#C084FC` | orange `#F45C10` |
| Typo dominante | Inter 600–700 | Inter/Geist 600–700 + mono | Inter/Manrope 800–900 | Inter 600–800 + serif italique | Inter 800 | Nunito/Inter 800 | Playfair italique + sans black | Inter/Poppins 600–900 | Inter 800 |
| Captions | centrées y≈770, boîtes rouges | haut y≈170, encadré vert | milieu y≈735–790, mot orange | haut y≈170, boîte bleue / serif | y≈775, blanc, mot bleu | bas-gauche y≈770, étiquette blanche | dans cartes (pas de bandeau fixe) | haut y≈165–240, mot violet souligné | sur PiP y≈640–700, surlignage orange |
| Présence humaine | mascotte cartoon | aucune | créateur PiP + plein cadre | mascotte line-art | créateur PiP + plein cadre | aucune | photos N&B | mascotte cartoon | créateur en PiP photo |
| Musique (rea) | non détectée | 141,6 BPM, Fa M | non détectée | 129,2 BPM, Fa M | non détectée | 5,4 % | 83,4 BPM, Fa M | 5,8 % | 8,8 % |
| SFX (rea) | 31 (pop ×20, ding ×3, click ×3, whoosh ×2, other ×3) | 35 (whoosh ×21, other ×6, click ×4, pop ×3, ding ×1) | 37 (other ×29, click ×5, whoosh ×2, pop ×1) | 6 (click ×5, pop ×1) | 26 (click ×13, pop ×6, whoosh ×3, ding ×2) | 32 (click ×20, pop ×8, ding ×4) | 12 (pop ×8, click ×2, whoosh ×1, other ×1) | 1 (pop) | 40 (whoosh ×27, pop ×5, other ×4, ding ×2, click ×2) |
| RMS / crête | −16,9 / −0,5 | −16,3 / −0,6 | −16,9 / −2,0 | −16,9 / −2,3 | −17,6 / −3,0 | −17,0 / −1,3 | −17,3 / −1,3 | −17,1 / −1,4 | −16,9 / −0,7 |
| Plans rea | 5 | 12 | 28 | 3 | 15 | 2 | 14 | 2 | 8 |
| CTA | Commente **CLONE** | (question + abonnement) | (abonnement, « à demain ») | Commente **CLOUDFLARE** | Commente **MONTAGE** | Commente **SEO** | « Prenez de l'avance » | Abonne-toi + commente **GUIDE** | Commente **GUIDE** |

## 2.2 Rythme et formats

- **Shorts « standard »** : 34–55 s (D1, D2, D4, D5, D6, D7, D8), 1 idée toutes les 2–4 s, 1,6–1,9 mot/s de voix off en moyenne (environ 115–170 mots par vidéo).
- **Tutoriels longs** : 74–75 s (D3, D9), débit rapide maintenu, 5 étapes ou 8 arguments, 1 composant par étape.
- **Coupes/min** (rea) : D1 5,7 ; D2 16,2 ; D3 21,6 ; D4 2,7 ; D5 16,4 ; D6 1,1 ; D7 14,7 ; D8 1,7 ; D9 5,7. Ce chiffre mesure les **changements de scène majeurs**, pas les mutations d'UI à l'intérieur d'un plan (les vidéos « 2 plans » de D6/D8 contiennent 25–30 changements de cartes).
- **Sous-titres OCR** : lignes de 1 à 4 mots (médiane 2 en D2–D5, 4 en D6 et D8 car l'OCR regroupe deux groupes sur une ligne), entrée dominante **hard in** (70–95 % des lignes), quelques `scale pop`, `fade in`, `type-on`, `slide in`.

## 2.3 Les 7 familles de styles (arbre de décision)

```
La nouvelle vidéo doit-elle montrer une personne réelle ?
├─ OUI → le créateur parle face caméra
│        ├─ avec maquettes UI au-dessus et PiP arrondi en bas
│        │    ├─ fonds par chapitre (crème/sombre/gris/bleus) + mot orange-rouge → V1 « T3 Code » (D3)
│        │    ├─ fond noir + bleu électrique + label chapitre en haut  → V1 « noir/bleu » (D5)
│        │    └─ fond beige + mockups macOS + surlignage orange         → V7 « tutoriel clair » (D9)
│        └─ dans un spot de marque posé, photos N&B, 16:9 letterboxé  → V5 « éditorial jaune » (D7)
└─ NON
   ├─ comparatif chiffré, prix, factures, « X vs Y » → V2 « papier quadrillé » (D4)
   ├─ outils pour développeurs / motion / code, fausse IDE → V3 « Motion IDE » (D2)
   ├─ démo d'un pipeline, d'une automatisation, d'agents   → V6 « canvas n8n » (D6)
   └─ annonce d'un outil IA, liste de features, « gratuit »
        ├─ rouge cramoisi + mascotte pull rouge            → V4 « néon rouge » (D1)
        └─ violet électrique + mascotte lunettes + data    → V4 « néon violet » (D8)
```

### V1 — Face caméra + maquettes UI (Download 3, 5 ; cousin de 9)
- **Deux dispositions** : (A) **PiP** en bas (créateur en carte arrondie) + maquette UI au-dessus + captions entre les deux ; (B) **plein cadre** du créateur pour les respirations (2–4 s), captions en bas.
- **Déclinaisons** :
  - D3 : PiP bas (x 88–596, y 848–1244, rayon 28, bord `#D9D9D9`), fonds unis par chapitre : crème `#F5F3ED`, sombre `#121212`, gris froid `#E9EAED`, bleu clair `#DCE8F7`, bleu roi `#1838C3`. Captions 46–50 px, poids 800–900, mots dits noirs (ou blancs sur sombre), mots à venir gris, mot-clé orange-rouge `#BE3311` (ou pêche `#FFD3A8` sur bleu roi).
  - D5 : PiP bas x 40–670, y 925–1240, **bord bleu 2–3 px `#2E8BE6` + glow**, fond noir `#050608` + halo bleu `#123C8C` ; **label de chapitre en haut à gauche** (mot-clé dans une pilule bleue) ; captions blanches 800 à y≈775 ; 26 SFX clic/pop/whoosh.
  - D9 : voir V7.
- **Quand l'utiliser** : revue d'outil, tutoriel incarné, démonstration produit où la confiance vient du créateur.
- **Règles** : le PiP ne s'arrête jamais pendant les changements de maquettes ; basculer en plein cadre 2–4 s toutes les 15–25 s ; les maquettes sont reconstruites en HTML/CSS (pas de capture floue).

### V2 — Papier quadrillé + cartes + mascotte line-art (Download 4)
- **Fond** : blanc `#FFFFFF` + grille 48 px `#DDDDDD` (1,5 px), plan sombre `#0E0F12` + grille `#1C1D20` pour les chiffres chocs, CTA final en dégradé blanc → `#C7DAFC`.
- **Cartes** : blanches, rayon 20 px, ombre `0 12px 40px rgba(16,24,40,0.10)`, padding 22–28 px.
- **Accent unique** : bleu `#3283FE` (boîtes de mots-clés, badges, courbes, pilules).
- **Mascotte** : portrait line-art noir (103×121 px en bas à gauche, 260×310 px à l'intro et au CTA final), inversée en blanc sur le plan sombre.
- **Captions** : haut y≈170, 44 px Inter 700 ; mot courant noir, mots dits gris `#9A9A9A` ; **mot-clé en boîte** (fond `#EEF5FF`, bord 2 px `#3283FE`, rayon 10) ; mots « stylés » en **serif italique bleu** sans boîte (`gaffe.`, `simple`, `gratuit`, `perso`, `confiance`, `bientôt !`).
- **Transitions** : dissolves 0,3 s, sorties en flou, aucune coupe brutale.
- **Quand l'utiliser** : comparatif, démonstration de prix, tout sujet qui gagne à être « clair, papier, chiffré ».

### V3 — Motion IDE (Download 2)
- **Fond** : nuit `#0C0F18` + grille discrète + champ d'étoiles au début ; cartes `#131A24` / `#14181F`, bord `#252D3A`.
- **Accents** : orange Claude `#D7775D` (astérisque à 12 branches, médaillons), orange vif `#F6671D` (blocs « dans ton style »), vert `#4EAE66` (encadrés des mots-clés, lecteur, timeline).
- **Signature** : **timeline 6 pistes** en bas (y 855–1095) : `FILE`, `ref / copie`, `courbes`, `beats`, `mots` (+ `subagents`), tête de lecture verte, blocs Gantt, courbes d'easing, peigne de beats.
- **Captions** : haut y≈170–235, 44 px 600–700, mots dits gris `#9BA1A6`, mot courant blanc, mot-clé dans **encadré vert 2 px** (rayon 8) avec deux points verts aux coins.
- **Autres motifs** : cartes dépôts GitHub blanches (avatar, étoiles, langage), lecteurs vidéo noirs, panneaux de code Remotion, cube 3D noir « Rubik » (référence resend.com), heatmap verte d'alignement, blocs orange plein « in / any / style ».
- **Quand l'utiliser** : contenu développeur / motion design / IA créative, listes d'outils, démonstration « fait en code ».

### V4 — Sombre néon + mascotte cartoon (Download 1 rouge, 8 violet)
- **Tronc commun** : fond sombre avec grille de points/halo, **mascotte cartoon en bas au centre** (buste 300–400 px), **cartes UI/data au centre**, **gros chiffres**, **captions mot à mot au-dessus de la mascotte** avec mot-clé surligné (boîte rouge en D1 ; violet souligné ou encadré en D8), SFX pops/clicks, transitions rapides.
- **D1 rouge** : fond `#141414`, halo bordeaux, rouge `#C01824` (boîtes, tampons) et rouge vif `#F61206`, touche de bleu `#4E7EF6` / `#38A0F0` ; mascotte homme bouclé barbu en **pull rouge** (peau `#F0D0BC`, pull `#C01824`) ; tuiles d'apps Adobe/Microsoft floutées en fond (référence au « reverse engineering ») ; tampons inclinés « GRATUIT 0 € », « 100 % GRATUIT », « DANGER ».
- **D8 violet** : fond `#0C0712`, halo violet ; violet `#8B5CF6` et lavande `#C084FC` ; **bandeau fixe** en haut à gauche « NEMOTRON 3 ULTRA » + pilule violette « GRATUIT » ; cartes `#150F1E` bord `#3B2A5A` ; jauge 4 %, compteur 1 000 000, « 5.9× », barres comparatives GLM-5.1 / Kimi K2.6 / Nemotron 3 Ultra, terminal `curl … | bash`, liste de modèles OpenCode ; mascotte à lunettes et veste bleu marine.
- **Quand l'utiliser** : annonce d'outil IA, « gratuit », liste de fonctionnalités, démo d'interface avec un ton énergique et complice.

### V5 — Éditorial crème / noir / jaune fluo, 16:9 letterboxé (Download 7)
- **Cadre** : vidéo 16:9 insérée dans le 1280 de haut : bande utile **720×405 centrée (y 437–842)**, barres noires `#000`.
- **Palette** : crème `#E5E1D8` / `#F4F4F0`, noir `#111111`, **jaune fluo `#E6EE2A`** en surlignage marqueur (texte noir par-dessus), photos en noir et blanc contrasté, logos clients en gris.
- **Typographie** : **serif italique** (Playfair Display / Didot-like, poids 600–700) pour le discours, **sans black** (Inter/Helvetica 900) pour les accroches et les mots surlignés jaune, 30–46 px dans la bande 16:9.
- **Motifs** : cartes papier avec une grande phrase + une photo N&B, mur d'étiquettes de tâches IA, captures UI en cartes flottantes, graphe de flux (Mails, Devis, Clients, Planning…), anneau d'icônes d'outils autour du logo Blink, grille de logos clients, **1 plan 3D** (écran posé sur un bureau en bois), ouverture d'iris sur un œil avec logo jaune, carte finale logo + `fr-blink.com` + logos clients.
- **Audio** : musique posée 83,4 BPM (Fa majeur, beat 0,33), voix off publicitaire posée, 12 SFX discrets, RMS −17,3 dBFS, crête −1,3.
- **Quand l'utiliser** : spot de marque B2B, offre de service, discours institutionnel — à réserver aux contenus où le ton « agence » est voulu.

### V6 — Canvas de workflow n8n animé (Download 6)
- **Fond** : noir brun `#100F10` + halo bordeaux sombre en bas ; **en-tête fixe** y≈50–80 : « VOLE MON ÉQUIPÉ D'**AGENTS IA SEO** » (blanc 900, bloc surligné rose-rouge `#E8395A`) ; **badge horloge** centré y≈120–160 (pilule noire bord `#2A2D33`, lune/soleil jaune, « 02:00 » → « 07:05 », passe en jaune vers 07:01) ; **canvas bleu nuit** `#141C30` (x 35–685, y 170–740) avec grille de points.
- **Nœuds** : cartes `#1E2748` bord `#32407A`, icône colorée, titre 11–13 px, sous-titre gris ; **nœud actif** : bord rose-rouge 2–3 px + halo + coche verte `#2ECC71` ; liens : courbes de Bézier vertes `#3EB963` ou jaunes `#F5C518` ; curseur blanc ; zoom/pan de la caméra virtuelle sur chaque nœud actif.
- **Sous-titres** : sur **étiquette blanche arrondie** (rayon 10 px, padding 6×12) à texte noir 800 ~27 px, ancrée à gauche (x≈70) ou centrée, y≈770–805 ; mots-clés surlignés rose `#F7B3C0` ou vert.
- **CTA** : maquette de champ de commentaire (« Tu veux cette automatisation ? »), bouton rouge « Publier », mot « SEO » tapé, puis « et je te l'envoie. »
- **Audio** : voix 0,75 du temps (F0 146 Hz), 32 SFX (click ×20, pop ×8, ding ×4), 15 calés sur l'entrée d'un sous-titre, pas de musique détectée, RMS −17,0.
- **Quand l'utiliser** : expliquer un pipeline, des agents, une automatisation, un process étape par étape.

### V7 — Tutoriel UI clair à surlignage orange (Download 9)
- **Fond** : beige crème `#EFE9DF` uni.
- **Zone haute (y 50–650)** : mockups macOS blancs `#FBF9F5` (barre de titre, ombre douce, rayons 16–20), cartes qui s'empilent, captures Claude Desktop (Réglages, Instructions, Connecteurs, conversation, Finder, Programmé), navigateur de téléchargement, conversation guidée, livre 3D final.
- **PiP créateur (y 660–1160, x 36–690)** : rectangle arrondi rayon ≈ 22 px, ombre, cadrage poitrine (homme barbu, casquette, t-shirt noir, pièce claire, escalier à gauche), passe parfois en grand à droite pour un mot.
- **Captions** : à cheval sur le bord haut du PiP (y≈640–700), sans 800 ~40 px, noir `#16130F` ; **chaque mot prononcé reçoit un surlignage orange `#F45C10`** (boîte arrondie 4 px) ; les mots non encore prononcés restent noirs sans fond.
- **Accents** : orange `#F45C10` / `#FC8434`, toggles iOS vert `#34C759` et bleu `#007AFF`, icône Claude orange `#D97757`.
- **Audio** : 40 SFX dont **27 whooshs** (transitions entre mockups) + pop ×5 + ding ×2 + click ×2, RMS −16,9, crête −0,7.
- **Quand l'utiliser** : tutoriels logiciels pas à pas, « comment configurer X », démonstrations d'app.

## 2.4 Constantes d'écriture et de packaging

- **Titre / promesse** : toujours un bénéfice concret ou une rupture (« vient de tuer Claude Code et Codex », « 5 repos gratuits qui font de Claude un vrai motion designer », « Comment configurer Claude comme un pro en moins d'une heure »).
- **Chiffres** : 96 280 $, 650 000 utilisateurs, 43,2k étoiles, 1 000 000 de tokens, 5,9×, 4 %, 2h → 7h, +212 %, 212 %… presque chaque vidéo a **son chiffre héros** affiché en très grand (58–110 px).
- **Concurrence / contraste** : Vercel vs Cloudflare, Nemotron vs Claude Code / Codex, gratuit vs 20 $/mois, 5 comptes vs 1 compte, humain vs agents.
- **Noms réels** : les outils, modèles, dépôts et marques sont nommés et logotypés (Claude, Claude Code, Codex, Antigravity, T3 Code, OpenCode, FFmpeg, Whisper, HyperFrames, GSAP, rough.js, three.js, Blender, n8n, NVIDIA, Hugging Face, Vercel, Cloudflare, Blink, OpenAI…).
- **Langage parlé** : tutoiement, phrases courtes, connecteurs oraux (« Du coup », « Et c'est là que », « Sauf que », « D'ailleurs », « Moi je… »), une question rhétorique ou un défi (« Lequel tu installes en premier ? »).
- **CTA** : mot-clic en majuscules (CLONE, MONTAGE, SEO, GUIDE, CLOUDFLARE) + maquette de commentaire (champ « Ajouter un commentaire… », bouton Publier) ou de DM + promesse d'envoi (« je te l'envoie », « je t'envoie tout le système »).
- **Signature** : prénom + « abonne-toi » + rythme de publication (« une vidéo par jour », « à demain »).

---

# 3. Design system transverse

Toutes les valeurs en **px pour un canvas 720×1280** (×1,5 pour 1080×1920, ×3 pour 2160×3840).

## 3.1 Canvas, grilles et zones

| Élément | Valeur | Source |
|---|---|---|
| Canvas | 720×1280, 30 i/s | les 9 |
| Safe areas | 90–120 px en haut et en bas | usage Shorts |
| Grille V2 | maille 48 px, trait 1–2 px (`#DDDDDD` clair, `#1C1D20` sombre) | D4 mesuré |
| Grille V3 | ~48 px très discrète, contraste < 4 % | D2 |
| Bande V5 | 720×405 centrée, y 437–842, barres noires | D7 mesuré |
| Zone PiP V1/V7 | D3 : x 88–596, y 848–1244, r 28 ; D5 : x 40–670, y 925–1240, r 24 ; D9 : x 36–690, y 660–1160, r 22 | D3/D5/D9 |
| Zone maquette haute | D3 : x 84–612, y 80–820 ; D5 : x 60–660, y 210–830 ; D9 : y 50–650 | D3/D5/D9 |
| Zone captions | D4/D2 : y 170–235 ; D3 : y 735–790 ; D5 : y 770–800 ; D6 : y 770–805 ; D8 : y 165–240 ; D9 : y 640–700 | notes par vidéo |
| Mascotte | D4 : 103×121 (x 50, y 868) ; D1 : buste ~300×390 en bas ; D8 : ~300–340 px, y 960–1270 | mesures |
| Timeline V3 | x 36–684, y 855–1095, 6 pistes | D2 |
| Canvas V6 | x 35–685, y 170–740 | D6 |
| Horloge V6 | y 120–160, centrée | D6 |
| En-tête V6 / D8 | y 50–80 | D6/D8 |

## 3.2 Palettes (mesurées puis recommandées)

Le détail complet, couleur par couleur, est dans `design-tokens.json` → `couleurs.<id>`. Rappel des valeurs clés :

| Rôle | D4 V2 | D3 V1 | D5 V1 | D2 V3 | D1 V4 | D8 V4 | D6 V6 | D7 V5 | D9 V7 |
|---|---|---|---|---|---|---|---|---|---|
| Fond principal | `#FFFFFF` | `#F5F3ED` / `#121212` / `#DCE8F7` / `#1838C3` | `#050608` | `#0C0F18` | `#141414` | `#0C0712` | `#100F10` | `#E5E1D8` | `#EFE9DF` |
| Carte / panneau | `#FFFFFF` | `#FFFFFF` | `#0E1118` | `#131A24` | `#232528` | `#150F1E` | `#1E2748` | `#F4F4F0` | `#FBF9F5` |
| Encre | `#0B0C0E` | `#0F0F0F` | `#FFFFFF` | `#F3FAFA` | `#F5F5F5` | `#F8F5FF` | `#FFFFFF` | `#111111` | `#16130F` |
| Encre secondaire | `#8E9094` | `#7C7C7C` | `#8E97A6` | `#9BA1A6` | `#9CA3AF` | `#A79BB8` | `#98A2C0` | `#8C8C8C` | `#7A746C` |
| Accent primaire | `#3283FE` | `#C63A18` | `#2E8BE6` | `#D7775D` / `#4EAE66` | `#C01824` | `#8B5CF6` / `#C084FC` | `#E8395A` / `#3EB963` | `#E6EE2A` | `#F45C10` |
| Accent secondaire | `#EEF5FF` (boîte) | `#1838C3`, `#FFD3A8` | `#7FB6FF`, `#D97757` | `#F6671D` | `#4E7EF6`, `#FFC64E` | `#F0ABFC`, `#FBBF24` | `#F5C518`, `#3B82F6` | `#000000` | `#FC8434`, `#34C759`, `#007AFF` |
| Surlignage caption | boîte `#EEF5FF` + bord `#3283FE` | texte `#C63A18` / `#BE3311` | mot sur pilule `#2E8BE6` | encadré `#4EAE66` | boîte `#C01824`, texte blanc | texte `#C084FC` souligné `#8B5CF6` | boîte blanche `#FFFFFF`, texte `#0B0B0C`, mot `#F7B3C0` | « boîte » = mot sans black sur `#E6EE2A` | bloc `#F45C10`, texte blanc |

Repères de conversion : à 1080×1920, les grilles et rayons sont multipliés par 1,5 (maille 72 px, rayons 30–39 px, PiP 744 px de large en D3…).

## 3.3 Typographie

**Polices recommandées (toutes libres, Google Fonts)** :

| Rôle | Police | Fallback | Graisses / styles | Usage |
|---|---|---|---|---|
| Sans principale | **Inter** | Manrope, `-apple-system`, Segoe UI, Arial | 400–900 | captions, UI, titres de cartes, CTA |
| Sans arrondie | **Nunito** | Inter | 700–900 | captions D6 (étiquette blanche), D1/D8 (mascottes) |
| Sans condensée | **Anton** | Arial Narrow, Impact | 400 | bandeaux type « VOLE MON ÉQUIPÉ » (D6), accroches |
| Serif éditoriale | **Playfair Display** | Georgia, Times New Roman | 500–900, **italique** | discours D7, mots « stylés » D4, titres du livre D9 |
| Mono | **JetBrains Mono** | Courier New | 400–600 | code, terminal, URLs, labels de pistes (D2, D5, D8) |
| UI macOS | Inter / SF Pro-like | `-apple-system` | 500–700 | mockups D9, D3 |

**Échelle (720 px)** : micro-label 12 ; label 16 ; petit texte 22 ; texte UI 24–26 ; sous-titre UI 28–30 ; titre de carte 32–34 ; caption standard 36–44 ; caption grande 44–48 ; titre display 64–76 ; chiffre 58–96 (jusqu'à 110 pour « 1,000,000 » et « 5.9× ») ; mot CTA 66–76.

**Règles par famille** :
- **D4 (V2)** : captions 44 px / 700 / tracking −0,02 em ; mots-clés boîte 44 px 700 ; mots serif 46–47 px Playfair italique 700 bleus ; grand « Pourquoi ? » 110 px serif ; CTA « Comment » 66 px + « CLOUDFLARE » 76 px dans boîte 22 px de rayon.
- **D3 (V1)** : captions 46–50 px / 800–900 / tracking négatif, phrases par groupes de 2–4 mots, mots-clés orange-rouge (ou blanc sur rectangle rouge) ; titres de maquettes 26–34 px 800 ; UI 18–24 px.
- **D5 (V1)** : label chapitre 24–28 px 800 avec mot-clé en pilule bleue ; captions 36–40 px 800 blanches.
- **D2 (V3)** : captions 44 px 600–700 ; méta-UI mono 11–14 px ; titres « Your launch video » / « motion » 48–72 px ; blocs « in any style » ~90 px sur orange.
- **D1 (V4)** : captions 34–38 px 600–700 ; titres de cartes 26–34 px ; badges 12–16 px 700.
- **D8 (V4)** : bandeau 24–26 px 900 ; captions 34–36 px 600–700 ; chiffres 90–110 px 800 ; labels de sources 12–14 px gris.
- **D6 (V6)** : en-tête 24–28 px 900 (condensé ou Inter Black) ; étiquettes de sous-titres 26–28 px 800 Nunito/Inter ; nœuds 11–13 px 600–700 + sous-titres 9–10 px ; horloge 22–24 px 800 tabulaire.
- **D7 (V5)** : serif italique 32–46 px (dans la bande 405 px de haut) + sans black 28–38 px pour les accroches et mots surlignés ; logo wordmark 44 px.
- **D9 (V7)** : captions 38–42 px 800 ; titres de fenêtres 22–28 px 700 ; labels UI 16–20 px 500–600 ; titre du livre en serif.

**Effets** : ombre portée marquée sur les captions plein cadre de D3 (`0 2px 6px rgba(0,0,0,0.25)` à `0 3px 10px`) ; pas d'ombre sur les captions D2/D4/D6/D8/D9 (fond ou boîte fournit le contraste) ; tracking serré (−0,02 à −0,035 em) sur les gros titres ; chiffres en `font-variant-numeric: tabular-nums`.

## 3.4 Catalogue des composants réutilisables

Chaque composant est réalisable en HTML/CSS/SVG ou en React. Ceux marqués ✔ sont déjà implémentés dans le kit Remotion (`remotion/src/components/`) et/ou HyperFrames (`hyperframes/`).

| # | Composant | Description / dimensions | Utilisé dans | Kit |
|---|---|---|---|---|
| 1 | **Fond quadrillé** | grille 48 px, variantes clair / sombre / dégradé CTA | D4 | ✔ Remotion `PaperGrid` + HF `.paper` |
| 2 | **Carte blanche** | rayon 20, ombre douce, padding 22–28 ; entrée ressort + sortie flou | D4, D3, D9 | ✔ `Card` |
| 3 | **Carte sombre** | `#171A21`, ombre noire, texte blanc | D4 (Cara), D2, D8 | ✔ (style) |
| 4 | **Caption cinétique mot à mot** | mots gris → actifs ; boîte / serif / surlignage ; positions par famille | toutes | ✔ `KineticCaption` (Remotion), `.cap` (HF) |
| 5 | **Mascotte line-art** | portrait noir 103×121 (coin) / 260×310 (intro, final), inversé en blanc sur sombre | D4 | ✔ `MascotLineArt` (SVG) |
| 6 | **Mascotte cartoon** | buste 300–400 px, 3–4 poses (index levé, main ouverte, pouce, doigt sur tempe) | D1, D8 | à dessiner/commander (voir notes) |
| 7 | **PiP créateur** | rectangle arrondi 22–28 px, bord ou glow, ombre ; cadre poitrine | D3, D5, D9 | Remotion `<OffthreadVideo>` |
| 8 | **Label de chapitre** | « mot1 mot2 [mot-clé en pilule bleue] », coin haut gauche | D5 | à composer |
| 9 | **En-tête marque + pilule** | « NEMOTRON 3 ULTRA [GRATUIT] » ; « VOLE MON ÉQUIPÉ D'AGENTS IA SEO » | D6, D8 | HF/Remotion |
| 10 | **Badge horloge** | pilule noire/jaune avec lune/soleil + heure tabulaire qui défile | D6 | à composer |
| 11 | **Carte dépôt GitHub** | avatar, `owner/repo`, étoiles, licence, description, badge langage | D1, D2, D5, D8 | à composer |
| 12 | **Fenêtre navigateur / terminal** | barre de titre à 3 pastilles, URL ou prompt, texte tapé, curseur | D1, D2, D5, D8, D9 | à composer |
| 13 | **Compteur animé** | 0 → 650 000 ; 0 → 96 280 $ ; 40 000 → 160 000 → 650 000 ; paliers | D4, D1, D8 | ✔ `CountUp` |
| 14 | **Courbe sparkline** | trait bleu qui se trace (stroke-dashoffset), point final | D4 | ✔ `LineChart` |
| 15 | **Barres hachurées** | 8 barres arrondies contour noir, hachures grises, montée en cascade | D4 | ✔ `BarChart` |
| 16 | **Jauge circulaire** | arc violet sur piste sombre, valeur au centre (4 %, 5.9×) | D8 | ✔ `Gauge` |
| 17 | **Barres comparatives** | libellé + valeur + piste horizontale (GLM-5.1 1.0×, Kimi 1.2×, Nemotron 5.6×) | D8 | ✔ `HBar` |
| 18 | **Pilule / tampon incliné** | pilule bleue (badge, chiffre) ; tampon rouge « GRATUIT 0 € » | D4, D1, D5 | ✔ `Pill`, `Stamp` |
| 19 | **Carte comparatif A/B** | deux cartes côte à côte, cadre bleu sur la gagnante, curseur | D4 | ✔ (dans `Download4.tsx`) |
| 20 | **Champ de commentaire** | « Ajouter un commentaire… » + bouton Publier ; mot-clic tapé | D1, D5, D6, D8, D9 | à composer |
| 21 | **Timeline multi-pistes** | 6 pistes, tête de lecture, blocs Gantt, courbes, peigne de beats | D2 | à composer |
| 22 | **Canvas de workflow** | nœuds, liens Bézier, coches, zoom/pan caméra virtuelle | D6 | à composer (SVG) |
| 23 | **Étiquette de sous-titre** | carte blanche arrondie, texte noir, mots clés rose/vert | D6 | HF `.cap` variante |
| 24 | **Carte éditoriale** | fond crème, grande phrase serif + photo N&B, surlignage jaune | D7 | à composer |
| 25 | **Fenêtre macOS / iOS** | barre de titre, menus latéraux, toggles, champs, bouton | D9, D3 | à composer |
| 26 | **Livre 3D** | couverture noire, titre serif, pages qui s'ouvrent (2 pages « Au programme » / « À copier ») | D9 | à composer |
| 27 | **Bouton d'abonnement** | « Suivant ✓ » / « Abonne-toi » | D8, D9 | à composer |

## 3.5 Motion design : durées, easings, patterns

| Pattern | Spécification | Où |
|---|---|---|
| Entrée de carte | opacity 0→1 + y +20–30 px + scale 0,96→1, **0,4–0,55 s**, `power3.out` ou ressort (damping 18, stiffness 140) | D4, D8, D9 |
| Sortie de carte | opacity→0 + blur 8 px + y −12 px, **0,25–0,3 s**, `power2.in` | D4 |
| Dissolve entre fonds | **0,3 s** (D4 : 3,17–3,47 et 8,17–8,47) | D4 |
| Transition de scène | cut / jump (D2, D3, D5, D6) ; slide horizontal + flash blanc (D7, D9) ; wipe (D1, D2, D9) | toutes |
| Apparition d'un mot | hard in 1–2 images, micro-pop scale 1,06→1 en 5 images (0,16 s) | D4, D8 |
| Mot précédent | passage en gris en 0,08 s au moment où le mot suivant arrive | D2, D4, D8 |
| Compteur | interpolation ease-out, 0,6–2,6 s, paliers intermédiaires pour les gros sauts (40 000 → 160 000 → 650 000) | D4, D1, D8 |
| Tracé de courbe | stroke-dashoffset → 0, 1,2–2,1 s, ease in-out | D4, D2 |
| Barres | scaleY 0→1, origine bas, stagger 0,06–0,08 s, `back.out(1.4)` | D4, D8 |
| Curseur | glisse vers la cible en 0,3 s puis clic (scale 1→0,85→1 + onde) | D4, D1, D8, D9 |
| Zoom / pan canvas | coupes franches entre cadrages ou léger zoom 1,0→1,15 en 0,4 s ; blur 6–10 px en sortie | D6 |
| Tampon | scale 1,6→1 + rotation −8° + opacity 0→1, 0,25 s | D1 |
| Tracé de flèche / lien | stroke-dashoffset, 0,3–0,6 s, avec points de passage qui pop | D6 |
| Coches | scale 0,4→1 `back.out(1.7)` 0,22 s + ligne qui s'éclaire | D4, D6, D8, D9 |
| Tapage de texte | 1,6 s pour ~52 caractères, curseur clignotant 0,44 s | D8, D9, D4 |
| Sortie finale | plan fixe 1,5–3 s sur CTA / logo / signature | toutes |

**Easings de référence** : `power3.out` (entrées), `power2.in` (sorties), `back.out(1.4–1.7)` (pops, coches, pilules), `power1.inOut` (compteurs, tracés), `steps(1)` (curseur). Jamais de `linear` sur une entrée de carte.

## 3.6 Audio : voix, musique, SFX

| Paramètre | Cible | Observations |
|---|---|---|
| Loudness intégré | **−17 dBFS RMS** (plage −16,3 à −17,6) | mesuré sur les 9 |
| Crête | **≤ −1 dBFS** (−0,5 à −3,0 mesurés) | laisser 1 dB de marge |
| Silence | 0 % (sauf respirations très courtes) | D5 : 0 % ; D8 : 6 % |
| Voix | française, rapide, 2,8–3,4 mots/s ; D7 plus posée (~2,3 mots/s) | TTS (ElevenLabs, Minimax…) ou voix du créateur |
| Musique | instrumentale continue, 120–145 BPM (D2 141,6 ; D4 129,2), Fa majeur dans les deux cas ; D7 83,4 BPM | niveau ≈ 0,15–0,2 sous la voix ; coupée net ou fondu 0,3 s |
| SFX | `pop`, `click`, `whoosh`, `ding` ; 6 à 40 événements | 12–90 % calés sur une apparition de texte ; niveaux −20 à −50 dBFS |
| SFX ↔ image | ± 2 images | pop/click à l'apparition d'une carte, d'une icône, d'un mot-clé ; whoosh sur les transitions |
| Voix off + musique | voix toujours dominante | side-chain ou simple mix à 0,18 |

**SFX par vidéo (rea)** :

| Vidéo | Nombre | Répartition | Exemples de timestamps |
|---|---|---|---|
| D1 | 31 | pop ×20, other ×3, ding ×3, whoosh ×2, click ×3 | 0,95 / 1,79 / 2,5 / 3,43 / 4,27 / 5,36 / 6,84 / 9,81 / 12,68 … 40,26 |
| D2 | 35 | whoosh ×21, other ×6, click ×4, pop ×3, ding ×1 | 0,05 / 1,03 / 1,59 / 2,74 / 4,32 / 5,89 / 7,83 / 9,27 … 38,54 |
| D3 | 37 | other ×29, click ×5, whoosh ×2, pop ×1 | 0,09 / 0,69 / 1,26 / 2,94 / 8,5 / 9,76 / 11,76 … 70,34 |
| D4 | 6 | click ×5, pop ×1 | 3,92 / 4,61 / 5,03 / 8,55 / 41,58 / 42,02 |
| D5 | 26 | click ×13, pop ×6, whoosh ×3, ding ×2, other ×2 | 0,49 / 2,71 / 3,29 / 4,48 / 12,68 / 14,54 / 15,9 … 46,05 |
| D6 | 32 | click ×20, pop ×8, ding ×4 | 2,24 / 2,98 / 4,02 / 4,51 / 5,27 … 45,51 / 49,66 |
| D7 | 12 | pop ×8, click ×2, other ×1, whoosh ×1 | 2,85 / 9,5 / 9,93 / 11,59 / 16,57 / 28,1 / 37,8 … 52,02 |
| D8 | 1 | pop ×1 | 14,18 |
| D9 | 40 | whoosh ×27, pop ×5, other ×4, ding ×2, click ×2 | 0,46 / 1,14 / 2,18 / 3,21 / 4,52 / 6,43 / 11,45 … 70,65 |

(La liste complète horodatée est dans `data/<id>.json` → `audio.sfx_events`.)

## 3.7 Packaging éditorial

- **Titre implicite** : la première phrase prononcée est le hook, souvent reprise à l'écrit dans les cartes (D4 « Pourquoi ? », D8 « NEMOTRON 3 ULTRA GRATUIT », D6 « VOLE MON ÉQUIPÉ D'AGENTS IA SEO »).
- **Densité** : 1 idée toutes les 2–4 s ; 2 à 5 arguments ; chaque argument = un titre court + un composant visuel + 1 à 3 phrases de voix.
- **Chaîne de preuve** : chiffre réel → capture / maquette → phrase de conclusion.
- **CTA** : toujours dans les 8 dernières secondes, toujours un mot simple à commenter (1 mot en majuscules), avec montré le champ de commentaire ou le DM.
- **Fin** : plan fixe de 1,5 à 3 s (logo + site + logos clients en D7 ; prénom + champ en D9 ; « abonne-toi » en D8/D3).

---

# 4. Fiches détaillées par vidéo

Chaque fiche est autosuffisante : identité, script nettoyé, storyboard horodaté, palette, typographie, maquettes/UI, motion, audio/SFX, packaging, règles de reproduction et écarts/incertitudes. Les notes brutes correspondantes sont dans `notes/<id>.md`, les données structurées dans `data/<id>.json`, les extraits rea dans `extraits-rea/<id>.md`, les transcripts dans `transcripts/<id>.srt`.

---

## 4.1 Download (1) — Craft Anything (40,67 s)

**Famille** : V4 « sombre néon rouge + mascotte cartoon » · **Id** : `download` · **Fichier source** : `references/Reference/Download.mp4` · **Notes** : `notes/download.md`.

### Concept et script nettoyé
L'équipe qui recrée les applis d'Adobe et de Microsoft sort **Craft Anything**, un outil gratuit de reverse engineering : on pointe un site, une appli ou un jeu, on décrit ce qu'on veut, et un agent (Claude Code) reconstruit une version dans le langage voulu, puis la compare à l'originale jusqu'à 93 % de ressemblance. CTA : « commente CLONE et je t'envoie le lien directement ».

> L'équipe qui a recréé toutes les applis d'Adobe et de Microsoft vient de sortir un truc de fou. Ils ont créé une appli gratuite qui te permet de faire du reverse engineering et de reconstruire n'importe quoi. Ça s'appelle « Craft Anything ». Tu la pointes sur n'importe quel site, appli ou bien jeu. Tu lui dis ce que tu veux, genre recréer ce site, et t'appuies sur « Démarrer ». D'abord, elle parcourt tout le site d'origine et note chaque page, chaque couleur, chaque police et chaque espacement. Ensuite, ton propre Claude Code prend le relais et en construit une toute nouvelle version dans le langage que tu veux. Une fois que c'est construit, Craft Anything compare ta version à l'originale et continue de la corriger jusqu'à ce que les deux soient quasiment identiques. C'est entièrement gratuit et open source, donc si tu veux le tester toi-même, commente CLONE et je t'envoie le lien directement.

### Storyboard horodaté (repères 1 s)
| Temps | Visuel | Caption / mot-clé |
|---|---|---|
| 0–2 s | carte GitHub « ArtCraft » en haut (x 35–690, y 120–185) ; grille de tuiles Adobe (Ai, Ps, Ae, Pr…) ; mascotte pull rouge, main levée | « L'équipe » → « toutes » → « d'Adobe et de Microsoft » (boîtes rouges « d'Adobe », « Microsoft ») |
| 2–4 s | la grille se remplit (Adobe + Word/Excel/PowerPoint) ; X rouge / éclair barre l'écran | « vient de sortir » → « un truc de fou. » (boîte « fou. ») |
| 4–6 s | alerte « DANGER » (bandeaux jaunes + tampon rouge) sur la grille ; fenêtre noire à cadre bleu | « Ils ont créé une appli gratuite » (boîte « gratuite ») |
| 6–9 s | site « KNOW YOUR HONEY » (titre serif, pot de miel cow-boy) en carte, badge rouge « 100 % GRATUIT », vue inclinée en perspective | « qui te permet de » / « du reverse engineering » (surligné rouge) / « et de reconstruire » |
| 9–11 s | 2 fenêtres « Know Your Honey » côte à côte, panneaux « Données » et « Output » (logs verts) | « n'importe quoi. » (boîte rouge) |
| 11–12 s | médaillon icône Craft Anything (oiseau sur fond bleu-violet), titre « Craft Anything », badge « storytold / craft-anything », « ★ 43,2k · MIT », anneau rouge pointillé | « Ça s'appelle Craft » |
| 12–15 s | fenêtre Craft Anything plein cadre : « Que voulez-vous recréer ? », modes (Un site web / Une appli / Un jeu / Rien — partir de zéro), champ URL, textarea rouge, « Construit par Automatique (Claude Code) », bouton « ▷ Démarrer » | « Tu la pointes sur n'importe quel » (« pointes ») → « site, appli ou bien » (« appli ») → « jeu. » ; « tu lui dis ce que tu veux, genre » |
| 15–18 s | champ d'URL surligné rouge + vignette du site + bouton Démarrer + curseur ; « recréer ce site » en rouge ; écran de progression (Étudier → Construire → Vérifier → Prêt, barre Ressemblance) | « recréer ce site » / « et t'appuies sur Démarrer. » |
| 18–23 s | vue « Étudier » : page Know Your Honey + vignettes accumulées ; hélice d'ADN horizontale (attributs : page, couleur, espacement, typo) ; compteurs « 0/24 → 9/24 → 23/24 pages » | « Il parcourt tout le site d'origine » → « et note chaque page, » → « chaque couleur, chaque » → « et chaque espacement. » → « Ensuite, ton » |
| 23–28 s | vue « Construire » : ADN + éditeur VS Code-like (`const…`, `Write(index.html)`, `Write(src/App.tsx)`, `Write(src/styles.css)`, coches vertes) ; roue des langages (Rust, Ruby, Go, Swift, Kotlin, Python, Java, C#) | « prend le relais et en construit une toute nouvelle » / « dans le langage que tu veux. » |
| 28–31 s | vue « Vérifier » : progression (Étudier ✓, Construire ✓) + comparateur double « ORIGINAL / TA VERSION » ; « Ressemblance 47 % → 81 % → 93 % » | « Une fois que c'est construit, Craft Anything compare ta version à l'originale » |
| 31–35 s | comparateur 68 % → 87 % → 91 % → 93 % ; barres rouge/vert, ADN | « et continue jusqu'à ce que les deux soient quasiment identiques. » / « C'est entièrement gratuit et open source » |
| 35–40 s | carte GitHub `storytold/craft-anything` (★ 43,2k, MIT) + tampon « GRATUIT 0 € » ; panneau « Craft Anything v0.6.1 [Installé] », onglets Windows/macOS/Linux, bouton vert « Télécharger pour macOS », tile CLI `git clone https://github.com/storytold/craft-anything.git` | « Donc si tu veux le tester toi-même, » / « et je » |
| 40–40,67 s | panneau commentaires (avatars, « CLONE ») + champ « Ajouter un commentaire… [Publier] » ; bulle « voici le lien » avec carte dépôt + « Télécharger » | « et je t'envoie le lien directement. » (fin courte, 40,67 s ffprobe) |

### Palette
Fond `#141414` / `#1A1B1D`, halo bordeaux `#3A0E14` derrière la mascotte, grille de points sombre. Accent principal rouge cramoisi `#C01824` (boîtes de mots, tampons) et rouge vif `#F61206` ; secondaires bleu `#4E7EF6` / cyan `#38BDF8` (2ᵉ boîte du prompt, lien GitHub), jaune `#FFC64E` (bandeaux d'alerte). Cartes `#232528` / `#2A2C30`, bordures `#35383D`, encre `#F5F5F5`, gris `#9CA3AF`. Mascotte : peau `#F0D0BC`, cheveux/barbe bruns, pull `#C01824`, col noir. Tuiles d'apps Adobe/Microsoft floutées (Ps, Ai, Pr, Ae, Lr, Word, Excel, PowerPoint).

### Typographie
Captions sans (Inter/Manrope-like) 600–700, 34–38 px, centrées y≈760–790, 1–2 lignes ; mots dits gris `#9CA3AF`, mot actif blanc, **mot-clé dans un rectangle rouge arrondi (rayon 4–6, padding 4–10) à texte blanc** ; parfois mot en rouge souligné (« reverse engineering », « fou. », « n'importe quoi. ») ou surlignage jaune translucide. UI : sans 500–700 (titres de cartes 26–34 px), mono pour code/chemins, badges 700 12–16 px.

### Maquettes et composants
Mascotte cartoon (buste ~300×390 px, y≈840–1230, 4 poses) ; grille de tuiles d'apps en fond ; fenêtre Craft Anything (barre macOS 3 pastilles, onglets Interface/…, formulaire complet) ; carte dépôt GitHub (`storytold/craft-anything`, ★ 43,2k, MIT) ; site cible « Know Your Honey » (pot de miel cow-boy, ticker, grille produits) ; hélice d'ADN horizontale avec paires colorées et compteurs de pages ; éditeur de code sombre avec lignes `Write(…)` et coches vertes ; comparateur double ORIGINAL / TA VERSION + barre de ressemblance ; panneau d'installation (filtres OS, bouton vert, commande git clone) ; panneau commentaires/DM (avatars « CLONE », champ, bulle « voici le lien »).

### Motion et transitions
Entrées de cartes par slide + scale + blur ; tampons inclinés qui « claquent » (scale 1,6→1, rotation −8°) ; compteurs de pages et barres de ressemblance qui montent ; ADN qui se remplit ; œil/éclair pour les ruptures ; transitions rea : wipe ×3, dissolve ×1 ; 5 plans, 5,7 coupes/min. Style global : énergie rapide, quasi une nouvelle carte toutes les 2 s, la mascotte reste au premier plan bas.

### Audio (rea)
31 SFX : pop ×20, other ×3, ding ×3, whoosh ×2, click ×3 ; **20 SFX sur texte** (18 `label_in`, 1 `subtitle_in`). RMS −16,9 dBFS, crête −0,5 dBFS, silence faible. Voix non détectée par rea (f0 184,5 Hz), musique non détectée (bed énergique à caler sur ~130 BPM, non identifié). 12 sous-titres OCR (médiane 2 mots), 593 cues OCR (dont textes des maquettes : 297 étiquettes). Durée rea 41,9 s contre 40,67 s ffprobe : se fier à ffprobe.

### Packaging et CTA
Titre implicite : « L'équipe d'Adobe et Microsoft sort Craft Anything ». Preuve : ★ 43,2k, MIT, 93 % de ressemblance. CTA final : « commente **CLONE** et je t'envoie le lien directement » illustré par un champ de commentaire + DM. Tampons « GRATUIT 0 € », « 100 % GRATUIT », « DANGER ».

### Règles de reproduction
- Fond `#141414`, points, tuiles d'apps floutées, halo bordeaux derrière la mascotte.
- Mascotte cartoon en bas au centre (~380 px de haut), toujours présente sauf gros plans UI ; 4 poses suffisent.
- Caption centrée y≈770, 34–38 px 600–700, mots-clés en boîte `#C01824`.
- Cartes UI réalistes en HTML/CSS ; toute la démo Craft Anything est reconstructible (fenêtre, formulaire, 4 étapes, ADN, code, comparateur, install, commentaires).
- SFX pop/click à chaque apparition de carte ou d'étiquette ; musique énergique ; voix off rapide.

### Écarts et incertitudes
Production réelle : **motion code + maquettes** (le verdict rea « live/AI 67 % + code 33 % » est faux). Musique non détectée par rea. Le nom du créateur n'apparaît pas (pas de signature parlée). Les libellés internes des maquettes reproduits ci-dessus viennent de l'OCR et de la revue visuelle ; quelques micro-textes sont illisibles (6–10 px) et peuvent être reformulés.

---

## 4.2 Download 2 — 5 repos GitHub pour Claude motion designer (40,67 s)

**Famille** : V3 « Motion IDE » · **Id** : `download-2` · **Source** : `Download 2.mp4` · **Notes** : `notes/download-2.md`.

### Concept et script nettoyé
Cinq dépôts GitHub gratuits qui transforment Claude en motion designer : **Cinétique** (génère une vidéo de lancement en code Remotion), **Reanimate** (recopie une animation image par image), **Motion Maxxing** (règle le timing/easing de chaque mouvement), **Librosa** (détecte les beats, Claude cale les animations dessus), **WhisperX** (sous-titres alignés à la milliseconde). Conclusion : « tu mets les cinq ensemble et Claude te sort une vidéo complète » ; question « Lequel tu installes en premier ? » ; signature « Moi c'est Barthélemy, abonne-toi pour des astuces IA » (prénom à confirmer).

> Cinq repos GitHub gratuits qui font de Claude un vrai motion designer. Numéro 1, Cinétique. Tu demandes une vidéo de lancement et Claude l'anime direct en code, dans le style que tu veux. Numéro 2, Reanimate. Tu lui montres une animation trouvée en ligne et il la recopie image par image. Numéro 3, mon préféré, Motion Maxxing. Le nom dit tout : il ajuste le timing de chaque mouvement et ton animation a l'air faite par un vrai designer. Numéro 4, Librosa. Il trouve les beats de ta chanson et Claude cale les animations dessus. Numéro 5, WhisperX. Il ajoute les sous-titres calés à la milliseconde près. Tu mets les cinq ensemble et Claude te sort une vidéo complète, du début à la fin. Lequel tu installes en premier ? Moi, c'est Barthélemy. Abonne-toi pour des astuces IA.

### Storyboard horodaté
| Temps | Visuel | Voix / caption |
|---|---|---|
| 0–3 s | champ étoilé ; 3 cartes projets sombres ; 5 cartes dépôts en orbite autour de l'astérisque orange géant ; badge « MOTION DESIGNER » | « Cinq repos GitHub gratuits » (mot-clé encadré vert) « qui font de Claude un vrai motion designer. » |
| 3–4 s | astérisque Claude orange géant centré, panneau timeline 6 pistes en bas | « un vrai motion designer. » |
| 4–8 s | **1. Cinétique** : carte GitHub blanche `Leonxlnx/cinetic` (« 3.8k · MIT · Write code that moves »), lecteur vidéo noir avec bouton play, panneau Claude Code `> Fais-moi une vidéo de lancement`, `Write (BEATS.md)` (tranches 0–8 s Brain, 8–14 Boucle, 14–40 l'histoire s'écrit, 40–90 la scène se pose, 90–120 le texte monte) ; blocs orange « in / any / style » ; `Write (Film.tsx)` avec extrait Remotion (`import { Sequence } from "remotion"; … durationInFrames={216}`) | « Numéro un : Cinétique. » / « Tu demandes une vidéo de lancement » / « et Claude l'anime direct » / « dans le style que tu veux. » |
| 8–11 s | **2. Reanimate** : carte GitHub `reanimate` (1.8k) ; lecteur « Morning Light » (mini-page blanche, photo bleue, titre serif, compteur 0:40) ; prompt `/reanimate le cube de resend.com` ; cube 3D noir type Rubik dans une fenêtre navigateur `resend.com` ; `Write (Frame.tsx)` ; badges `ref 0.82` `copie 0.82` ; « 14 frames 0,11 % d'écart » | « Numéro deux : Reanimate. » / « Tu lui montres une animation trouvée en ligne » / « et il la recopie image par image. » |
| 12–15 s | « Numéro trois : » + plan « Your launch video » blanc sur noir (site motionmaxxing) | « Numéro trois : » |
| 15–22 s | **3. Motion Maxxing** : carte noire `lookmaxxing for motion graphics`, grand mot « motion » serif dans un canvas ; panneaux courbes (linéaire vs ease-out) ; réglages `slop 60 / mid 60 / maxxed 60`, `4 px`, `softland 65.0°`, `weight 680`, `-0.045 em` ; checklist (dir, splitlang, tags, caméra, 4K, release, linear, snapshot) ; code `const motion = new Motion(); ease: [0.34, 1.56, 0.64, 1] drop: 1.2px vinyl: 0.6 opacity: 0.03 width: 2.2; mesh: 0.004 skew: 1.6deg` ; puis transition cube 3D (22 s) | « Numéro trois, mon préféré, Motion Maxxing. » / « Le nom dit tout. » / « Il ajuste le timing de chaque mouvement » / « et ton animation a l'air faite par un vrai designer. » |
| 22–27 s | **4. Librosa** : carte `librosa/librosa ★ 9.3k`, onglet `librosa.librosa/librosa` ; code `tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")` ; waveform + ticks de beats (136 BPM affiché), `beats_round(3) [0.07, 0.48, 0.929, 1.37, 1.811, 2.229, 2.694…]` | « Numéro quatre : Librosa. » / « Il trouve les beats de ta chanson » / « et Claude cale les animations dessus. » |
| 27–29 s | **5. WhisperX** : titre « Numéro cinq : WhisperX. » ; retours des blocs orange « dans / ton / style » ; panneau barres orange `npx skills add whisperX` ; badge `bzh-beats/whisperX ★ 23.8k` | « Numéro cinq : WhisperX. » |
| 29–34 s | panneau `01:52.22` avec pistes `Fil de coupe`, `Whisper Phonèmes`, `Alignement` ; boîtes code `npx skills add whisperX` ; heatmap verte `Aligned, 240 ms / 30.456 s` ; 5 piles colorées | « Il ajoute les sous-titres calés à la milliseconde près. » / « Tu mets les cinq ensemble, et Claude te sort une vidéo complète » |
| 34–38 s | lecteur vidéo noir avec cube 3D, sous-titre « Voici ta vidéo de lancement, faite en code. » ; carte blanche « motion » ; timeline 6 pistes entièrement remplie ; curseur `npx skills add Leonxlnx/cinetic` | « Lequel tu installes en premier ? » (mot-clé encadré vert) |
| 38–40,67 s | signature sur cube 3D en fond + panneau code `npx skills add …` + timeline ; plan final ~4,7 s | « Moi, c'est Barthélemy. » / « Abonne-toi pour des astuces IA. » |

### Palette
Fond nuit `#0C0F18` (mesuré `#0C0F14`–`#0E1117`), grille discrète `#161B26`, panneaux `#131A24` / `#14181F`, bord `#252D3A`. Accent orange Claude `#D7775D` ; orange vif `#F6671D` pour les blocs plein « dans / ton / style » ; vert `#4EAE66` (encadrés de mots, lecteur, timeline, heatmap) ; encre `#F3FAFA`, gris `#9BA1A6`, gris caption `#70747C`. Cartes dépôts blanches (thème GitHub clair).

### Typographie
Captions Inter/Geist 600–700, 44 px, positionnées **en haut** y≈170–235 ; mots dits gris `#9BA1A6`, mot courant blanc, **mot-clé dans un encadré vert 2 px, rayon 8, deux points verts aux coins** (haut-gauche / bas-droite). Méta-UI mono 11–14 px (labels `FILE`, `ref / copie`, `courbes`, `beats`, `mots`). Gros titres de démo « Your launch video » / « motion » en sans black italique 48–72 px ; « in any style » ~90 px sur orange.

### Maquettes et composants
Panneau « dépôt » blanc façon README (avatar, chemin, étoiles, langage) ; **timeline 6 pistes** (x 36–684, y 855–1095) : FILE (commandes/`Write(...)`), ref/copie (vignettes), courbes (easing bleues/vertes), beats (peigne de ticks + blocs Gantt), mots (blocs gris/verts), + `subagents`, tête de lecture verte avec timecode ; astérisque Claude 12 branches (logo plein, particules en orbite) ; cube 3D noir subdivisé (type Rubik) dans fenêtre navigateur `resend.com` ; fenêtre terminal avec autocomplétion (`/reanimate`, `/cinetique`, `/motionmaxxing`) ; waveform + heatmap d'alignement ; lecteur vidéo noir ; cartes de code Remotion.

### Motion et transitions
Changements d'UI dans un plan continu (12 plans rea, 16,2 coupes/min, plan max 16,2 s) : remplacement de cartes, apparitions de panneaux, curseur, blocs orange en wipe ; cut, jump, wipe, flash. 18 % des coupes tombent sur le beat (musique 141,6 BPM, beat_strength 0,10). Entrées de mots hard in ; type-on sur le prompt ; timeline qui se remplit piste par piste.

### Audio (rea)
35 SFX : whoosh ×21, other ×6, click ×4, pop ×3, ding ×1 ; 12 sur entrée de sous-titre, 3 sur coupe. RMS −16,3 dBFS, crête −0,6 dBFS. Musique détectée : **141,6 BPM, Fa majeur**, segments 7,49–39,44 s (durée totale 40,67 s). Voix : rea propose F0 298 Hz / « female » — **douteux**, timbre masculin jeune audible sur la vidéo, à ne pas utiliser comme référence de voix. 27 sous-titres OCR (médiane 3 mots), 444 cues.

### Packaging et CTA
Liste numérotée 1→5 (« Numéro un : … »), chaque dépôt a sa carte GitHub et sa démo ; bilan « les cinq ensemble » ; **question d'engagement** « Lequel tu installes en premier ? » ; signature prénom + « abonne-toi pour des astuces IA ». Pas de CTA commentaire.

### Règles de reproduction
- Canvas 720×1280 fond `#0C0F18`, grille 48 px très discrète ; jamais d'aplat clair plein écran sauf cartes blanches de dépôt.
- Caption en haut y≈170–230, mots gris → blanc, mot-clé encadré vert + points aux coins.
- Maquettes = « scènes dans la scène » : carte dépôt + lecteur/panneau + timeline en bas comme composant signature.
- Astérisque orange et cube noir = mascottes ; orange vif plein réservé aux blocs « in any style ».
- 21 whooshs : almost one per UI change, so the audio is part of the style (whoosh at each scene change).

### Écarts et incertitudes
Transcription whisper à corriger : « cinétique » (nom du dépôt `cinetic`), « réanimate » (le dépôt s'écrit `reanimate`), « motion maxing » → Motion Maxxing, « Librosa » OK, « Whisperix » → WhisperX, « bits » → beats, « calme » → cale, « Bartelomiu » → Barthélemy (non vérifié), « astucia » → astuces IA. Le nom exact du dépôt Reanimate, le star count (1.8k) et certains textes de code sont issus de l'OCR et peuvent varier de quelques caractères.

---

## 4.3 Download 3 — T3 Code (75,13 s)

**Famille** : V1 « face caméra + maquettes UI » (déclinaison fonds par chapitre) · **Id** : `download-3` · **Source** : `Download 3.mp4` · **Notes** : `notes/download-3.md`.

### Concept et script nettoyé
Nicolas (créateur) présente **T3 Code**, l'app open source de Théo (youtubeur américain) qui réunit Claude Code, Codex et Antigravity dans une seule interface : on garde ses abonnements (pas de frais d'API exorbitants), on gagne un écosystème complet (navigateur, émulateur de téléphone, terminal, explorateur de fichiers, issues, PR, worktrees, conversations regroupées par état), une app PC + téléphone avec tunnel et connexion de services, le support de toutes les harness (Claude Code, Antigravity, Codex, OpenCode…), la reprise des conversations, et le travail en parallèle sur un même projet. Conclusion : « essaie T3 Code pour regrouper tout ça en un seul endroit » ; « c'était Nicolas, je fais une vidéo par jour, abonne-toi et à demain ».

> J'ai arrêté d'utiliser Claude Code, Codex et Antigravity, chacun dans leur coin. Maintenant, je les utilise tous depuis la même application. Ça s'appelle T3 Code, ça a été fait par Théo, un youtubeur américain. C'est gratuit, open source, il y a beaucoup de contributeurs, ça avance très vite, et ça utilise directement tes abonnements, du coup il n'y a pas besoin de payer des prix d'API exorbitants. Ce qui m'a vraiment fait switcher, c'est tout l'écosystème qui a été construit autour du projet. Dedans, ils ont intégré un navigateur internet, un émulateur de téléphone, ton terminal, un explorateur de fichiers, toutes les fonctionnalités : les issues, les PR… Les worktrees sont même mis en avant pour que tu puisses faire bosser des agents en parallèle sans qu'ils se marchent dessus. Et toutes tes conversations sont regroupées par état, donc tu vois directement toutes celles qui ont besoin de toi sans avoir à cliquer partout. C'est vraiment l'avenir du travail qui a été pensé pour les développeurs qui utilisent l'IA, sans qu'ils se bloquent dans un fournisseur. Et il y a un truc que j'utilise tous les jours maintenant : l'application est disponible sur ton PC et ton téléphone, et tu peux faire un tunnel entre les deux. Tu peux aussi connecter des services à T3 pour orchestrer des agents entre tes différentes machines. Et avec l'application de téléphone, tu peux orchestrer depuis n'importe où. Et dernier point de dingue, T3 Code fait tourner directement Claude Code, Antigravity, Codex… et toutes tes harness, pareil OpenCode, peu importe, et ils communiquent entre eux. Du coup t'as tout ton setup, tes skills, tes MCP, toute ta config, toutes tes règles. Tu peux même emporter les conversations que tu as eues dans toutes tes harness directement dans T3. Et du coup ça va être le pied, parce que je peux faire bosser Claude Code, Codex et Antigravity sur un même projet… ou changer un peu comme je veux. Si tu utilises déjà Claude Code, Codex, Antigravity, pareil, peu importe, je t'invite à essayer T3 Code pour regrouper tout ça en un seul endroit. En attendant, c'était Nicolas, je fais une vidéo par jour, abonne-toi et à demain.

> Note : whisper a produit « l'envers de mon travail » ; le contexte suggère « l'avenir du travail » (à réécouter). « Cloud Code » = Claude Code, « tes trois codes » = T3 Code, « harnesses » = harness (mot employé au singulier/pluriel par le créateur), « à 10 » = à T3.

### Storyboard horodaté
| Temps | Disposition / fond | Maquette | Caption |
|---|---|---|---|
| 0,0–6,07 | PiP crème `#F5F3ED` | 3 cartes blanches inclinées (−3° à −1°) « Claude Code », « Codex », « Antigravity » (icônes carrées noires) → se réduisent en 3 icônes alignées + carte « T3 Code » + fenêtre sombre T3 Code (barre latérale, éditeur, terminal) | « J'ai arrêté d'utiliser / Claude Code, Codex / chacun dans leur coin. » puis « Maintenant, je les utilise tous depuis la même application. » |
| 6,07–11,6 | **Plein cadre** | créateur poitrine, fond chambre/atelier | « Ça s'appelle T3 Code, ça a été fait par Théo, un youtubeur américain. » / « C'est gratuit, open source… ça avance très vite. » |
| 11,6–14,93 | PiP sombre `#121212` | titre « Tes abonnements » blanc 46 px 800 ; icônes Claude/Codex/Antigravity reliées par traits courbes bleus/gris vers le carré noir T3 ; « Frais d'API » barré en rouge puis « des prix API exorbitants. » | « Tes abonnements / directement tes abonnements. / pas des prix d'API exorbitants. » |
| 14,93–17,87 | **Plein cadre** | créateur | « Ce qui m'a vraiment fait switcher, c'est tout l'écosystème construit autour. » |
| 17,87–22,1 | PiP gris froid `#E9EAED` | menu sombre « Open a surface » (Browser B, Terminal T, Files F, Diff D, Pull request P, Linked items L, Device M, Side chat S) avec curseur | « Dedans, ils ont intégré / un navigateur Internet, / ton / un émulateur de téléphone, ton terminal, un explorateur de fichiers, » |
| 22,1–25,0 | PiP gris froid | panneaux noirs arrondis : git (main / Commit / Changes +0 −0), « Issues » (Search issues), « Pull requests » (Search pull requests, or label:bug) | « toutes les fonctionnalités / les issues / les PR, » |
| 25,0–28,3 | PiP gris froid puis bleu clair `#DCE8F7` | panneaux « BeeBox / Open in editor / Setup Worktree » puis liste « Lineage · 4 running » (Share link docs 19s, Share link tests 21s, Share link API 23s, Dashboard share button 25s) | « les worktrees sont même mis en avant / pour que tu puisses faire bosser des agents en parallèle sans qu'ils se marchent dessus » |
| 28,3–32,5 | PiP bleu clair | liste de tâches (postplan, Dark Mode Dashboard Polish, Disk and RAM check / Done), « Working / Add Expiring Draft Share Links » + « Waiting 18s » ; maquette téléphone T3 Code (statuts Working/Approval) | « et toutes tes conversations sont regroupées par état. / Donc tu vois directement toutes celles qui ont besoin de toi sans avoir à cliquer partout. » |
| 32,5–39,0 | **Plein cadre** | créateur | « C'est vraiment l'avenir du travail qui a été pensé pour les développeurs qui utilisent l'IA sans qu'ils se bloquent dans un fournisseur. » |
| 39,0–45,6 | PiP bleu clair | laptop sombre (gauche) + téléphone (droite) reliés par une pilule bleue « Tunnel » avec point animé ; maquette « Environments » (BeeBox, Moonbase Terminal, Kernel Cabin, toggles bleus) | « elle est disponible sur ton PC et ton téléphone / et tu peux faire un tunnel entre les deux. / Tu peux aussi connecter des services à T3 pour orchestrer des agents entre tes différentes machines. » |
| 45,6–48,1 | PiP bleu roi `#1838C3` | gros plan téléphone : chat T3 Code blanc, messages en français, champ « Lance les tests de l'API. » | « Et avec l'application téléphone, tu peux orchestrer depuis n'importe où. » (« orchestrer » en pêche `#FFD3A8`) |
| 48,1–49,7 | **Plein cadre** | créateur | « Et dernier point de dingue, c'est T3 Code, il fait tourner directement Claude Code, Antigravity, Codex… » |
| 49,7–55,4 | PiP sombre | liste de harness (Claude, OpenCode, Codex, Grok Build, Muse Code, Antigravity) avec lignes focus bleues et coche ; le curseur change la sélection ; carré T3 grand avec rayons vers les icônes | « et toutes tes harness, pareil OpenCode, peu importe, directement, et ils communiquent entre eux. » |
| 55,4–58,5 | **Plein cadre** | créateur | « Du coup, t'as tout ton setup, tes skills, tes MCP, toute ta config, toutes tes règles. » |
| 58,5–62,0 | PiP bleu roi | 3 bulles de conversation blanches inclinées convergent vers l'icône T3 noire ; carré T3 géant (~160 px) | « Tu peux même emporter les conversations que t'as eues dans toutes tes harness directement dans T3. » |
| 62,0–63,2 | **Plein cadre** | créateur | « Et du coup, ça va être le pied, parce que je peux faire bosser Claude Code, Codex et Antigravity sur un même projet… » |
| 63,2–66,0 | PiP clair | carte noire arrondie « 4 subagents » (émojis/avatars + pastille bleue) ; liste « Lineage · 4 running » | « …ou changer un peu comme je veux. » |
| 66,0–70,1 | **Plein cadre** | créateur | « Si tu utilises déjà Claude Code, Codex, Antigravity, pareil, peu importe, je t'invite à essayer T3 Code pour regrouper tout ça en un seul endroit. » |
| 70,1–72,8 | PiP crème | 3 icônes alignées + titre « T3 Code » 64 px 900 + carré T3 + sous-titre « t3.codes » | « en un seul endroit. » |
| 72,8–75,13 | **Plein cadre** | créateur, fondu de fin | « En attendant, c'était Nicolas, je fais une vidéo par jour, abonne-toi et à demain. » |

### Palette
5 fonds de chapitre : crème `#F5F3ED`, sombre `#121212`, gris froid `#E9EAED`, bleu clair `#DCE8F7`, bleu roi `#1838C3` (+ retour crème). Encre `#0F0F0F` (blanc sur sombre/bleu), gris mots futurs `#7C7C7C` / `#B9B9B9`, orange-rouge `#C63A18` (`#BE3311`), surlignage rouge vif `#E0391E`, pêche `#FFD3A8` sur bleu roi. PiP : bord `#D9D9D9`.

### Typographie
Captions sans extra-bold (Inter ExtraBold / Manrope ExtraBold) 46–50 px, poids 800–900, tracking négatif ; groupes de 2–4 mots ; mots dits noirs (blancs sur sombre), mots à venir gris, mot-clé orange-rouge (ou pêche sur bleu roi) ; parfois mot blanc sur rectangle rouge. Plein cadre : blanc 800 avec ombre portée marquée (`0 2px 6px rgba(0,0,0,0.25)`). Maquettes : titres 26–34 px gras, UI 18–24 px medium, logos carrés arrondis noirs 100–130 px.

### Maquettes et composants
Cartes d'apps inclinées ; fenêtre T3 Code ; schéma « abonnements → T3 » ; menu « Open a surface » ; panneaux git / Issues / PR ; Worktree / Lineage ; listes de tâches ; maquette téléphone ; laptop + Tunnel + Environments ; téléphone chat ; liste de harness ; bulles de conversation ; carte « 4 subagents ». Toutes sont reconstruisibles en HTML/CSS/SVG ; ne pas capturer les maquettes miniatures floues de la référence (texte 6–12 px illisible) : recréer net.

### Motion et transitions
28 plans rea (21,6 coupes/min), en réalité ~8 bascules plein cadre + nombreux changements de maquettes dans la même prise. Le PiP continue de jouer pendant les changements de maquettes ; bascule plein cadre pour les respirations (2–4 s). Fond qui change par chapitre (cut). Apparitions de cartes par slide/scale, traits qui se tracent, curseur, coches, lignes focus.

### Audio (rea)
RMS −16,9 dBFS, crête −2,0 dBFS, silence faible. Voix masculine grave (f0 113,7 Hz), français rapide, énergie constante. Musique non détectée proprement (4,7 % du temps) : ne pas inventer de BPM, prévoir un lit discret ou aucun. 37 SFX : other ×29, click ×5, whoosh ×2, pop ×1 ; exemples 0,09 / 0,69 / 1,26 / 2,94 / 8,5 / 9,76 / 11,76 … 70,34 s. 42 sous-titres OCR (médiane 2 mots), 325 cues.

> **Verdict rea erroné** : « 60 % 3D + 36 % IA ». Réalité : **tournage réel (webcam/téléphone) + maquettes UI animées + sous-titres**, zéro 3D, zéro IA générative. Production réelle : V1 facecam + motion design UI.

### Packaging et CTA
Pas de CTA commentaire : appel à l'essai (« je t'invite à essayer T3 Code »), signature « c'était Nicolas, je fais une vidéo par jour, abonne-toi et à demain ». Preuves : open source, gratuit, contributeurs, t3.codes. Structure : hook « j'ai arrêté X » → démo par bénéfices (abonnements, surfaces, git/PR, worktrees, conversations, tunnel, harness, subagents) → conclusion.

### Règles de reproduction
- Deux dispositions à alterner : PiP bas (x 88–596, y 848–1244, rayon 28, bord `#D9D9D9`) + maquette haute (x 84–612, y 80–820) + caption centrale y≈735–790 ; plein cadre pour les respirations.
- Fond uni par chapitre (aucune texture) ; couleur du chapitre = couleur du fond, mots-clés orange-rouge (ou pêche sur bleu roi).
- Caption 46–50 px 800–900, groupes de 2–4 mots, mots dits noirs, mots à venir gris.
- Maquettes recréées en HTML/CSS (texte net) ; bascule plein cadre toutes les 15–25 s.
- SFX discrets (clics, whoosh), voix grave naturelle, pas de musique affirmée.

### Écarts et incertitudes
Transcription : « Cloud Code » → Claude Code ; « tes trois » → T3 Code ; « à 10 » → à T3 ; « harnesses » ; « l'envers de mon travail » probablement « l'avenir du travail » ; « ce qui m'a fait » vs « ce qui m'a vraiment fait » (SRT). Durée 75,13 s. Musique réelle à vérifier à l'écoute (non détectée par rea).

---

## 4.4 Download 4 — Vercel vs Cloudflare (44,10 s)

**Famille** : V2 « papier quadrillé + cartes UI + mascotte line-art » · **Id** : `download-4` · **Source** : `Download 4.mp4` · **Notes** : `notes/download-4.md` · **Exemple complet livré** : `remotion/src/scenes/Download4.tsx` et `hyperframes/` (voir §5 et §6).

### Concept et script nettoyé
Comparatif **Vercel vs Cloudflare** pour lancer un projet. Hook : si ton site tourne sur Vercel, la facture peut exploser (carte Cara virale, 650 000 utilisateurs, facture 96 280 $). Explication : chez Vercel, le gratuit c'est pour les projets persos ; dès que tu vends, c'est 20 $/mois et chaque visite se paye. Cloudflare : gratuit bien plus longtemps (100 000 visites/jour, images et pages fixes illimitées, pas de facture surprise), une seule plateforme pour site + fichiers + base de données (pas 5 comptes à relier), et des skills Cloudflare pour Claude qui mettent ton projet en ligne gratuitement en deux minutes. Conclusion : Vercel c'est très bien fait, mais pour lancer ton projet prends Cloudflare. CTA : « Commente CLOUDFLARE ».

> Si t'as mis ton site sur Vercel, fais gaffe. Le jour où il marche, ça peut te coûter une fortune. En 2024, une appli Cara devient virale en une semaine. Résultat : une facture Vercel à 96 280 $. Pourquoi ? Chez Vercel, le gratuit c'est que pour les projets persos. Dès que tu vends quelque chose, tu passes à 20 $ par mois. Et au-delà, chaque visite se paye. Plus ça grimpe, plus c'est cher. Cloudflare, c'est aussi simple que gratuit pour beaucoup plus longtemps. 100 000 visites par jour, gratuites. Tes images, tes pages fixes, c'est illimité. Et en gratuit, pas de facture surprise. Ton site, tes fichiers, ta base de données, sur une seule plateforme gratuite. Pas 5 comptes à relier. Cloudflare a sorti des skills pour Claude. « Mets mon projet en ligne, avec une base de données. » Et le site est sur Internet gratuitement, en deux minutes. Vercel, c'est très bien fait, mais pour lancer ton projet, prends Cloudflare. Fais-moi confiance. Commente CLOUDFLARE et je t'envoie le prompt pour mettre en ligne ton premier projet. À bientôt !

> Remarque : le SRT dit « une facture Vercel à 96 000 $ » ; l'écran et les cartes affichent **96 280 $**.

### Storyboard horodaté
| Temps | Fond / scène | Visuel | Caption |
|---|---|---|---|
| 0,00–3,30 | papier quadrillé clair | mascotte géante centre (0–0,75 s) puis rétrécit vers le coin bas-gauche (0,6–1,0 s, taille finale 103×121 à x 50, y 868) ; logo Vercel géant (y≈300, scale 1,1→1) ; 6 curseurs flèches noirs orbitent (2,0–2,8 s) ; carte « Facture » (icône reçu) + compteur 439 $ → 9 999 $ (2,4–3,25 s) | « Si t'as mis ton site sur Vercel » (boîte « Vercel ») « fais gaffe. » (serif) « Le jour où il marche, ça peut te coûter une fortune. » (boîte « fortune. ») |
| 3,15–8,45 | fondu vers papier sombre `#0E0F12` (dissolve 0,3 s) | badge « 2024 » (x 84–176, y 323–366) ; carte sombre « Cara / Utilisateurs » (x 84–600, y 375–600) : compteur 40 000 → 160 000 → 650 000 + courbe bleue tracée + pilule « En 1 semaine » ; carte blanche « Facture Vercel » (x 84–600, y 617–770) : compteur 0 → 15 435 → 96 280 $ + tampon « En 1 semaine » ; mascotte blanche en bas ; mention « Facture réelle d'un projet devenu viral en une semaine. » | « En 2024, une appli Cara devient virale en une semaine. » (boîtes « En », « 2024, », « Cara », « semaine. ») « Résultat : une facture Vercel à 96 000 $. » |
| 8,20–13,00 | papier clair | grand « Pourquoi ? » serif 110 px (« Pourquoi » bleu italique, « ? » noir) apparaît 8,3–8,9 s puis blur ; carte « Gratuit » (x 84–338, y 340–495) avec triangle Vercel + chip « Perso » ; carte « Pro » (x 364–614) « 20$ / mois » glisse depuis la droite | « Pourquoi ? Chez Vercel, le gratuit c'est que pour les projets persos. » (boîtes « Pourquoi », « ? », « Chez », « Vercel, », « gratuit » ; serif « persos. ») puis « Dès que tu vends quelque chose, tu passes à 20$ par mois. » (boîte « 20$ ») |
| 12,95–15,60 | papier clair | cartes Gratuit et Pro conservées en haut ; grande carte « Ta facture » (x 84–616, y 535–812) avec 8 barres verticales arrondies hachurées (contour noir 3 px) qui montent en cascade + pilule noire « ça grimpe » | « Et au-delà, chaque visite se paye. Plus ça grimpe. » (boîte « chaque », serif « grimpe. ») |
| 15,40–24,00 | papier clair | logo Cloudflare (tuile blanche 112×112 + mot « Cloudflare » 64 px) et pilule « Gratuit bien plus longtemps » (texte + « longtemps » serif) ; grande carte « 100 000 visites par jour, gratuites » (x 90–620, y 485–620) ; chips « Tes images » + badge « ∞ Illimité » (20,3–20,8 s), « Tes pages fixes » + « ∞ Illimité » (21,1–21,5 s) ; carte « Facture 0$ » + pilule noire « Pas de surprise » (x 360–612, y 690–786) ; sortie blur 23,2–23,5 s | « Cloudflare. C'est aussi simple que gratuit pour beaucoup plus longtemps. » (serif « simple ») « 100 000 visites par jour, gratuites. Tes images, tes pages fixes, c'est illimité. Et en gratuit, pas de facture surprise. » |
| 23,70–29,00 | papier clair | en-tête Cloudflare compact (icône 48 + « Cloudflare » 36 px) ; 3 chips empilées glissant depuis la gauche : « Ton site » (globe), « Ta base de données » (base), « Tes fichiers » (fichier) ; badge « 1 SEULE PLATEFORME » (bord bleu 3 px, radius 12) pop à 27,2 s ; carte « Ailleurs : 5 comptes » (x 88–620, y 675–800) avec 5 avatars gris + barre noire qui se remplit, « 5 comptes » barré puis « 1 compte » bleu à 28,1 s | « Ton site, tes fichiers, ta base de données, sur une seule plateforme gratuite. » (boîtes « site, », « fichiers, », « données, », « seule » ; serif « gratuite. ») « Pas 5 comptes à relier. » (boîte « 5 ») |
| 28,90–36,80 | papier clair | carte « Claude » (étoile orange + « Claude », x 90–620, y 328–545) avec chips « Skills Cloudflare » puis « ✓ Installés » ; la carte se réduit à 150 px de haut (31,95 s) ; frappe du prompt « Mets mon projet en ligne, avec une base de données. » (32,4–34,0 s) ; carte « Claude crée tout » (y 545–759) : 3 lignes à coche « Ton site », « Ta base de données », « En ligne » + chip `ton-site.workers.dev` + pastille « 0$ » inclinée | « Cloudflare a sorti des skills pour Claude. » (boîte « skills ») « Mets mon projet en ligne, avec une base de données… » (boîte « données… ») « et le site est sur Internet gratuitement. en deux minutes. » (boîte « gratuitement. ») |
| 36,60–41,00 | papier clair | carte Vercel (x 90–345, y 330–598) « Très bien fait » ; carte Cloudflare (x 364–619) « Sans stresser » en bleu ; cadre bleu 3 px autour de la carte Cloudflare (38,4 s) ; pilule « Prends Cloudflare » centrée y≈660 ; curseur pointant la carte Cloudflare | « Vercel, c'est très bien fait, mais pour lancer ton projet, prends Cloudflare, fais-moi confiance. » (boîte « fait, », « Cloudflare, » ; serif « confiance. ») |
| 40,20–44,10 | dégradé blanc → `#C7DAFC` sur la grille | la mascotte quitte le coin et vient au centre bas (~260×300, y 708–930) ; « Comment » (66 px 700) ; boîte « CLOUDFLARE » (76 px 700 bleu, fond `#EAF2FF`, bord 3 px, radius 22) ; carte blanche « Le prompt » (étoile Claude + titre + sous-titre « Mettre en ligne ton premier projet ») ; « À bientôt ! » en haut (« À » gris, « bientôt ! » serif italique bleu) | « Fais-moi confiance. pour mettre en ligne ton premier projet, » |

### Palette
Blanc `#FFFFFF`, grille `#DDDDDD` (maille 48 px, trait 1,5 px) ; plan sombre `#0E0F12`, grille `#1C1D20` ; dégradé CTA bas `#C7DAFC` (transition vers y≈650), grille `#D5E0F5`. Cartes blanches rayon 20, ombre `0 12px 40px rgba(16,24,40,0.10)`, padding 22–28. Encre `#0B0C0E`, gris `#8E9094` / `#9A9A9A`, gris clair sur sombre `#6F757E`. Bleu accent `#3283FE`, boîte `#EEF5FF`, CTA `#EAF2FF`. Logos : Cloudflare dégradé `#FAAE3C → #F48120`, Claude `#D97757`, Vercel noir. Coche `#2F80FF`.

### Typographie
Captions Inter/Manrope 700, 44 px, centrées y≈170, tracking −0,02 em, 1–2 lignes ; mots dits gris `#9A9A9A`, mot courant noir (blanc sur sombre) ; **boîte** : fond `#EEF5FF`, bord 2 px `#3283FE`, radius 10, padding 1–9 px (2e ligne 3 px), texte noir 700 ; **serif** : Playfair Display italique 700, bleu `#3283FE`, ~1,06 em, sans boîte. Grand « Pourquoi ? » : 110 px serif. CTA : « Comment » 66 px 700, « CLOUDFLARE » 76 px 700. UI : titres 30–34 px 700–800, chiffres 40–62 px 800 tabulaires, labels 22–24 px 500–600 gris, URL en mono 20 px.

### Maquettes et composants
Mascotte line-art (SVG, 103×121 en coin, 260×310 en intro, 260×300 au CTA ; blanche sur fond sombre) ; logos Vercel / Cloudflare / Claude ; cartes facture, compteurs, courbe sparkline, barres hachurées, cartes Gratuit/Pro, pilules, tampon incliné, chips d'icônes, badge « 1 SEULE PLATEFORME », carte « 5 comptes » avec avatars et barre, carte Claude avec prompt tapé + coches, cartes comparatif A/B + cadre bleu + curseur, CTA avec boîte mot-clic + carte « Le prompt ».

### Motion et transitions
3 plans rea (2,7 coupes/min) : dissolves 0,3 s à 3,17–3,47 s et 8,17–8,47 s ; sorties de cartes en blur/fondu (0,25–0,3 s, y −12 px) ; entrées ressort/opacity y +20–30 px ; 0 % des coupes sur beat ; mascotte intro scale/position 0,6–1,0 s ; compteurs 0,6–1,0 s à paliers ; barres en cascade (stagger 0,06–0,08 s) ; frappe 52 caractères en 1,6 s, curseur clignotant.

### Audio (rea)
6 SFX : click ×5 (3,92 / 4,61 / 5,03 / 41,58 / 42,02 s), pop ×1 (8,55 s) ; discret. RMS −16,9 dBFS, crête −2,3 dBFS. Musique : **129,2 BPM, Fa majeur**, beat_strength 0,08, segment 0–43,43 s, coupée net à la fin (stock non identifié). Voix française claire, débit rapide, f0 médiane 175 Hz ; rea : TTS 64 % / humain 27 % (à confirmer). 22 sous-titres OCR (médiane 3 mots), 132 cues. Production : **code 100 %** (confiance 0,90) — verdict fiable.

### Packaging et CTA
Titre implicite : « Ton site sur Vercel peut te coûter une fortune ». Chiffres héros : 439 $ → 9 999 $ au hook, 650 000 utilisateurs, 96 280 $, 20 $/mois, 100 000 visites/jour, 0 $, 5 comptes → 1 compte, 2 minutes. CTA final : « Comment CLOUDFLARE » + promesse du prompt ; signature « À bientôt ! ».

### Règles de reproduction
- 720×1280, grille 48 px, cartes blanches rayon 20, un seul bleu accent, mascotte line-art toujours présente en bas à gauche (sauf CTA où elle est centrée).
- Caption en haut y≈170 : 44 px 700, boîtes bleues pour ~1 mot sur 8 (noms propres, chiffres, promesses), serif italique bleu pour les mots de connivence (« gaffe. », « persos. », « grimpe. », « gratuite. », « confiance. », « bientôt ! »).
- Une idée = une carte ; les cartes s'empilent sans coupe brutale ; sortie blur ; dissolve 0,3 s entre plans clair/sombre/clair.
- 6 SFX discrets suffisent (clics sur étapes, pop sur le « Pourquoi ? »).
- Musique ~129 BPM, mix −17 dBFS, voix dominante.

### Écarts et incertitudes
- Le SRT dit « 96 000 $ » ; l'écran affiche 96 280 $ (utiliser 96 280).
- Le SRT de whisper écrit « Versel » → Vercel ; corriger.
- Le mot « une facture Vercel à 96 000 $. » est OCR ; la voix réelle peut dire « 96 280 $ » (écouter la vidéo pour trancher).
- La mascotte SVG du kit est une approximation géométrique du portrait line-art : remplacer par le SVG original du créateur pour une fidélité au pixel.
- La musique (129,2 BPM, Fa majeur) n'est pas identifiée : utiliser un équivalent libre de même tempo/tonalité.
- Le texte « Pourquoi ? » et certains libellés de cartes (ex. « Facture réelle d'un projet devenu viral en une semaine. ») sont issus de l'OCR : vérifier la formulation exacte.

---

## 4.5 Download 5 — 10 dépôts GitHub pour monter ses vidéos (51,20 s)

**Famille** : V1 « face caméra + overlays » (déclinaison noir + bleu électrique) · **Id** : `download-5` · **Source** : `Download 5.mp4` · **Notes** : `notes/download-5.md`.

### Concept et script nettoyé
Dix dépôts GitHub gratuits pour monter ses vidéos avec Claude Code, du rush brut à la 3D : **FFmpeg** (coupe les blancs, recolle les reprises), **Whisper** (transcrit la voix mot pour mot en local), **HyperFrames** (transforme une page web écrite par Claude en vidéo), **GSAP** (anime au rythme de la voix) et **rough.js** (dessine à la main), **claude-video** (donne des yeux), **earshot** (vérifie que chaque bruitage tombe pile sur l'image), **RMBG** (détoure pour passer derrière un titre), **three.js + Blender** (3D pilotée par Claude Code). CTA commentaire « MONTAGE ».

> Voici les 10 dépôts GitHub gratuits pour monter tes vidéos avec Claude Code, du rush brut jusqu'à la 3D. Tu peux tous les installer aujourd'hui, et le plus utile n'est pas celui qui fait le montage de ta vidéo. D'abord il faut couper ton rush : FFmpeg enlève les blancs et il recolle tes reprises. Mais pour caler les sous-titres, Claude doit savoir quand tu dis chaque mot. Donc il y a Whisper, qui va venir transcrire ta voix, mot pour mot, sur ton ordinateur. Ensuite, il y a le moteur HyperFrames, qui permet de faire le montage : Claude écrit ta vidéo comme une page web, HyperFrames la transforme en vidéo. Ensuite, GSAP anime chaque texte au rythme de ta voix, et rough.js dessine tes schémas à la main. D'ailleurs, tu peux commenter MONTAGE et je t'envoie la liste des 10 dépôts GitHub avec le guide. Sauf que Claude ne voit pas ce qu'il monte : claude-video lui donne des yeux. Il regarde une vidéo image par image, et c'est le plus utile des 10. Et earshot lui donne des oreilles : il vérifie que chaque bruitage tombe pile sur l'image. RMBG te détoure pour passer un titre derrière toi, et pour la 3D, three.js et Blender, pilotés par Claude Code. 10 outils gratuits et un seul moteur, Claude. Donc n'oublie pas de commenter MONTAGE et je t'envoie la liste avec le guide.

### Storyboard horodaté
| Temps | Chapitre (en-tête) | Overlay / scène | Caption |
|---|---|---|---|
| 0–3 s | « 10 dépôts **[gratuits]** » | grille 5×2 d'icônes d'outils (FFmpeg, Whisper, HyperFrames, GSAP, rough.js / claude-video, earshot, rembg, three.js, Blender) ; mascotte Claude orange « Claude Code » ; carte « Rush brut » (vidéo verticale N&B du créateur, badge REC) glisse à 2,5 s | « les / gratuits / avec » |
| 3–6 s | « 10 dépôts gratuits » | maquette téléphone verticale (créateur + 3D filaire), puis téléphone en perspective avec vidéo du créateur dedans, label « 10 outils », anneaux lumineux au sol, mascotte Claude | « 3D » / « installer » |
| 6–8,6 | — | **PLEIN CADRE créateur** (gros plan épaules/tête, fond atelier bleu, micro sur pied) | « plus » / « qui fait » / « vidéo » |
| 8,6–12,6 | « Couper **[FFmpeg]** » | icône FFmpeg centrée ; bande de 5 clips arrondis (bleus/gris) sur timeline ; ciseaux coupent un clip puis ripple delete ; légende « FFmpeg enlève les blancs et recolle les reprises » | « ton » / « FFmpeg » / « et » / « reprises » |
| 12,6–15,4 | « Caler **[chaque mot]** » | capture calendrier/emploi du temps grille blanche avec blocs, puis cercle de chargement qui tourne | « quand » / « mot » |
| 15,4–18,7 | « Transcrire **[Whisper]** » | icône Whisper ; waveform blanche animée ; mots qui s'affichent un par un ; carte « 100 % en local » avec cadenas (bleu nuit, bord bleu) | « quand / tu / viens / mot » |
| 18,7–24,6 | « Le moteur **[HyperFrames]** » | icône HyperFrames ; page web encodée (`<title>claude-video</title>`, `<meta name=…>`, « 10 outils grat… ») dans un cadre vertical, bascule 2D → perspective 3D | « a / qui / Claude / comme / HyperFrames / vidéo » |
| 24,6–29,4 | « Animer **[GSAP + rough.js]** » | icône GSAP verte + maquette de page web blanche « Claude Code » qui se compose ; icône rough.js (stylo) ; schéma dessiné à la main au trait blanc (cadre + flèche) sur fond noir | « GSAP / au / rough.js / dessine / main » |
| 29,4–32,8 | « La liste **[dans tes DM]** » | CTA intermédiaire : « Commente » + pilule bleue « MONTAGE » (pop + éclaircissement) ; carte GitHub « 10 dépôts GitHub » (ligne « FFmpeg, Whisper, HyperFrames, GSAP… », pastille « + le guide ») | « la main » |
| 32,8–34,1 | — | **PLEIN CADRE** (respiration) | « ne voit » |
| 34,1–38,1 | « Des yeux **[claude-video]** » | icône œil ; anneau de vignettes de films tournant autour d'une carte « claude-video » ; mascotte Claude orange au-dessus ; puces « 20 images » / « 30 s » ; badge « Le plus utile des 10 » | « claude-video / regarde » |
| 38,1–41,9 | « Des oreilles **[earshot]** » | icône earshot ; maquette de logiciel de montage (timeline multicolore : Video, B-roll, Bruitages), waveform + bruitages bleus ; badge « 0 image d'écart » | « earshot / bruitage / sur » |
| 41,9–44,1 | « Détourer **[rembg]** » | carte verticale : créateur détouré, le mot « TITRE » blanc géant apparaît **derrière** lui | « rembg / derrière toi / titre » |
| 44,1–46,6 | « La 3D **[three.js + Blender]** » | mascotte Claude orange 3D (cube à pattes) sur socle à anneaux ; icônes three.js et Blender ; badge « piloté par Claude Code » | « Blender / Code » |
| 46,6–48,5 | — | **PLEIN CADRE** (sourire) | « et un » |
| 48,5–51,2 | « La liste **[dans tes DM]** » | CTA final : « Commente » / « MONTAGE » (pilule bleue) ; grille des 10 icônes ; carte commentaire (avatar « Baptiste Simard », champ) ; PiP | « Code » |

### Palette
Fond `#050608` → `#0A0C10`, halo bleu nuit `#0F2A5C` → `#123C8C` en haut à droite/derrière l'overlay, fin quadrillage de points. Bleu accent `#2E7CF6` / `#3B8BFF`, bleu clair texte `#7FB6FF`, blanc `#FFFFFF`, gris `#8E97A6`, orange Claude `#D97757` (mascotte), FFmpeg vert `#3CB44A`, Blender orange `#F5792A`, three.js gris `#9AA0A6`. PiP bord bleu 2–3 px + glow.

### Typographie
Sans (Inter/Manrope/Helvetica-like) : label de chapitre 24–28 px 800 (mot-clé dans pilule bleue `#2E7CF6`, texte blanc), sous-titres 36–40 px 800 blancs centrés y≈770–800, titres de cartes 26–34 px 700, mono pour lignes de code/terminal (`cat > skill.md`, `npx …`). Mascotte Claude orange.

### Maquettes et composants
Grille d'icônes d'outils (tuiles noires ~100–110 px, bord fin, logo + nom) ; carte « Rush brut » ; téléphone/3D filaire ; icônes FFmpeg, Whisper, HyperFrames, GSAP, rough.js, claude-video, earshot, rembg, three.js, Blender ; waveform ; carte « 100 % en local » ; page web encodée en perspective ; schéma trait blanc ; pilule CTA « MONTAGE » ; carte GitHub « 10 dépôts » ; anneau de vignettes ; timeline multicolore ; carte détourage avec titre derrière ; mascotte Claude 3D ; grille finale des 10 icônes + carte commentaire.

### Motion et transitions
15 plans rea (16,4 coupes/min, plan max 10,3 s) ; bascules plein cadre à 6–8,6 s, 32,8–34,1 s, 46,6–48,5 s ; transitions : cut ×6, jump ×4, blur ×3, wipe ×1. Entrées de composants en cut/pop/slide/reveal ; icônes qui pop ; timeline qui se remplit ; curseur. 53 sous-titres OCR (46 lignes, médiane 2 mots, 23 monolignes) ; anim_in : cut ×31, fade ×4, pop ×6, slide ×4, reveal ×4 ; 23 SFX sur texte.

### Audio (rea)
26 SFX : click ×13, pop ×6, whoosh ×3, ding ×2, other ×2 ; 23 sur entrée de texte, 0 sur coupe. RMS −17,6 dBFS, crête −3,0 dBFS. Voix : **non détectée par rea** (faux : voix off continue très rapide) ; musique **non détectée** (bed discret probable, à choisir ~130 BPM). 234 cues.

> **Verdict rea erroné** : « 68 % 3D + 32 % IA ». Réalité : **tournage du créateur (PiP + plein cadre) + motion design HTML/SVG/CSS** ; un seul élément 3D stylisé (mascotte cube et téléphone en perspective). Production réelle : V1.

### Packaging et CTA
Titre implicite : « 10 dépôts GitHub gratuits pour monter tes vidéos ». Numérotation implicite par chapitres-outils ; **CTA intermédiaire** au milieu (29,4 s) et **CTA final** (48,5 s) : « Commente MONTAGE » + carte GitHub « + le guide » + carte commentaire. Respiration créateur plein cadre aux moments de transition.

### Règles de reproduction
- 720×1280 : zone overlay x 60–660, y 210–830 sur fond noir + halo bleu ; PiP créateur x 40–670, y 925–1240 (rayon 24, bord bleu 2–3 px + glow) ; caption blanche 800 36–40 px à y≈775 ; label de chapitre en haut à gauche avec mot-clé en pilule bleue.
- Rythme très rapide : un outil par 3–4 s, icône centrée + schéma/maquette animé.
- Mascotte Claude orange en apparitions ponctuelles.
- SFX clics/pops sur chaque apparition ; 3 bascules plein cadre max.
- Maquettes reconstruites en HTML/CSS/SVG.

### Écarts et incertitudes
Transcription : « Cloudcode » → Claude Code ; « FFM PEG » → FFmpeg ; « des JZAP » → GSAP ; « Raw.js » → rough.js ; « Cloud vidéo » → claude-video ; « Airshot » → earshot ; « RMBG » OK ; « 3JS » → three.js ; « chaque test » → chaque texte ; « reprises » = reprises (faux départs). Le nom de l'avatar de commentaire (« Baptiste Simard ») vient de l'OCR, à vérifier. La durée de 51,2 s et les bornes de plans viennent de rea/ffprobe (fiables).

---

## 4.6 Download 6 — Équipe d'agents IA SEO (55,23 s)

**Famille** : V6 « canvas de workflow n8n animé » · **Id** : `download-6` · **Source** : `Download 6.mp4` · **Notes** : `notes/download-6.md`.

### Concept et script nettoyé
Automatisation SEO multi-agents (style n8n) : à 2 h du matin, un **agent de recherche** scanne les concurrents de la ville (sites, avis Google, fiches Maps), les compare au site page par page et trouve 6 recherches sans page dédiée ; l'**agent stratégie** regarde le volume de chaque recherche et choisit la meilleure ; l'**agent rédacteur** écrit 7 pages avec les vraies infos, le ton de la marque, les villes et la FAQ ; l'**agent correcteur** vérifie selon les bonnes pratiques Google et ChatGPT, trouve deux corrections, renvoie au rédacteur qui corrige ; la **publication** met la page en ligne et met à jour une ancienne page ; quand quelqu'un demande à Google ou ChatGPT qui appeler, l'entreprise est dans la réponse. « À 7 h, tout est fait, et ce soir à 2 h, ça recommence. » CTA : « commente le mot SEO et je te l'envoie ».

> À 2 h du matin, mon agent de recherche scanne tous les concurrents de ma ville : il lit leurs sites, leurs avis Google et leurs fiches Maps. Ensuite, il les compare à mon site page par page. Il trouve 6 recherches sur lesquelles ils apparaissent et pour lesquelles je n'ai aucune page. Mon agent stratégie regarde combien de personnes font chacune de ces recherches et choisit la meilleure. Mon agent rédacteur écrit 7 pages avec les vraies infos de mon entreprise et le ton de ma marque. Il ajoute les villes où je travaille et les réponses aux questions que mes clients me posent. Ensuite, mon agent correcteur la vérifie par rapport aux bonnes pratiques de Google et ChatGPT. Il trouve deux choses à corriger, donc il renvoie la page au rédacteur. Le rédacteur les corrige et, cette fois, elle passe. Mon agent de publication met la page en ligne sur mon site. Ensuite, il revient sur une ancienne page et la met à jour avec de nouvelles infos. Du coup, quand quelqu'un demande à Google ou à ChatGPT qui appeler, mon entreprise est dans la réponse. À 7 h, tout est fait, et ce soir, à 2 h, ça recommence. Si tu veux tester cette automatisation toi-même, commente le mot SEO et je te l'envoie.

> Corrections whisper : « il y leur site » → « il lit leurs sites » ; « fishmaps » → fiches Maps ; « 6 recherches » ; « écrit 7 pages » ; « cette fois, elle passe » ; « qui appelait » → qui appeler ; « chat GPT » → ChatGPT.

### Storyboard horodaté
| Temps | Zoom / nœud actif | Contenu | Caption (étiquette blanche) |
|---|---|---|---|
| 0–3 s | plan large → zoom « Agent de recherche » (bord rouge, coche verte, horloge 02:03) | canvas n8n plein (nœuds reliés), liens vers Lamba, Avisto Google, Fiches Maps | « À 2h du » / « de recherche scanne » / « tous les concurrents » |
| 3–6 s | zoom « Agent de recherche » → « Il lit leurs sites » (02:16–02:23) | nœuds « Sites », « Avis Google », « Fiches Maps » | « leurs avis Google » / « et leurs fiches Maps » |
| 6–9 s | dézoom plan large | curseur passe sur le nœud « Comparer » | « Ensuite, il les compare » / « à mon site » |
| 9–12 s | zoom « Comparer » | « site » + « 6 recherches que je ne référence pas » → « nouvelles pages » | « Il trouve six recherches » / « sur lesquelles ils apparaissent » / « je n'ai aucune page. » |
| 12–16 s | zoom « Agent stratégie » (bord rouge) | champs « Recherche / mois », « Concurrence », « Monétisation » | « Mon agent stratégie » / « regarde combien de personnes » / « font chacune » / « de ces recherches » |
| 16–19 s | suite → zoom « Agent rédacteur » | branches « Mots-clés », « Ma voix », « Mes villes », « FAQ » | « et choisit la meilleure. » / « Mon agent rédacteur » / « écrit cette page » / « de mon entreprise » |
| 19–24 s | zoom « Agent rédacteur » | nœuds « Mots-clés », « Ma voix », « Mes villes », « FAQ » | « et le ton de ma marque. » / « Il ajoute les villes » / « où je travaille » / « aux questions » |
| 24–29 s | document « Rédige la page sur votre métier de la ville » → zoom « Agent correcteur » (coche verte, « Vérifie la page ») | « Bonnes pratiques » relié à Google et ChatGPT | « que mes clients me posent. » / « Ensuite, mon agent correcteur » / « la vérifie par rapport » / « aux bonnes pratiques » / « de Google et ChatGPT. » |
| 29–32 s | zoom « Agent correcteur » | « 2 choses à corriger » → « Corriger le titre », « Ajouter une ville », « Ajouter une section FAQ » | « Il trouve deux choses » / « à corriger » / « donc il renvoie la page » |
| 32–35 s | retour « Agent rédacteur » | le correcteur revient avec une coche verte | « au rédacteur. » / « Le rédacteur les corrige » / « et cette fois, elle passe. » |
| 35–40 s | zoom « Publication » (icône crayon, « Met la page en ligne ») | nœuds « En ligne sur mon site », « Ancienne page », « Mise à jour » | « Mon agent de publication » / « met la page en ligne » / « sur mon site. » / « Ensuite, il revient » / « sur une ancienne page » / « avec de nouvelles infos. » |
| 40–45 s | nœud central « Question à un LLM / demande » (bulle) | relié à Google, ChatGPT, « Mon entreprise » (logo) ; badges « Ils l'ont recommandée », « Online est dans la réponse » | « Du coup, quand quelqu'un demande » / « à Google ou à ChatGPT » / « qui appeler, mon entreprise est » / « dans la réponse. » |
| 45–49 s | zoom « Recommandation » | horloge 07:01 → 07:05 (badge jaune) ; panneau « ✓ Tout est fait à 07:00 » ; plan large du workflow (48–49 s) | « À 7h, tout est fait » / « et ce soir, à 2h, » / « ça recommence. » |
| 49–55,23 | CTA | carte commentaire style n8n (fond gris `#2A2D31`, « Tu veux cette automatisation ? », champ « 💬 Ajouter un commentaire… » + bouton rouge « Publier ») ; « SEO » tapé ; texte « et je te l'envoie tout le système ⬇ » | « Si tu veux tester » / « cette automatisation » / « le mot SEO » / « et je te l'envoie. » |

### Palette
Fond brun noir `#100F10` / `#0A0908`, halo bordeaux sombre en bas (`#2A0F10`). Canvas bleu nuit `#141C30` / `#141C3A`–`#18224A`, grille de points. Nœuds `#1E2748`, bord `#32407A`, texte `#EEF1F8`, sous-titre `#98A2C0`. Nœud actif : bord `#E8395A` / `#F04E6E` + glow + coche `#2ECC71`. Liens verts `#3EB963` / `#3DDC84`, jaunes `#F0B429` / `#F5C542`. Accents : rose-rouge `#E8395A` (en-tête, mots), jaune `#F5C518` (badge 07:01), vert `#2ECC71`, bleu `#3B82F6`. Étiquette de sous-titre blanche `#FFFFFF`, texte `#0B0B0C`.

### Typographie
En-tête : sans condensed/black 900, 24–28 px (« VOLE MON ÉQUIPÉ D'**AGENTS IA SEO** », bloc surligné rose-rouge). Étiquette de sous-titre : sans arrondi/géométrique 800, 26–28 px noir sur blanc, rayon 10, padding 6×12, ancrée à gauche (x≈70) ou centrée, y≈770–805 ; mots-clés surlignés saumon `#F7B3C0` ou verts. Nœuds : 11–13 px 600–700 + sous-titres 9–10 px. Horloge 22–24 px 800 tabulaire. Bouton Publier rouge.

### Maquettes et composants
En-tête fixe y 50–80 ; badge horloge centré y 120–160 (pilule noire bord `#2A2D33`, lune/soleil jaune, heure 02:00 → 07:05, passe en jaune à 07:01) ; canvas workflow (x 35–685, y 170–740) avec nœuds et liens Bézier ; curseur blanc ; caméra virtuelle (zoom/pan) ; documents-textes ; badges de statut ; carte commentaire n8n (champ + bouton rouge « Publier »).

### Motion et transitions
2 plans rea (1,1 coupe/min, dissolve ×1 en fin) : en réalité **une scène continue** avec zoom/pan du canvas (coupes franches entre cadrages ou léger zoom 1,0→1,15 en 0,4 s, blur 6–10 px en sortie), coches qui pop (scale 0,4→1 `back.out(1.7)`), liens qui se tracent (0,3–0,6 s), curseur, horloge qui défile, mots tapés. Sous-titres : cut ×73, pop ×1, slide ×1. 15 SFX sur sous-titre (20 des 78 `subtitle_in` ont un SFX).

### Audio (rea)
RMS −17,0 dBFS, crête −1,3 dBFS, silence 3,6 %. Voix présente (0,75 du temps), f0 146 Hz (homme), speech. Musique non détectée (5,4 % du temps) : bed discret probable, à définir (~110–125 BPM dub/tech). 32 SFX : click ×20, pop ×8, ding ×4 ; 15 sur entrée de sous-titre (ex. 2,24 / 2,98 / 4,02 / 4,51 / 5,27 … 45,51 / 49,66 s). 78 sous-titres OCR (médiane 4 mots, 62 lignes ≥ 2 mots), 311 cues.

### Packaging et CTA
Titre-choc en en-tête : « VOLE MON ÉQUIPÉ D'AGENTS IA SEO ». Preuve : 2 h du matin → 7 h, 6 recherches, 7 pages, 2 corrections, « mon entreprise est dans la réponse ». CTA : champ de commentaire « Tu veux cette automatisation ? » + « SEO » + promesse « et je te l'envoie tout le système ⬇ ».

### Règles de reproduction
- Fond brun noir + canvas bleu nuit, en-tête fixe avec bloc rouge, badge horloge qui défile, étiquette blanche de sous-titre en bas-gauche.
- Graphe de nœuds + caméra virtuelle : un nœud actif à la fois, bord rouge + coche verte ; liens qui se tracent ; curseur.
- Un chrono narratif (02:00 → 07:05) porté par le badge : c'est le fil conducteur visuel.
- CTA : carte de commentaire gris foncé + bouton rouge « Publier ».
- SFX clics/pops/discrets sur entrées d'étiquettes et changements de nœud.

### Écarts et incertitudes
Transcription : « il y leur site » → « il lit leurs sites » ; « fishmaps » → fiches Maps ; « qui appelait » → qui appeler ; « chat GPT » → ChatGPT ; « bonnes pratiques » ; le nombre de pages (7) et de recherches (6) sont dits et écrits. Musique non détectée (bed non identifié). Les libellés internes des nœuds (ex. « Lamba », « Avisto Google », « Online est dans la réponse ») sont issus de l'OCR : à réécrire proprement (ex. « Lambda », « Avis Google »).

---

## 4.7 Download 7 — Spot Blink (16:9 letterboxé, 53,17 s)

**Famille** : V5 « éditorial crème / noir / jaune fluo » · **Id** : `download-7` · **Source** : `Download 7.mp4` · **Notes** : `notes/download-7.md`.

### Concept et script nettoyé
Spot B2B pour **Blink** (agence IA, intégration de « Léa », l'IA de ChatGPT Enterprise) : « On n'a pas besoin d'une agence IA, on a déjà ChatGPT. » → « Mais est-ce que vous savez vraiment tout ce que l'IA peut faire aujourd'hui ? » → l'IA répond/agit, mais vous êtes concentré sur votre travail et vous n'avez pas le temps. « Nous, c'est Blink. On vous accompagne : on cartographie, on développe vos agents sur mesure branchés sur vos outils, on centralise tout dans une seule application Blink sur mesure. Léa prépare, votre équipe valide. On vous forme. On suit chacun de nos clients. Blink, c'est Paul et Bastien. Une vingtaine d'applications construites. La prochaine, c'est la vôtre. Prenez de l'avance. »

> « On n'a pas besoin d'une agence IA, on a déjà ChatGPT. » Mais est-ce que vous savez vraiment tout ce que l'IA peut faire aujourd'hui ? Elle répond, elle raisonne, elle agit… Non. Vous ne savez pas, parce que vous êtes concentré sur votre travail et vous n'avez pas le temps. Nous, c'est Blink. Et c'est exactement là qu'on vous accompagne. On intègre Léa dans votre entreprise, de A à Z. On vous l'écoute, on cartographie, on développe vos premiers agents sur mesure, branchés sur vos outils, puis les suivants, et on centralise tout dans une seule et même application. Tout vit dans votre application Blink sur mesure. Léa prépare, votre équipe valide. Ensuite, on vous forme : Léa, vous et vos équipes. On suit chacun de nos clients. Blink, c'est Paul et Bastien. Déjà une vingtaine d'applications construites. La prochaine, c'est la vôtre. Prenez de l'avance.

> Corrections whisper : « JETGPT » / « Lia » → ChatGPT / Léa (ou « l'IA » selon l'écoute : le spot personnifie l'IA sous le nom « Léa ») ; « Paul Hébastein » → Paul et Bastien ; « Tout vide » → Tout vit ; « branchés » ; « On vous l'écoute » (formulation orale du spot).

### Storyboard horodaté (bande utile 720×405, y 437–842)
| Temps | Type | Contenu |
|---|---|---|
| 0–2,7 | photo N&B | deux hommes devant des écrans ; texte blanc sans black « « On n'a pas besoin d'une agence IA, on a déjà **ChatGPT**. » » (« ChatGPT » surligné jaune) |
| 2,7–4,5 | carte crème | photo N&B d'une femme au téléphone + mot serif italique « vous » à droite |
| 4–5,5 | photo | femme + logo OpenAI noir + « ChatGPT » surligné jaune |
| 5,5–7 | carte crème | « Mais est-ce que » serif italique + photo femme |
| 7–8,3 | mur d'étiquettes | « tout ce que l'IA peut faire aujourd'hui ? » sans black, « tout » surligné jaune ; fond de petites étiquettes de tâches (Générer du contenu, Créer des visuels, Analyse de données, Service client, Traduction, Automatisation, Rédaction, Résumé de réunion, Planification, Recherche…) |
| 8,3–8,6 | transition | la carte glisse |
| 8,6–9,5 | capture UI ChatGPT | prompt « Quel client relancer cette semaine ? », réponse « Relancer Rose, devis de 2 400 €, sans réponse depuis 3 jours. » ; « L'IA répond. » |
| 9,5–10,2 | visuel radar | « Elle répond » |
| 10,2–11,2 | photo N&B | homme devant écran + « **Non.** » surligné jaune |
| 11,2–12 | photo | homme grimaçant + « Non. » |
| 12–13 | carte crème | texte flou/slide |
| 13–14 | carte crème + photo | « parce que vous êtes concentré » (serif + sans) + homme au téléphone, cercle jaune autour de la tête + petite carte « Email reçu » |
| 14–15 | photo | homme âgé + « sur votre travail » et « et vous n'avez pas le temps. » |
| 15–16 | carte crème | « pas le temps. » surligné jaune (glitch/slide) |
| 16–19 | carte crème | logo Blink (carré noir arrondi + losange à facettes jaunes + wordmark « blink ») + « fr-blink.com » ; « **Et c'est** » ; puis photo N&B (homme + femme) reliés par pointillés au logo |
| 20–23 | carte crème | « **dans votre** » serif + photo femme au téléphone ; « dans votre **entreprise** de A à Z » (« entreprise », « de A à Z » surlignés jaune) |
| 23–24 | bande sombre | « On vous **é…** » (typing/surlignage jaune) + waveform blanche à droite |
| 24–28 | carte crème + schéma | « On **cartographie** » + flux (Mails, Devis, Clients, Planning, Stocks, Relances ; agents en boîtes noires/bleues reliées par pointillés) ; puis cartes sombres « On développe vos premiers **agents** sur mesure » avec étiquettes empilées (Agent devis, Agent relances, Agent planning, Agent rapports) ; 27–28 : carte crème « **branchés sur vos** » + grille d'icônes d'outils (Gmail, Slack, Drive, Notion…) |
| 28–30 | cartes sombres/crème | étiquettes « Agent devis… » et « puis les **suivants** » ; « Et on centralise tout dans **une seule** » + anneau d'icônes d'outils autour du logo Blink ; « l'appli Blink sur mesure » (transition floue) |
| 31–35 | capture appli | application Blink claire (tableau de bord, colonnes, cartes) + bandeau jaune « Votre application Blink » en haut à gauche + étiquette noire « sur mesure » en bas à droite ; 35–36 : « Léa prépare, **votre** » + capture (tâches, bouton bleu) |
| 36–39 | carte crème + UI | « On vous » + capture « Votre formation : Votre application / Vos agents / Léa au quotidien » ; 38–39 : « vous et vos **équipes.** » + photo N&B de 4 personnes + pastilles « Léa prépare » / « Vous validez » |
| 39–43 | carte crème + logos | « On **suit chacun** de nos clients. » + grille de logos clients blancs (IAE, Junko Studio, POZZO…) ; 42–43 : logos qui filent en flou |
| 43–45 | photo N&B | deux fondateurs + label jaune « Blink, c'est Paul et Bastien. » |
| 45–48 | **3D** | écran d'ordinateur sur bureau en bois dans une pièce lambrissée, interface claire ; textes serif « Une vingtaine d'applications construites. » ; « **La prochaine, c'est la vôtre.** » (surligné jaune) |
| 48–49,5 | 3D → iris | l'écran montre « Votre entreprise » + graphe à barres ; fondu vers un **œil en gros plan** (ouverture d'iris) avec logo Blink jaune au centre : « Prenez de l'avance. » |
| 49,5–53,17 | carte finale | carte crème logo Blink (carré noir + losange jaune, wordmark « blink », « fr-blink.com ») + bandeau de logos clients en bas ; plan fixe ~2,7 s |

### Palette
Crème papier `#E5E1D8` / `#ECE9E2`, gris très clair `#F4F4F0`, noir encre `#111111`, gris texte `#8C8C8C`, **jaune fluo `#E6EE2A`** (surlignage, texte noir par-dessus), barres letterbox `#000000`, photos N&B à contraste moyen et grain léger.

### Typographie
**Serif italique** (Playfair Display / Didot / Bodoni-like, 600–700) pour le discours, 32–46 px dans la bande 405 px ; **sans black** (Inter/Helvetica Black 900) pour les accroches et les mots surlignés jaune (28–38 px) ; wordmark « blink » 44 px. Toujours deux familles max, contraste fort.

### Maquettes et composants
Cartes typographiques crème (phrase + photo N&B), mur d'étiquettes de tâches, capture UI ChatGPT, radar « Elle répond », visuel « Email reçu » + cercle jaune, carte logo Blink + site, schéma de flux (Mails, Devis, Clients, Planning, Stocks, Relances), étiquettes d'agents, grille/anneau d'icônes d'outils, captures de l'appli Blink, cartes de formation, grille de logos clients, photo fondateurs + label jaune, plan 3D bureau/écran, œil en iris, carte finale logo + site + logos clients.

### Motion et transitions
14 plans rea (14,7 coupes/min, plan max 12,5 s) ; transitions : slide ×5, cut ×4, fade ×2, blur ×1, jump ×1 ; flashs blancs ; cartes qui glissent latéralement ; phrases qui se composent/surlignent mot à mot ; 8 % des coupes sur beat (musique 83,4 BPM, beat_strength 0,325). 12 SFX : pop ×8, click ×2, whoosh ×1, other ×1 ; 2 sur coupe (ex. 2,85 / 9,5 / 9,93 / 11,59 / 16,57 / 28,1 / 37,8 … 52,02 s).

### Audio (rea)
RMS −17,3 dBFS, crête −1,3 dBFS. Musique détectée : **83,4 BPM, Fa majeur**, beat_strength 0,325, segment 0–52,42 s (piano/électro douce non identifiée). Voix off posée, débit ~2,3 mots/s (publicitaire/corporate, rea ne la détecte pas). 15–17 sous-titres OCR (médiane 2 mots), 205 cues. Production : 85 % code / 8 % still / 5 % AI / 2 % 3D (en pratique : cartes typographiques, photos N&B, captures UI, un plan 3D).

### Packaging et CTA
Spot de marque : accroche par la objection (« on a déjà ChatGPT »), démonstration du problème (l'IA répond mais vous n'avez pas le temps), présentation de l'agence, méthode en 5 verbes (intégrer, écouter, cartographier, développer, centraliser, former, suivre), preuve (20 applications, logos clients, fondateurs), CTA de marque : « Prenez de l'avance. » + `fr-blink.com` + logos clients.

### Règles de reproduction
- Produire en 16:9 puis letterboxer dans le 9:16 (bande 720×405, y 437–842, barres noires pures).
- Deux polices : serif italique pour le discours, sans black pour les accroches/surlignés jaune ; surlignage `#E6EE2A` toujours sous du texte noir sans black.
- Photos en noir et blanc contrasté, cartes crème pour les respirations, captures UI en cartes flottantes.
- Phrases qui se composent mot à mot, sorties par glissement latéral ou flash blanc.
- Musique ~83 BPM posée, mix −17 dBFS, 12 SFX discrets.

### Écarts et incertitudes
Transcription : « JETGPT » → ChatGPT ; « Lia » → Léa/l'IA ; « Paul Hébastein » → Paul et Bastien ; « Tout vide dans votre application » → « Tout vit dans votre application » ; « On vous l'écoute » (formulation orale possible) ; « branchés » (pas « branchez ») ; « Prenez de l'avance » (confirmé par le visuel). Le logo OpenAI apparaît à l'écran (4–5,5 s). La musique et la voix précise (comédien vs TTS) ne sont pas identifiées.

---

## 4.8 Download 8 — NVIDIA Nemotron 3 Ultra (34,30 s)

**Famille** : V4 « sombre néon violet + mascotte cartoon + cartes data » · **Id** : `download-8` · **Source** : `Download 8.mp4` · **Notes** : `notes/download-8.md`.

### Concept et script nettoyé
NVIDIA lance **Nemotron 3 Ultra**, une IA 100 % open source et gratuite : 1 000 000 de tokens de contexte, 5,9× plus rapide que les autres modèles ouverts ; un seul prompt → code, plan, tests, débogage → landing page 3D ; installation en 3 étapes (installer OpenCode avec une commande, connecter l'API gratuite, choisir Nemotron 3 Ultra). CTA : « Abonne-toi et commente GUIDE, je te l'envoie. »

> NVIDIA vient de tuer Claude Code et Codex. Ils ont lancé Nemotron 3 Ultra, une IA 100 % open source et gratuite. Tu as une fenêtre de contexte géante d'un million de tokens. Et il est 5 fois plus rapide que les autres outils open source. Donne-lui un seul prompt : il gère le code, le plan, les tests et le débogage tout seul, et il te livre une superbe landing page en 3D. L'installation est super simple. Ouvre ton terminal et installe OpenCode avec cette seule commande. Connecte ton API gratuite. Choisis Nemotron 3 Ultra dans la liste, et c'est tout. Si tu veux le guide complet, étape par étape, pour l'API gratuite, abonne-toi et commente GUIDE. Je te l'envoie.

### Storyboard horodaté
| Temps | Visuel | Caption / mot-clé |
|---|---|---|
| 0–3,2 | bandeau fixe « NEMOTRON 3 ULTRA » + pilule violette « GRATUIT » ; nuage de points violet formant le logo NVIDIA ; logos « Claude Code / Anthropic » (astérisque en particules) et « Codex / OpenAI » (nœud en particules) | « NVIDIA vient de tuer » (« tuer » violet souligné) « Claude Code et Codex. » |
| 3,2–5,1 | carte repo Hugging Face « NVIDIA-Nemotron-3-Ultra-… » (badge « 25.4k », étoiles) ; plaque 3D noire « NVIDIA NEMOTRON 3 ULTRA » avec connecteurs « MTP » | « Ils ont lancé Nemotron 3 Ultra. » |
| 5,1–7,7 | jauges circulaires « 4 % » (arc violet) ; cercle « Négligeable Poids » (tête de mort) + tags « Open weights », « Open datasets » ; carte prix « $0 / FREE TO DOWNLOAD / Downloads last month 537,139 » | « une IA 100 % open source et gratuite. » |
| 7,7–10,6 | carte « 59,065 TOKENS » + grille de tokens flous ; barre « CONTEXT WINDOW » (blocs ACT/EAT, TRACE, SPAN, BUILD, TEST, handlers) ; carte « 1,000,000 TOKENS » + grand cadre violet « CONTEXT WINDOW » | « Tu as une fenêtre de contexte géante d'un… » « million » (encadré violet) « de tokens, » |
| 10,6–13,2 | jauge « OUTPUT SPEED · RELATIVE / TOK/S / VS GLM-5.1 » + « 5.9× » violet ; barres horizontales comparatives GLM-5.1 1.0×, Kimi K2.6 1.2×, Nemotron 3 Ultra 5.6× (barre violette) | « et il est cinq fois plus rapide que les autres outils open source. » |
| 13,2–14,5 | carte input prompt sombre (bulle violette, placeholder « Build a stunning 3D landing page ») ; texte tapé « Build me a stunning 3D landing page » | « Donne-lui un seul prompt : » |
| 14,5–17,8 | cartes en éventail : CODE / CODING (`const scene = new Scene()`, `function makeHero()`, `renderer.render(scene, camera)`, `export default Landing`), PLANNING (Hero with 3D object / Nav + call to action / Pricing table / 3D), TESTS (PASS 12/12 tests), DEBUGGING (Fix hero camera → `camera.position.set(0, 2, 8)`, `patch landing.tsx:42`, `fixed: re-render tests`) | « Il gère le code, le plan, les tests et le débogage, tout seul. » |
| 17,8–20,2 | fenêtre navigateur « nordved.B100 » : logo « orbit », nav Produit / Pricing / Docs, bouton violet « Get started », hero « Ship ideas at orbit speed », bouton « Start free », visuel 3D abstrait violet (anneau + sphère) ; labels « 3D hero », « three.js » | « Et il te livre une superbe landing page en 3D. » |
| 20,2–21,8 | carte « 3 steps / OPENCODE · FREE API » : 1 INSTALL, 2 CONNECT, 3 PICK MODEL | « L'installation est super simple. » |
| 21,8–24,8 | terminal « zsh — ~/projects » ; commande tapée `curl -fsSL https://opencode.ai/install | bash` puis « ✓ opencode installed » | « Ouvre ton terminal et installe OpenCode avec cette seule commande. » |
| 24,8–26,2 | carte terminal/home OpenCode : `/connect — OpenCode Zen — API key •••••••••••••• — connected · Free tier`, champ « Add another provider » | « Connecte ton API gratuite. » |
| 26,2–28,9 | carte « Select model » : Claude Opus 5.5 (Anthropic), Kimi K2.6 (Moonshot AI), GLM-5.1 (Z.ai), Qwen3.5 (Alibaba), Nemotron 3 Ultra [FREE] (NVIDIA) en surbrillance violette + curseur | « Choisis Nemotron 3 Ultra dans la liste, et c'est tout. » |
| 28,9–32,0 | carte dossier « STEP-BY-STEP / Free API guide » (Get your free API key, Install OpenCode, Connect the provider, Pick Nemotron 3 Ultra, Prompt your first app), icône document violette | « Si tu veux le guide complet, étape par étape, pour l'API gratuite, » |
| 32,0–34,3 | CTA : carte profil (avatar, bouton « Suivant ✓ »), champ commentaire « Ajouter un commentaire… [Post] » où « GUIDE » se tape en violet | « Abonne-toi et commente GUIDE. Je te l'envoie. » |

### Palette
Fond aubergine quasi noir `#0C0712` / `#0B0710` → `#140B1F`, halo violet `#5B21B6` (15 %) en haut à droite, léger grain. Violet primaire `#8B5CF6` / `#A855F7`, violet clair `#C084FC`, rose-violet `#E879F9`, lavande `#DDD6FE`. Cartes `#150F1E` / `#1A1226`, bord `#3B2A5A`, glow violet doux. Encre `#F8F5FF`, gris `#A79BB8`, gris foncé `#6B5F7E`. Accents : ambre `#FBBF24`, vert `#4ADE80`, rose `#F472B6`.

### Typographie
Sans géométrique ronde (Inter/Poppins/Geist-like) : bandeau 900 24–26 px, captions 600–700 34–36 px centrées y≈165–240, chiffres 800 90–110 px (« 1,000,000 », « 59,065 », « 5.9× », « $0 »), titres de cartes 700 24–30 px, labels 500 14–18 px, mono pour terminal. Caption : mots dits gris clair, mot courant blanc, **mot-clé actif en violet clair `#C084FC` avec soulignement épais violet** (ou encadré violet).

### Maquettes et composants
Bandeau marque + pilule « GRATUIT » ; mascotte cartoon à lunettes et veste bleu marine (buste ~300–340 px, y 960–1270, poses variées : mains levées, index, bouche ouverte, clin d'œil) ; nuages de particules (logos NVIDIA, Claude Code, Codex) ; carte repo Hugging Face ; jauges circulaires ; carte prix ; cartes tokens / CONTEXT WINDOW ; jauge de vitesse + barres comparatives ; cartes de code en éventail ; fenêtre navigateur « orbit » ; terminal ; carte modèle OpenCode ; carte guide ; carte profil + commentaire.

### Motion et transitions
2 plans rea (1,7 coupe/min, wipe ×1) : en réalité **plan continu avec ~25 cartes qui défilent** (remplacement rapide, cut/pop/fade) ; compteurs, jauges qui se remplissent, barres qui poussent, texte tapé, curseur, nuages de particules. 20 sous-titres OCR (médiane 4 mots ; cut ×13, pop ×2, reveal ×2, fade ×2). Rythme le plus rapide des 9 (34,3 s).

### Audio (rea)
RMS −17,1 dBFS, crête −1,4 dBFS, silence 6 %. Voix présente (f0 145,1 Hz, homme). Musique non détectée (5,8 %). **1 seul SFX pop détecté (14,18 s)** : sous-détection probable, prévoir pops/clicks discrets sur les cartes et un léger whoosh aux transitions. 332 cues OCR.

> **Verdict rea erroné** : « 85 % screen recording ». Réalité : **motion code + cartes dessinées (HTML/CSS/SVG) + mascotte cartoon**, pas d'enregistrement d'écran.

### Packaging et CTA
Titre implicite : « NVIDIA vient de tuer Claude Code et Codex ». Preuve : 100 % open source, gratuit, 1 000 000 de tokens, 5,9× plus rapide, $0, 537 139 téléchargements, 25,4k. Tutoiement, rythme maximal. CTA : « Abonne-toi et commente GUIDE » + champ commentaire.

### Règles de reproduction
- Bandeau fixe en haut à gauche (marque + pilule « GRATUIT ») ; captions sous le bandeau y≈165–240 ; carte centrale x 60–660, y 240–800 ; mascotte cartoon en bas au centre.
- Un seul violet comme accent (décliné en 3 valeurs) ; cartes `#150F1E`, bord `#3B2A5A` ; chiffres géants 90–110 px.
- Une carte = une idée ; remplacement rapide toutes les 1–2 s avec pop/scale.
- SFX discrets (pop/click) malgré la sous-détection rea ; musique électronique montante ~128 BPM.

### Écarts et incertitudes
Transcription : « Cloud Code » → Claude Code ; « débeugage » → débogage ; « open source » (la voix dit « open source ») ; chiffres : la voix dit « 5 fois plus rapide » et l'écran affiche 5.9× / 5.6× (barres : GLM-5.1 1.0×, Kimi K2.6 1.2×, Nemotron 3 Ultra 5.6× ; le « 5.9× » est le titre de la jauge). La liste de modèles (Claude Opus 5.5, Kimi K2.6, GLM-5.1, Qwen3.5) et « nordved.B100 » sont issus de l'OCR : à vérifier à l'écran. Musique et SFX sous-détectés.

---

## 4.9 Download 9 — Configurer Claude comme un pro (73,97 s)

**Famille** : V7 « tutoriel clair à surlignage orange » (variante V1) · **Id** : `download-9` · **Source** : `Download 9.mp4` · **Notes** : `notes/download-9.md`.

### Concept et script nettoyé
Tutoriel en **5 étapes** (+ étape zéro) pour configurer Claude Desktop comme un pro en moins d'une heure : 0. installer Claude Desktop ; 1. poser le prompt « profil » (Claude interroge l'utilisateur et rédige ses instructions) ; 2. coller ces instructions dans Paramètres → Instructions ; 3. connecter quelques outils (MCP / Connecteurs), sans surcharger le contexte ; 4. donner le second prompt « second cerveau » (Claude interroge sur le travail et la vie perso, range tout dans des fichiers) ; 5. demander à Claude de relire ce qu'il sait et de proposer la tâche qui fait gagner le plus de temps, puis l'automatiser (skill ou tâche programmée). CTA : « commente GUIDE » + guide + abonnement ; signature « Yannis Haismann ».

> Voici comment configurer Claude comme un pro en moins d'une heure. Si tu débutes sur Claude, tes réglages sont mille fois plus importants que les prompts que tu vas coller. Et oui, on peut mal configurer Claude. Alors voici cinq étapes, les seules dont tu auras besoin pour avoir un Claude configuré comme un pro. Suis bien les étapes une à une, parce que si une n'est pas respectée, c'est toute la configuration qui tombe à l'eau. Étape zéro : évidemment, tu télécharges Claude pour qu'il ait accès à ton ordinateur. Étape une : mets le prompt que je te mets juste au-dessus, il va te poser des questions sur toi pour avoir les informations de base à ton sujet et que tu n'aies plus jamais à te répéter. On va dans les paramètres, instructions, et on colle le texte final que tu as récupéré à l'étape une. Claude va le lire dans chaque discussion : il sait qui tu es, ce que tu veux et comment te parler. Étape trois : connecte tes outils à Claude. Attention, ne pas trop en connecter, ça pourrait alourdir le contexte de l'IA et la rendre complètement débile. Le but, c'est de sélectionner quelques petits outils dont tu as une grande utilité et de les connecter. Exemple : moi j'utilise Treq (nom à confirmer), qui est un outil qui nous donne accès à toutes les bases de données : TikTok, Instagram, YouTube, etc., du monde. Étape quatre : colle ce deuxième prompt que je te mets juste au-dessus. Étape cinq : demande à Claude de tout relire, il trouve la tâche qui va te faire gagner le plus de temps, puis il peut l'automatiser en créant un skill ou une tâche programmée. J'ai préparé un guide très rapide pour que tu puisses setup ton Claude à la perfection, comme un pro, comme un guide, et je te l'envoie. Pense bien à être abonné, sinon je ne pourrai pas te l'envoyer.

> Corrections whisper : « les charges Claude » → télécharge Claude ; « des promes » → des prompts ; « une a pas respecté » → si une n'est pas respectée ; « à l'étape une » (pas « deux ») ; « Treg » → nom d'outil incertain (Treq ?) ; « setup » (oral) ; « comme un guide » (formulation orale).

### Storyboard horodaté
| Temps | Mockups (haut, y 50–650) | Caption (sur PiP, y≈640–700) |
|---|---|---|
| 0–2,5 | carte « Settings » (rouge pastille, Memory/Artifacts) + chrono noir « 22:12.19 » (boutons Tour / Arrêter) ; grille d'icônes d'apps (Safari, Messages, Notes, Mail…) | « Voici comment » → « Claude comme un… » |
| 2,5–4 | chrono « 43:04.04 » / « 47:12.38 » + pastille verte « Démarrer » ; cartes « Settings », « Connectors » ; carte « Agis comme un expert… PASTED » (icône Claude) avec barres verticales vides | « d'une heure » / « sur Claude » |
| 4–6 | deux barres verticales : l'une se remplit en orange « 1 000× » vs l'autre vide « 0× » | « sont 1 000 » (surligné orange) « fois plus importants que » / « tu vas coller » |
| 6–7 | PiP plein cadre (zoom) | « configurer » |
| 7–9 | retour layout ; carte liste d'options : Connecteurs, Instructions (toggle), Interroge-moi sur moi (champ) | « alors voici cinq » |
| 9–11 | la liste s'enrichit : « Chaque matin ⏰ », « Second cerveau », « Connecteurs (Gmail, Drive, Notion…) », « Instructions » | « les seules dont » / « pour avoir un » / « Claude configuré » |
| 11–15 | liste complétée : « Chaque matin • Programmé » (vert), « Second cerveau », « Connecteurs », « Instructions » (toggle on), « Interroge-moi sur moi » ; coches orange ✓ qui tombent sur chaque ligne | « étapes une à » / « une de pas » / « c'est toute la » / « qui tombe à » |
| 15–16 | flou + bande bleue en bas de liste (glitch) | — |
| 16–19 | fenêtre navigateur « Télécharger Claude » (claude.com/download, bouton noir « Télécharger pour macOS », onglets macOS/Windows) ; fenêtre Claude Desktop (barre de titre, « Bonjour, Yannis », champ « Comment puis-je vous aider ? », onglets Documents / Skills) | « évidemment » / « Claude pour » / « à ton ordinateur » / « mets le prompt » |
| 19–25 | conversation « Entretien pour mes instructions » : prompt « Pose-moi des questions une par une pour tout savoir de moi : mon métier, mes projets, mon public, ma façon d'écrire. Quand tu as tout, rédige mes instructions pour Claude en quelques lignes. » ; Q/R : « Sur quoi tu travailles en ce moment ? » → « Un kit pour monter des Shorts avec Claude. » ; « Comment tu préfères qu'on te parle ? » → « Tuto-moi, sois direct, sans jargon. » ; « Pour qui tu crées tes vidéos ? » → « Créateur YouTube, je fais des Shorts sur l'IA. » ; « Et ta façon d'écrire ? » → « Des phrases courtes, des exemples concrets. » ; « Quels outils tu utilises chaque jour ? » → « Claude, Premiere Pro et Notion. » ; « Merci, j'ai tout ce qu'il me faut. » | « au-dessus » / « des questions » / « informations de » / « sujet et que » / « jamais à te » / « étape deux » |
| 25–28 | fenêtre « Instructions » (texte généré : « Je suis créateur YouTube, je fais des Shorts sur l'IA. Je prépare un kit pour monter des Shorts avec Claude. J'écris pour des créateurs qui débutent avec l'IA. Tuto-moi, sois direct et sans jargon. Phrases courtes, exemples concrets. ») ; fenêtre Paramètres → Instructions (menus Général, Ton Claude, Compte, Confidentialité, Facturation, Capacités, Connecteurs) ; texte collé + curseur ; bouton « Enregistrer » | « instructions » / « texte final que » / « à l'étape une » |
| 28–32 | la fenêtre Paramètres se réduit ; fenêtre Claude : « Aide-moi pour ma prochaine vidéo. » → « Salut ! Tu es créateur YouTube et tu veux lancer ton kit : voici des idées de Shorts, sans jargon et droit au but. » | « il lit dans chaque » / « Il sait qui » / « veux et comment » |
| 32–39 | fenêtre « Connecteurs » (grille d'apps : Gmail, Google Agenda, Notion, Google Drive, Slack, GitHub, Stripe, LinkedIn, Chrome, Brevo, Mailchimp, Cloudflare, Reddit, X, Google Maps, Granola, Metacool, Lumail, DataForSEO, Higgsfield, Notes, Messages, Mail, Contacts ; champ Rechercher ; barre « Contexte ») ; les apps se chargent dans le désordre, la barre Contexte monte ; PiP passé en grand à droite (zoom) « débile » | « Étape trois » / « outils à Claude » / « pas trop en » / « alourdir le » / « débile » |
| 38–41 | fenêtre Connecteurs filtrée « Gmail, Google Agenda, Notion » avec toggles bleus, barre Contexte orange, bouton blanc « Connecter » | « quelques petits » / « outils dont tu » / « utilité et de » |
| 41–43 | icône Claude orange seule + icône de l'outil (carré noir) | « Exemple » |
| 43–45 | nœud central de l'outil + icônes TikTok, Instagram, YouTube reliées par pointillés | « outils qui me » / « toutes les bases » |
| 45–46 | « +212 % » badge, « Vidéo 3,7 M vues @studio.cousine », « Tendance +212 % » | « TikTok » / « etc » |
| 46–49 | fenêtre Claude : prompt « Interroge-moi sur mon travail et ma vie perso, puis range tout ce que tu apprends dans des fichiers de mon dossier Second cerveau. » → « Avec plaisir. On commence par ton travail : quel est ton métier, et sur quoi tu avances en ce moment ? » | « colle ce » / « que je te » / « t'interroge sur » |
| 49–51 | conversation (réponse « Je fais des vidéos sur l'IA et je lance ma formation. ») ; fenêtre Finder « Second cerveau » (dossiers Amis, famille.md, santé.md, projets, sport.md, Voix.md) | « ta vie perso, » / « il range tout » / « dans ton second » |
| 51–55 | la conversation crée des fichiers (marque.md, clients.md, veille.md, objectifs.md) ; Finder « Second cerveau » (projets-en-cours.md, clients.md, marque.md…) | « une base de » / « contient toutes » / « à ton sujet » / « chaque fois à » |
| 55–59 | conversation : « Merci. Je range tout ça dans tes fichiers. [✓ Second cerveau mis à jour] » ; « D'après tes projets en cours, ta priorité est le lancement de ta formation. » | « contexte » / « il va piocher » / « elle en aura » |
| 59–64 | fenêtre Claude : « Relis tout ce que tu sais de moi et propose la tâche qui me ferait gagner le plus de temps. » → liste (Préparer mes posts LinkedIn de la semaine / Monter mes Shorts / Répondre aux commentaires / Trier mes emails) ; « Préparer mes posts LinkedIn de la semaine » passe en surbrillance orange → « Créer un skill : posts-linkedin-semaine / Skill · SKILL.md ✓ Créer un skill » | « demande à Claude » / « de tout relire » / « tâche qui va » / « temps » / « en créant un skill » |
| 64–67 | fenêtre « Programmé » (toggle, « Nouvelle tâche », « Posts LinkedIn — Chaque lundi · 08:00 ») ; carte-livre 3D « Configurez Claude — Les réglages et les deux prompts, prêts à copier. » (couverture noire, titre serif) | « programmée. » / « guide très » / « tu puisses setup » |
| 67–71 | le livre s'ouvre : page « Au programme » (Ton profil / Tes instructions / Tes outils / Ta mémoire / Tes automatisations) et page « À copier » (cartes « Ton profil », « Ta mémoire » avec bouton « Copier », « Tes automatisations ») ; carte commentaire « GUIDE » + bouton « Publier » (orange, curseur) | « la perfection » / « comme un guide et » / « GUIDE » |
| 71–74 | carte de fin fond crème à points bosselés + mains/visages sculptés qui se tendent + halo orange doux ; avatar rond, « **Yannis Haismann** » (serif), carte « Commente ce mot / Je t'envoie tout dans la seconde. », champ « GUIDE » en cours de frappe + bouton orange « Publier » | (fin visuelle) |

### Palette
Fond beige `#EFE9DF` / `#EDE7DC`. Cartes `#FFFFFF` / `#FBF9F5`, barre de titre `#F6F4F0`, séparateurs `#E7E2DA`, ombre douce. Orange accent `#F45C10` / `#F26B1D` (surlignage captions, boutons, icône Claude), orange clair `#FC8434` / `#F58A4B`, texte sur orange blanc. Encre `#16130F`, gris `#7A746C`, bordures `#DCD6CC`, vert iOS `#34C759`, bleu iOS `#007AFF`, icône Claude `#D97757`.

### Typographie
Captions sans lourde (Inter/Helvetica 800) 38–42 px, centrées, à cheval sur le bord haut du PiP (y≈640–700) : **chaque mot prononcé reçoit un surlignage orange** (boîte arrondie 4 px) ; mots non encore prononcés noirs sans fond ; mot-clé parfois blanc sur orange plein. UI : SF Pro/Inter, titres de fenêtres 22–28 px 700, labels 16–20 px 500–600, champs 16–18 px. Fin : serif pour « Configurez Claude » et « Yannis Haismann ».

### Maquettes et composants
Chrono de défi (noir, boutons Tour/Arrêter) ; listes d'options à toggles ; barres verticales 1 000× vs 0× ; fenêtre navigateur de téléchargement ; fenêtre Claude Desktop (Bonjour, champ, onglets) ; conversations guidées ; fenêtre Paramètres → Instructions (menu latéral) ; fenêtre Connecteurs (grille d'apps, recherche, barre de contexte, toggles) ; schéma d'outil + réseaux (TikTok, Instagram, YouTube) ; fenêtre Finder « Second cerveau » ; liste de tâches + carte « Créer un skill » ; fenêtre « Programmé » ; livre 3D qui s'ouvre (2 pages) ; carte commentaire ; carte de fin signature + champ. PiP créateur : x 36–690, y 660–1160, rayon 22, ombre ; passe parfois en grand à droite (zoom).

### Motion et transitions
8 plans rea (5,7 coupes/min, plan max 19,1 s) ; transitions : wipe ×3, flash ×2, dissolve ×1, fade ×1. En réalité ~30 changements de cartes/fenêtres : remplacement de fenêtre, slide/scale/fade, coches orange qui tombent, barres qui montent, curseur, texte tapé, livre qui s'ouvre en 3D, zoom PiP. 40 SFX : whoosh ×27, pop ×5, other ×4, ding ×2, click ×2 ; 25 sur texte (ex. 0,46 / 1,14 / 2,18 / 3,21 / 4,52 / 6,43 / 11,45 … 70,65 s). Sous-titres réels non comptés par l'OCR (5–6 lignes seulement).

### Audio (rea)
RMS −16,9 dBFS, crête −0,7 dBFS. Voix : non détectée par rea (f0 137 Hz) mais voix off continue (probable TTS ou voix du créateur). Musique non détectée (8,8 %). 40 SFX dominés par les whooshs (changement de mockup). 645 cues OCR (dont 411 étiquettes de texte : maquettes très riches). Production : verdict rea « 71 % 3D + 26 % screen » → **faux** : il s'agit de maquettes UI + PiP photo (+ un livre 3D final).

### Packaging et CTA
Titre implicite : « Comment configurer Claude comme un pro en moins d'une heure ». Structure en étapes numérotées (« Étape zéro », « Étape une »…), captures réelles de l'app Claude Desktop, promesse de guide (« prêts à copier »), CTA « GUIDE » + commentaire + abonnement, signature « Yannis Haismann ». Preuves : 1 000× plus important, +212 %, 3,7 M de vues, 5 étapes.

### Règles de reproduction
- Fond beige, mockups macOS blancs en haut (y 50–650), PiP créateur arrondi en bas (y 660–1160), captions 38–42 px 800 à cheval sur le PiP avec surlignage orange mot à mot.
- Mockups Claude Desktop fidèles en HTML/CSS (fenêtres, menus, conversation, instructions, connecteurs, Finder, Programmé) ; transitions par remplacement de fenêtre.
- Un whoosh par changement de mockup (27 sur 40 SFX), ding sur les coches/toggles, pop sur les apparitions.
- Toujours tutoyer, ton direct ; badge d'étape orange ; fin livre 3D + carte commentaire + carte signature.

### Écarts et incertitudes
Transcription : « les charges Claude » → télécharge Claude ; « promes » → prompts ; « une a pas respecté » → si une n'est pas respectée ; « Treg » (outil cité à l'étape 3) : graphie incertaine (Treq ? Treg ?) ; « setup » ; « comme un guide » (oral). L'OCR des sous-titres est très incomplet (5–6 lignes) : les captions ont été reconstituées depuis le script whisper et les notes visuelles. Certains textes de maquettes (app « Metacool », « Granola », « Lumail ») sont à vérifier.

---

# 5. Guide HyperFrames

## 5.1 Ce qu'est HyperFrames et ce qu'il faut sur le poste

HyperFrames (Apache-2.0, voir `docs/REGISTRE_CAPACITES.md`) rend une **page HTML** en vidéo : on écrit une scène HTML/CSS/SVG, on anime avec **GSAP**, et le moteur capture la timeline image par image avec FFmpeg. Il n'y a **aucune étape de build** : pas de bundler, pas de framework, un `index.html` + des fichiers statiques.

Prérequis : **Node.js ≥ 22.19** et **FFmpeg** dans le `PATH`. Installation / commandes :

```powershell
npm i -g hyperframes          # ou : npx -y hyperframes@latest …
npx hyperframes --help
npx hyperframes skills update # installe les skills officiels (/hyperframes, /hyperframes-cli)
```

## 5.2 Contrat HyperFrames (à ne jamais violer)

1. **Stage** : un élément racine avec
   `<div id="stage" data-composition-id="download4" data-start="0" data-width="720" data-height="1280">`.
2. **Clips** : tout élément visible à une plage de temps donnée porte la classe `clip` et les attributs `data-start`, `data-duration`, `data-track-index` (dans ce kit : tracks 1–2 = scènes, track 3 = captions, tracks 4–5 = audio).
3. **Animation seekable** : toutes les animations sont dans **une seule timeline GSAP** créée avec `gsap.timeline({paused: true})` et exposée sur `window.__timelines['<data-composition-id>']`. Pas d'animation CSS, pas de `setTimeout`, pas de `requestAnimationFrame`, pas de `Date.now()` : le moteur « seek » la timeline à chaque image, y compris en arrière.
4. **Durée totale** : la timeline doit couvrir toute la durée (dans `app.js` : `tl.to({}, {duration: 0.001}, DATA.duration - 0.01)`), et chaque scène a un `data-duration` exact.

## 5.3 Arborescence livrée : `docs/rapport-references/hyperframes/`

| Fichier | Rôle |
|---|---|
| `index.html` | Définitions SVG partagées (logos Vercel, Cloudflare, Claude, coche, mascotte), stage, 9 sections `.scene.clip` (tracks 1 et 2), `#captions` vide (rempli par `app.js`, track 3), audio commenté (tracks 4 et 5), chargement GSAP CDN + `data.js` + `app.js`. |
| `styles.css` | Tokens Download 4 en variables CSS (`--paper`, `--grid`, `--blue`, `--blue-box`…), fonds `.paper` / `.paper.dark` / `.paper.fade` (grille 48 px), cartes, pills, tampon, captions `.cap`, styles de chaque scène. `[data-anim]{opacity:0}` masque ce que GSAP révèle. **Ordre d'empilement** : `z-index` explicite par scène (`#scene-hook` 12, `#scene-compare` 11, `#scene-why` / `#scene-platform` / `#scene-cta` 10, `#captions` 30), car l'index de track ne fixe pas l'ordre de peinture (c'est l'ordre DOM qui prime, et les scènes en fondu doivent passer au-dessus des scènes opaques). |
| `data.js` | `window.DOWNLOAD4_DATA` : `id`, `duration` (44,1), `fps`, et **`captions`** = groupes `{start, end, top, chunk?, dark?, words:[{t, s, c}]}` (`c: 'box' | 'serif'`, `chunk: 0` = pas de découpage). Seule partie à réécrire pour une autre vidéo. |
| `app.js` | Construit les clips de captions dans `#captions` (track 3, un clip par morceau d'au plus 22 caractères comme côté Remotion), dessine les curseurs et les barres hachurées, puis crée la timeline en pause (`tl.fromTo/to/set`, temps absolus en secondes) et l'enregistre dans `window.__timelines.download4`. |
| `README.md` | Mode d'emploi, contrat, audio, réutilisation par famille. |

## 5.4 Minutage des scènes (Download 4, 44,1 s)

| Scène (`id`) | Track | `data-start` | `data-duration` | Contenu |
|---|---|---|---|---|
| `#scene-hook` | 2 | 0,00 | 3,6 | grille claire, mascotte géante → coin, logo Vercel, curseurs en orbite, carte Facture 439 $ → 9 999 $ ; sortie en fondu 3,15 → 3,33 s |
| `#scene-cara` | 1 | 3,15 | 5,35 | grille sombre, badge 2024, carte Cara (40 000 → 160 000 → 650 000 + sparkline), carte Facture Vercel (0 → 15 435 → 96 280 $), mascotte blanche |
| `#scene-why` | 2 | 8,20 | 4,8 | « Pourquoi ? », cartes Gratuit (chip Perso) et Pro 20 $/mois ; papier en fondu `power3.out` 8,20 → 8,44 s |
| `#scene-billing` | 1 | 12,95 | 2,65 | cartes Gratuit/Pro conservées, carte « Ta facture » + 8 barres hachurées + pilule « ça grimpe » |
| `#scene-cloudflare` | 1 | 15,60 | 8,1 | logo Cloudflare, pilule « Gratuit bien plus longtemps », carte 100 000 visites, chips Illimité, carte Facture 0 $, sortie blur 23,3 → 23,6 s |
| `#scene-platform` | 2 | 23,40 | 5,6 | 3 chips glissantes, badge « 1 SEULE PLATEFORME », carte « Ailleurs : 5 comptes » → « 1 compte » |
| `#scene-claude` | 1 | 28,90 | 7,9 | carte Claude + skills, frappe du prompt, carte « Claude crée tout » + coches + 0 $ |
| `#scene-compare` | 1 | 36,60 | 4,55 | cartes Vercel / Cloudflare, cadre bleu, pilule « Prends Cloudflare », curseur ; sortie croisée 40,84 → 41,04 s |
| `#scene-cta` | 1 | 40,20 | 3,9 | fond dégradé, mascotte centrée, « Commente CLOUDFLARE », carte « Le prompt » ; les animations démarrent à 40,84 s (le clip est en place dès 40,20 mais reste transparent sous le comparatif) |

Les scènes se chevauchent (0,05–0,15 s pour les coupes franches ; fondus croisés plus longs pour Hook→Cara, Why et Compare→CTA). Le fond opaque de la scène suivante masque la précédente pour les coupes franches ; pour les plans en fondu, c'est le `z-index` explicite de `styles.css` qui met la scène sortante au-dessus. Les captions (track 3) sont des clips générés : un par morceau (≤ 22 caractères), `start`/`end` absolus, `top` (170, 140 ou 160 px), `dark` pour le plan sombre.

## 5.5 Ce que fait `app.js`

- **`countTo(el, from, to, at, dur, suffix)`** : anime un objet `{v}` vers la cible (ease `power1.inOut`) et écrit `fmt(v) + suffix` dans `onUpdate` (`fmt` insère des espaces fines `\u202F` comme séparateurs de milliers). Comme `onUpdate` est rejoué au seek, les compteurs restent corrects en avant et en arrière.
- **`pop(el, at, dur, y, scaleFrom)`** : `fromTo` opacity 0 + y 24 + scale 0,97 → opacity 1 + y 0 + scale 1, ease `power3.out`.
- **Captions** : chaque groupe est découpé en morceaux d'au plus `CHUNK_CHARS = 22` caractères (`chunkWords` ; `chunk: 0` désactive le découpage pour les groupes courts du comparatif/CTA). Pour chaque morceau, un `.cap-clip.clip` (track 3) est créé avec `data-start` / `data-duration` (du 1er mot du morceau au 1er mot du morceau suivant, ou à la fin du groupe), contenant les `<span class="w">`. Chaque mot : `tl.set(el, {opacity: 1}, w.t)` + micro-pop `scale 1,06 → 1` (0,16 s) ; le mot précédent non stylé passe en gris (`#9A9A9A`, ou `#6F757E` en sombre) au moment où le suivant arrive (`duration: 0.08`). C'est une **approximation acceptée** du mot-à-mot de la référence (l'algorithme exact de la référence n'est pas répliqué) : un seul morceau est visible à la fois et certains timings peuvent être décalés de quelques dixièmes de seconde.
- **Blocs de scène** : `// 2.` à `// 10.` dans `app.js` — un bloc par scène, dans l'ordre chronologique, avec les temps absolus (facile à relire en regardant `data.js` et la cue sheet de `notes/download-4.md`).
- **Enregistrement** : `window.__timelines = window.__timelines || {}; window.__timelines[DATA.id] = tl;`.

## 5.6 Lancer, prévisualiser, rendre

```powershell
cd C:\video_IA\Yi-Studio\docs\rapport-references\hyperframes
npx hyperframes lint                 # vérifie le contrat (stage, clips, timeline, ids)
npx hyperframes preview              # ouvre l'aperçu avec scrub de la timeline
npx hyperframes render --output download4.mp4
```

- **GSAP** est chargé depuis `https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js` (version utilisée pour les rendus de contrôle : HyperFrames 0.10.80, Node 24, FFmpeg 9.1). Le fallback local `vendor/gsap.min.js` est **documenté mais non fourni** : pour un rendu **hors-ligne**, exécuter `npm i gsap`, copier `node_modules/gsap/dist/gsap.min.js` dans `vendor/gsap.min.js`, et pointer le `<script>` dessus.
- **Polices** : Inter, Playfair Display et JetBrains Mono sont appelées dans la pile CSS avec repli système. Pour un rendu identique sur toute machine, installer les polices localement ou ajouter un `<link>` Google Fonts et attendre `document.fonts.ready` (ou embarquer les `.woff2` dans `fonts/` avec `@font-face`). Sans elles, le texte reste lisible et à la bonne taille, mais certaines largeurs changent (ex. « Pourquoi ? » occupe plus de largeur qu'avec Playfair Display).
- **Audio** : le kit est livré sans audio. Déposer `vo.mp3` et `music.mp3` dans `assets/`, décommenter les deux `<audio class="clip" …>` en bas de `index.html` (`data-start="0" data-duration="44.1" data-track-index="4"` et `"5"`, volumes 1 et 0,18). Le moteur cale l'audio sur la timeline lors du rendu. Les rendus de contrôle ont été faits **sans audio**.
- **Contrôles réels** : `npx -y hyperframes@latest lint .` passe avec **0 erreur et 10 avertissements** (`composition_file_too_large` et 9 × `nested_structure_needs_subcomposition`, non bloquants) ; `render` produit 44,1 s en 720×1280 en **≈ 1 min 20–30 s** sur le poste de développement (compile 3 s, capture 65 s, encodage 7–13 s, 3 workers), ≈ 2,0 Mo. Le CLI recrée un dossier de cache `.hyperframes/` à chaque exécution : il n'est pas versionné et doit être **supprimé avant tout commit** (pas de `.gitignore` dans ce dossier). Le rendu de sortie a été écrit hors dépôt (`%TEMP%\opencode\hf\`) pendant les contrôles.

## 5.7 Adapter la composition à une autre référence

1. **Changer de famille visuelle** : modifier les variables de `:root` dans `styles.css` (couleurs de `design-tokens.json`), les fonds, les styles de `.cap` (ex. V3 : bord vert `#4EAE66`, fond transparent ; V4 : boîte rouge `#E0182D` ; V6 : étiquette blanche à texte noir ; V7 : surlignage orange `#F45C10` ; V5 : bande 16:9 + serif/sans black + jaune `#E6EE2A`).
2. **Remplacer `index.html` scène par scène** : garder le squelette stage + `.scene.clip` + `#captions` + scripts. Chaque scène = une `<section>` avec son `data-start`/`data-duration`.
3. **Réécrire `data.js`** : découper le script corrigé en groupes de 4–8 mots, un groupe = `{start, end, top, dark?, words:[{t, s, c}]}`. Les timestamps `t` sont ceux du JSON mot-à-mot de whisper.cpp (voir §6.4 pour la commande).
4. **Réécrire les blocs `// 2.` à `// 10.`** de `app.js` avec les mêmes primitives (`pop`, `countTo`, `tl.fromTo`, `tl.to`, `tl.set`). Conserver la ligne finale qui fixe la durée totale.
5. **Vérifier** : `npx hyperframes lint`, scrub dans `preview`, rendu, puis checklist QA.

## 5.8 Pièges connus

- **Toute animation doit être dans la timeline GSAP** : un `transition` CSS ou une `@keyframes` ne sera pas seekée et rendra fixe/noire.
- **Les `data-start`/`data-duration` des clips générés par JS** doivent être posés **avant** que le moteur ne lise le DOM (c'est le cas : `app.js` s'exécute de façon synchrone au chargement, avant l'initialisation du moteur). Ne pas différer la construction des captions dans un `setTimeout` ou `DOMContentLoaded` inutile (le script est en bas de `<body>`).
- **Pas de `gsap.to` hors timeline** : `gsap.to(el, …)` global créerait une animation non seekable. Toujours `tl.to(...)`.
- **Fondu/flou de sortie** : ne pas compter sur la disparition du clip à son `data-duration` pour faire un fondu ; animer explicitement `opacity`/`filter` avant.
- **Empilement des scènes (corrigé le 29/12/2026)** : l'index de track ne fixe pas l'ordre de peinture ; c'est l'ordre du DOM qui prime. Sans `z-index`, le Hook passait sous la grille sombre de Cara pendant le fondu (trou sombre de 3,15 à 3,33 s). `styles.css` pose désormais `#scene-hook` 12, `#scene-compare` 11, `#scene-why` / `#scene-platform` / `#scene-cta` 10 et `#captions` 30, et le CTA reste transparent sous le comparatif jusqu'à 40,82 s.
- **Fondus croisés (corrigé le 29/12/2026)** : pour Hook→Cara et Compare→CTA, le fond papier de la scène sortante doit s'effacer très vite (0,06–0,12 s) pendant que cartes, cadre, mascotte et curseurs s'effacent et se floutent en 0,18–0,20 s ; sinon le papier voile le titre de la scène entrante (« Commente » dans la référence est net dès 40,93 s). Le fantôme du comparatif reste net environ une image de plus dans les kits que dans la référence.
- **Sortie de Cloudflare vers Platform** : la scène Platform doit rester transparente (papier compris) pour laisser voir le fantôme flouté de Cloudflare ; en contrepartie, dans Remotion, le sous-titre « Et » est rendu hors du fondu d'entrée (sinon il apparaît 2–3 images trop tard).
- **Cache `.hyperframes/`** : le CLI (lint, render) recrée ce dossier à chaque exécution ; il n'y a pas de `.gitignore` dans `hyperframes/` et il doit être supprimé avant commit.
- **HTML très long** : `index.html` fait ~16 Ko et `styles.css` ~14 Ko, c'est normal pour une scène dense ; pour un nouveau projet, mieux vaut un fichier par scène ou garder ce format monolithique (les deux marchent, HyperFrames sert les fichiers statiques du dossier).
- **Vérifier sur des images pleine résolution indexées** : extraire avec `ffmpeg -i video -vf "select=eq(n\,N)" -vframes 1 img.png` et `t = N/30` (ou décoder en flux brut). Un `-ss` placé avant `-i` renvoie l'image suivante (décalage d'une image) et des vignettes réduites masquent les écarts de fondu ou de typographie.

---

# 6. Guide Remotion

## 6.1 Structure du kit `docs/rapport-references/remotion/`

```
remotion/
├─ package.json          remotion ^4, @remotion/cli ^4, react 18, typescript 5.5
├─ package-lock.json     versions verrouillées (Remotion 4.0.552 installé le 29/12/2026)
├─ .gitignore            node_modules/, out/, public/audio/ (jamais versionnés)
├─ remotion.config.ts    h264, crf 18, yuv420p, images PNG sans perte, concurrency 4, ANGLE
├─ tsconfig.json         strict, jsx react-jsx, moduleResolution Bundler, noEmit
├─ README.md             mode d'emploi, limites
└─ src/
   ├─ index.ts           registerRoot(RemotionRoot)
   ├─ Root.tsx           <Composition id="Download4" …1323 frames> + <Composition id="StyleShowcase" …270 frames>
   ├─ theme.ts           FPS=30, WIDTH=720, HEIGHT=1280, COLORS (d1..d9, d4 détaillé), FONTS, MOTION, s(sec)
   ├─ components/        8 fichiers (19 briques, voir §6.3)
   ├─ data/
   │  └─ download4Captions.ts  groupes de sous-titres de Download 4 (temps absolus) + captionGroupsFor(from, to)
   └─ scenes/
      ├─ Download4.tsx   exemple complet 44,1 s (9 scènes + BillingScene)
      └─ StyleShowcase.tsx  planche 9 s (V2, V3, V4, V5/V7)
```

## 6.2 Démarrer et rendre

```powershell
cd C:\video_IA\Yi-Studio\docs\rapport-references\remotion
npm install
npm run typecheck        # tsc --noEmit
npm run studio           # aperçu interactif (http://localhost:3000)
npm run render:download4 # -> out/download4.mp4
npm run render:showcase  # -> out/showcase.mp4
npm run still:download4  # -> out/download4.png (frame 150)
```

Rendu direct par la CLI (équivalent) :

```powershell
npx remotion render src/index.ts Download4 out/download4.mp4
npx remotion render src/index.ts StyleShowcase out/showcase.mp4
```

- **Exécuté et rendu le 29/12/2026** sur le poste de développement (Windows, Node 24.17, npm 11.13, FFmpeg 9.1) : `npm install` (Remotion 4.0.552, React 18.3.1, TypeScript 5.5), `npm run typecheck` OK, `npm run render:download4` → 1323 images, 720×1280, 30 i/s, 44,1 s, H.264 `yuv420p`, ≈ 1,5 Mo, en 1 à 2 min, **sans audio** ; `npm run render:showcase` et `npm run still:download4` OK. Voir le bilan des comparaisons à la référence au §7.1.
- Le premier rendu télécharge Chrome Headless Shell (`npx remotion browser ensure` si besoin).
- `remotion.config.ts` fixe H.264, CRF 18, `yuv420p`, des images intermédiaires **PNG** (sans perte) et la concurrence 4. Le format d'image JPEG (pourtant demandé avec `yuv420p`) faisait sortir l'encodeur en `yuvj420p` (plage complète) ; le PNG garantit le `yuv420p` attendu par la checklist QA. Pour l'audio, Remotion encode l'AAC dès qu'une `<Audio>` est présente.
- `node_modules/`, `out/` et `public/audio/` sont ignorés par `remotion/.gitignore` ; `package-lock.json` est versionné pour retrouver les versions testées.

## 6.3 API des composants

Tous les composants se placent dans une `<Sequence from={frameDebut} durationInFrames={n}>` et lisent `useCurrentFrame()` relatif à la séquence.

| Composant | Props principales | Rôle |
|---|---|---|
| `PaperGrid` | `variant?: 'light' \| 'dark' \| 'blueFade'`, `size?=48`, `gradientStartY?=520`, `children` | fond quadrillé 48 px (SVG pattern) clair, sombre ou dégradé CTA. |
| `KineticCaption` | `words: CaptionWord[]` (`text`, `start` absolu en s, `end?`, `style?: 'normal'\|'box'\|'serif'\|'highlight'`, `color?`), `sequenceStart?` (début absolu de la séquence, pour comparer aux timestamps absolus), `top?=170`, `size?=44`, `dark?`, `accent?`, `boxBackground?`, `activeColor?`, `pastColor?`, `align?`, `maxWidth?=600` | caption mot à mot : les mots futurs sont masqués, le mot courant pop (1,07→1 en 5 images), les mots dits passent en gris, `box` = boîte bleue, `serif` = serif italique accent, `highlight` = surlignage plein. |
| `Card` | `enterAt?` (frame relative, `<0` = déjà là), `exitAt?`, `from?: 'bottom'\|'left'\|'right'\|'scale'`, `distance?=30`, `style` (position/taille), `children` | carte blanche rayon 20, ombre `COLORS.d4.cardShadow`, entrée ressort (damping 18, stiffness 140, 18 frames) + sortie fondu/blur 8 px. Passer `style={{background, border}}` pour une variante sombre. |
| `CountUp` | `fromFrame`, `durationInFrames`, `start`, `end`, `mid?` (palier intermédiaire), `decimals?`, `prefix?`, `suffix?`, `style` | compteur tabulaire à ease-out cubic, séparateur de milliers `\u202F` ; `mid` pour un compteur à deux paliers (40 000 → 160 000 → 650 000). |
| `Pill` | `background?=bleu`, `color?`, `border?`, `size?=22`, `style`, `children` | pilule arrondie (badge, chip, compteur). |
| `Stamp` | `color?=rouge D1`, `rotate?=-8`, `size?=26`, `children` | tampon encadré incliné (« GRATUIT 0 € », « DANGER »). |
| `LineChart` | `width?=150`, `height?=96`, `progress` (0..1), `color?=bleu`, `strokeWidth?=5` | sparkline tracée par `strokeDashoffset` + point final. |
| `BarChart` | `bars?: number[]` (8 valeurs 0..1), `width?=470`, `height?=190`, `startFrame`, `staggerFrames?=2` | barres arrondies hachurées contour noir, montée ressort en cascade. |
| `Gauge` | `value` (0..100), `size?=180`, `stroke?=14`, `color?=violet`, `track?`, `startFrame?`, `children` | jauge circulaire (arc violet, valeur au centre). |
| `HBar` | `label`, `value`, `max`, `color?`, `delayFrames?`, `suffix?='×'`, `dark?=true` | barre horizontale comparative (libellé + valeur + piste). |
| `CheckPop` | `atFrame`, `color?`, `size?=26` | coche dans un cercle qui pop (`back.out`, 0,4→1). |
| `fadeIn(frame, at, dur=8)` | utilitaire | interpolation 0→1 ease-out cubic. |
| `VercelMark` / `VercelLogo` | `size` / `height`, `color?='#000'`, `style` | triangle / triangle + mot-symbole « Vercel » (tracking −0,055 em). |
| `CloudflareMark` / `CloudflareLogo` | `size` / `height`, `color?`, `style` | nuage dégradé `#FAAE3C → #F48120` / nuage + mot « Cloudflare ». |
| `ClaudeStar` / `ClaudeLogo` | `size` / `height`, `color?='#D97757'` / `color?=encre`, `style` | astérisque 12 branches / astérisque + mot « Claude ». |
| `MascotLineArt` | `width?=103`, `height?=121`, `color?='#0B0C0E'`, `strokeWidth?=3.2`, `style` | mascotte line-art SVG (approximation du portrait du créateur ; blanche sur fond sombre). |

`theme.ts` expose aussi `COLORS.d1` … `COLORS.d9` (palettes de toutes les familles), `FONTS` (`sans`, `sansRounded`, `sansCondensed`, `serif`, `serifItalic`, `mono`), `MOTION` (`micro 0.18`, `fast 0.3`, `standard 0.45`, `cardIn 0.55`, `exit 0.25`, `staggerWord 0.08`, `dissolveD4 0.3`) et `s(sec)` (secondes → frames à 30 i/s).

## 6.4 Lire et modifier `Download4.tsx`

Le fichier est découpé en scènes autonomes (`t = frame / fps` local, temps absolus pour les sous-titres), assemblées par `<Sequence>` à la fin :

```tsx
<Seq from={3.15} to={8.6}><CaraScene /></Seq>
<Seq from={0} to={3.6}><HookScene /></Seq>            {/* dessiné après Cara pour passer au-dessus pendant le fondu */}
<Seq from={8.2} to={13.0}><WhyScene /></Seq>
<Seq from={12.95} to={15.6}><BillingScene /></Seq>
<Seq from={15.6} to={23.6}><CloudflareScene /></Seq>
<Seq from={23.4} to={29.0}><PlatformScene /></Seq>
<Seq from={23.4} to={23.9}><KineticCaption groups={GROUPS.et} sequenceStart={23.4} … /></Seq>
<Seq from={28.9} to={36.8}><ClaudeScene /></Seq>
<Seq from={40.82} to={44.1}><CtaScene /></Seq>
<Seq from={36.6} to={41.08}><CompareScene /></Seq>    {/* dessiné après CTA : le comparatif reste au-dessus pendant sa sortie */}
```

`export const DOWNLOAD4_DURATION_IN_FRAMES = 1323;` (44,1 s × 30).

- Les groupes de sous-titres vivent dans `src/data/download4Captions.ts` (`DOWNLOAD4_CAPTIONS`, temps **absolus** ; `captionGroupsFor(from, to)` les filtre par scène). Les scènes reçoivent `sequenceStart` (début absolu de la `<Sequence>`) pour comparer aux timestamps absolus ; `GROUPS` en tête de `Download4.tsx` associe un groupe à chaque scène (`et` = « Et » / « Et surtout » 23,36–23,90, rendu hors du fondu d'entrée de Platform pour être net dès 23,40 ; `cta` à partir de 40,20 s).
- Les cartes utilisent `<Card enterAt={s(x)}>`, `CountUp` et `LineChart`/`BarChart` reçoivent des temps en images relatives (`s(x)`).
- Les durées et styles clés mesurés sur la référence (images indexées à 30 i/s) : sortie du Hook 3,15→3,33 (paliers 1 / 0,9 / 0,7 / 0,2 / 0) ; fondu papier de Why 8,20→8,45 (`cubic-out`) ; sortie Cloudflare 23,30→23,53 (décor) et 23,36→23,58 (facture) ; comparatif : Vercel s'estompe 39,27→39,47 jusqu'à opacité 0,60, cadre + curseur 39,27→39,50, pilule « Prends Cloudflare » 39,38→39,47 ; sortie croisée Compare→CTA : papier jusqu'à 40,84 puis contenu 40,84→41,02/41,06, CTA papier 40,82→40,94, dégradé 40,92→41,18, mascotte 40,95→41,17, titre « Commente » 40,82→40,92, boîte CLOUDFLARE 41,10→41,17, carte prompt 42,22→42,44.
- `SceneAudio` (en tête du fichier) est prêt à recevoir l'audio :

```tsx
import {Audio, staticFile} from 'remotion';
const SceneAudio: React.FC = () => (
  <>
    <Audio src={staticFile('audio/vo.mp3')} />
    <Audio src={staticFile('audio/music.mp3')} volume={0.18} />
  </>
);
```

Déposer les fichiers dans `public/audio/`, puis remplacer le `return null;` de `SceneAudio`. Cible : mix ≈ −17 dBFS RMS, musique à 0,15–0,2.

- **Calage mot à mot** : générer un JSON avec les timestamps mots de la voix :

```powershell
whisper-cli.exe -m ggml-small.bin -l fr -f vo.wav -oj -ojf -of vo_words
# → vo_words.json : transcription[].tokens ou segments[].tokens avec offsets en ms (selon la version)
```

Puis convertir chaque token en `{text, start: t_ms/1000}` et remplacer les `words` de la scène correspondante. Sans cela, les timestamps fournis (calés sur la référence Download 4) servent de modèle.

- **Polices** : `theme.ts` utilise Inter, Playfair Display, JetBrains Mono avec repli système. Pour un rendu identique partout, installer les polices ou ajouter `@remotion/google-fonts` :

```tsx
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import {loadFont as loadPlayfair} from '@remotion/google-fonts/Playfair_Display';
loadInter('normal', {weights: ['400', '500', '600', '700', '800'], subsets: ['latin']});
loadPlayfair('italic', {weights: ['600', '700', '800'], subsets: ['latin']});
```

## 6.5 Adapter à une autre vidéo

1. Copier `src/scenes/Download4.tsx` en `src/scenes/<Nom>.tsx`.
2. Choisir la palette dans `theme.ts` (`COLORS.dN`), adapter les composants : pour V8/V4 violet, passer `style={{background: COLORS.d8.carte, border: '1.5px solid ' + COLORS.d8.bord}}` aux `Card` ; pour V3, remplacer `PaperGrid` par un fond nuit + grille et `KineticCaption` avec `accent={COLORS.d2.vert}`, `boxBackground="transparent"` (voir `StyleShowcase.tsx`, slide `IdeSlide`).
3. Récrire les scènes avec les timestamps de `data/<id>.json` et `notes/<id>.md`.
4. Déclarer la nouvelle composition dans `Root.tsx` :

```tsx
<Composition id="MaVideo" component={MaVideo}
  durationInFrames={Math.round(duree_s * 30)} fps={30} width={720} height={1280} />
```

5. `npm run studio` pour vérifier, puis `npx remotion render src/index.ts MaVideo out/ma-video.mp4`.

**Autres formats** : le kit est calé sur 720×1280 avec des coordonnées en pixels absolus. Pour du 1080×1920, le plus sûr est d'envelopper chaque scène dans un conteneur `transform: scale(1.5); transform-origin: top left; width: 720px; height: 1280px` dans une composition 1080×1920, ou de recalculer les coordonnées (facteur 1,5).

## 6.6 Limites du kit Remotion

- **Exécuté et rendu** le 29/12/2026 (voir §6.2 et le bilan comparatif du §7.1) : `npm install`, `npm run typecheck`, `npm run render:download4`, `npm run render:showcase` et `npm run still:download4` passent sur le poste de développement. Il reste un kit de démonstration : non branché dans `yi/runtimes.py`, non testé sur un autre poste.
- **Polices non embarquées** : Inter, Playfair Display et JetBrains Mono ne sont pas fournies ; sans elles, le rendu utilise les polices système (largeurs et métriques différentes : « Pourquoi ? » reste à 72 px mais s'étale davantage, la boîte CTA « CLOUDFLARE » est plus étroite que dans la référence).
- **Mascotte** : `MascotLineArt` est une approximation vectorielle (trait plus fin, pas le visage réel) ; remplacer par le SVG original du créateur pour la fidélité au pixel (les 9 vidéos utilisent des mascottes différentes : cartoon D1/D8, line-art D4, mascotte Claude orange D5).
- **Sous-titres mot à mot approximés** : `KineticCaption` affiche des groupes découpés en morceaux d'au plus 22 caractères, un seul morceau à la fois, sans flou d'apparition/sortie ; l'algorithme exact de la référence (boîtes, largeur de ligne, fondu des mots) n'est pas répliqué. Conséquences mesurées : la ligne « pas de facture surprise. » est coupée en « facture surprise. » ; « Fais-moi confiance. » disparaît à 40,83 sans fondu (la référence l'efface jusqu'à 40,87) ; le mot « Et » isole est arrivé 2–3 images trop tard avant le correctif du 29/12 (désormais rendu hors du fondu de `PlatformScene`, net dès 23,40 comme la référence).
- **Audio non branché** : `SceneAudio` renvoie `null` ; les rendus de contrôle sont muets.
- **Maquettes non implémentées** : le kit fournit les briques génériques (cartes, captions, compteurs, data-viz, logos). Les maquettes propres à chaque vidéo (site « Know Your Honey », fenêtres Craft Anything, Claude Desktop, canvas n8n, timeline 6 pistes, livre 3D, appli Blink…) sont décrites dans `notes/<id>.md` et à reconstruire en JSX/CSS/SVG.
- **`StyleShowcase`** est une planche de démonstration (textes d'exemple) et non une reproduction d'une référence ; elle sert à vérifier visuellement les briques de 4 familles.

---

# 7. HyperFrames ou Remotion : que choisir ?

| Critère | HyperFrames | Remotion |
|---|---|---|
| Langage | HTML + CSS + SVG + **GSAP** (JS) | **React / TypeScript / TSX** |
| Build | aucun | bundler Remotion (webpack interne) |
| Licence | Apache-2.0 | open source, **gratuit ≤ 3 salariés** (voir `REGISTRE_CAPACITES.md`) |
| Rendu | CLI `hyperframes render` (FFmpeg) | CLI `remotion render` (Chrome headless + FFmpeg) |
| Prérequis | Node ≥ 22.19 + FFmpeg + GSAP | Node ≥ 18 + Chrome headless (auto) |
| Force | maquettes HTML/CSS/SVG très riches, timelines GSAP, itération rapide sans build, contrôle fin du seek | composants réutilisables typés, données JSX, écosystème React, audio natif `<Audio>`, `spring`, `Sequence` |
| Faiblesse | pas de typage, DOM à la main, pièges de seek (tout doit être dans la timeline) | installation plus lourde (node_modules, Chrome), licence payante au-delà de 3 salariés |
| Idéal pour | V6 canvas n8n (SVG), V5 éditorial (mise en page HTML), V2/V3 rapides à styliser en CSS | V1/V7 (PiP vidéo + couches React), V4 (cartes data), tout ce qui réutilise des composants et des données |

**Recommandation pratique** : pour une nouvelle vidéo, choisir le moteur selon l'équipe — si le monteur écrit HTML/CSS/GSAP, prendre **HyperFrames** (partir de `hyperframes/`) ; si le monteur écrit React/TS, prendre **Remotion** (partir de `remotion/`). Pour les vidéos **V1/V7 avec PiP vidéo du créateur**, Remotion est plus direct (`<OffthreadVideo>` + séquences). Pour **V6 (canvas n8n)** et **V5 (spot 16:9)**, HyperFrames est plus léger. Les deux kits partagent exactement les mêmes tokens (`design-tokens.json`) et la même structure narrative, donc une vidéo peut être portée de l'un à l'autre.

## 7.1 Retour d'expérience des rendus réels (Download 4)

Les deux kits ont été installés, lancés et rendus le **29 décembre 2026** sur le poste de développement (Windows, Node 24.17, npm 11.13, FFmpeg 9.1), puis comparés à la référence locale `references/Reference/Download 4.mp4` **image par image** (images pleine résolution indexées `n`, `t = n/30` ; mesures de pixels et planches côte à côte, pas de vignettes). Les vidéos de référence ne sont ni copiées ni versionnées ; les rendus de contrôle restent hors dépôt (`out/` pour Remotion, `%TEMP%` pour HyperFrames).

### Ce qui a été exécuté

| Contrôle | Remotion | HyperFrames |
|---|---|---|
| Version | `remotion` 4.0.552 (npm, `package-lock.json` versionné) | `npx -y hyperframes@latest` 0.10.80 (Apache-2.0) |
| Installation | `npm install` (node_modules local ignoré) | aucune (CLI via `npx`) |
| Vérification | `npm run typecheck` OK | `lint` : **0 erreur, 10 avertissements** (composition longue, sous-compositions suggérées) |
| Rendu Download 4 | `npm run render:download4` : 1323 images, 720×1280, 30 i/s, 44,1 s, H.264 `yuv420p`, ≈ 1,5 Mo, 1–2 min, sans audio | `render .` : 1323 images, 720×1280, 30 i/s, 44,1 s, H.264 `yuv420p`, ≈ 2,0 Mo, ≈ 1 min 20–30 s (3 workers), sans audio |
| Autres sorties | `render:showcase` (planche 9 s) et `still:download4` (PNG image 150) OK | — |

### Correctifs apportés après comparaison

- **Empilement HyperFrames** : `z-index` par scène (`hook` 12, `compare` 11, `why`/`platform`/`cta` 10, `captions` 30) ; le Hook n'est plus recouvert par la grille sombre de Cara pendant le fondu 3,15→3,33 s.
- **Hook → Cara** : sortie du Hook en paliers (3,15→3,33), fond clair → sombre mesuré quasi identique à la référence (moyenne d'image 237 / 221 / 185 / 124 / 76 / 46 / 31 contre 237 / 221 / 184 / 117 / 50 / 16 / 16).
- **Pourquoi ?** : fondu du papier `8,20→8,44` (`power3.out` HF, `cubic-out` Remotion), mesures alignées à ±1 image (médiane 82/150/207/237/255 dans la référence, 98/160/203/231/253 en Remotion, 123/189/227/245/255 en HyperFrames).
- **Cloudflare → Platform** : sortie floutée de Cloudflare (décor 23,33→23,58, facture 23,36→23,58, « Pas de surprise » 23,52→23,63) et papier Platform en fondu 23,40→23,55 ; le fantôme reste visible jusqu'à ~23,50 comme dans la référence.
- **Sous-titres** : ajout de « Et » (23,37→23,73) et « Et surtout » (23,73→23,90), remplacement de « facture surprise. » par « pas de facture surprise. » jusqu'à 23,33, correction de « stresser » (38,77), ajout du groupe « Commente / Cloudflare » (40,87 / 41,13) ; « bien » et « stresser » en serif (grisés une fois dits), « surprise. » en serif bleu ; dans Remotion, « Et » est rendu hors du fondu de `PlatformScene` (net dès 23,40 au lieu de 23,50).
- **Comparatif** : Vercel s'estompe 39,27→39,47 jusqu'à opacité 0,60 (rapport d'encre 0,60 dans la référence, 0,60 en Remotion, 0,64 en HyperFrames), cadre + curseur 39,27→39,50, pilule « Prends Cloudflare » 39,38→39,47, sous-titre « Pour lancer ton projet » 38,68–38,88, « Fais-moi confiance. » jusqu'à 40,83.
- **Compare → CTA** : papier du comparatif effacé très vite (40,82→40,88 HF, 40,84 Remotion) pour ne pas voiler le titre ; contenu effacé/flouté 40,84→41,02 ; CTA papier 40,82→40,94, dégradé 40,92→41,18 (HF 40,96→41,26), mascotte 40,95→41,18 (Remotion) et 40,96→41,18 (HF, `power2.out`), titre « Commente » 40,82→40,92, boîte CLOUDFLARE 41,10→41,18, carte prompt 42,22→42,44. Sur le rendu final, l'encre du titre CTA suit la référence à ~1 image près (référence 537k/1051k/1558k/1620k aux images 1226–1229 ; Remotion 588k/1038k/1577k/1692k ; HyperFrames 465k/1473k/1742k/1793k) et la mascotte apparaît à ±1 image (progression 3/21/49/70/80/90/95 % dans la référence, 15/27/40/55/69/85/96 % en Remotion, 3/32/51/66/77/84/89 % en HyperFrames aux images 1229–1235).
- **Format de sortie Remotion** : en format d'image JPEG, l'encodeur H.264 sortait du `yuvj420p` malgré `yuv420p` demandé ; `remotion.config.ts` produit maintenant ses images intermédiaires en PNG, et le MP4 de contrôle est bien en H.264 `yuv420p` (comme HyperFrames).

### Écarts résiduels mesurés (assumés)

- **Polices** : sans Inter / Playfair Display / JetBrains Mono, les largeurs diffèrent (titre et boîte « CLOUDFLARE » du CTA plus étroits, texte des cartes et sous-titres plus large) ; les valeurs absolues d'encre ou de pixels bleus ne sont donc pas comparables, seules les chronologies le sont.
- **Mascotte** : `MascotLineArt` (trait fin) donne ~20–25 % d'encre en moins que la mascotte de la référence ; les chronologies d'apparition restent à ±1 image.
- **Sous-titres** : groupe « pas de facture surprise. » coupé en « facture surprise. » (découpage à 22 caractères) ; pas de flou d'apparition/sortie (la boîte CLOUDFLARE est nette dès son apparition, la référence l'amène en flou sur ~2 images) ; « Et » et « Et surtout » sont nets chez les kits alors que la référence les amène en flou ; petite image blanche à 23,367 (la référence y montre « Et » flou) ; « Fais-moi confiance. » s'efface à 40,83 au lieu de 40,87 ; les mots serif passés (« bien », « stresser ») restent légèrement bleutés (`#8FA2C0`) au lieu de gris dans la référence.
- **Chronologies** : les animations de cartes, cadres, pilules et mascottes sont calées à **±1 à 2 images** (33–66 ms) ; la pilule « Prends Cloudflare » d'HyperFrames est ~0,5 image en avance, le cadre bleu du comparatif démarre ~2 images plus tard en Remotion (1181 contre 1178–1179), la sortie de Cloudflare vers Platform est ~2–3 images plus tardive en Remotion et ~1 image en HyperFrames ; le fantôme du comparatif pendant le fondu est un peu plus net dans les kits que dans la référence.
- **Audio** : absent des deux rendus (vocal, musique et SFX à brancher, voir §5.6 et §6.4).

### Reste à faire avant une adoption

1. Embarquer les polices (`@remotion/google-fonts` ou `.woff2` + `@font-face` dans HyperFrames).
2. Remplacer la mascotte par le SVG du créateur et brancher la voix, la musique et les SFX (niveaux −16 à −17,5 dBFS RMS, musique 0,15–0,2).
3. Refaire l'algorithme exact des sous-titres mot à mot (découpage, flous, boîtes) si la fidélité au pixel est exigée.
4. Tester sur un autre poste, puis seulement envisager l'intégration dans `yi/runtimes.py` (les deux moteurs restent des **candidats**).

---

# 8. Checklist QA et contrôle final

La checklist complète, à dérouler avant chaque livraison, est dans **`docs/rapport-references/CHECKLIST_QA.md`** (7 sections : Format, Design, Captions, Structure, Motion, Audio, Vérification finale sur le MP4). Points bloquants à retenir :

- **Technique** : 720×1280, 30 i/s exact, H.264 `yuv420p`, AAC 44,1 kHz stéréo, durée conforme à la famille ; pas de noir accidentel ni de gel > 0,3 s.
- **Design** : palette conforme à `design-tokens.json` (vérifier 5 pixels au hasard), grille 48 px si V2/V3, rayons 20–26 px, ombres douces, safe areas 90–120 px.
- **Captions** : français correct (relire les SRT, corriger les noms propres), 1–4 mots, 2 lignes max, mot-clé surligné au moment où il est dit (± 2 images), mots dits grisés.
- **Structure** : hook 0–3 s, preuve chiffrée dans les 8 premières secondes, 2–5 blocs, CTA commentaire dans les 8 dernières secondes, signature si la référence en a.
- **Motion** : entrée de carte 0,4–0,55 s ease-out/ressort, sortie blur 0,25 s ou cut, pas de mouvement linéaire mou, transitions conformes à la famille.
- **Audio** : intégré −16 à −17,5 dBFS (cible −17), crête ≤ −1 dBFS, musique 0,15–0,2 sous la voix, 6–40 SFX selon la famille, calage SFX ± 2 images, pas de saturation/silence.
- **Contrôle final** sur le MP4 rendu :

```powershell
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate,channels -of default=noprint_wrappers=1 out.mp4
ffmpeg -i out.mp4 -af loudnorm=print_format=summary -f null - 2>&1 | Select-String "Input Integrated|Input True Peak"
ffmpeg -ss 2 -i out.mp4 -frames:v 1 out_002.png   # répéter à 5 timestamps (début, 25 %, 50 %, 75 %, fin)
```

---

# 9. Limites, incertitudes et erreurs de rea-video corrigées

## 9.1 Bilan des verdicts rea-video vs réalité

| Vidéo | Verdict rea (production) | Réalité (revue visuelle) | Verdict conservé ? |
|---|---|---|---|
| D1 Craft Anything | live/AI 67 % + code 33 % | **motion code + maquettes HTML/CSS/SVG** (+ captures stylisées du site cible) | non |
| D2 5 repos | code 74 % / screen 17 % / 3D 9 % | **motion code** (le « 3D » = cube Rubik dessiné en CSS/3D) | oui (à préciser : 100 % code) |
| D3 T3 Code | 3D 60 % + IA 36 % | **tournage réel + maquettes UI animées + sous-titres** | non |
| D4 Vercel/Cloudflare | code 100 % (confiance 0,90) | **motion code** | oui |
| D5 10 dépôts | 3D 68 % + IA 32 % | **tournage (PiP + plein cadre) + motion design** ; 1 mascotte/téléphone en perspective | non |
| D6 Agents SEO | code/template 100 % | **canvas n8n + motion code** | oui |
| D7 Blink | code 85 % / still 8 % / AI 5 % / 3D 2 % | **cartes HTML + photos N&B + captures UI + 1 plan 3D** | oui (préciser les photos) |
| D8 Nemotron 3 | screen 85 % / code 15 % | **motion code + cartes dessinées + mascotte cartoon** | non |
| D9 Configurer Claude | 3D 71 % / screen 26 % / code 3 % | **maquettes UI + PiP photo + livre 3D final** | non |

Autres limites de rea déjà citées : voix/musique parfois non détectées (D1, D3, D5, D8, D9, D7), SFX sous-détectés (D8 : 1 pop), sous-titres OCR manquants (D9 : 5–6 lignes), durée D1 41,9 s au lieu de 40,67 s, découpage en plans inadapté aux scènes continues (D6, D8).

## 9.2 Corrections de transcription (whisper.cpp small, `-l fr`)

| Vidéo | Whisper | Correction retenue |
|---|---|---|
| D1 | appliques, Cloud Code, commente clone | applis, Claude Code, commente CLONE |
| D2 | cinétique, réanimate, motion maxing, Whisperix, bits, calme, Bartelomiu, astucia | Cinétique, Reanimate, Motion Maxxing, WhisperX, beats, cale, Barthélemy (à confirmer), astuces IA |
| D3 | Cloud Code, tes trois, harnesses, à 10, envers de mon travail | Claude Code, T3 Code, harness, à T3, l'avenir du travail (à réécouter) |
| D4 | Versel, 96 000 (SRT) / 96 280 (écran) | Vercel, 96 280 $ (écran) |
| D5 | Cloudcode, FFM PEG, des JZAP, Raw.js, Cloud vidéo, Airshot, 3JS, chaque test | Claude Code, FFmpeg, GSAP, rough.js, claude-video, earshot, three.js, chaque texte |
| D6 | il y leur site, fishmaps, chat GPT, qui appelait | il lit leurs sites, fiches Maps, ChatGPT, qui appeler |
| D7 | JETGPT, Lia, Paul Hébastein, Tout vide, branchez | ChatGPT, Léa/l'IA, Paul et Bastien, Tout vit, branchés |
| D8 | Cloud Code, débeugage | Claude Code, débogage |
| D9 | les charges, promes, une a pas respecté, Treg | télécharge, prompts, si une n'est pas respectée, Treq (nom d'outil incertain) |

## 9.3 Incertitudes non levées (à vérifier à l'écoute / à l'œil sur les fichiers d'origine)

1. **Musiques** : seules D2 (141,6 BPM, Fa M) et D4 (129,2 BPM, Fa M) et D7 (83,4 BPM, Fa M) sont détectées ; pour D1, D3, D5, D6, D8, D9, le bed est non détecté ou absent : écouter avant de choisir un morceau. Les morceaux ne sont pas identifiés (utiliser des équivalents libres de même tempo/tonalité).
2. **Voix** : D4 est probablement une voix TTS jeune (f0 175 Hz) ; D7 est posée (publicitaire) ; D3 est une voix humaine grave ; D8/D9 non détectées. Le timbre exact n'est pas garanti par rea.
3. **Mascottes** : les illustrations cartoon (D1, D8, mascotte Claude D5) ne sont pas fournies ; le SVG D4 est une approximation. Un illustrateur ou une génération d'image (puis vectorisation) est nécessaire pour une fidélité au pixel.
4. **Textes de maquettes** : issus de l'OCR et de la revue visuelle ; quelques libellés minuscules (6–12 px) ou mal reconnus sont signalés par « à vérifier » dans les fiches (ex. « Lamba »/« Lambda », « Avisto »/« Avis », « nordved.B100 », « Treq », « Baptiste Simard »).
5. **Noms propres incertains** : « Barthélemy » (D2), « l'avenir du travail » (D3), « Treq » (D9).
6. **Kits exécutés et comparés depuis (29/12/2026)** : le projet Remotion et la composition HyperFrames ont été installés, vérifiés (`typecheck`, `lint`) et rendus sur Download 4, puis comparés image par image à la référence ; les écarts résiduels (polices non embarquées, mascotte vectorielle, audio absent, sous-titres approximés, chronologies à ±1–2 images) sont listés au §7.1. Les moteurs ne sont pas branchés dans `yi/runtimes.py` et n'ont pas été testés sur un autre poste.
7. **Download 7** : le spot est un 16:9 letterboxé ; les coordonnées internes de la bande utile (y 437–842) sont mesurées, mais les cartes à l'intérieur de la bande sont décrites en proportions, pas au pixel.
8. **Palettes** : les couleurs « mesurées » viennent d'un échantillonnage PNG ; préférer les valeurs `reco` de `design-tokens.json` pour une charte propre et constante.

## 9.4 Ce qui n'a pas été fait (et pourquoi)

- **Pas de vidéos de référence versionnées** ni envoyées à un tiers : elles restent dans `references/Reference/` (hors git) ; les rendus de contrôle restent locaux (`out/` ignoré pour Remotion, `%TEMP%` pour HyperFrames).
- **Pas d'adoption des moteurs** : les kits Remotion et HyperFrames ont été exécutés et rendus (§7.1), mais aucun des deux n'est branché dans `yi/runtimes.py` ni testé sur un autre poste ; ils restent des candidats (`docs/REGISTRE_CAPACITES.md`).
- **Pas de fidélité au pixel** : polices non embarquées (repli système), mascotte vectorielle approximative, audio absent, sous-titres mot à mot approximés par morceaux (§7.1).
- **Pas de test sur les 8 autres références** : seul Download 4 est livré comme exemple complet ; les autres familles sont décrites (§4, §5.7, §6.5) et illustrées par `StyleShowcase`.

---

# 10. Annexes : index des fichiers et correspondances

## 10.1 Index des fichiers livrés

| Chemin (relatif à `C:\video_IA\Yi-Studio\`) | Contenu |
|---|---|
| `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` | ce rapport |
| `docs/rapport-references/design-tokens.json` | tokens : canvas, 7 familles, couleurs mesurées/recommandées par vidéo, typo, grilles, composants, motion, audio, packaging |
| `docs/rapport-references/data/download.json` … `download-9.json` | 9 JSON : `id`, `lecture_critique`, `source`, `summary`, `shots`, `audio` (voix, musique, `sfx_events` horodatés), `packaging` (cues OCR), `captions_ocr_brutes` |
| `docs/rapport-references/notes/download.md` … `download-9.md` | notes visuelles détaillées par vidéo (source des fiches §4) |
| `docs/rapport-references/extraits-rea/download.md` … `download-9.md` | extraits lisibles des sorties rea (plans, OCR, audio, narration, palette) |
| `docs/rapport-references/transcripts/download.srt`/`.txt` … `download-9.srt`/`.txt` | transcripts français (whisper.cpp small ; `download-4` a `.srt` seulement) |
| `docs/rapport-references/remotion/` | kit Remotion : thème, 8 fichiers de composants (19 briques), `Download4.tsx`, `StyleShowcase.tsx`, `Root.tsx`, `src/data/download4Captions.ts`, config, `package-lock.json`, `.gitignore`, README (testé et rendu le 29/12/2026) |
| `docs/rapport-references/hyperframes/` | composition HyperFrames Download 4 : `index.html`, `styles.css`, `data.js`, `app.js`, README (lint + rendu le 29/12/2026) |
| `docs/rapport-references/SKILL_REPRODUIRE_REFERENCES.md` | skill copiable (procédure de production d'une nouvelle vidéo dans un style) |
| `docs/rapport-references/CHECKLIST_QA.md` | checklist QA de livraison |
| `docs/REFERENCES.md` | registre des 9 références (mis à jour) |
| `skills/monter/bibliotheque/<id>/` | 9 fiches de style Yi-Studio (format court, lues par `yi reference`) |
| `docs/REGISTRE_CAPACITES.md` | licences HyperFrames (Apache-2.0) et Remotion (gratuit ≤ 3 salariés) |

## 10.2 Correspondance id ↔ fichier ↔ famille

| Id | Fichier source | Famille | Transcript | Notes | Données | Extrait rea |
|---|---|---|---|---|---|---|
| `download` | `Download.mp4` | V4 rouge | `transcripts/download.srt` | `notes/download.md` | `data/download.json` | `extraits-rea/download.md` |
| `download-2` | `Download 2.mp4` | V3 Motion IDE | `transcripts/download-2.srt` | `notes/download-2.md` | `data/download-2.json` | `extraits-rea/download-2.md` |
| `download-3` | `Download 3.mp4` | V1 PiP | `transcripts/download-3.srt` | `notes/download-3.md` | `data/download-3.json` | `extraits-rea/download-3.md` |
| `download-4` | `Download 4.mp4` | V2 papier quadrillé | `transcripts/download-4.srt` | `notes/download-4.md` | `data/download-4.json` | `extraits-rea/download-4.md` |
| `download-5` | `Download 5.mp4` | V1 PiP noir/bleu | `transcripts/download-5.srt` | `notes/download-5.md` | `data/download-5.json` | `extraits-rea/download-5.md` |
| `download-6` | `Download 6.mp4` | V6 canvas n8n | `transcripts/download-6.srt` | `notes/download-6.md` | `data/download-6.json` | `extraits-rea/download-6.md` |
| `download-7` | `Download 7.mp4` | V5 éditorial 16:9 | `transcripts/download-7.srt` | `notes/download-7.md` | `data/download-7.json` | `extraits-rea/download-7.md` |
| `download-8` | `Download 8.mp4` | V4 violet | `transcripts/download-8.srt` | `notes/download-8.md` | `data/download-8.json` | `extraits-rea/download-8.md` |
| `download-9` | `Download 9.mp4` | V7 tutoriel orange | `transcripts/download-9.srt` | `notes/download-9.md` | `data/download-9.json` | `extraits-rea/download-9.md` |

## 10.3 Régénérer les données (pour mémoire, sans rea-video)

Les scripts de production sont dans `C:\video_IA\rea-out\scripts\` (hors dépôt) : `build_data.py` (JSON structurés), `summarize.py` (résumé compact des `breakdown.json`), `extract.py` (extraits lisibles), `measure_all.py` (mesures de palettes), `make_sheets.ps1` (planches contact). Les sorties brutes rea sont dans `C:\Users\HP\.local\share\yi-runtime\rea-video\out\<id>\` (`breakdown.json`, `report.md`). Aucun de ces chemins n'est nécessaire pour reproduire une vidéo : le rapport et ses annexes suffisent.

## 10.4 Maintenance

- Pour ajouter une dixième référence : dupliquer le schéma d'analyse (`data/<id>.json`, `notes/<id>.md`, `extraits-rea/<id>.md`, transcript corrigé), ajouter la famille ou la variante au §2.3 et les tokens dans `design-tokens.json`, puis compléter §4 et le tableau §2.1.
- Les valeurs `mesure` de `design-tokens.json` sont des relevés ; les valeurs `reco` sont les valeurs à utiliser pour produire. En cas d'écart, suivre `reco`.
- Le rapport est daté du 29 décembre 2026 (version 1.1 ; version 1.0 du 28 décembre 2026) : toute modification des kits (Remotion/HyperFrames) doit être répercutée dans le §5, le §6, le §7.1 et le README du kit concerné.

---

*Fin du rapport.*
