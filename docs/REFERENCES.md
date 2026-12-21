# Références de style

Le projet apprend des vidéos de référence : on les analyse, on en tire une **fiche de style** courte, et cette fiche guide
le motion design et le montage des Shorts. Une fiche est versionnée avec le pack, donc récupérée sur n'importe quel PC.

À ne pas confondre avec la **bibliothèque de moments du créateur** (`yi/montage/references.py`, `index.sqlite`, réglée par
`[montage] references` dans `yi.toml`) : celle-là indexe ses propres extraits et c'est elle que cite `reference` dans
`realisation.json`. Les fiches de style, elles, décrivent des vidéos de référence entières et vivent dans le pack.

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

## Ce que contient une fiche

- **source** : fichier, empreinte SHA-256, durée, format, images par seconde, ratio ;
- **production** : part de rendu code, de capture d'écran, de 3D, d'IA, de tournage ;
- **rythme** : nombre de plans, coupes par minute, durée médiane, plus long et plus court plan ;
- **plans** : bornes, durée, transition d'entrée ;
- **textes** : lignes de sous-titres, mots par ligne (médiane sur les lignes de 2 mots et plus ; les lignes d'un seul mot
  viennent souvent d'une lecture mot à mot et sont comptées à part), entrées (hard in, type-on, fade, pop), couleurs ;
- **son** : BPM, part des coupes sur un beat, effets et leur famille, effets calés sur un texte ou sur une coupe ;
- **règles** : ce qu'il faut retenir pour nos vidéos, en phrases courtes.

## Les six références du créateur

Dossier `references/Reference/` (hors git), six vidéos 720×1280.

| Fichier | Durée | Contenu | Analyse |
|---|---|---|---|
| Download 2 | 40,7 s | tutoriel Remotion, motion par code | **faite** (`download-2`) : 12 plans, 74 % code, 28 sous-titres, médiane 3 mots, 142 BPM |
| Download 3 | 75,2 s | face caméra + sous-titres + maquettes UI | **déléguée** (`docs/DELEGATION.md`) — référence prioritaire V1 |
| Download 4 | 44,2 s | animation d'interface (grille, cartes) | à faire (délégation D2 après Download 3) |
| Download 5 | 51,2 s | « 10 outils », surtout 3D + IA | **faite** (`download-5`) : 15 plans, 43 sous-titres, médiane 2 mots, 22 effets sur texte |
| Download 6 | 55,4 s | automatisations n8n | à faire (peu utile) |
| Download | 55,1 s | scène 3D « livres de marketing » | à faire (3D) |

## Ce que Download 2 nous apprend (premier enseignement)

- sous-titres courts, médiane **3 mots** sur les lignes de 2 mots et plus, entrée franche (`hard in` ×18), quelques
  `type-on` ×2, `fade in` et `scale pop` ×1 ;
- **mot-clé coloré** pendant qu'il est prononcé ;
- `wipe` et `flash` de **0,2 s** aux moments forts, `jump cut` ailleurs ;
- **whoosh** sur l'apparition d'un texte (21 whoosh sur 35 effets), clics sur les pops, 11 effets calés sur du texte ;
- musique à **142 BPM**, 18 % des coupes sur un beat, coupes rapprochées en fin de vidéo.

Download 5 confirme le calage son/texte : **22 effets sur 26** tombent sur l'apparition d'un texte (clics ×13, pops ×6,
whoosh ×3), avec 43 lignes de sous-titres et 171 étiquettes de texte. Sa production est en revanche 68 % 3D + 32 % IA :
c'est un modèle d'habillage, pas de motion code.

Ces règles vont dans le gabarit de sous-titres et la palette de sons du moteur `motion_dom` (rôles déjà prévus : `mot`,
`glisse`, `transition`, `clic`, `impact`).

## Ce qu'on copie de rea-video

- **copié** : la lecture du `breakdown.json` (plans, textes, effets, rythme) et le calcul des parts de production — du
  Python pur, sans dépendance (`yi/reference.py`) ;
- **externe** : le moteur d'analyse lui-même (OpenCV, onnxruntime, modèles) — voir `docs/OUTILS.md`.

Tests : `tests/test_reference.py` (fiche, bibliothèque, outil requis, commande simulée).

## Délégation en cours

L'analyse de **Download 3** (et éventuellement Download 4) est trop lente sur le PC de développement ; elle est confiée à un
collaborateur/PC plus performant via `docs/DELEGATION.md` (tâche D1). Le compte rendu, les mesures réelles et les limites seront
consignés dans ce fichier et dans `docs/ETAT_ET_ROADMAP.md` après reprise.
