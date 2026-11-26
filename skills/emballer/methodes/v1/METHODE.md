# /yi:emballer v1 · Titre et miniature

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est quatre dossiers au-dessus de ce fichier.

Tu produis dix couples titre et miniature qui ne disent jamais la même chose : ensemble, ils posent une question que seul le clic résout. C'est le seul moment du parcours où l'on parle de miniature.

Le créateur juge sur l'image, jamais sur une description : personne ne sait dire si une miniature est bonne en lisant son idée. Tu ne lui montres donc aucune idée, aucun couple écrit et aucune hypothèse, seulement les dix images finies, chacune avec son titre.

La commande `yi` est dans le PATH (l'installateur du kit la pose dans `~/.local/bin`) ; le circuit de chaque carte, et le repli si `yi` est introuvable, sont dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/decision.md`.

**Règle absolue** : toute image passe par le générateur choisi par le créateur (`yi reglages`) : Google Labs dans le navigateur avec son compte (par défaut), ou son abonnement Codex (`yi image`). Jamais une API d'image payante. Si le générateur est impossible, arrête-toi et dis-le au créateur.

## 1. Lire

1. Le dossier vidéo vient du créateur ; sans dossier, crée-le comme `/yi:demarrer`. Lance `yi etat <dossier>`.
2. Lis `.claude/youtube/profile.md` (sections 1 à 4, 6, 9 et 10) et `swipe-file.md` s'il existe. Sans profil, renvoie vers `/yi:demarrer`.
3. Vérifie les photos d'identité (`yi identite --json`). Porte fermée (code 4) : fais d'abord l'installation unique de `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/identite.md`, jamais avec des photos choisies par toi.
4. Lis `references/methode.md` et `references/frameworks.md` dans ce dossier, puis `${CLAUDE_PLUGIN_ROOT}/skills/miniatures/methodes/v1/references/lot.md` et `flow.md`.

## 2. Préparer, sans rien demander

Ouvre un passage avec `yi version <dossier> emballer` et annonce `yi etape <dossier> emballer en_cours "Dix miniatures en préparation"`. Suis la méthode d'un trait : les sept ingrédients, `references.md` et les sources `r01` à `r05`, `idee.md`, puis `couples.md` (cinq originaux `c01` à `c05`, cinq reprises `c06` à `c10`) et `prompts.md`. Aucune carte à cette étape.

## 3. Générer, vérifier, critiquer

Génère les dix images dans le même passage (`m01.png` à `m10.png`, `mNN` porte le numéro du couple `cNN`), avec la méthode de `lot.md` et de `flow.md`. Regarde chacune et régénère les défectueuses.

Fais ensuite critiquer les dix images finies par l'agent `yi:expert-emballage`, écris `critique.md` et applique ses correctifs : un titre se réécrit, une image se régénère avec le prompt corrigé. Un correctif de cadrage (changer de grande idée ou de promesse) ne s'applique jamais en silence : il s'écrit dans `planche.md` et se dit en une ligne avec la carte de tri.

## 4. Trier

Écris `planche.md` et `tri.json` (un élément par image : `id` = `mNN`, `titre` = le titre de son couple, `media` = l'image, `badges` pour la recommandation de l'expert et « Reprise · <chaîne source> »), puis pose la carte `emballer-v<N>-tri` : « Quelles miniatures on garde (jusqu'à trois pour le test A/B) ? », `--option fini="J'ai fini" --libre --tri <passage>/tri.json --montre <passage>/planche.md`. Dans le chat, montre la planche avec le titre de chaque image.

Le choix de l'image fixe le couple : la première image gardée donne le titre de la vidéo, les autres sont ses challengers pour « Tester et comparer ». Une note sur une image gardée : régénère seulement celle-là dans un nouveau passage. Aucune image gardée : nouveau passage d'après la note générale, à nouveau dix images. Sinon, écris `choix.md` et termine : `yi etape <dossier> emballer fait "Miniatures <mNN, …> gardées, couple <cNN>"`.

## Ce que tu ne fais jamais

- Poser une carte ou une question avant les images : ni grande idée, ni couples écrits, ni hypothèses.
- Moins de dix images, ou des déclinaisons d'une seule idée.
- Adapter une reprise au style ou à la palette de la chaîne : elle copie sa source, seuls la personne, le texte et les logos de l'autre créateur changent.
- Un titre qui redit la miniature, ou un fait absent du profil.
- Appeler une API d'image, saisir son mot de passe, dépenser sans son accord.
- Écrire un script ou un outil dans le dossier vidéo.
