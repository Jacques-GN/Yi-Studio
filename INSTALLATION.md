# Installer l'équipe d'agents YouTube

Version 0.3.6 du plugin « yi ». Compte une dizaine de minutes, dont l'essentiel en téléchargements.

## Avant de commencer

Il te faut, sur ton ordinateur :

- **Claude Code ou Codex**, connecté à ton abonnement Claude ou ChatGPT. Les skills lancent des commandes : une conversation dans un navigateur ne suffit pas.
- **Python 3.11 ou plus** (python.org), **ffmpeg** (`brew install ffmpeg` sur Mac) et **Node.js** (nodejs.org). Tous gratuits.
- Pour le montage, **Palmier Pro** (gratuit) si tu es sur un Mac Apple Silicon sous macOS 26. Sans lui, le kit rend l'aperçu avec ffmpeg.

Le kit a été vérifié sur Mac. Windows n'a pas été testé.

## 1. Installer en une commande

Décompresse le ZIP, ouvre un terminal dans le dossier où il a été décompressé (souvent Téléchargements), puis lance :

```bash
bash equipe-agents-youtube/installer.sh
```

La commande :

1. installe le plugin « yi » dans Claude Code et dans Codex, ceux qu'elle trouve ;
2. pose la commande `yi` dans `~/.local/bin` ;
3. prépare le Python du kit (numpy, onnxruntime) pour le dérush, le modèle de ressemblance des visages pour les miniatures, et le moteur de motion (Playwright, Chromium) pour le montage, dans `~/.local/share/yi-runtime` ;
4. te propose whisper.cpp pour transcrire tes rushes, puis te dit ce qui est prêt et ce qui manque.

Garde le dossier `equipe-agents-youtube` là où il est : c'est le catalogue d'où ton assistant a installé le plugin.

Si tu préfères passer par l'interface de Claude Code, écris `/plugin marketplace add <chemin du dossier equipe-agents-youtube>`, puis `/plugin install yi@equipe-agents-youtube`. Le dérush et le montage demandent ensuite `python3 equipe-agents-youtube/bin/yi installer`.

## 2. Les deux réglages qui restent

- **La transcription**, pour le dérush : whisper.cpp la fait sur ton ordinateur, gratuitement (`brew install whisper-cpp` sur Mac, l'installateur te le propose), et Palmier Pro la fait aussi quand il est ouvert. En option, une clé ElevenLabs est plus précise, pour environ 0,004 $ la minute de rush : range-la avec `yi installer --cle elevenlabs`, jamais dans un fichier du kit.
- **Les images** : au premier lancement, `/yi:demarrer` te demande avec quoi les générer. Google Labs (Flow, Whisk) dans ton navigateur, avec ton compte, est recommandé ; ton abonnement Codex est l'autre choix. Le kit n'appelle jamais une API d'image payante.

## 3. Ta première victoire, en 15 minutes

1. Ouvre une nouvelle conversation dans ton assistant, dans le dossier de ta chaîne.
2. Écris `/yi:demarrer`. Il écrit le profil de ta chaîne à partir de son adresse et de quelques questions, puis crée le dossier de ta prochaine vidéo.
3. Écris `/yi:emballer` et raconte ta prochaine vidéo en quelques phrases, à l'écrit ou en dictée.
4. Choisis ton couple titre et miniature parmi les dix proposés et notés par l'agent `expert-emballage`.

## 4. La suite, dans l'ordre de la vidéo

| Étape | Skill |
|---|---|
| Les images de la miniature | `/yi:miniatures` (appelé par `/yi:emballer`) |
| Le script et sa relecture | `/yi:ecrire` |
| Le tournage | toi, puis tes rushes dans le dossier `rushes/` de la vidéo |
| Le dérush | `/yi:derush` |
| Le montage et les retours | `/yi:monter` |
| La description | `/yi:finir` |
| La publication | `/yi:diffuser` |

À chaque décision, l'agent te pose la question dans le chat et attend ta réponse. `/yi:demarrer` te dit à tout moment où en est chaque vidéo.

## En cas de souci

- **« yi : commande introuvable »** : ouvre un nouveau terminal, pour qu'il voie `~/.local/bin`. Les skills se replient de toute façon d'eux-mêmes sur `python3 <dossier du plugin>/bin/yi`.
- **Le dérush dit que numpy manque** : relance `bash equipe-agents-youtube/installer.sh`, ou `python3 equipe-agents-youtube/bin/yi installer`.
- **Le moteur de motion manque** : installe Node.js, puis relance la même commande.
- **La transcription manque** : `brew install whisper-cpp`, ou range une clé ElevenLabs avec `yi installer --cle elevenlabs`.
- **Vérifier à tout moment** : `python3 equipe-agents-youtube/bin/yi installer --verifier`.
- **Mettre à jour** : télécharge le nouveau ZIP depuis ta page d'accès, remplace le dossier, puis relance `bash equipe-agents-youtube/installer.sh`.
