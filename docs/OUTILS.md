# Outils, dépendances et portabilité

Ce fichier est le **manifeste** : ce qui doit être installé, en quelle version, où, et comment le vérifier. Il permet de
reprendre le projet sur un autre PC sans l'historique de la conversation. Règle complète dans `AGENTS.md` §13.

## La règle

- **Petite brique** (quelques fonctions, un fichier, aucune dépendance lourde) : copiée dans `yi/`, attribution et licence
  dans `THIRD_PARTY.md`.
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
# 1. le kit (Python, Playwright, Chromium, OCR)
python bin\yi installer

# 2. whisper.cpp : télécharger la release Windows et ggml-small.bin
#    (voir AGENTS.md §2 pour le chemin attendu, references/whisper/)

# 3. rea-video (outil requis pour l'analyse de références) — commande manuelle pour l'instant
$root="$HOME\.local\share\yi-runtime\rea-video"
git clone --depth 1 https://github.com/JuneYaooo/rea-video.git "$root\src"
& "C:\...\Python312\python.exe" -m venv "$root\venv"
& "$root\venv\Scripts\python.exe" -m pip install "$root\src[ocr]"
& "$root\venv\Scripts\python.exe" -m pip uninstall -y opencv-python
& "$root\venv\Scripts\python.exe" -m pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"
```

`yi installer` ne prend pas encore rea-video en charge : c'est la prochaine étape (profil `socle`). En attendant, la commande
ci-dessus est la référence.

## Versions épinglées

Une vidéo validée note les outils et versions qui ont servi (même principe que `yi methodes verifier`). Reproduire cette
vidéo exige les mêmes versions ; sinon le projet le dit au lieu de rendre autre chose.

## Pièges Windows connus

- `git` n'est pas dans le PATH par défaut : préfixer avec les variables `Machine` et `User`.
- Le raccourci npm `opencode` peut être cassé : préférer le CLI Desktop (`%APPDATA%\ai.opencode.desktop\cli\<version>\opencode-cli.exe`).
- `pip install ".[ocr]"` installe `opencv-python` (GUI) qui écrase la version headless : réinstaller `opencv-python-headless`
  après, comme ci-dessus.
- Sorties ffmpeg/whisper en UTF-8 (`$env:PYTHONUTF8='1'`), sinon les accents cassent les noms de fichiers.
