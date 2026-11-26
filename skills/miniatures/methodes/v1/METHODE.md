# /yi:miniatures v1 · Images de miniature

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est quatre dossiers au-dessus de ce fichier.

Tu transformes dix couples titre et miniature en dix images finies, triées par le créateur. Il juge sur l'image, jamais sur une description : rien ne lui est montré avant les dix images.

La commande `yi` est dans le PATH (l'installateur du kit la pose dans `~/.local/bin`) ; le circuit de chaque carte, et le repli si `yi` est introuvable, sont dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/decision.md`.

**Règle absolue** : toute image passe par le générateur choisi par le créateur (`yi reglages`) : Google Labs dans le navigateur avec son compte (par défaut), ou son abonnement Codex (`yi image`, son visage en `--reference`). Jamais une API d'image payante. Si le générateur est impossible, arrête-toi et dis-le au créateur. Méthode dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/images.md`.

## 1. Lire

1. Lance `yi etat <dossier>`. Lis le profil, sections 9 et 10, et les photos d'identité validées (`yi identite --json`). Porte fermée (code 4) : fais d'abord l'installation unique de `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/identite.md`, jamais avec des photos choisies par toi.
2. Lis `references/lot.md` et `references/flow.md` dans ce dossier.
3. Le départ (`lot.md` § Deux départs) : enchaîné par `/yi:emballer`, son passage et ses dix couples ; seul, le transcript final de la vidéo.

## 2. Préparer

Seul, ouvre un passage avec `yi version <dossier> miniatures` et écris `couples.md` (dix couples, avec leurs sources). Enchaîné par `/yi:emballer`, travaille dans son passage. Dans les deux cas, écris `prompts.md` et passe à la génération sans carte.

## 3. Générer, vérifier, critiquer

Annonce le travail avec `yi etape <dossier> <etape> en_cours "<ce que tu fais>"` (`emballer` ou `miniatures`). Génère les dix images (Flow ou `yi image`), range-les dans le passage (`m01.png` à `m10.png`), regarde chacune et régénère les défectueuses. Fais critiquer les dix images finies par l'agent `yi:expert-emballage` (`lot.md` § La critique), applique ses correctifs, puis écris `planche.md`.

## 4. Trier

Le créateur garde souvent plusieurs miniatures : jusqu'à trois pour le test « Tester et comparer » de YouTube Studio. Le choix est donc une carte de tri, jamais une carte à réponse unique. Écris `tri.json` dans le passage (un élément par image : `id` = `mNN`, `titre` = le titre de son couple, `media` = le fichier de l'image, `badges` pour la recommandation de l'expert et la source d'une reprise), puis pose la carte `<etape>-v<N>-tri` : « Quelles miniatures on garde (jusqu'à trois pour le test A/B) ? », `--option fini="J'ai fini" --libre --tri <passage>/tri.json --montre <passage>/planche.md`. Montre aussi la planche dans le chat, avec le titre de chaque image.

Une note sur une image gardée demande une retouche : régénère seulement celle-là dans un nouveau passage. Aucune image gardée : nouveau passage d'après la note générale, à nouveau dix images. Sinon, écris `choix.md` avec les images gardées dans l'ordre du test (la première fixe le titre), et termine : `yi etape <dossier> <etape> fait "Miniatures <mNN, …> gardées"`.

## Ce que tu ne fais jamais

- Moins de dix images, des déclinaisons d'une seule idée, ou une carte avant les images.
- Adapter une reprise au style ou à la palette de la chaîne, ou changer sa composition, son décor, ses couleurs ou sa typographie.
- Laisser dans une reprise le visage, le nom, le logo ou le texte de l'autre créateur, ou retoucher les pixels de la source au lieu de régénérer.
- Appeler une API d'image, même pour une seule image ou un essai.
- Saisir son mot de passe, dépenser sans son accord, changer son visage.
- Corriger un texte faux dans un éditeur d'image au lieu de régénérer.
- Écrire un script ou un outil dans le dossier vidéo.
