# Outils, dépendances et portabilité

Ce fichier est le **manifeste** : ce qui doit être installé, en quelle version, où, et comment le vérifier. Il permet de
reprendre le projet sur un autre PC sans l'historique de la conversation. Règle complète dans `AGENTS.md` §5 et §10.

## La règle

- **Petite brique** (quelques fonctions, un fichier, aucune dépendance lourde) : réimplémentée ou copiée dans `yi/`, attribution
  et licence dans `THIRD_PARTY.md`. Exemple : les idées du sélecteur de runtime (OpenMontage) réimplémentées dans `yi/runtimes.py`.
- **Outil clé** : installé et **imposé**. S'il manque, le projet s'arrête (code 5) avec la commande exacte à lancer. Pas de
  repli dégradé.
- **Outil hors cœur** (Blender, 3D lourde) : la fonction est indisponible, jamais approximée ; il s'installe quand une vidéo
  le déclare.

## Socle (toujours installé)

Versions constatées le 17/12/2026 sur le PC de développement (Windows 11, Core Ultra 7 155H, 22 threads, pas de GPU NVIDIA).

| Outil | Version | Poids | Licence | Vérification |
|---|---|---|---|---|
| Python du kit | 3.12.10 | — | PSF | `python --version` |
| Node.js | 26.13.1 | — | MIT | `node --version` |
| ffmpeg / ffprobe | 9.1-full_build (Gyan) | ~200 Mo | GPL/LGPL | `ffmpeg -version` |
| Playwright + Chromium | 1.65.1 | ~150 Mo | Apache-2.0 | `yi motion verifier` |
| whisper.cpp + `ggml-small.bin` | 1.9.6 / small | ~0,5 Go | MIT | `yi derush analyser` (ou `yi installer` état) |
| RapidOCR (`rapidocr-onnxruntime`) | 1.4.4 | ~80 Mo | Apache-2.0 | `yi installer` état |
| rea-video + modèles | 0.1.0 | ~0,4 Go | Apache-2.0 | `yi reference verifier` |

Le socle doit produire une vidéo du genre de `Download 2` (motion code), `Download 3` (face caméra + UI) et `Download 5`
(habillage texte, sous-titres, son ; le rendu 3D lui-même demande Blender).

## Runtimes de composition (candidats ; kits de démonstration testés le 29/12/2026)

Le registre `yi/runtimes.py` (`python bin\yi runtime etat`) déclare les moteurs et leurs capacités. Il ne sonde que ce qui est
déjà présent, sans rien installer.

| Runtime | État au 21/12/2026 | Licence | Rôle |
|---|---|---|---|
| Motion DOM (studio) | disponible, testé | MIT (code du studio) | compositions HTML/CSS/JS, sous-titres, textes, sons calés |
| FFmpeg | disponible, testé | GPL/LGPL selon le build | traitement média (découpe, transcodage, muxage, audio, sous-titres) |
| Remotion | candidat : kit de démonstration exécuté le 29/12/2026 (typecheck + rendu Download 4, 4.0.552) ; moteur non branché dans `yi/runtimes.py`, non testé sur un autre poste | licence commerciale Remotion : gratuite pour un individu ou une société de 3 salariés au plus, payante au-delà | compositions React structurées, UI, avatar |
| HyperFrames | candidat : kit de démonstration exécuté le 29/12/2026 (lint + rendu Download 4, 0.10.80 via `npx`), GSAP par CDN ; moteur non branché dans `yi/runtimes.py`, non testé sur un autre poste | Apache-2.0 (paquet npm `hyperframes`, dépôt `heygen-com/hyperframes`) | HTML/CSS/GSAP, typographie cinétique, motion web |

Installer Remotion ou HyperFrames exige l'accord du créateur et un test comparatif sur un même brief avant adoption
(`docs/REGISTRE_CAPACITES.md` §6). Aucun repli silencieux : `yi runtime choisir --besoins …` bloque (code 5) avec le conseil
d'installation si aucun moteur disponible ne couvre les besoins.

## Extensions (déclarées par la vidéo)

| Extension | Outil | Quand |
|---|---|---|
| `blender` | Blender + rendu 3D | la vidéo déclare des plans 3D |
| `three` | three.js | plans 3D temps réel dans un module de motion |

Une vidéo porte la liste de ses extensions dans son projet ; `yi verifier` exige le socle **plus** ces extensions, rien de
plus. Sans extension déclarée, Blender n'est pas requis.

## Où les choses s'installent

Tout le lourd reste **hors dépôt**, dans `%USERPROFILE%\.local\share\yi-runtime` :

```
yi-runtime/
  python/                  le Python du kit (numpy, onnxruntime, rapidocr)
  node_modules/            Playwright + Chromium
  modeles/                 modèles éventuels
  whisper/                 whisper.cpp et son modèle (ou references/whisper)
  rea-video/src            dépôt rea-video cloné (lecture seule)
  rea-video/venv           son Python dédié
  rea-video/out            analyses de référence
```

`references/` est ignoré par git ; le runtime aussi. Un nouveau PC les recrée par l'installation.

## Installation sur un nouveau PC

```powershell
# 1. le kit (Python, Playwright, Chromium, OCR) et rea-video (références, Git requis)
python bin\yi installer
python bin\yi runtime etat

# 2. whisper.cpp : télécharger la release Windows et ggml-small.bin
#    (voir AGENTS.md §2 pour le chemin attendu, references/whisper/)
```

`yi installer` installe aussi rea-video dans le runtime (`rea-video/src` cloné, `rea-video/venv` dédié, extrait `[ocr]`,
`opencv-python` remplacé par `opencv-python-headless`). `yi reference verifier` et `yi installer --verifier` le
contrôlent ; sans lui, `yi reference analyser` s'arrête avec le code 5 et affiche la commande exacte.

## Versions épinglées

Une vidéo validée note les outils et versions qui ont servi (même principe que `yi methodes verifier`). Reproduire cette
vidéo exige les mêmes versions ; sinon le projet le dit au lieu de rendre autre chose.

## Pièges Windows connus

- `git` n'est pas dans le PATH par défaut : préfixer avec les variables `Machine` et `User`.
- Le raccourci npm `opencode` peut être cassé : préférer le CLI Desktop (`%APPDATA%\ai.opencode.desktop\cli\<version>\opencode-cli.exe`).
- `pip install ".[ocr]"` installe `opencv-python` (GUI) qui écrase la version headless : réinstaller `opencv-python-headless`
  après, comme ci-dessus.
- Sorties ffmpeg/whisper en UTF-8 (`$env:PYTHONUTF8='1'`), sinon les accents cassent les noms de fichiers.
