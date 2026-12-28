# Références de style

Le projet apprend des vidéos de référence : on les analyse, on en tire une **fiche de style** courte, et cette fiche guide
le motion design et le montage des Shorts. Une fiche est versionnée avec le pack, donc récupérée sur n'importe quel PC.

À ne pas confondre avec la **bibliothèque de moments du créateur** (`yi/montage/references.py`, `index.sqlite`, réglée par
`[montage] references` dans `yi.toml`) : celle-là indexe ses propres extraits et c'est elle que cite `reference` dans
`realisation.json`. Les fiches de style, elles, décrivent des vidéos de référence entières et vivent dans le pack.

> **Rétro-ingénierie complète** : les 9 références ont été analysées en détail (rea-video + revue visuelle + transcriptions
> whisper.cpp local). Le rapport autonome est **[`docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md`](RAPPORT_RETRO_INGENIERIE_REFERENCES.md)** ;
> ses annexes (tokens, données, notes, transcripts, kits Remotion et HyperFrames, skill, checklist QA) sont dans
> **[`docs/rapport-references/`](rapport-references/)**. Tout ce qui suit n'est que le registre court utilisé par `yi reference`.

## Où ranger

```
skills/monter/bibliotheque/
  <id>/
    fiche.json      données structurées (lues par le code)
    fiche.md        résumé lisible (lu par l'agent et le créateur)
```

L'`id` est stable : `slug` du nom de fichier, débarrassé du préfixe de téléchargement (`download-2`, `download-5`).

## Comment analyser

```powershell
python bin\yi reference analyser "references\Reference\<vidéo>.mp4"
python bin\yi reference analyser "<vidéo>" --id download-3 --analyse "$HOME\.local\share\yi-runtime\rea-video\out\ref3"
python bin\yi reference lister
python bin\yi reference montrer <id>
python bin\yi reference verifier
```

L'analyse utilise **rea-video** (outil requis, voir `docs/OUTILS.md`) : il découpe la vidéo en plans, sépare voix / musique
/ effets, lit les textes à l'écran et mesure le rythme. Son `breakdown.json` est gardé dans le runtime local
(`%USERPROFILE%\.local\share\yi-runtime\rea-video\out\<id>\`), jamais dans git. `yi reference` le lit et en extrait une
fiche. Si rea-video manque, la commande s'arrête avec la commande d'installation exacte : pas d'analyse approximative.

- `--analyse <dossier>` : réutilise un `breakdown.json` déjà produit (relance instantanée ; `--forcer` ne réécrit que la
  fiche, il ne relance pas l'analyse) ;
- sans `--analyse` : relance `rea-video decompose <vidéo> -o <out> --lang en` si le breakdown manque ou avec `--forcer` ;
- une fiche existante avec une autre empreinte SHA-256 est refusée sans `--forcer` ou un autre `--id`.

**Limites connues de la chaîne** (détaillées au §1 et §9 du rapport) :

- rea-video n'existe qu'en `zh` / `en` (lancé avec `--lang en` sur des vidéos françaises) : voix et musique parfois non
  détectées, SFX sous-détectés, sous-titres OCR incomplets, découpage en plans inadapté aux scènes continues, et verdicts
  de production (« 3D + IA », « screen recording ») souvent faux — les fiches Yi gardent le verdict brut de rea-video ; la
  lecture corrigée est dans le champ `lecture_critique` de `docs/rapport-references/data/<id>.json`, dans le tableau du §9.1
  du rapport et dans chaque fiche détaillée §4.x ;
- **transcription française** : faite hors rea-video avec **whisper.cpp** local (`ggml-small.bin`, `-l fr`), puis corrigée à
  la main (noms propres, sigles) — les coquilles restantes sont listées au §9.2 du rapport ;
- **pas de VLM** dans rea-video : la lecture visuelle (maquettes, couleurs, typo, animations) a été faite par revue humaine
  image par image, consignée dans `docs/rapport-references/notes/<id>.md` ;
- les vidéos de référence restent locales (`references/Reference/`, hors git) et ne sont jamais envoyées à un tiers.

## Ce que contient une fiche

- **source** : fichier, empreinte SHA-256, durée, format, images par seconde, ratio ;
- **production** : part de rendu code, de capture d'écran, de 3D, d'IA, de tournage ;
- **rythme** : nombre de plans, coupes par minute, durée médiane, plus long et plus court plan ;
- **plans** : bornes, durée, transition d'entrée ;
- **textes** : lignes de sous-titres, mots par ligne (médiane sur les lignes de 2 mots et plus ; les lignes d'un seul mot
  viennent souvent d'une lecture mot à mot et sont comptées à part), entrées (hard in, type-on, fade, pop), couleurs ;
- **son** : BPM, part des coupes sur un beat, effets et leur famille, effets calés sur un texte ou sur une coupe ;
- **règles** : ce qu'il faut retenir pour nos vidéos, en phrases courtes.

## Les neuf références du créateur

Dossier `references/Reference/` (hors git), neuf vidéos **720×1280 à 30 i/s** (H.264/AAC), analysées par rea-video.

| Id | Fichier | Durée | Famille | Sujet | Fiche | Rapport |
|---|---|---|---|---|---|---|
| `download` | `Download.mp4` | 40,67 s | V4 sombre néon rouge + mascotte | Craft Anything : reverse engineering d'applis/sites par agent | `skills/monter/bibliotheque/download/` | §4.1 |
| `download-2` | `Download 2.mp4` | 40,67 s | V3 Motion IDE | 5 dépôts GitHub pour faire de Claude un motion designer | `skills/monter/bibliotheque/download-2/` | §4.2 |
| `download-3` | `Download 3.mp4` | 75,13 s | V1 face caméra + maquettes UI | T3 Code : Claude Code, Codex et Antigravity dans une seule app | `skills/monter/bibliotheque/download-3/` | §4.3 |
| `download-4` | `Download 4.mp4` | 44,10 s | V2 papier quadrillé + mascotte line-art | Vercel vs Cloudflare : la facture qui explose (96 280 $) | `skills/monter/bibliotheque/download-4/` | §4.4 |
| `download-5` | `Download 5.mp4` | 51,20 s | V1 face caméra + overlays (noir/bleu) | 10 dépôts GitHub pour monter ses vidéos avec Claude Code | `skills/monter/bibliotheque/download-5/` | §4.5 |
| `download-6` | `Download 6.mp4` | 55,23 s | V6 canvas de workflow n8n | Équipe d'agents IA SEO (recherche, stratégie, rédaction, correction, publication) | `skills/monter/bibliotheque/download-6/` | §4.6 |
| `download-7` | `Download 7.mp4` | 53,17 s | V5 éditorial crème / noir / jaune (16:9 letterboxé) | Spot B2B Blink : « Prenez de l'avance » | `skills/monter/bibliotheque/download-7/` | §4.7 |
| `download-8` | `Download 8.mp4` | 34,30 s | V4 sombre néon violet + mascotte | NVIDIA Nemotron 3 Ultra : open source, gratuit, 1 M de tokens | `skills/monter/bibliotheque/download-8/` | §4.8 |
| `download-9` | `Download 9.mp4` | 73,97 s | V7 tutoriel clair à surlignage orange | Configurer Claude comme un pro en 5 étapes (+ étape zéro) | `skills/monter/bibliotheque/download-9/` | §4.9 |

Chiffres clés (détail au §2.1 du rapport) : loudness −16,3 à −17,6 dBFS RMS, crêtes −0,5 à −3,0 dBFS ; SFX 1 à 40 selon la
vidéo (whoosh dominants sur D2, D9) ; musiques détectées par rea sur D2 (141,6 BPM, Fa M), D4 (129,2 BPM, Fa M) et D7
(83,4 BPM, Fa M) seulement.

## Les sept familles de style

| Famille | Références | Signature |
|---|---|---|
| **V1** Face caméra + maquettes UI | D3, D5, D9 | PiP du créateur (ou plein cadre) + scène de motion design au-dessus ; D3 = fonds unis par chapitre, D5 = noir + halo bleu, D9 = beige + surlignage orange |
| **V2** Papier quadrillé + cartes + mascotte line-art | D4 | grille 48 px claire/sombre, cartes blanches, bleu `#3283FE`, captions en haut avec boîtes bleues et serif italique |
| **V3** Motion IDE | D2 | fond nuit, faux IDE/timeline 6 pistes, orange Claude + vert, captions en haut encadrées |
| **V4** Sombre néon + mascotte cartoon | D1 (rouge), D8 (violet) | fond sombre, accent néon, mascotte cartoon en bas, cartes data, gros chiffres |
| **V5** Éditorial crème / noir / jaune fluo | D7 | 16:9 letterboxé, serif italique + sans black, photos N&B, surlignage jaune `#E6EE2A` |
| **V6** Canvas de workflow n8n | D6 | canvas bleu nuit, nœuds reliés, badge horloge, captions sur étiquette blanche |
| **V7** Tutoriel clair à surlignage orange | D9 | fond beige, mockups macOS blancs, PiP photo, captions noires sur blocs orange `#F45C10` |

## Ce que Download 2 nous apprend

- sous-titres courts, médiane **3 mots** sur les lignes de 2 mots et plus, entrée franche (`hard in` ×18), quelques
  `type-on` ×2, `fade in` et `scale pop` ×1 ;
- **mot-clé coloré** pendant qu'il est prononcé ;
- `wipe` et `flash` de **0,2 s** aux moments forts, `jump cut` ailleurs ;
- **whoosh** sur l'apparition d'un texte (21 whoosh sur 35 effets), clics sur les pops, 11 effets calés sur du texte ;
- musique à **142 BPM**, 18 % des coupes sur un beat, coupes rapprochées en fin de vidéo.

Download 5 confirme le calage son/texte : **23 effets sur 26** tombent sur l'apparition d'un texte (clics ×13, pops ×6,
whoosh ×3), avec 53 lignes de sous-titres (OCR). Sa production réelle est **tournage du créateur (PiP + plein cadre) +
motion design HTML/CSS/SVG** (un seul élément 3D stylisé) — et non « 3D + IA » comme l'affichait le premier verdict rea,
corrigé depuis.

Ces règles vont dans le gabarit de sous-titres et la palette de sons du moteur `motion_dom` (rôles déjà prévus : `mot`,
`glisse`, `transition`, `clic`, `impact`).

## Ce qu'on copie de rea-video

- **copié** : la lecture du `breakdown.json` (plans, textes, effets, rythme) et le calcul des parts de production — du
  Python pur, sans dépendance (`yi/reference.py`) ;
- **externe** : le moteur d'analyse lui-même (OpenCV, onnxruntime, modèles) — voir `docs/OUTILS.md`.

Tests : `tests/test_reference.py` (fiche, bibliothèque, outil requis, commande simulée).

## Délégation (reprise et clôture)

L'analyse de **Download 3** et **Download 4**, initialement déléguée faute de puissance sur le PC de développement
(`docs/DELEGATION.md`, tâche D1), a finalement été réalisée avec les huit autres références : rea-video (`--lang en`) +
whisper.cpp local pour le français + revue visuelle. Les 9 fiches sont à jour (`yi reference lister`), les 9 analyses
rea sont dans le runtime local et leurs extraits dans `docs/rapport-references/extraits-rea/`. La délégation est close ;
`docs/DELEGATION.md` n'a plus lieu d'être pour ces vidéos.
