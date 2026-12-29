# YI Studio

Studio local de production vidéo pour **Windows 11**. Le créateur importe une prise brute ; le studio prépare le dérush,
le montage, les textes et les rendus, puis demande une validation avant les décisions importantes et toute publication.

> **Statut : développement actif, projet privé.** Priorité V1 : Shorts 9:16 commercialisables (cible « Download 3 », face caméra +
> animation). Le cycle sur la vraie prise est rendu en **9:16 et 16:9** ; la revue locale est complète ; le sélecteur de runtime est
> implémenté. Whisper transcrit la prise de 97 s en environ 34 s sur la machine de développement (04/12/2026). Le motion design avancé
> reste à démontrer dans un cycle réel (v4 ne contient que des sous-titres `texte`).

## Ce qui existe réellement

- Le pack `yi` à la racine : `skills/`, `agents/`, `bin/yi` et les modules Python de `yi/`.
- Le contrat de dossier vidéo : `projet.json`, `etat.json`, cartes de décision, `scenes.json`, timeline et portes mesurées.
- Les commandes de transcription, dérush, montage et export du pack.
- `yi_agent.py`, orchestrateur sans dépendance Python externe : modes `gratuit` ou `payant`, mémoire de session,
  compactage du contexte et outils bornés.
- Le pont vers le moteur Shorts de référence, avec les outils dédiés `short` et `page` (`short.mjs` et `vision-web.mjs`).
- Le moteur de motion DOM et les contrôles ffmpeg/ffprobe.
- **La régie de revue** (`yi regie <dossier>`, depuis le 03/12/2026) : serveur local sur `127.0.0.1` et page
  Tailwind servie hors ligne (Tailwind et les polices sont dans `yi/regie_statique/tiers/`, pas de CDN). Mise en page
  du wireframe du créateur : colonne des versions, lecteur au ratio du montage (9:16 ou 16:9), timeline zoomable
  (MOTION pour le motion design et les images, SUBS pour les sous-titres), transcript cliquable, panneau Feedback.
  Sous-titres corrigeables, dessin réel sur l'image (souris/tactile), Options (image, animation, effet, voix, audio,
  style), dépôt d'images PNG/JPEG/WebP, forme d'onde mesurée sur le mix et synchronisation SSE sont branchés. Le front
  est découpé en modules ES (`yi/regie_statique/js/`), avec chargement, erreur et lecture seule après réponse. La page
  est responsive : les zones s'empilent sur mobile et tablette, les trois colonnes reviennent sur grand écran. Les
  retours portent un timecode et une portée « Cette vidéo » / « Le style », avec Valider/Retoucher ; chaque version
  affiche sa réponse (Validée / À retoucher). L'envoi demande une **deuxième confirmation**, puis les retours sont
  transmis immédiatement à la session OpenCode avec un accusé de réception dans la page. La réponse passe par le
  contrat des cartes, donc la version suivante et l'apprentissage du style fonctionnent sans adaptation ;
  `?version=v1` rouvre une version déjà revue en lecture seule. Les tests Playwright
  (`tests/test_regie_navigateur.cjs`) couvrent les parcours principaux.
- Les sous-titres du studio : éléments `texte` calés sur les scènes (`mots: "exacts"`, `sous_titre: true`), mot à mot sur la
  voix, en police de texte de l'identité, **2 à 3 mots par ligne**, placés plus haut, entrée franche (`hard in`) par défaut
  d'après les fiches de style `download-2`/`download-5`. Options par élément : `entree` (`monte`, `franche`, `machine`),
  `mots_par_groupe` (1 à 6), `son_entree: true` (souffle court à chaque ligne). Le 9:16 se règle par `largeur`/`hauteur`
  du document `scenes.json` (voir `docs/CONTRAT.md`, §6.2).
- **Le sélecteur de runtime** (`yi/runtimes.py`, `python bin\yi runtime etat|choisir`) : registre unique motion DOM (studio), Remotion,
  HyperFrames et FFmpeg ; choix déterministe et traçable par scène, repli explicite seulement si un autre moteur couvre tous les
  besoins, sinon blocage (code 5) avec le conseil d'installation. Motion DOM et FFmpeg sont disponibles et testés ; Remotion et
  HyperFrames sont candidats : leurs kits de démonstration (Download 4) ont été installés et rendus sur le poste de développement le
  29/12/2026, mais les moteurs ne sont pas branchés dans le sélecteur ni testés sur un autre poste.

Le dossier `references/kit-short-viral/` est une **référence locale ignorée par git**, pas une copie intégrée au pack.
L'écran de revue web existe (voir `yi regie` ci-dessus) ; les adaptateurs d'images et la veille restent à construire.

## Documentation de référence

- `AGENTS.md` : consignes universelles pour tout agent IA (OpenCode, Codex, Antigravity, Claude Code), registre des capacités,
  rôles génériques et workflow de délégation entre PCs.
- `docs/VISION.md` : vision, priorité V1 Shorts, local d'abord, hybride en cible.
- `docs/ETAT_ET_ROADMAP.md` : état réel, limites, priorités P0–P3.
- `docs/REGISTRE_CAPACITES.md` : capacités, candidats (REA-Video, Remotion, HyperFrames, OpenMontage…), statuts et protocole de comparaison.
- `docs/POSTE_DE_TRAVAIL.md` : diagnostic d'un poste et rapport normalisé.
- `docs/ARCHITECTURE_CIBLE_V1.md` et `docs/PLAN_ADOPTION_OPENMONTAGE.md` : architecture cible et idées retenues d'OpenMontage.
- `docs/DELEGATION.md` : tâches déléguées à un autre PC, dont l'analyse REA-Video de **Download 3** (D1).
- `docs/CONTRAT.md`, `docs/ARCHITECTURE.md`, `docs/OUTILS.md`, `docs/REFERENCES.md` : contrats, carte du dépôt, outils, références.

## Installation (Windows 11, PowerShell)

Prérequis : Python 3.11 ou plus (testé avec 3.14), Node.js, Git, ffmpeg et ffprobe dans le PATH.

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

L'installateur prépare le runtime Python, Playwright/Chromium, rea-video (analyse des vidéos de référence) et les
modèles nécessaires. Il peut être long au premier lancement sur une machine peu puissante.

### Transcription whisper.cpp

Le binaire local `references/whisper/Release/whisper-cli.exe` et le modèle `references/whisper/models/ggml-small.bin`
sont détectés automatiquement (le runtime du kit Shorts et `%LOCALAPPDATA%/whisper-cpp/` restent acceptés). Le modèle
`small` est le défaut : sur le PC de développement, la prise de 97 s est transcrite en **33,6 s** avec 16 threads.
`large-v3-turbo-q5_0` reste utilisable pour une passe plus précise, mais plus lente. Un appel est arrêté proprement
après 15 minutes.

Pour changer de binaire, de modèle ou de nombre de threads :

```powershell
$env:WHISPER_CLI = "C:\chemin\vers\whisper-cli.exe"
$env:WHISPER_MODEL = "C:\chemin\vers\ggml-large-v3-turbo-q5_0.bin"
$env:WHISPER_THREADS = "16"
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
python bin\yi runtime etat
python bin\yi runtime choisir --besoins module_dom,sous_titres_mots
```

Le dérush produit un transcript et des repères. Les retraits éditoriaux sont relus par le créateur avant application ;
le montage produit un aperçu et des contrôles mesurés.

### Revue dans le navigateur

```powershell
python bin\yi monter controler <dossier-video>   # ouvre la porte : sans elle, pas de revue
python bin\yi regie <dossier-video>              # sert la revue et ouvre le navigateur (Ctrl+C pour arrêter)
```

Dans la page : espace pour lire/pauser, ←/→ pour reculer/avancer de 2 s (Maj : 10 s), **C** pour un retour
« Cette vidéo », **D** pour un retour « Le style » à l'instant affiché. Clique un mot du transcript pour t'y rendre.
Les retours restent dans le navigateur tant que tu n'as pas cliqué sur **Valider** ou **Retoucher** ; une carte
n'accepte qu'une seule réponse. « Retoucher » sans retour ni note est refusé : ce serait une décision vide.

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

**129 tests Python passent** le 21/12/2026 (contrat, cartes, timeline, transcription, gabarits de texte, régie, références de
style, sélecteur de runtime, pont orchestrateur et optimisations). Les 11 parcours Playwright de la régie
(`node --test tests/test_regie_navigateur.cjs`) avaient été vérifiés le 04/12/2026 ; lors de la passe du 21/12/2026 sur le PC de
développement, ils ont produit des timeouts intermittents (lecture vidéo/attente Chromium), à relancer sur un poste stable.

Une vraie prise de 2 min 02 (360×640) est versionnée dans `cycle_reel/` avec l'accord du créateur. Le cycle a été mené au
bout et validé le 01/12/2026 :

- **Dérush v3** : 121,94 s → 97,74 s, 47 morceaux, 17 jointures, porte passée avec les compteurs explicitement acceptés.
- **Montage v1** : aperçu 9:16 validé, puis **v2** avec les 19 sous-titres du studio, validé aussi.
- Résultat 9:16 : `cycle_reel/etapes/monter/v2/apercu.mp4`, 404×720@30, 97,74 s, −13,9 LUFS.
- **Montage v3 en 16:9** : `scenes.json` en 1920×1080, caméra `prise-large.mp4` (image verticale entière sur fond flou),
  aperçu 1280×720 et master 1920×1080@30, 97,744 s. Revue répondue : deux retouches (sous-titres plus courts et plus haut).
- **Montage v4 en 16:9** : sous-titres **2–3 mots par ligne**, position plus haute, entrée franche, `st-s09` corrigé.
  Aperçu et master 1920×1080@30 rendus, porte ouverte (97,744 s, synchro 0,01 s, −13,9 LUFS, aucun noir/gel/flash) ;
  **la revue humaine de v4 reste à faire**.
- Whisper est transcrit par `ggml-small` à 16 threads : 97,7 s d'audio en 33,6 s sur le PC de développement.

Une limite connue, à ne pas présenter comme résolue : la prise d'origine contient déjà des textes incrustés. Le karaoké
du bas est sorti du cadre par un recadrage de la caméra ; la bulle de l'auteur en haut (0–2,5 s) n'est pas effaçable
proprement (delogo et resserrement essayés), donc les sous-titres du studio ne commencent qu'à 2,5 s.

Seuls les livrables et les journaux sont versionnés : les artefacts régénérables (`travail/`, `renders/`, `cache/`,
`apercu.mp4`, caméra recadrée…) sont ignorés par git, soit environ 450 Mo qui ne doivent pas entrer dans l'historique.
Seul `.env` contient des secrets et reste hors du dépôt.

## Structure du dépôt

```text
Yi-studio/
├─ AGENTS.md / CLAUDE.md       consignes pour les agents
├─ README.md / INSTALLATION.md
├─ docs/                        CONTRAT.md, ARCHITECTURE.md, ARCHITECTURE_CIBLE_V1.md, OUTILS.md, REFERENCES.md,
│                               VISION.md, ETAT_ET_ROADMAP.md, REGISTRE_CAPACITES.md, POSTE_DE_TRAVAIL.md,
│                               PLAN_ADOPTION_OPENMONTAGE.md, DELEGATION.md
├─ THIRD_PARTY.md              origine des briques tierces
├─ yi_agent.py                 orchestrateur API
├─ bin/yi                      point d'entrée de la commande yi
├─ yi/                         noyau Python : média, dérush, montage, rendu…
├─ yi/regie_statique/          page de la régie, modules JS et tiers servis en local
├─ skills/ et agents/          skills et agents du pack
├─ tests/                      tests unitaires et fabriques de médias
├─ references/                 références locales, ignorées par git
└─ cycle_reel/                 essai de la vraie prise (vidéo, journaux, transcript)
```

## Prochaine étape (V1 Shorts)

1. Faire la revue humaine de v4 (`cycle_reel/etapes/monter/v4/final.mp4`) et appliquer les retours éventuels.
2. Reprendre la tâche déléguée **D1** (`docs/DELEGATION.md`) : analyser Download 3 avec REA-Video sur un PC plus performant,
   produire `skills/monter/bibliotheque/download-3/` et mettre à jour `docs/REFERENCES.md` et `docs/ETAT_ET_ROADMAP.md`.
3. Convertir les observations en éléments structurés, brancher au moins un vrai gabarit motion/UI/insert/son dans `scenes.json`,
   produire et faire valider un cycle réel avec ces éléments.
4. Ensuite seulement : adaptateurs d'images et veille YouTube, vidéo longue, voix off, preuves, publication.

## Garde-fous

- Aucune publication sans validation explicite du créateur.
- Chaque information publiée doit avoir une source.
- Pas de visage réel généré ou modifié par IA ; une voix n'est clonée qu'avec autorisation écrite consignée.
- Les clés restent dans `.env`, ignoré par git ; `.env.example` sert de modèle sans valeur réelle.
- La prise d'essai de `cycle_reel/` est versionnée avec l'accord du créateur ; les autres médias personnels ne le sont pas.

Voir `THIRD_PARTY.md` pour l'origine des briques tierces.
