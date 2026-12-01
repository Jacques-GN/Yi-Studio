# YI Studio

Studio local de production vidéo pour **Windows 11**. Le créateur importe une prise brute ; le studio prépare le dérush,
le montage, les textes et les rendus, puis demande une validation avant les décisions importantes et toute publication.

> **Statut : développement actif, projet privé.** Le premier cycle complet sur une vraie prise n'est pas encore validé.

## Ce qui existe réellement

- Le pack `yi` à la racine : `skills/`, `agents/`, `bin/yi` et les modules Python de `yi/`.
- Le contrat de dossier vidéo : `projet.json`, `etat.json`, cartes de décision, `scenes.json`, timeline et portes mesurées.
- Les commandes de transcription, dérush, montage et export du pack.
- `yi_agent.py`, orchestrateur sans dépendance Python externe : modes `gratuit` ou `payant`, mémoire de session,
  compactage du contexte et outils bornés.
- Le pont vers le moteur Shorts de référence, avec les outils dédiés `short` et `page` (`short.mjs` et `vision-web.mjs`).
- Le moteur de motion DOM et les contrôles ffmpeg/ffprobe.

Le dossier `references/kit-short-viral/` est une **référence locale ignorée par git**, pas une copie intégrée au pack.
L'écran de revue web, les adaptateurs d'images et la veille restent à construire.

## Installation (Windows 11, PowerShell)

Prérequis : Python 3.11 ou plus (testé avec 3.14), Node.js, ffmpeg et ffprobe dans le PATH.

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

L'installateur prépare le runtime Python, Playwright/Chromium et les modèles nécessaires. Il peut être long au premier
lancement sur une machine peu puissante.

### Transcription whisper.cpp

Le binaire installé dans `references/kit-short-viral/skills/shorts/.runtime/whisper/Release/whisper-cli.exe` est détecté
automatiquement. Le modèle par défaut est recherché dans `%LOCALAPPDATA%/whisper-cpp/`.

Pour utiliser un autre binaire ou modèle :

```powershell
$env:WHISPER_CLI = "C:\chemin\vers\whisper-cli.exe"
$env:WHISPER_MODEL = "C:\chemin\vers\ggml-large-v3-turbo-q5_0.bin"
```

Une clé ElevenLabs peut également être utilisée par le pack pour la transcription payante. Elle ne doit jamais être écrite
dans le dépôt.

## Utilisation

### Commande `yi`

```powershell
python bin\yi etat <dossier-video>
python bin\yi derush analyser <dossier-video> rushes/prise.mp4
python bin\yi monter formats
python bin\yi installer --verifier
```

Le dérush produit un transcript et des repères. Les retraits éditoriaux sont relus par le créateur avant application ;
le montage produit un aperçu et des contrôles mesurés.

### Orchestrateur API

Crée un fichier `.env` à la racine (ou reprends `.env.example` s'il est présent), puis renseigne un seul mode et un seul fournisseur :

```dotenv
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=votre-modele:free
OPENROUTER_API_KEY=...
```

Pour le mode payant, utilise les variables `PAYANT_FOURNISSEUR`, `PAYANT_MODELE` et la clé du fournisseur choisi.
Les noms de modèles et les prix changent : vérifie-les chez le fournisseur avant de les fixer.

```powershell
python yi_agent.py --travail machaine
```

Dans la conversation : `/yi:demarrer`, `/yi:emballer`, `/yi:ecrire`… puis `/quitter`.
`/memoire`, `/oublier` et `/reprendre` gèrent la mémoire et la reprise de session.

L'orchestrateur écrit seulement dans le dossier de travail. `run` est limité à `yi`, `ffmpeg` et `ffprobe` ; les moteurs
Node passent exclusivement par les outils `short` et `page`.

## État des tests et du premier cycle réel

```powershell
python -m unittest discover -s tests
```

**55 tests passent** (contrat, cartes, timeline, transcription, pont orchestrateur et optimisations).

Une vraie prise de 2 min 02 a été copiée dans `cycle_reel/` pour le premier essai. L'extraction ffmpeg fonctionne, mais la
transcription whisper du rush complet a dépassé 30 minutes sans produire le fichier attendu. Un essai isolé de 5 secondes a
finalement produit un JSON et une phrase, après plusieurs minutes : le problème actuel est donc la **performance et la
terminaison de whisper sur cette machine**, pas la lecture de la vidéo. Le cycle dérush → montage → revue n'est pas encore
validé. La prise, les extraits d'essai et les journaux sont versionnés dans `cycle_reel/` pour pouvoir rejouer le cycle ; seul
`.env` reste hors du dépôt.

## Structure du dépôt

```text
Yi-studio/
├─ AGENTS.md / CLAUDE.md       consignes pour les agents
├─ README.md / INSTALLATION.md
├─ docs/CONTRAT.md             contrat reconstitué depuis le code
├─ THIRD_PARTY.md              origine des briques tierces
├─ yi_agent.py                 orchestrateur API
├─ bin/yi                      point d'entrée de la commande yi
├─ yi/                         noyau Python : média, dérush, montage, rendu…
├─ skills/ et agents/          skills et agents du pack
├─ tests/                      tests unitaires et fabriques de médias
├─ references/                 références locales, ignorées par git
└─ cycle_reel/                 essai de la vraie prise (vidéo, journaux, transcript)
```

## Prochaine étape

1. Rendre la transcription whisper utilisable sur une prise de plusieurs minutes (performance et arrêt du processus).
2. Terminer le premier cycle réel : dérush validé → `scenes.json` → aperçu → revue → export 16:9/9:16.
3. Construire l'écran de revue locale, puis les adaptateurs d'images et de veille.

## Garde-fous

- Aucune publication sans validation explicite du créateur.
- Chaque information publiée doit avoir une source.
- Pas de visage réel généré ou modifié par IA ; une voix n'est clonée qu'avec autorisation écrite consignée.
- Les clés restent dans `.env`, ignoré par git ; `.env.example` sert de modèle sans valeur réelle.
- La prise d'essai de `cycle_reel/` est versionnée avec l'accord du créateur ; les autres médias personnels ne le sont pas.

Voir `THIRD_PARTY.md` pour l'origine des briques tierces.
