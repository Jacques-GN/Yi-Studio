# Installer YI Studio (Windows 11)

Version 0.3.6 du plugin « yi ». Compte une dizaine de minutes, dont l'essentiel en téléchargements.

## Avant de commencer

Il te faut, sur ton ordinateur :

- **Claude Code ou Codex**, connecté à ton abonnement Claude ou ChatGPT. Les skills lancent des commandes : une conversation dans un navigateur ne suffit pas.
- **Python 3.12 ou plus** (python.org, testé avec 3.14), **ffmpeg** (dans le PATH, ex. `gyan.dev` ou `BTBN`), **Node.js 26+** (nodejs.org), **git**. Tous gratuits.
- **whisper.cpp** pour la transcription (voir §2).
- Pour le montage : **DaVinci Resolve (gratuit)** recommandé pour retoucher l'export XML, sinon ffmpeg seul suffit.

Windows 11 est la cible principale. Le kit a été vérifié sur Windows (PowerShell).

## 1. Installer

Décompresse le projet, ouvre **PowerShell** dans le dossier racine, puis lance :

```powershell
python bin\yi installer
```

La commande :
1. installe le plugin « yi » dans Claude Code et Codex (ceux qu'elle trouve) ;
2. prépare le Python du kit (numpy, onnxruntime) pour le dérush, le modèle de ressemblance des visages, et le moteur de motion (Playwright + Chromium) dans `%USERPROFILE%\.local\share\yi-runtime` ;
3. te dit ce qui est prêt et ce qui manque (notamment whisper.cpp).

Garde le dossier du projet là où il est : c'est le catalogue d'où ton assistant a installé le plugin.

Alternative via l'interface de Claude Code :
```powershell
claude plugin marketplace add C:\chemin\vers\Yi-studio
claude plugin install yi@yi-studio
```
Puis : `python bin\yi installer` pour le runtime.

## 2. Les deux réglages qui restent

### La transcription (obligatoire pour le dérush)

`whisper.cpp` (gratuit, local) : le binaire `references/whisper/Release/whisper-cli.exe` et le modèle par défaut
`references/whisper/models/ggml-small.bin` sont détectés automatiquement. Le modèle `small` (~0,5 Go) est téléchargé une
seule fois si absent ; sur le PC de développement, 97 s d'audio sont transcrits en 33,6 s avec 16 threads.

Pour utiliser un autre binaire ou modèle (par exemple `large-v3-turbo-q5_0`, plus lent mais plus précis) :

```powershell
$env:WHISPER_CLI = "C:\chemin\vers\whisper-cli.exe"
$env:WHISPER_MODEL = "C:\chemin\vers\ggml-large-v3-turbo-q5_0.bin"
$env:WHISPER_THREADS = "16"   # facultatif, 16 au plus par défaut
```

Ou installe via le gestionnaire de paquets (ex. `scoop install whisper-cpp`) qui met `whisper-cli` dans le PATH.
Le runtime de `references/kit-short-viral/` et le cache `%LOCALAPPDATA%/whisper-cpp/` sont également détectés. Un appel
qui dépasse 15 minutes est arrêté au lieu de rester bloqué.

Option payante : clé ElevenLabs (Scribe v2, plus précis sur les reprises) :
```powershell
yi installer --cle elevenlabs
```
(la clé est rangée dans le Credential Manager Windows, jamais dans un fichier).

**Vérifie** : `python bin\yi installer --verifier` doit afficher « transcription du dérush …… prêt ».

### Les images

Au premier `/yi:demarrer`, choisis le générateur : **Google Labs (Flow, Whisk)** dans ton navigateur (recommandé, gratuit avec ton compte Google), ou ton **abonnement Codex**. Le kit n'appelle jamais d'API d'image payante.

## 3. Configuration des modèles (IA)

Copie `.env.example` vers `.env` (ou crée `.env`) et remplis selon ton mode :

```ini
# Mode gratuit (OpenRouter :free, Google, NVIDIA NIM, Groq, Ollama)
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=meta-llama/llama-3.3-70b-instruct:free
OPENROUTER_API_KEY=sk-or-...

# Mode payant (Claude Opus 5.5, ElevenLabs, etc.)
# YI_MODE=payant
# PAYANT_FOURNISSEUR=anthropic
# PAYANT_MODELE=claude-sonnet-5-5
# ANTHROPIC_API_KEY=sk-ant-...
# ELEVENLABS_API_KEY=...
```

Deux modes **exclusifs** : `gratuit` OU `payant`, jamais de mélange. Les clés restent dans `.env` (gitignoré).

## 4. Ta première vidéo, en 15 minutes

1. Ouvre une nouvelle conversation dans ton assistant, **dans le dossier de ta chaîne** (ex. `C:\mes-videos\machaine`).
2. Écris `/yi:demarrer`. Il écrit le profil de ta chaîne, puis crée le dossier de ta prochaine vidéo.
3. Écris `/yi:emballer` et raconte ta prochaine vidéo en quelques phrases.
4. Choisis ton couple titre + miniature parmi les dix proposés et notés par l'agent `expert-emballage`.

## 5. La suite, dans l'ordre de la vidéo

| Étape | Skill |
|---|---|
| Images de la miniature | `/yi:miniatures` (appelé par `/yi:emballer`) |
| Script et relecture | `/yi:ecrire` |
| Tournage | toi, puis rushes dans `rushes/` de la vidéo |
| Dérush | `/yi:derush` |
| Montage et retours | `/yi:monter` |
| Description | `/yi:finir` |
| Publication | `/yi:diffuser` |

À chaque décision, l'agent pose la question dans le chat et attend ta réponse. `/yi:demarrer` te dit à tout moment où en est chaque vidéo.

## 6. Lancer l'orchestrateur `yi_agent.py` (optionnel)

Pour faire tourner les skills sans Claude Code/Codex :

```powershell
python yi_agent.py --travail C:\mes-videos\machaine
# puis dans la conversation : /yi:demarrer, /yi:emballer, /yi:ecrire...
```

Options : `--mode gratuit|payant`, `--fournisseur`, `--modele`, `--travail`.

## 7. En cas de souci

- **« yi : commande introuvable »** : ouvre un nouveau terminal PowerShell. Les skills se replient sur `python <dossier-projet>\bin\yi`.
- **Le dérush dit que numpy/onnxruntime manque** : relance `python bin\yi installer`.
- **Le moteur de motion manque** : installe Node.js 26+, puis relance `python bin\yi installer`.
- **La transcription manque** : installe `whisper.cpp` (voir §2) et définis `WHISPER_CLI` / `WHISPER_MODEL`, ou range une clé ElevenLabs.
- **Vérifier à tout moment** : `python bin\yi installer --verifier`.
- **Mettre à jour** : `git pull` dans le dossier du projet, puis `python bin\yi installer`.

## 8. Structure du dossier de travail

```
<dossier-travail>/
├─ idees.json              # banque d'idées (créée par /yi:demarrer)
├─ .claude/
│  └─ youtube/
│     ├─ profile.md        # profil de la chaîne
│     └─ yi.toml           # réglages locaux (optionnel)
└─ <AAAA-MM-JJ-slug>/      # une vidéo
   ├─ projet.json
   ├─ etat.json
   ├─ journal.jsonl
   ├─ reponses/
   ├─ etapes/
   │  ├─ derush/v1/
   │  └─ monter/v1/
   │     ├─ scenes.json
   │     └─ realisation.json
   └─ idee.md
```

---

*Licence : MIT (fichier LICENSE à la racine à décider au déploiement).*