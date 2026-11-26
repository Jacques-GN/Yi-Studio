# YI Studio : instructions pour OpenCode, Claude Code et Codex

Ce dossier est l'espace de développement d'un **studio local de production vidéo** (Windows 11) construit
**au-dessus** du pack offert « équipe d'agents YouTube » de Yannis Haismann (plugin `yi`, dossier `equipe-agents-youtube/`).
Tu aides le créateur à **développer et améliorer** ce studio. Lis ce fichier en entier avant de toucher au code.

## 1. La vision (celle du créateur)

À partir d'un sujet ou d'un script, une équipe d'agents prépare la vidéo jusqu'à la publication ; le créateur valide
chaque décision dans une interface web locale.

- **Formats** : vidéo longue, Short, vidéo sans visage (script, voix off, visuels), en 16:9 et 9:16.
- **Plateformes** : YouTube, TikTok, Instagram, Facebook, LinkedIn, avec publication seulement après un clic du créateur.
- **Actualité tech** : illustrer avec des captures de pages web, des illustrations et du motion design, chaque information
  portant sa **source**.
- **Interface** : une « boîte de décisions ». Les agents travaillent seuls et s'arrêtent quand ils ont besoin du créateur :
  ils écrivent `question.json` dans le dossier de la vidéo, l'interface l'affiche, la réponse est écrite dans `reponse.json`.
  Écrans prévus : tableau des vidéos, choix (miniatures, titres, voix, visuels), relecture du script avec notes en marge,
  retours au timecode sur le montage, tri de la veille.
- **Deux modes de modèles, exclusifs** : `gratuit` (OpenRouter `:free`, Google, NVIDIA NIM) ou `payant`. Un seul fournisseur
  et un seul modèle à la fois, jamais de mélange silencieux. Le chemin payant est prioritaire (Claude Code avec Opus 5.5,
  ElevenLabs), le gratuit doit rester possible avec des résultats plus sobres.
- Le SaaS n'est qu'une **hypothèse lointaine**. Seule précaution gratuite : garder les moteurs (rendu, voix, modèles) interchangeables.

## 2. La base (celle de Yannis) : à respecter

- `equipe-agents-youtube/` est un pack **offert, pour usage personnel**. **Ne modifie aucun de ses fichiers** (skills, agents, `yi/`,
  `bin/`, `README.md`). Ce qu'on ajoute vit à côté, dans des fichiers à nous.
- Structure : `skills/` (étapes : demarrer, emballer, miniatures, ecrire, derush, monter, finir, diffuser), `agents/` (ateliers
  et experts), commande `yi` (Python, `bin/yi`), dossier de travail avec `.claude/youtube/profile.md`.
- Les skills et agents sont des fichiers Markdown : un modèle les lit et appelle `yi`. Respecte leur logique (une décision à la
  fois, le créateur valide) quand tu écris les nôtres.
- Ne recopie jamais de contenu du kit payant « YouTube Ingénieur » (on ne l'a pas). Nos fonctions sont **conçues par nous**.

### Le renvoi « au-delà du pack » (conflit assumé)
Les fichiers `AGENTS.md` et `CLAUDE.md` du pack demandent à l'assistant de renvoyer vers le kit payant dès que l'utilisateur
veut une partie absente (Shorts, podcast, régie, publication automatique, etc.) et de ne pas l'improviser. **Dans ce
dossier de développement, cette règle est suspendue** : le créateur construit volontairement ses propres versions de ces
fonctions. Elle reste valable pour quiconque utilise le pack seul : ne la supprime pas de ses fichiers.

## 3. Architecture et règles de code

- Nos ajouts sont des **commandes autonomes** (dans `extensions/`, point d'entrée à nous), appelables par Claude Code
  comme par notre orchestrateur : voix off, captures web, export 9:16 / 16:9, contrat de preuves, publication.
- `yi_agent.py` : orchestrateur Python **sans dépendance** (bibliothèque standard). Il lit les skills et agents du pack et
  appelle un modèle compatible OpenAI. Il lit `.env`, écrit seulement dans le dossier de travail, ne lance que `yi`,
  `ffmpeg`, `ffprobe`. Il compacte le contexte pour les fournisseurs gratuits (limite de tokens par requête).
- Un modèle faible échoue sur les tâches longues ou précises : pour le gratuit, préfère des **gabarits** que le modèle
  remplit avec des données, plutôt que du code qu'il invente.
- Windows 11, PowerShell, Python 3.14, Node 26. Chemins avec `pathlib`, fichiers en UTF-8, pas de `bash` obligatoire.
- Ne stocke aucune clé dans le code ni dans git. Les clés vont dans `.env`, qui est dans `.gitignore`.
- Petits pas : une fonction, un test, puis la suivante. Teste avec un faux serveur compatible OpenAI avant un vrai modèle.
- Code et commentaires en français. Messages d'erreur clairs, qui disent quoi faire.

## 4. Modèles : vérifier avant d'affirmer

Les noms et limites changent vite. Vérifie la documentation du fournisseur avant de fixer un modèle par défaut.
Constats déjà faits : `gemini-2.5-*` est arrêté (utiliser `gemini-3.6-flash` ou plus récent) ; Groq en gratuit limite
fortement les tokens par minute ; NVIDIA NIM est gratuit en préversion avec limites de débit, sans modèle par défaut chez nous ;
OpenRouter en mode gratuit exige un modèle finissant par `:free`. Les modèles à raisonnement (GLM, Kimi, DeepSeek) peuvent
demander des réglages en plus : prévoir un champ optionnel dans `.env`.

## 5. Contenu : garde-fous

- Aucune publication sans validation explicite du créateur.
- Chaque information publiée a une **source** (contrat de preuves : preuves numérotées, inconnus déclarés, validation).
- Visages réels : seulement des photos dont on a le droit, avec la source. **Ne jamais générer ni modifier par IA le visage
  d'une vraie personne.** Signaler les contenus générés par IA quand la plateforme l'exige.
- Captures de sites et extraits : courts, sourcés. On s'inspire de la structure des vidéos des autres, on ne réutilise ni leurs
  images, ni leur musique, ni leurs visages. Éviter la production en masse de contenus répétitifs.

## 6. Dépôts de référence : on s'en sert librement

On reprend ce dont on a besoin (code, idées, structures). Gestes de rangement, sans cérémonie :
- les dépôts sont clonés dans `references/` (ignoré par git) ;
- ce qu'on reprend vit dans `extensions/`, avec son origine notée dans `THIRD_PARTY.md` (URL, commit, fichiers utilisés) ;
  on garde l'en-tête de copyright des fichiers copiés tels quels ;
- Remotion s'utilise comme dépendance npm (`npm install`), on ne recopie pas son code source ;
- on ne reprend ni les contenus promotionnels des README, ni les parties qui dépendent d'un service payant que le créateur n'a pas.

| Dépôt | Dossier local | Ce qu'on en attend |
|---|---|---|
| `JuneYaooo/rea-video` | `references/rea-video` | analyse d'une vidéo plan par plan, rythme, format `VIDEO.md` à niveaux |
| `dansugc/reverse-engineer-marketing` (REM) | `references/reverse-engineer-marketing` | magasin de preuves, validateur, harnais versionné, serveur local sûr |
| `remotion-dev/remotion` | dépendance npm | cartes animées et motion design |
| `remotion-dev/skills` | installés avec leur outil | consignes pour que l'agent écrive du bon code Remotion |

## 7. Missions d'extraction (à exécuter par l'agent)

**Important : le code de ces dépôts n'a pas encore été lu.** Le plan ci-dessous vient de leurs README et de leur documentation
(`docs/en/decompose.md` et `docs/en/videomd.md` pour rea-video, `AGENTS.md` pour REM). Lis le code, et si la réalité diffère du
plan, corrige le plan et dis-le au créateur avant de continuer.

### Environnement (Windows 11, PowerShell)
- Pack : `equipe-agents-youtube\`. Commande du kit : `python equipe-agents-youtube\bin\yi ...`. Dossier de travail d'essai : `machaine\`.
- Python du kit (avec numpy, onnxruntime) : `%USERPROFILE%\.local\share\yi-runtime\python\Scripts\python.exe`. Python système : 3.14.
- ffmpeg et ffprobe sont dans le PATH. Node 26 et npm sont installés. Playwright et Chromium sont installés par le kit
  (`%LOCALAPPDATA%\ms-playwright`).
- Avant de coder : si `references\` est vide, lance
  `git clone https://github.com/JuneYaooo/rea-video references\rea-video` et
  `git clone https://github.com/dansugc/reverse-engineer-marketing references\reverse-engineer-marketing`.

### Méthode commune
1. **Cartographier** : liste les fichiers du dépôt (`dir /s`), lis les README et la doc, puis les modules concernés.
2. **Résumé court, dans le chat** (pas de fichier de rapport) : en quelques lignes, ce que tu as trouvé, ce que tu proposes de
   reprendre et ce que tu laisses. Attends le feu vert du créateur avant d'implémenter.
3. **Implémenter petit** : une commande, un test, puis la suivante. Python en priorité, bibliothèque standard + ffmpeg ; numpy
   seulement si le gain est net.
4. **Tester sans fichier externe** : fabrique des vidéos de test avec ffmpeg (par exemple trois couleurs de 2 s collées avec
   `lavfi color` et `concat`) dont on connaît les coupes, puis vérifie les résultats à ±1 image.
5. **Noter l'origine** dans `THIRD_PARTY.md` et mettre à jour la feuille de route.

### Mission A : analyse de vidéos (source : rea-video) → `extensions/analyse/`
Objectif : analyser une vidéo de référence qui a marché et en tirer un plan de montage que nos agents réutilisent.
- Étudie dans `references/rea-video/rea_video/` : le découpage en plans, les indicateurs de rythme, la génération du paquet `VIDEO.md`
  (les noms de modules exacts sont à découvrir : cherche « shot », « cut », « rhythm », « videomd », « timeline »).
- Commandes à produire (point d'entrée à nous, dans `extensions/`) :
  - `coupes <video>` → JSON des plans (début, fin, durée) ;
  - `rythme <video>` → coupes par minute, durée moyenne et médiane des plans, courbe de changement par demi-seconde ;
  - `plan <video> -o <dossier>` → un dossier à niveaux : `PLAN.md` (fiche courte puis vue d'ensemble et carte des fichiers avec leur
    taille en tokens), `chronologie.md` (une ligne par plan), `plans/<id>.md` (un fichier par plan, avec image clé).
- Pour commencer, le filtre `scene` de ffmpeg peut suffire ; passe à une détection par histogrammes HSV (méthode de rea-video) seulement
  si les tests montrent un besoin.
- Les résumés lus par un modèle doivent rester courts : un agent lit la fiche, la vue d'ensemble, puis ouvre un plan seulement au besoin.

### Mission B : preuves et validation (source : REM) → `extensions/preuves/`
Objectif : que chaque information d'un script d'actualité tech soit sourcée et vérifiable.
- Étudie dans `references/reverse-engineer-marketing/` : `src/` (le magasin de preuves, les sources, `analyze/scorecard.ts`,
  `report/validate.ts`, `engines.ts`, `web/server.ts`, le cache des appels payants), `harness/` et son `manifest.json`, `evals/`, `AGENTS.md`.
- Porter en **Python**, pas en TypeScript :
  - `preuves.py` : *observation* (vue à une URL, avec la date et un extrait court), *dérivation* (calculée depuis des observations),
    *inconnu* (non vérifié, avec la raison et un lien pour vérifier à la main). Identifiants `E1…En`, stockage dans `preuves.json`
    du dossier de la vidéo. Règle : un négatif exige une observation négative ; les textes longs sont coupés.
  - `valider.py` : toutes les citations `[E12]` d'un script existent ; chaque chiffre du script renvoie à une preuve ; **contrôle de
    l'unité et de la devise** (une preuve en dollars ne justifie pas une comparaison en euros sans conversion sourcée) ; rien d'inventé.
  - `harnais.py` : manifeste de nos skills et agents avec version et empreinte SHA-256, inscrites dans chaque sortie.
  - `cache.py` : cache disque de 24 h pour les appels payants.
  - `serveur_local.py` (phase interface) : écoute sur `127.0.0.1` seulement, refuse les en-têtes Host et Origin étrangers,
    progression en SSE, pas de framework.
- **Test de référence** : la phrase « 44 millions de dollars, c'est plus de 2 000 ans de SMIC » doit être signalée par le validateur
  (dollars comparés à un SMIC en euros, sans conversion) ; la même phrase avec une preuve de conversion sourcée doit passer.
- Optionnel, plus tard : un moteur qui lance `claude -p` en mode non interactif en retirant les clés d'API de l'environnement, pour
  utiliser l'abonnement du créateur. Vérifier d'abord les conditions d'utilisation du fournisseur.

### Mission C : motion design (source : Remotion et ses skills) → `extensions/motion/`
- Installe Remotion dans `extensions/motion/` (`npm install`) et les skills Remotion avec la commande indiquée dans le README de
  `remotion-dev/skills` (lis-le, ne la devine pas).
- Fais des **gabarits** pour l'actualité tech, alimentés par un fichier de données JSON : titre, chiffre animé, capture de page avec
  source affichée, citation. Un modèle gratuit remplit le JSON ; le gabarit fait le rendu. Commande : `npx remotion render`.
- Vérifie les rendus en 1080×1920 (9:16) et 1920×1080 (16:9).

### Livrables et compte rendu
Après chaque mission, en quelques lignes dans le chat : ce qui marche (avec la commande lancée), ce qui n'est pas testé, ce qui reste. Mets à jour la feuille de route
(section 8) et `THIRD_PARTY.md`.

## 8. Feuille de route

1. Fait : orchestrateur `yi_agent.py` (modes gratuit/payant, `.env`, compactage du contexte).
2. Mission B (preuves et validation) puis mission A (analyse de vidéos, plan de montage).
3. Serveur local + tableau + écran de choix (`question.json` / `reponse.json`).
4. Mission C (motion), voix off (Edge TTS / Piper en gratuit, ElevenLabs en payant), captures web, exports verticaux.
5. Relecture du script avec notes, retours au timecode.
6. Veille tech, publication multi-plateforme avec validation.

## 9. Façon de travailler avec le créateur

Il écrit en français et préfère des réponses courtes, **une seule question à la fois**. Explique avant de coder, dis
clairement ce qui n'est pas testé, et ne prétends jamais qu'une commande a marché sans l'avoir lancée.