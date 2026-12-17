# Références de style

Le projet apprend des vidéos de référence : on les analyse, on en tire une **fiche de style** courte, et cette fiche guide
le motion design et le montage des Shorts. Une fiche est versionnée avec le pack, donc récupérée sur n'importe quel PC.

## Où ranger

```
skills/monter/bibliotheque/
  <id>/
    fiche.json      données structurées (lues par le code)
    fiche.md        résumé lisible (lu par l'agent et le créateur)
```

L'`id` est stable et cité par le montage : chaque passage d'atelier `motion` porte déjà une `reference` (voir
`yi/montage/realisation.py`, `reference_id`), et `yi/montage/equilibre.py` refuse un passage motion sans référence.

## Comment analyser

```powershell
python bin\yi reference analyser "references\Reference\<vidéo>.mp4"
python bin\yi reference lister
python bin\yi reference montrer <id>
```

L'analyse utilise **rea-video** (outil requis, voir `docs/OUTILS.md`) : il découpe la vidéo en plans, sépare voix / musique
/ effets, lit les textes à l'écran et mesure le rythme. `yi reference` lit ensuite son `breakdown.json` et en extrait une
fiche. Si rea-video manque, la commande s'arrête avec la commande d'installation exacte : pas d'analyse approximative.

## Ce que contient une fiche

- **source** : fichier, empreinte SHA-256, durée, format, images par seconde, ratio ;
- **production** : part de rendu code, de capture d'écran, de 3D, d'IA, de tournage ;
- **rythme** : nombre de plans, coupes par minute, durée médiane, plus longs et plus courts plans ;
- **plans** : bornes, durée, transition d'entrée ;
- **textes** : lignes de sous-titres, mots par ligne, entrées (hard in, type-on, fade, pop), mots-clés colorés ;
- **son** : BPM, part des coupes sur un beat, effets et leur famille, effets calés sur un texte ;
- **règles** : ce qu'il faut retenir pour nos vidéos, en phrases courtes.

## Les six références du créateur

Dossier `references/Reference/` (hors git), six vidéos 720×1280.

| Fichier | Durée | Contenu | Analyse |
|---|---|---|---|
| Download 2 | 40,7 s | tutoriel Remotion, motion par code | **faite** : 12 plans, 74 % code, 28 sous-titres, 142 BPM |
| Download 3 | 75,2 s | face caméra + sous-titres + maquettes UI | à faire |
| Download 4 | 44,2 s | animation d'interface (grille, cartes) | à faire |
| Download 5 | 51,2 s | « 10 outils », surtout 3D + IA | **faite** : 15 plans, 43 sous-titres, 22 effets sur texte |
| Download 6 | 55,4 s | automatisations n8n | à faire (peu utile) |
| Download | 55,1 s | scène 3D « livres de marketing » | à faire (3D) |

## Ce que Download 2 nous apprend (premier enseignement)

- sous-titres de **2 à 4 mots**, entrée franche (`hard in`), quelques `type-on` ;
- **mot-clé coloré** pendant qu'il est prononcé ;
- `wipe` et `flash` de **0,2 s** aux moments forts, `jump cut` ailleurs ;
- **whoosh** sur l'apparition d'un texte, clics sur les pops, 11 effets calés sur du texte ;
- musique à **142 BPM**, coupes rapprochées en fin de vidéo.

Ces règles vont dans le gabarit de sous-titres et la palette de sons du moteur `motion_dom` (rôles déjà prévus : `mot`,
`glisse`, `transition`, `clic`, `impact`).

## Ce qu'on copie de rea-video

- **copié** : la lecture du `breakdown.json` (plans, textes, effets, rythme) et le calcul des parts de production — du
  Python pur, sans dépendance ;
- **externe** : le moteur d'analyse lui-même (OpenCV, onnxruntime, modèles) — voir `docs/OUTILS.md`.
