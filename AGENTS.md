# YI Studio : instructions pour l'agent (OpenCode, Claude Code, Codex)

Studio local de production vidéo (Windows 11). Tu aides le créateur à **développer et améliorer** ce projet. Lis ce fichier en entier avant de
toucher au code. Le créateur décide ; toi, tu analyses, tu proposes, puis tu développes après son feu vert.

## 1. Vision
- **Fonctionnalité principale** : le montage complet d'une vidéo brute. Le créateur importe une vidéo non montée ; le studio fait le dérush
  (silences, hésitations, répétitions, faux départs, meilleures prises), les sous-titres, les animations et le motion design, les captures et
  illustrations sourcées, les transitions et le son, puis exporte en 16:9 et 9:16. Le créateur valide et donne ses retours au timecode.
- **Fonctionnalités secondaires** (pour qui n'a pas de vidéo, ou seulement un script) : voix off et clonage de SA voix, vidéo sans visage,
  emballage et miniatures, script, veille d'actualité tech avec preuves, publication. Elles réutilisent les briques du montage.
- **Indépendant de Claude Code et de Codex** : le système fonctionne par API, avec des modèles gratuits (OpenRouter `:free`, Google, NVIDIA NIM)
  ou payants. Deux modes exclusifs, jamais de mélange silencieux. Claude Code (Opus 5.5) et ElevenLabs sont le chemin payant prioritaire.
- **Principe de construction** : s'appuyer beaucoup sur des systèmes open source robustes (les lire, s'en inspirer, les brancher). Avant de
  construire, cherche une brique existante et maintenue ; construis de zéro seulement quand rien de solide n'existe.
- Projet privé, local d'abord. Le SaaS est envisageable mais n'est pas prévu : reste modeste, garde seulement les moteurs interchangeables.

## 2. État réel du dépôt (ne décris pas le futur comme existant)
- **Pack `yi`** (à la racine) : `skills/` (demarrer, emballer, miniatures, ecrire, derush, monter, finir, diffuser), `agents/` (ateliers et
  experts), commande Python `yi` (`bin/yi`, dossier `yi/`), `.claude-plugin/`. Licence MIT.
- **À nous** : `yi_agent.py` (orchestrateur Python sans dépendance : modes gratuit/payant via `.env`, compactage du contexte, mémoire de session
  `memoire/`), `.env` (jamais publié), `README.md`, `THIRD_PARTY.md`, ce fichier.
- **N'existent pas encore** : `skills/shorts/` dans le pack (le moteur reste dans `references/kit-short-viral/`, sans copie).
  `docs/CONTRAT.md` et `tests/` existent ; les tests couvrent le contrat, la timeline, les cartes et le pont orchestrateur.
- **Zip de référence** : `kit-short-viral.zip` (204 fichiers, `skills/shorts/` + `styles/`, pas de `SKILL.md`, pas d'`agents/`, pas d'`outils/pages/`).
  Optionnel, à étudier dans `references/kit-short-viral/` (ignoré par git) pour s'inspirer du moteur Node + whisper.cpp + MediaPipe.
- Environnement : Windows 11, PowerShell, Python 3.14, Node 26, ffmpeg OK, **pas de GPU NVIDIA** (Core Ultra 7 155H,
  22 threads). whisper.cpp `b5907` est installé dans `references/whisper/Release/whisper-cli.exe` ; le modèle par défaut
  est `references/whisper/models/ggml-small.bin`. `yi/transcription.py` retrouve ce runtime local, puis celui du kit
  Shorts et le cache `%LOCALAPPDATA%/whisper-cpp/`, sans variable d'environnement.

## 3. Décisions validées par le créateur
- **Contrat existant** : cartes (`etat.json` + `reponses/`), `scenes.json`, `realisation.json`. On étend `yi/`. Pas de dossier `extensions/`, pas de
  `question.json` ni `montage.json`. Ce qui manque (sous-titres, transitions, formats) s'ajoute à ces fichiers.
- **Interface de revue** : la nôtre, modeste, après le premier montage validé (mission 5).
- **Le module Shorts est adapté à Windows par notre système** (pas de dépendance Mac, pas de dépendance à Claude Code).
- **Images** : un adaptateur d'API qui garde les sous-commandes de `flow.mjs` ; fournisseurs interchangeables (mission 4).
- **Repérage d'idées** : une alternative open source à treg (payant) ; le créateur cherche des pistes et te donnera les liens.
- Recommandées, à confirmer avant d'agir : transcription par whisper.cpp via `setup.mjs` ; 9:16 d'abord comme un format de plus ; tests dès
  maintenant (vidéos de synthèse ffmpeg) ; OCR RapidOCR (vérifier Python 3.14) ; clés par variables d'environnement ; nettoyage de l'auteur
  d'origine et des renvois commerciaux (`plugin.json`, `yi/cli.py` `_KIT_COMPLET`, skills) ; `yi` reste le nom technique, le produit est YI Studio.

## 4. Mission 1 : étudier le zip `kit-short-viral.zip` (optionnel, pour s'inspirer)
Le zip (204 fichiers) contient `skills/shorts/` (moteur Node + Chrome + ffmpeg, `whisper.mjs`, `derush.mjs`, `camera.mjs`, `regles.mjs`, `audio.mjs`, références, exemples) et `styles/`.
Il **ne contient pas** : `skills/shorts/SKILL.md`, `agents/`, `outils/pages/`, `outils/veille/`, `skills/demarrer|reperer|programmer/`.
1. Décompresse-le dans `references/kit-short-viral/` (ignoré par git). Ne copie rien dans le dépôt.
2. Compare au dépôt. Donne un **résumé court dans le chat** (ce qui est réutilisable : whisper.cpp Windows, MediaPipe, recadrage visage, structure du moteur) et attends le feu vert.
3. `THIRD_PARTY.md` : note l'origine (URL, commit, licence MIT du moteur).

## 5. Mission 2 : installer et tester le moteur Shorts sous Windows
`node skills/shorts/engine/setup.mjs --check`, puis l'installation (Node, ffmpeg, Chrome ou Edge, whisper.cpp et son modèle d'environ 0,5 Go).
**Demande-moi avant d'installer.** Note tout ce qui échoue ; le kit est pensé pour Mac d'abord et son support Windows n'est pas testé. Premier test
utile : transcrire un court audio de synthèse.

## 6. Mission 3 : le pont pour l'orchestrateur (`yi_agent.py`)
- L'outil `run` n'autorise que `yi`, `ffmpeg`, `ffprobe`. Ajoute une **liste fermée** de scripts Node du moteur (jamais de commande libre), via des
  commandes `short` et `page`, avec la variable `SHORT_EDITING_HOME` par appel.
- Les skills du module contiennent des lignes bash (`SHORT_EDITING_HOME=... node ...`) : fournis l'équivalent PowerShell ou le pont.
- `yi/cli.py` : les 12 commandes vitrines (`shorts`, `pub`, `dessins`, `veille`, `regie`, `monter intro`, `diffuser comptes/publier`, …) pointent
  vers le moteur ou affichent « à construire », sans renvoi vers un kit payant.
- `yi_agent.py` reste sans dépendance (bibliothèque standard).

## 7. Mission 4 : adaptateurs d'API (images et veille)
- **Images** : le kit n'accepte que Google Flow piloté par navigateur (`flow.mjs`) et refuse les API d'image. Écris un adaptateur qui garde les
  **mêmes sous-commandes** (`nouveau`, `importer`, `generer`, `telecharger`, `lister`) pour que les skills ne changent pas, avec des fournisseurs
  interchangeables : API payante, API gratuite si elle existe, ComfyUI en local. **Cherche d'abord** des briques open source ; vérifie les noms de
  modèles et les prix par recherche web. Point difficile : la cohérence des personnages (images de référence selon le fournisseur).
- **Veille** : remplacer treg. Pistes : API officielle de YouTube et `yt-dlp` (multiplicateur = vues divisées par la médiane de la chaîne). TikTok et
  Instagram : pas d'accès officiel équivalent. Attends les liens du créateur avant de choisir.

## 7. Mission 4 (ex-5) : écran de revue — **terminé et vérifié le 04/12/2026**
La base est la carte `revue` (`yi/cartes.py`, `yi/contrat.py`, `yi/montage/revue.py`, `apprendre.py`) + `docs/CONTRAT.md`.
`yi regie <dossier>` sert la revue sur `127.0.0.1` seulement (Host/Origin, aucun CORS, médias bornés au projet avec
plages HTTP) : **le créateur a choisi de rester sur cette version locale, pas de cloud pour le moment**.
L'interface suit `wirefram.html` : versions, lecteur au ratio du montage (9:16 ou 16:9), timeline, transcript,
Feedback. La timeline a **MOTION** (`revue.motion`, motion design et images) et **SUBS** (`revue.sous_titres`). Sont
réels et vérifiés : playhead, scrub, zoom partagé par les pistes, forme d'onde RMS du mix (`yi/onde.py`, `/api/onde`,
cache mémoire), corrections de sous-titres (`type: "sous_titre"`, `note`/`citation`/bornes), dessin souris et tactile
(`dessin.js`, traits normalisés et zone), Options (`options.js` : image, animation, effet, voix, audio, style, chaque
réglage devient un commentaire ciblé pour la version suivante), dépôt PNG/JPEG/WebP de 10 Mo au plus (`/api/image`,
octets vérifiés, nom serveur, `retour.fichier`), et SSE (`/api/evenements`) qui signale réponse/plan/rendu sans écraser
le brouillon. Draw fige la vidéo ; la carte Feedback réaffiche traits et images. Le lecteur passe en `object-contain`
et son ratio vient de `revue.cadre`, donc la revue 16:9 n'est pas recadrée.
Le front est découpé en modules ES (`regie_statique/js/`), Tailwind et polices restent locaux. Responsive vérifié à
390×844, 820×1180 et 1440×900. Le suivi du transcript **ne défile que dans son encadré**, jamais la page. L'aide vide
de Feedback est en français et cliquable ; une aide dynamique explique Comment, Cut et Sous-titre sous les boutons.
`?version=v1` rouvre une version en lecture seule si répondue ; les versions affichent
Validée / À retoucher / Ouverte. La réponse part par `cartes.repondre` (`source: "regie"`), une seule fois ;
« Retoucher » sans retour reste bloqué. Brouillon `localStorage`. **Depuis le 04/12/2026, l'envoi exige une deuxième
confirmation** dans une boîte dédiée (annulation sans écriture), puis `avertir_assistant` poste immédiatement le détail
des retours à la session OpenCode (`OPENCODE_SESSION_ID` ou `YI_OPENCODE_SESSION`, CLI local auto-détecté). La page
affiche « L'assistant les a bien reçues » seulement si le service a répondu ; sinon elle dit que la réponse est
enregistrée mais que la notification a échoué, sans jamais perdre la réponse.
**Tests** : `tests/test_regie.py` (16 tests HTTP, dont dessin, upload, notification et SSE) et `tests/test_regie_navigateur.cjs`
(**11 parcours Playwright**, node:test + Playwright déjà présent dans `~/.local/share/yi-runtime`, aucune dépendance
ajoutée) : chargement hors ligne, scroll du transcript, aide Feedback, onde, sous-titre, dessin, Options, drop PNG,
zoom/responsive et réponse SSE.
La fixture `tests/serveur_regie_essai.py` fabrique une vraie petite vidéo, pour ne jamais consommer une vraie carte.
Leçon du premier essai : un clic accidentel sur « Retoucher » avait enregistré une réponse vide ; annulée à la demande
du créateur (fichier de réponse supprimé, carte rouverte, ligne `reponse_annulee` au journal). Depuis, « Retoucher »
sans retour ni note est bloqué dans la page.

## 8. Étape 0 : hygiène (faite)
`docs/CONTRAT.md` **créé** (reconstitué depuis le code). Pas de `DROITS.md` (licence MIT, on tranche au déploiement). `README.md` et `AGENTS.md` à jour.
Nettoyage de l'auteur d'origine et des renvois commerciaux en cours. `tests/` contient 64 tests, tous lancés avec succès le
01/12/2026. Dernière passe : chemins du pont `short`/`page` corrigés, `run` limité à `yi`/`ffmpeg`/`ffprobe`, lectures de
fichiers à la demande, cache des sondes ffprobe et de la disponibilité Chromium, sorties ffmpeg/whisper en UTF-8.
01/12/2026 : passe de propreté (imports et variables mortes retirés, fins de fichiers, aucun changement de comportement),
champs `mots: "exacts"` et `sous_titre` documentés dans `docs/CONTRAT.md`, fichiers d'essai sortis de `cycle_reel/` et de la
racine. Profil de `yi monter assembler` : ~24 s sur 26 s sont de l'attente des sous-processus (ffmpeg, Chromium) — le Python
n'est pas le goulot, inutile d'optimiser le code pour la vitesse ; les rendus sont déjà cachés par empreinte.

### Premier essai sur une vraie prise (30/11/2026)
- `cycle_reel/rushes/prise.mp4` : 121,94 s, 360×640, 30 i/s, copie locale d'une prise fournie par le créateur ; média et journaux
  commités avec le projet (seul `.env` reste hors dépôt, `.env.example` sert de modèle).
- `yi derush analyser` a été interrompu après 120 s puis après 30 min : extraction FLAC réussie, mais aucun `r0.mots.json` complet.
- Sur un extrait de 5 s, `whisper-cli.exe` a fini par écrire un JSON avec « l'IA c'est vraiment une révolution mais surtout pour les
  experts », après plusieurs minutes. Le problème à traiter est la lenteur/terminaison de whisper sur cette machine, pas le chemin du rush.
- À cette date, le cycle n'était pas bouclé et whisper restait trop lent sur cette machine.

### Premier cycle validé par le créateur (01/12/2026)
- Dérush **v3** accepté (121,94 s → 97,74 s, 47 morceaux, 17 jointures), porte passée avec les compteurs explicitement acceptés.
- Montage **v1** 9:16 validé (« c'est pas mal »), puis **v2** avec les sous-titres du studio, validé aussi (« c'est parfait »).
- **v2** : `etapes/monter/v2/apercu.mp4`, 404×720@30, 97,74 s, −13,9 LUFS. Caméra recadrée `rushes/prise-nue.mp4`
  (`crop=256:456:50:0`) pour sortir le karaoké brûlé du bas ; 19 éléments `texte` (`mots: "exacts"`, `sous_titre: true`),
  calés sur les scènes. Le 9:16 se règle par `largeur`/`hauteur` du document, pas par un format dédié.
- Limite connue : la bulle de l'auteur en haut (0–2,5 s) n'est pas effaçable proprement (delogo et resserrement essayés,
  tous deux mauvais). Elle reste donc seule à l'écran et les sous-titres du studio commencent à 2,5 s.
- La lenteur de Whisper est **résolue depuis le 04/12/2026** (voir ci-dessous). L'orchestrateur, c'est l'agent dans
  le chat ; la régie `yi regie` se lance à la demande.

### Whisper et export 16:9 résolus (04/12/2026)
- Mesures sur la même prise, sans GPU : `large-v3-turbo-q5_0` = 20,07 s pour 5 s d'audio avec 16 threads ;
  `ggml-small` = 3,47 s avec beam 5. Le défaut est donc `small`, 16 threads au plus (`WHISPER_THREADS` pour changer),
  avec timeout de 900 s qui tue le processus au lieu de le laisser bloqué. La fonction réelle `_whisper` (DTW et
  invite verbatim comprises) transcrit les 97,742 s de `derush/v3/voix.wav` en **33,58 s**, 410 mots. Pour plus de
  précision, `WHISPER_MODEL` peut pointer sur le gros modèle, au prix de la lenteur.
- **v3 16:9** : `cycle_reel/etapes/monter/v3/scenes.json` en 1920×1080, `motion` propre à v3, caméra
  `rushes/prise-large.mp4` (dérivée de `prise-nue.mp4` : image verticale entière au centre, fond flou 1920×1080, sans
  punch-in). L'aperçu 1280×720 et le master `v3/final.mp4` **1920×1080@30** sont rendus ; les deux portes sont
  ouvertes : 97,744 s, synchro 0,01 s, −13,9 LUFS, aucun noir/gel/flash. La revue humaine du master reste à faire.
- Le runtime whisper et les modèles de `references/` restent hors git ; `prise-large.mp4` est régénérable et ignoré.

### Sous-titres v4 et briques de style (17/12/2026)
- `scenes.json` (`docs/CONTRAT.md` §6.2) accepte pour `texte`/`carton` : `entree` (`monte`, `franche`, `machine`), `mots_par_groupe`
  (1 à 6), `son_entree` (souffle court, rôle `transition` de la palette, au départ de chaque ligne, vérifié sur les
  poses : écart 0 image).
- `yi/rendu/motion_dom/gabarits.py` : un sous-titre prend par défaut **3 mots par ligne au plus** (répartition 3+1 →
  2+2 via `grouper(..., repartir=True)`, jamais de ligne seule), la position `POSITION_SOUS_TITRE_PART = 0,76` (au lieu
  de 0,833), l'entrée **franche** (`hard in`, mot visible dès son instant) ; `entree="machine"` fait un type-on lettre à
  lettre ; `moteur.js` (`E.groupe`/`E.montrerMots`) gère les trois entrées. Dernière ligne : la fin ne passe jamais avant
  son début (défaut corrigé à `l'IA.` en fin de `st-s09`).
- **v4** : `yi monter suivante cycle_reel` depuis v3 (motion propre `v4/motion`), `st-s09` reçoit le texte corrigé de la
  note 35,61 s (identique mot à mot à la transcription). Aperçu et master 16:9 rendus, **porte ouverte** (97,744 s,
  synchro 0,01 s, −13,9 LUFS, aucun noir/gel/flash) ; images contrôlées (« tu le délègues » sur 3 mots, plus haut).
  Suite complète : 105 tests OK. Reste la revue humaine de v4.

## 9. Ordre de travail
0. Hygiène **faite** (CONTRAT.md, docs, nettoyage identité en cours).
1. Étudier le zip `kit-short-viral.zip` dans `references/` (optionnel, pour s'inspirer).
2. Whisper.cpp Windows installé et mesuré ; transcription rapide **résolue le 04/12/2026** (small, 16 threads, timeout).
3. Pont orchestrateur (`yi_agent.py` → commandes `short`/`page` fermées) **fait et vérifié**.
4. **Premier cycle : un Short monté depuis une prise brute** validé le 01/12/2026 ; **export 16:9 v3 rendu et contrôlé
   le 04/12/2026**, puis **v4** (retouches de revue : sous-titres 2–3 mots, plus haut, entrée franche, `st-s09` corrigé)
   rendue et porte ouverte le 17/12/2026. Reste la revue humaine de v4.
5. Écran de revue : **terminé et vérifié le 04/12/2026**, tests HTTP + 11 parcours Playwright.
6. Adaptateurs images (Flow-compatible) et veille (YouTube API / yt-dlp).
7. Vidéo longue (moteur de référence : pack `yi monter assembler` vs module Shorts `short.mjs`), puis voix off, preuves, publication.

## 11. Mémoire
Le pack apprend déjà des retours (profil, `retours.md`, `apprendre.py`). `yi_agent.py` ajoute `memoire/` (préférences, profil, reprise de session). Une
seule source de vérité par information : propose un alignement (règles de style dans les fichiers du pack, `memoire/` pour la reprise de session).

## 12. Règles de code et garde-fous
- Windows 11, PowerShell, `pathlib`, UTF-8, pas de bash obligatoire. Aucune clé dans le code ni dans git (`.env` ignoré). Aucune dépendance Python
  ajoutée sans demander. Petits pas : une fonction, un test. Teste avec un faux serveur avant un vrai modèle.
- Les noms et les prix changent vite : vérifie par recherche web avant de fixer un modèle par défaut (par exemple `gemini-2.5-*` est arrêté).
- Aucune publication sans validation du créateur ; chaque information publiée a une source ; jamais de visage réel généré ou modifié par IA ; une
  voix n'est clonée qu'avec autorisation écrite consignée ; mentionner les contenus IA quand la plateforme l'exige.

## 13. Outils et portabilité (décidé le 17/12/2026)
Le projet doit être repris sur un autre PC (Windows 11, **8 Go de RAM minimum**) par un agent qui n'a pas l'historique de la
conversation. Pour tout dépôt extérieur (rea-video, HyperFrames, kit-short-viral…) :
- **Petite brique** (quelques fonctions, un fichier, aucune dépendance lourde) : copiée dans `yi/`, avec l'attribution et la
  licence notées dans `THIRD_PARTY.md`.
- **Outil clé** : jamais copié, jamais approximé. Il est installé et **imposé** : `yi installer` l'installe, `yi verifier`
  refuse de lancer un travail s'il manque (code 5, commande exacte affichée). **Pas de repli dégradé** : on installe, on ne
  produit pas une version au rabais.
- **Outil hors cœur** (Blender, 3D lourde) : la fonction est indisponible, jamais approximée ; il s'installe quand une vidéo
  le déclare.
Deux niveaux :
- **Socle** (toujours, imposé) : Python du kit, ffmpeg/ffprobe, Playwright + Chromium, Whisper `small`, OCR RapidOCR,
  `rea-video` et ses modèles, moteur `motion_dom`. Il doit produire une vidéo du genre de `Download 2` (motion code),
  `Download 3` (face caméra + UI) et `Download 5` (habillage texte/son ; le rendu 3D lui-même demande Blender).
- **Extensions déclarées par la vidéo** : `blender`, `three`, etc., listées dans le projet de la vidéo ; `yi verifier` exige
  le socle plus ces extensions, rien de plus.
Une vidéo validée **épingle les versions** des outils utilisés (même principe que `yi methodes verifier`) ; reproduire cette
vidéo exige les mêmes versions, sinon le projet le dit. Manifeste et installation : `docs/OUTILS.md`. Références :
`docs/REFERENCES.md`. Carte du dépôt : `docs/ARCHITECTURE.md`.

## 14. Façon de travailler avec le créateur
Il écrit en français et veut des réponses courtes, **une seule question à la fois**. En mode plans : un résumé court dans le chat, puis attends son feu
vert. Ne dis jamais qu'une commande ou un test a marché sans l'avoir lancé. Ne rouvre pas la question des licences. Pas de longs rapports en fichiers.
**Commits fréquents (demande du 03/12/2026)** : chaque modification importante ou étape clé est commitée **et poussée** sur
`origin/main` (dépôt privé), sans attendre qu'il le redemande. Petits commits thématiques, tests lancés avant, jamais de
code cassé poussé. Le PC de développement n'est pas le sien : signer avec l'identité du dépôt (`git -c user.name=… -c
user.email=…`, jamais de config globale), et vérifier qu'aucun secret ne part (`.env` ignoré). Il récupère ainsi son
travail sur sa propre machine à tout moment.