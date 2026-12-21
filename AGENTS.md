# YI Studio : instructions pour tout agent IA (OpenCode, Codex, Antigravity, Claude Code)

Studio local de production vidéo (Windows 11). Tu aides le créateur à **développer et améliorer** ce projet. Lis ce fichier en entier
avant de toucher au code. Le créateur décide ; toi, tu analyses, tu proposes, puis tu développes après son feu vert.

Ce fichier est la **source unique de vérité** des consignes. Il s'applique à tout agent IA, quel que soit l'outil (OpenCode, Codex,
Antigravity, Claude Code ou autre) et quel que soit le PC. `CLAUDE.md` et les autres fichiers d'outil y renvoient seulement.

## 1. Vision et priorité V1
- **V1 — priorité absolue** : produire des **Shorts verticaux 9:16 (1080×1920) commercialisables** à partir de rushes, en service de
  production interne (pas un SaaS). Cible de référence : type « Download 3 » (face caméra + animation). Le 16:9 reste supporté.
  Ne pas élargir le périmètre avant plusieurs livraisons payantes.
- **Fonctionnalité principale** : le montage complet d'une vidéo brute. Le créateur importe une vidéo non montée ; le studio fait le dérush
  (silences, hésitations, répétitions, faux départs, meilleures prises), les sous-titres, les animations et le motion design, les captures et
  illustrations sourcées, les transitions et le son, puis exporte en 16:9 et 9:16. Le créateur valide et donne ses retours au timecode.
- **Fonctionnalités secondaires** (après la V1, pour qui n'a pas de vidéo ou seulement un script) : voix off et clonage de SA voix, vidéo sans
  visage, emballage et miniatures, script, veille d'actualité tech avec preuves, publication. Elles réutilisent les briques du montage.
- **Local d'abord** : le studio tourne sur le PC local. L'exécution hybride (worker cloud/distant, API) est une **cible documentée**
  (`docs/VISION.md`), pas une implémentation immédiate. Aucun appel payant ni transfert de média à un tiers sans accord explicite.
- **Indépendant des outils d'agent** : le système fonctionne par API, avec des modèles gratuits (OpenRouter `:free`, Google, NVIDIA NIM)
  ou payants. Deux modes exclusifs, jamais de mélange silencieux. Claude Code et ElevenLabs restent le chemin payant prioritaire.
- **Principe de construction** : s'appuyer sur des systèmes open source robustes (les lire, s'en inspirer, les brancher). Avant de construire,
  cherche une brique existante et maintenue ; construis de zéro seulement quand rien de solide n'existe. Règle d'or (voir §5) : si le besoin
  est minime, reprends seulement les fichiers/patterns utiles et implémente-les proprement dans `yi/` ; si c'est tout l'outil qui est utile,
  ajoute-le comme dépendance installée par `yi installer` (comme `rea-video`). Ne traîne jamais un gros dépôt inutile.

## 2. État réel du dépôt (ne décris pas le futur comme existant)
- **Pack `yi`** (à la racine) : `skills/` (demarrer, emballer, miniatures, ecrire, derush, monter, finir, diffuser), `agents/` (ateliers et
  experts), commande Python `yi` (`bin/yi`, dossier `yi/`), `.claude-plugin/`. Licence MIT.
- **À nous** : `yi_agent.py` (orchestrateur Python sans dépendance : modes gratuit/payant via `.env`, compactage du contexte, mémoire de session
  `memoire/`), `.env` (jamais publié), `README.md`, `THIRD_PARTY.md`, `AGENTS.md`, `docs/`.
- **Existe et vérifié** : `docs/CONTRAT.md`, `tests/`, le dérush, la transcription whisper.cpp, le montage, le moteur motion DOM, l'export
  9:16 et 16:9, la régie locale `yi regie` (tests HTTP + 11 parcours Playwright), `yi installer` (runtime Python, Playwright/Chromium, `rea-video`,
  modèles), `yi reference` (fiches de style), et le sélecteur de runtime `yi runtime` (`yi/runtimes.py`).
- **N'existent pas encore** : `skills/shorts/` dans le pack (le moteur reste dans `references/kit-short-viral/`, sans copie). Les adaptateurs
  d'images et de veille, le montage long format, la voix off, les preuves et la publication. Le motion design avancé (UI animée, inserts,
  calques, bruitages) n'est pas encore démontré dans un cycle réel : v4 ne contient que 19 sous-titres `texte`.
- **Zip de référence** : `kit-short-viral.zip` (204 fichiers, `skills/shorts/` + `styles/`, pas de `SKILL.md`, pas d'`agents/`, pas d'`outils/pages/`).
  Optionnel, à étudier dans `references/kit-short-viral/` (ignoré par git) pour s'inspirer du moteur Node + whisper.cpp + MediaPipe.
- **Environnement de référence** : Windows 11, PowerShell, Python 3.14 (le kit vise 3.11+), Node 26, ffmpeg OK, **pas de GPU NVIDIA**
  (Core Ultra 7 155H, 22 threads). whisper.cpp `b5907` est installé dans `references/whisper/Release/whisper-cli.exe` ; le modèle par défaut
  est `references/whisper/models/ggml-small.bin`. `yi/transcription.py` retrouve ce runtime local, puis celui du kit Shorts et le cache
  `%LOCALAPPDATA%/whisper-cpp/`, sans variable d'environnement. Les autres PC peuvent différer : fais le diagnostic (`docs/POSTE_DE_TRAVAIL.md`).

## 3. Décisions validées par le créateur
- **Contrat existant** : cartes (`etat.json` + `reponses/`), `scenes.json`, `realisation.json`. On étend `yi/`. Pas de dossier `extensions/`, pas de
  `question.json` ni `montage.json`. Ce qui manque (sous-titres, transitions, formats) s'ajoute à ces fichiers.
- **Interface de revue** : la nôtre, modeste, locale (`127.0.0.1` seulement), pas de cloud pour le moment. Étendre la régie existante
  (lecteur, timeline, feedback) ; ne pas la reconstruire.
- **Le module Shorts est adapté à Windows par notre système** (pas de dépendance Mac, pas de dépendance à Claude Code).
- **Images** : un adaptateur d'API qui garde les sous-commandes de `flow.mjs` ; fournisseurs interchangeables.
- **Repérage d'idées** : une alternative open source à treg (payant) ; le créateur cherche des pistes et te donnera les liens.
- **Médias** : chaque média a un rôle explicite — `source_footage` (rushes), `style_reference` (guide créatif obligatoire), `support_asset`
  (image, capture, logo, musique). Une référence n'est pas un rush ; son contenu n'est pas copié littéralement. Sans référence, proposer un
  style ou demander une orientation. En cas de contradiction entre références, poser une question ciblée. Ne pas inventer une narration absente.
- **REA-Video** reste le composant obligatoire d'analyse des références (licence Apache-2.0, installé comme dépendance par `yi installer`) ;
  ne pas le remplacer par l'analyse d'OpenMontage. `yi/reference.py` transforme son `breakdown.json` en fiche de style consommée par le montage.
- **Runtimes de composition** : le studio garde son moteur motion DOM ; **Remotion** (React structuré) et **HyperFrames** (HTML/CSS/GSAP,
  typographie cinétique) sont des candidats sélectionnés selon les besoins de l'EditPlan et les capacités réellement installées/testées.
  FFmpeg reste le traitement média. Un seul moteur principal par responsabilité ; ne pas exiger les deux ; aucun repli silencieux dégradé.
  Le sélecteur (`yi runtime`) est la source unique du registre des moteurs et justifie chaque choix.
- **OpenMontage** (AGPL-3.0) : source d'inspiration (`reference_only`). On en reprend **les idées utiles** — sélecteur de runtime, protocole
  d'extension de capacités, manifeste de pipeline et checkpoint — réimplémentées dans notre code (`yi/runtimes.py`, contrats versionnés).
  Pas de copie massive ni de framework lourd. Toute reprise de code réellement copié serait tracée dans `THIRD_PARTY.md`.
- **Licences à ne pas confondre** : HyperFrames (paquet npm `hyperframes`) est Apache-2.0 ; Remotion n'est pas open source au sens standard
  (gratuit pour un individu ou une société de 3 salariés au plus, licence commerciale au-delà) ; OpenMontage est AGPL-3.0 ; REA-Video Apache-2.0.
- Recommandées, à confirmer avant d'agir : transcription par whisper.cpp ; 9:16 d'abord comme un format de plus ; tests dès maintenant
  (vidéos de synthèse ffmpeg) ; OCR RapidOCR (vérifier Python 3.14) ; clés par variables d'environnement ; nettoyage de l'auteur d'origine et des
  renvois commerciaux ; `yi` reste le nom technique, le produit est YI Studio.

## 4. Travailler avec n'importe quel agent IA
Les règles sont les mêmes pour tous les outils (OpenCode, Codex, Antigravity, Claude Code, autres) et pour tout collaborateur :
- **Rôles génériques, jamais liés à un outil** : *opérateur* (le créateur), *agent de développement* (code, tests, docs), *agent de production*
  (analyse de références, rendus, QA), *relecteur* (revue humaine obligatoire avant export). Un même agent peut cumuler plusieurs rôles ;
  l'humain garde la décision créative et l'autorisation.
- **Ordre de lecture** : `AGENTS.md` (ce fichier) → `docs/VISION.md` → `docs/ETAT_ET_ROADMAP.md` → `docs/POSTE_DE_TRAVAIL.md` →
  `docs/REGISTRE_CAPACITES.md` → `docs/CONTRAT.md` pour les formats. En cas de doute, inspecte le code et les tests réels.
- **Au démarrage sur un poste** : diagnostic en lecture seule (`docs/POSTE_DE_TRAVAIL.md`), état Git, tests existants. Ne jamais confondre
  `detected`, `available`, `tested`, `operational`. Ne jamais annoncer un test non exécuté comme réussi.
- **Avant d'implémenter** : inspecter, comprendre, proposer un plan court. Le créateur valide les décisions structurantes. Petits pas :
  une fonction, un test. Réponses courtes en français, **une seule question à la fois**.
- **Séparation orchestration/exécution** : l'interface et le backend décrivent les tâches ; les moteurs et workers les exécutent. Les contrats
  internes ne dépendent pas des formats propriétaires d'un fournisseur.
- **Pas de multi-agents disproportionné** : une seule session d'agent par tâche, des rôles clairs, pas de grappe d'agents redondants.

## 5. Registre des capacités et évaluation des outils externes (obligatoire)
Avant toute intégration d'un dépôt, logiciel, modèle, service ou API externe, lire `docs/REGISTRE_CAPACITES.md`, `THIRD_PARTY.md`,
`docs/VISION.md` et `docs/POSTE_DE_TRAVAIL.md`.

### A. Capacités avant fournisseurs
YI Studio expose des capacités stables (`reference_analysis`, `speech_to_text`, `voice_generation`, `image_generation`, `video_generation`,
`motion_rendering`, `video_rendering`, `audio_processing`, `subtitle_generation`) et non les commandes d'un fournisseur dans le cœur du
produit. Chaque moteur est branché derrière un adaptateur conforme à un contrat interne ; remplacer un fournisseur ne doit pas imposer de
réécrire les workflows, la régie ou l'orchestrateur. Ajouter une capacité seulement si une capacité existante ne couvre pas le besoin.

### B. Processus pour chaque outil ou dépôt
1. **Identifier** : URL officielle, dépôt exact, auteur/organisation, objectif, version ou commit observé, date, capacité(s) visée(s).
2. **Diagnostiquer** : licence, maintenance, plateforme, langages, dépendances, besoins CPU/RAM/GPU/stockage, modèles, local/cloud/API,
   authentification, coûts, quotas, restrictions et risques de confidentialité.
3. **Comparer** : ce qui existe déjà, chevauchements, qualité attendue, facilité de remplacement, coût total, intérêt réel.
4. **Tester en isolation** : cas représentatif, données non sensibles, mesures qualité/durée/ressources/erreurs/coût.
5. **Décider** : `candidate`, `evaluating`, `accepted`, `rejected`, `reference_only`, `deprecated` ou `blocked`, avec justification et
   conditions de réévaluation.
6. **Tracer** : évaluation fonctionnelle dans `docs/REGISTRE_CAPACITES.md` ; éléments réellement repris et licences dans `THIRD_PARTY.md` ;
   installer et vérifier dans `docs/OUTILS.md` ; mettre à jour contrats, adaptateurs, tests et docs après validation.

### C. Autonomie de l'agent pour les tests isolés
L'agent peut, sans demander à chaque commande : lire du code, examiner les dépendances, lancer `--version`/`--help`, exécuter les tests
unitaires existants, faire un prototype minimal réversible dans un dossier temporaire avec les outils déjà présents et des données
synthétiques ou publiques autorisées. Conditions : rien n'est installé ni modifié globalement ; aucun téléchargement volumineux ni modèle ;
aucun service payant, crédit ou quota ; aucun média/donnée client/personnelle envoyé à un tiers ; le noyau, les contrats, les workflows de
production et la configuration système ne sont pas modifiés ; les licences sont respectées.

### D. Autorisation explicite du créateur requise
Demander avant : toute installation/mise à jour/désinstallation d'outil, runtime, dépendance ou extension ; tout téléchargement important,
modèle, dataset ou binaire ; tout appel payant, achat, abonnement ou consommation de crédits ; tout transfert de média/données vers un
service externe ; toute modification destructive, migration, suppression ou écrasement de données ; toute modification structurelle du noyau,
des contrats, de l'architecture ou des workflows ; toute publication, déploiement, fusion sur `main` ou action Git distante partagée.
Ne jamais interpréter le silence comme une autorisation. En cas de doute sur le coût, le transfert ou l'impact, s'arrêter et demander.

### E. Quatre notions distinctes
`detected` (présence repérée), `available` (appelable dans l'environnement courant), `tested` (test concret exécuté avec résultat consigné),
`operational` (qualité, stabilité et performance suffisantes pour le cas d'usage réel). La présence d'un dépôt, d'un exécutable ou d'un GPU
ne prouve rien de plus.

### F. Pas de multiplication des moteurs
Ne pas installer plusieurs outils concurrents parce qu'ils sont intéressants. Pour des moteurs qui se chevauchent, comparer sur des tâches
identiques et proposer un choix. Un second moteur n'est retenu que pour un usage complémentaire démontré ou une résilience justifiée.

### G. Trois registres distincts
`docs/REFERENCES.md` (vidéos de référence et enseignements créatifs), `docs/REGISTRE_CAPACITES.md` (capacités, candidats, tests, décisions),
`THIRD_PARTY.md` (provenance et conformité juridique des composants repris/installés). Ne pas recopier les mêmes informations partout.

### H. Rapport d'évaluation obligatoire
Après l'étude d'un outil : capacité visée, dépôt/version, licence, maintenance, compatibilité poste/cloud, prérequis, coûts, test réalisé,
résultats mesurés, chevauchements, risques, statut recommandé, prochaine action. Toute donnée inconnue est marquée `inconnue` ou `non vérifiée`.

### I. Deux façons d'intégrer
- **Petite brique** (quelques fonctions, un fichier, aucune dépendance lourde) : réimplémentée ou copiée dans `yi/`, attribution et licence
  notées dans `THIRD_PARTY.md` (et `docs/REGISTRE_CAPACITES.md` pour l'évaluation).
- **Outil clé / gros projet** : jamais copié ni approximé ; installé et imposé par `yi installer`, vérifié par `yi verifier` (code 5 et
  commande exacte s'il manque), comme `rea-video`, ffmpeg, Playwright/Chromium, whisper.cpp.

## 6. Pipelines, Régie et QA
- **Pipelines** : étapes avec entrées/sorties, versions, critères, statuts, logs, reprise et invalidation des dépendances. Réutiliser
  `etapes/<etape>/v<N>/` et les contrats existants (`docs/CONTRAT.md`). Pas de framework lourd sans preuve. Statuts cibles : `pending`,
  `ready`, `running`, `succeeded`, `warning`, `failed`, `blocked`, `needs_review`, `approved`. Une nouvelle version ne remplace pas les
  précédentes ; une entrée modifiée invalide ses dépendances, pas les étapes indépendantes.
- **Régie** : étendre la page existante vers un tableau de production modeste (progression, médias et rôles, profil de référence, versions,
  runtime choisi et motif, artefacts, logs, temps/coûts, erreurs). Le choix de runtime est visible et modifiable avant rendu.
- **QA** : quatre couches — technique (fichier, codec, dimensions, FPS, durée, pistes), audio (synchro, sonie, crêtes, clipping, coupures),
  visuel (noirs, gels, flashs, débordements, lisibilité, zones de sécurité), créatif (rythme, cohérence, fidélité à la référence). Réutiliser
  `yi/controles.py` et `yi/montage/controles.py` ; chaque constat porte identifiant, catégorie, sévérité, timecode/intervalle, preuve, statut
  et correction proposée. Un contrôle technique réussi ne signifie pas réussite créative : **revue humaine obligatoire avant export final**.

## 7. Délégation entre PCs et entre agents
Le dépôt Git est la source de vérité commune ; aucun agent ne dépend de l'historique d'une conversation.
- **Tâches impossibles ou trop lentes sur un PC** (ex. analyse REA-Video de Download 3, rendu lourd, outil absent) : consignées dans
  `docs/DELEGATION.md` avec objectif, prérequis, commandes, résultats attendus, fichiers à mettre à jour et critères d'acceptation.
- **L'agent qui reçoit la tâche** : lit `AGENTS.md`, `docs/DELEGATION.md` et `docs/POSTE_DE_TRAVAIL.md`, lance le diagnostic, exécute la
  tâche sur sa branche dédiée (ou un worktree), consigne les mesures réelles, met à jour les documents concernés et `docs/DELEGATION.md`
  (statut, résultats, limites), lance les tests pertinents, commit et pousse.
- **Rapport** : résumé Markdown dans `docs/DELEGATION.md` (ou `docs/ETAT_ET_ROADMAP.md` pour l'état global) ; rapport machine brut éventuel
  dans `reports/` **local et anonymisé**, jamais commité tel quel s'il contient chemins, noms de machine ou données sensibles. Ne jamais
  exposer clé, jeton, donnée client ou identifiant privé.
- **Après la tâche** : mettre à jour `docs/DELEGATION.md` (tâche terminée, preuves, suites). S'il reste une tâche en attente, la prendre ;
  sinon choisir la priorité suivante de `docs/ETAT_ET_ROADMAP.md` (P0 → P1 → P2 → P3) ou ouvrir une branche d'amélioration ciblée, sans
  attendre une nouvelle conversation. Ne jamais fusionner automatiquement deux changements incompatibles sur les mêmes fichiers.

## 8. Historique des missions (état au 21/12/2026)
1. **Étudier le zip `kit-short-viral.zip`** (optionnel, pour s'inspirer) : contenu analysé, résumé dans `THIRD_PARTY.md`. Le zip reste dans
   `references/kit-short-viral/`, ignoré par git ; rien n'est copié dans le dépôt.
2. **Installer et tester le moteur Shorts sous Windows** : whisper.cpp et son modèle sont installés et mesurés ; la transcription locale
   rapide est **résolue le 04/12/2026** (`small`, 16 threads, timeout 900 s). Les outils du socle passent par `yi installer` / `yi verifier`.
3. **Pont orchestrateur (`yi_agent.py`)** : **fait et vérifié**. L'outil `run` n'autorise que `yi`, `ffmpeg`, `ffprobe` ; les scripts Node du
   moteur passent par une liste fermée (`short`, `page`) avec `SHORT_EDITING_HOME` par appel. `yi/cli.py` ne renvoie plus vers un kit payant.
   `yi_agent.py` reste sans dépendance (bibliothèque standard). Évolution visée : modèle agent-first inspiré d'OpenMontage, sans alourdir.
4. **Adaptateurs d'API (images et veille)** : **à construire**.
   - Images : garder les sous-commandes (`nouveau`, `importer`, `generer`, `telecharger`, `lister`) avec fournisseurs interchangeables
     (API payante, API gratuite si elle existe, ComfyUI local). Cohérence des personnages via images de référence selon le fournisseur.
   - Veille : remplacer treg. Pistes : API officielle YouTube + `yt-dlp` (multiplicateur = vues / médiane de la chaîne). TikTok et Instagram
     n'ont pas d'équivalent officiel simple. Attendre les liens du créateur avant de choisir.
5. **Écran de revue — terminé et vérifié le 04/12/2026** (puis complété). `yi regie <dossier>` sert la revue sur `127.0.0.1` seulement
   (Host/Origin, aucun CORS, médias bornés au projet avec plages HTTP). L'interface suit `wirefram.html` : versions, lecteur au ratio du
   montage (9:16 ou 16:9), timeline (pistes MOTION et SUBS), transcript, Feedback. Réels et vérifiés : playhead, scrub, zoom partagé, onde RMS
   (`yi/onde.py`, `/api/onde`), corrections de sous-titres (`type: "sous_titre"`), dessin souris/tactile (`dessin.js`), Options (`options.js` :
   image, animation, effet, voix, audio, style → commentaires ciblés), dépôt PNG/JPEG/WebP ≤ 10 Mo (`/api/image`, `retour.fichier`), SSE
   (`/api/evenements`). Draw fige la vidéo ; la carte Feedback réaffiche traits et images. Le lecteur est en `object-contain` avec le ratio
   de `revue.cadre`. Le front est en modules ES (`yi/regie_statique/js/`), Tailwind et polices restent locaux. Responsive vérifié à
   390×844, 820×1180 et 1440×900. Le transcript ne défile que dans son encadré. `?version=v1` rouvre une version répondue en lecture seule ;
   versions affichées Validée / À retoucher / Ouverte. La réponse passe par `cartes.repondre` (`source: "regie"`), une seule fois ;
   « Retoucher » sans retour reste bloqué ; brouillon `localStorage`. **Depuis le 04/12/2026, l'envoi exige une deuxième confirmation** dans
   une boîte dédiée (annulation sans écriture), puis `avertir_assistant` poste le détail des retours à la session OpenCode
   (`OPENCODE_SESSION_ID` ou `YI_OPENCODE_SESSION`, CLI local auto-détecté). La page affiche « L'assistant les a bien reçues » seulement si
   le service a répondu ; sinon elle dit que la réponse est enregistrée mais que la notification a échoué. La fixture
   `tests/serveur_regie_essai.py` fabrique une petite vidéo pour ne jamais consommer une vraie carte. Leçon du premier essai : « Retoucher »
   sans retour ni note est bloqué dans la page.
6. **Hygiène et outillage** : `docs/CONTRAT.md` reconstitué depuis le code ; pas de `DROITS.md` (licence MIT, on tranche au déploiement) ;
   profils : ~24 s sur 26 s de `yi monter assembler` sont de l'attente ffmpeg/Chromium, inutile d'optimiser le Python, les rendus sont cachés
   par empreinte ; `yi installer` installe le runtime Python, Playwright/Chromium, `rea-video` (avec uv/Python 3.12 quand présent) et les modèles.
7. **Sélecteur de runtime** : `yi/runtimes.py` et `yi runtime etat|choisir` implémentés et testés (`tests/test_runtimes.py`) le 21/12/2026.
   Registre : motion DOM (studio), Remotion, HyperFrames, FFmpeg. Choix déterministe par scène, traçable, repli explicite seulement si un
   autre moteur couvre tous les besoins, sinon blocage. État réel : motion DOM et FFmpeg disponibles/testés ; Remotion et HyperFrames
   absents et non testés (candidats).
8. **Documentation V1** : `docs/VISION.md`, `docs/POSTE_DE_TRAVAIL.md`, `docs/ETAT_ET_ROADMAP.md`, `docs/REGISTRE_CAPACITES.md`,
   `docs/ARCHITECTURE_CIBLE_V1.md`, `docs/PLAN_ADOPTION_OPENMONTAGE.md`, `docs/DELEGATION.md`.

### Premier essai sur une vraie prise (30/11/2026)
- `cycle_reel/rushes/prise.mp4` : 121,94 s, 360×640, 30 i/s, copie locale d'une prise fournie par le créateur ; média et journaux
  commités avec le projet (seul `.env` reste hors dépôt, `.env.example` sert de modèle).
- Premiers essais whisper interrompus (lenteur) ; résolu le 04/12/2026 (voir ci-dessous).

### Premier cycle validé par le créateur (01/12/2026)
- Dérush **v3** accepté (121,94 s → 97,74 s, 47 morceaux, 17 jointures), porte passée avec les compteurs explicitement acceptés.
- Montage **v1** 9:16 validé (« c'est pas mal »), puis **v2** avec les sous-titres du studio, validé aussi (« c'est parfait »).
- **v2** : `etapes/monter/v2/apercu.mp4`, 404×720@30, 97,74 s, −13,9 LUFS. Caméra recadrée `rushes/prise-nue.mp4`
  (`crop=256:456:50:0`) pour sortir le karaoké brûlé du bas ; 19 éléments `texte` (`mots: "exacts"`, `sous_titre: true`), calés sur les
  scènes. Le 9:16 se règle par `largeur`/`hauteur` du document, pas par un format dédié.
- Limite connue : la bulle de l'auteur en haut (0–2,5 s) n'est pas effaçable proprement (delogo et resserrement essayés, mauvais). Elle
  reste seule à l'écran et les sous-titres du studio commencent à 2,5 s.

### Whisper et export 16:9 résolus (04/12/2026)
- Mesures sur la même prise, sans GPU : `large-v3-turbo-q5_0` = 20,07 s pour 5 s d'audio avec 16 threads ; `ggml-small` = 3,47 s avec beam 5.
  Défaut : `small`, 16 threads au plus (`WHISPER_THREADS` pour changer), timeout de 900 s qui tue le processus. `_whisper` (DTW et invite
  verbatim comprises) transcrit les 97,742 s de `derush/v3/voix.wav` en **33,58 s**, 410 mots. `WHISPER_MODEL` peut pointer sur le gros
  modèle, au prix de la lenteur.
- **v3 16:9** : `cycle_reel/etapes/monter/v3/scenes.json` en 1920×1080, `motion` propre à v3, caméra `rushes/prise-large.mp4` (image verticale
  entière au centre, fond flou 1920×1080, sans punch-in). Aperçu 1280×720 et master `v3/final.mp4` **1920×1080@30** rendus ; portes
  ouvertes : 97,744 s, synchro 0,01 s, −13,9 LUFS, aucun noir/gel/flash.
- Le runtime whisper et les modèles de `references/` restent hors git ; `prise-large.mp4` est régénérable et ignoré.

### Sous-titres v4 et briques de style (17/12/2026)
- `scenes.json` (`docs/CONTRAT.md` §6.2) accepte pour `texte`/`carton` : `entree` (`monte`, `franche`, `machine`), `mots_par_groupe`
  (1 à 6), `son_entree` (souffle court, rôle `transition` de la palette, au départ de chaque ligne, écart 0 image vérifié sur les poses).
- `yi/rendu/motion_dom/gabarits.py` : un sous-titre prend par défaut **3 mots par ligne au plus** (répartition 3+1 → 2+2 via
  `grouper(..., repartir=True)`, jamais de ligne seule), position `POSITION_SOUS_TITRE_PART = 0,76` (au lieu de 0,833), entrée **franche**
  par défaut ; `entree="machine"` fait un type-on lettre à lettre ; `moteur.js` (`E.groupe`/`E.montrerMots`) gère les trois entrées. Dernière
  ligne : la fin ne passe jamais avant son début (défaut corrigé à `l'IA.` en fin de `st-s09`).
- **v4** : `yi monter suivante cycle_reel` depuis v3 (motion propre `v4/motion`), `st-s09` reçoit le texte corrigé de la note 35,61 s
  (identique mot à mot à la transcription). Aperçu et master 16:9 rendus, porte ouverte (97,744 s, synchro 0,01 s, −13,9 LUFS, aucun
  noir/gel/flash) ; images contrôlées (« tu le délègues » sur 3 mots, plus haut). **Reste la revue humaine de v4.**
- Fiches de style existantes : `download-2` et `download-5` (`skills/monter/bibliotheque/`). Download 3 et Download 4 restent à analyser
  (délégation en cours, voir `docs/DELEGATION.md`).

## 9. Ordre de travail
0. Hygiène **faite** (`CONTRAT.md`, docs, nettoyage identité).
1. Étudier le zip `kit-short-viral.zip` dans `references/` (optionnel, pour s'inspirer) — fait.
2. Whisper.cpp Windows installé et mesuré ; transcription rapide **résolue le 04/12/2026**.
3. Pont orchestrateur (`yi_agent.py` → commandes `short`/`page` fermées) **fait et vérifié** ; évolution agent-first à faire avec parcimonie.
4. **Premier cycle : un Short monté depuis une prise brute** validé le 01/12/2026 ; **export 16:9 v3 rendu et contrôlé le 04/12/2026**,
   puis **v4** (retouches de revue) rendue et porte ouverte le 17/12/2026. Reste la revue humaine de v4.
5. Écran de revue : **terminé et vérifié le 04/12/2026**, tests HTTP + 11 parcours Playwright.
6. Sélecteur de runtime **fait le 21/12/2026** (`yi/runtimes.py`, `tests/test_runtimes.py`). Prochaines étapes V1 (voir
   `docs/ETAT_ET_ROADMAP.md`) : analyser Download 3 (délégué, `docs/DELEGATION.md`), brancher au moins un vrai gabarit motion/UI/insert/son
   dans `scenes.json`, produire et faire valider un cycle réel avec ces éléments.
7. Ensuite seulement : adaptateurs images et veille (YouTube API / yt-dlp), vidéo longue, voix off, preuves, publication.

## 10. Outils et portabilité (décidé le 17/12/2026)
Le projet doit être repris sur un autre PC (Windows 11, **8 Go de RAM minimum**) par un agent sans l'historique de conversation.
- **Petite brique** : réimplémentée ou copiée dans `yi/`, attribution et licence dans `THIRD_PARTY.md`.
- **Outil clé** : jamais copié, jamais approximé. `yi installer` l'installe ; `yi verifier` refuse de lancer un travail s'il manque (code 5,
  commande exacte affichée). Pas de repli dégradé.
- **Outil hors cœur** (Blender, 3D lourde) : fonction indisponible, jamais approximée ; s'installe quand une vidéo le déclare.
- **Socle** : Python du kit, ffmpeg/ffprobe, Playwright + Chromium, Whisper `small`, OCR RapidOCR, `rea-video` et ses modèles, moteur
  `motion_dom`. **Extensions déclarées par la vidéo** : `blender`, `three`, etc., listées dans le projet ; `yi verifier` exige le socle plus
  ces extensions, rien de plus.
- Une vidéo validée **épingle les versions** des outils utilisés (comme `yi methodes verifier`) ; reproduire la vidéo exige les mêmes versions.
- Manifeste et installation : `docs/OUTILS.md`. Références : `docs/REFERENCES.md`. Carte du dépôt : `docs/ARCHITECTURE.md`.
- Diagnostics et rapports de poste : `docs/POSTE_DE_TRAVAIL.md`. Capacités : `docs/REGISTRE_CAPACITES.md`.

## 11. Mémoire
Le pack apprend déjà des retours (profil, `retours.md`, `apprendre.py`). `yi_agent.py` ajoute `memoire/` (préférences, profil, reprise de
session). Une seule source de vérité par information : règles de style dans les fichiers du pack, `memoire/` pour la reprise de session.

## 12. Règles de code et garde-fous
- Windows 11, PowerShell, `pathlib`, UTF-8, pas de bash obligatoire. Aucune clé dans le code ni dans git (`.env` ignoré). Aucune dépendance
  Python ajoutée sans demander. Petits pas : une fonction, un test. Teste avec un faux serveur avant un vrai modèle.
- Les noms et les prix changent vite : vérifie par recherche web avant de fixer un modèle par défaut (par exemple `gemini-2.5-*` est arrêté).
- Aucune publication sans validation du créateur ; chaque information publiée a une source ; jamais de visage réel généré ou modifié par IA ;
  une voix n'est clonée qu'avec autorisation écrite consignée ; mentionner les contenus IA quand la plateforme l'exige.
- Aucun secret, média client, modèle lourd, cache ou rendu régénérable dans Git. Seuls les livrables et journaux utiles sont versionnés.
- Ne jamais annoncer qu'une commande ou un test a marché sans l'avoir lancé. Ne pas décrire le futur comme existant.

## 13. Façon de travailler avec le créateur
Il écrit en français et veut des réponses courtes, **une seule question à la fois**. En mode plans : un résumé court dans le chat, puis attends
son feu vert. Ne rouvre pas la question des licences. Pas de longs rapports en fichiers.
**Commits fréquents (demande du 03/12/2026)** : chaque modification importante ou étape clé est commitée **et poussée** sur
`origin/main` (dépôt privé), sans attendre qu'il le redemande. Petits commits thématiques, tests lancés avant, jamais de code cassé poussé.
Le PC de développement n'est pas le sien : signer avec l'identité du dépôt (`git -c user.name=… -c user.email=…`, jamais de config
globale), et vérifier qu'aucun secret ne part (`.env` ignoré). Il récupère ainsi son travail sur sa propre machine à tout moment.
Quand une tâche doit être déléguée à un autre PC, mettre à jour `docs/DELEGATION.md` plutôt que de laisser une instruction orale.

## 14. Priorité en cas de contradiction documentaire
Décisions explicites les plus récentes du créateur → `AGENTS.md` → `docs/VISION.md` → `docs/CONTRAT.md` (normatif pour les formats de
fichiers jusqu'à évolution versionnée) → `docs/ARCHITECTURE.md` → `docs/OUTILS.md` → `docs/ETAT_ET_ROADMAP.md` → `README.md` → notes anciennes.
