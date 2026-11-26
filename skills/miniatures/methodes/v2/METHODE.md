# /yi:miniatures v2 · Dix reprises au pixel près

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est quatre dossiers au-dessus de ce fichier.

Tu fabriques dix miniatures finies, toutes parties d'une miniature réelle qui a fait ses preuves, puis le créateur les trie. Une bonne miniature ne s'invente pas : on reprend une image qui a déjà gagné, on la reproduit au pixel près et on ne change que ce qui doit l'être, un élément à la fois. La qualité vient du volume et des retouches en chaîne, pas d'un prompt parfait, et un créateur qui travaille ainsi garde en moyenne une image sur trente-cinq.

Le créateur juge sur l'image, jamais sur une description : rien ne lui est montré avant les dix images finies.

La commande `yi` est dans le PATH (l'installateur du kit la pose dans `~/.local/bin`) ; le circuit de chaque carte, et le repli si `yi` est introuvable, sont dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/decision.md`.

**Règle absolue** : toute image passe par le générateur choisi par le créateur (`yi reglages`) : Google Labs dans le navigateur avec son compte (par défaut), ou son abonnement Codex (`yi image`). Jamais une API d'image payante. Si le générateur est impossible, arrête-toi et dis-le au créateur. Méthode générale dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/images.md`.

## 1. Lire

1. Lance `yi etat <dossier>`. Lis le profil, sections 9 et 10, puis le dossier du créateur à côté du profil (`chaine.md` § Le dossier du créateur) : `swipe-file.md`, ses sources éprouvées (`miniatures-references/`), ses miniatures gagnantes (`miniatures-gagnantes/`) et sa banque de visages (`yi identite --json`, avec le `README.md` de `identite/banque/`). Les captures de la banque sont les seules images du créateur que reçoit le générateur. Porte fermée (code 4) : fais d'abord l'installation unique de `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/identite.md`, jamais avec des photos choisies par toi. Vérifie aussi que `yi ressemblance <une capture de la banque>` répond « lui » : c'est lui qui dit si un visage généré est bien le créateur (code 5 : relance l'installateur du kit). L'empreinte se construit d'elle-même à côté de la banque (`empreinte.json`) ; `--empreinte` la refait, seulement quand la banque a changé.
2. Lis `references/chaine.md` et, avec Google Labs, `references/flow.md` dans ce dossier.
3. Le départ (`chaine.md` § Deux départs) : enchaîné par `/yi:emballer`, son passage et ses dix couples ; seul, le transcript final de la vidéo.

## 2. Préparer

Seul, ouvre un passage avec `yi version <dossier> miniatures` et écris `couples.md` (dix couples, chacun avec sa source). Enchaîné par `/yi:emballer`, travaille dans son passage.

Pour chaque couple, rassemble les ingrédients (`chaine.md` § Les ingrédients) : la source, le logo du sujet si la source porte un logo (plusieurs logos assemblés sur une image avec `yi flow logos`), et, si elle montre une personne, deux paires de captures du créateur, chacune de la même séance et dans l'expression de la source. Une source qui écrase le visage (3D ou dessin, expression extrême, personne qui ressemble déjà au créateur) est remplacée avant de générer (`chaine.md` § Les sources qui écrasent le visage). Écris ensuite le plan de chaque chaîne dans `chaine.md` du passage (`chaine.md` § Le plan). Aucune carte à cette étape.

## 3. Générer en chaîne

Annonce le travail avec `yi etape <dossier> <etape> en_cours "<ce que tu fais>"` (`emballer` ou `miniatures`), par exemple « Miniature 3 sur 10 : le texte ».

Pour chaque miniature, déroule sa chaîne une étape à la fois, dans l'ordre du lot de référence (`chaine.md` § Le plan) : le texte puis les logos, avec la personne d'origine encore en place ; puis la personne ; puis au plus une passe qualité, gardée si le score de ressemblance ne baisse pas ; puis le 2K, relancé une fois s'il échoue, la 1K gardée sinon. Chaque étape suit les prompts éprouvés et leurs pièges (`chaine.md` § Les prompts) : une seule consigne, quatre essais par envoi, la meilleure gardée comme point de départ de l'étape suivante, et une correction ajoutée en « Attention, … » quand une étape rate. L'étape de la personne a ses propres règles (`chaine.md` § L'étape de la personne) : au moins vingt-quatre images avec deux paires de captures, toutes notées par `yi flow planche --source`, et le choix à l'œil contre ses captures et ses miniatures gagnantes. Range l'image finie dans le passage (`m01.jpg` à `m10.jpg`). Note chaque étape dans `chaine.md`, avec le prompt exact et le nom dans Flow de l'image retenue.

Enchaîne les dix miniatures sans demander l'accord du créateur entre deux : il ne voit que le lot fini.

## 4. Vérifier et critiquer

Passe `yi ressemblance <passage>/mNN.jpg --source <passage>/sources/rNN.jpg` sur chaque image finie qui doit montrer le créateur, puis regarde chaque image à côté de sa source (`chaine.md` § Vérifier). Une image « pas lui », « visage de la source gardé » ou « sans visage » n'est jamais montrée : reprends sa chaîne depuis l'image « personne », ou depuis une autre paire de captures. Une image « à revoir » peut aller au tri, marquée comme telle. Le score n'est qu'un filet contre les ratés grossiers : il ne dit pas si la tête est flatteuse, et le choix de chaque visage se fait à l'œil contre une miniature publiée du créateur. Reprends la chaîne à l'étape qui a introduit un défaut. Fais ensuite critiquer les dix images finies par l'agent `yi:expert-emballage` (`chaine.md` § La critique), écris `critique.md`, applique ses correctifs, puis écris `planche.md`, `planche.png` et `visages.png` (`chaine.md` § La planche).

## 5. Trier

Le créateur garde souvent plusieurs miniatures : jusqu'à trois pour le test « Tester et comparer » de YouTube Studio. Le choix est donc une carte de tri, jamais une carte à réponse unique. Écris `tri.json` dans le passage (un élément par image : `id` = `mNN`, `titre` = le titre de son couple, différent pour chaque image et affiché sous elle dans la carte, `media` = le fichier de l'image, `badges` pour la recommandation de l'expert, « Reprise · <chaîne source> » et, pour une image « à revoir », « Ressemblance à revoir · <score> »), puis pose la carte `<etape>-v<N>-tri` : « Quelles miniatures on garde (jusqu'à trois pour le test A/B) ? », `--option fini="J'ai fini" --libre --tri <passage>/tri.json --montre <passage>/planche.md`. Montre aussi la planche dans le chat, avec le titre de chaque image.

Une note sur une image gardée demande une retouche : reprends seulement cette chaîne, depuis sa dernière bonne image, dans un nouveau passage. Aucune image gardée : nouveau passage d'après la note générale, avec dix nouvelles sources. Sinon, écris `choix.md` avec les images gardées dans l'ordre du test (la première fixe le titre), et termine : `yi etape <dossier> <etape> fait "Miniatures <mNN, …> gardées"`.

## Ce que tu ne fais jamais

- Inventer une miniature sans source, faire moins de dix images, ou partir deux fois de la même source.
- Écrire un long prompt qui décrit la source : elle est donnée en image.
- Faire deux changements dans une même génération, ou réécrire un prompt qui a raté au lieu d'y ajouter la correction.
- Retoucher le texte ou un logo après la personne, ou faire plus d'une passe qualité.
- Mettre des guillemets français « » autour d'un texte à afficher, ou écrire « tuile » pour une icône d'application.
- Mettre un visage sur une source qui n'en a pas, ou prendre une photo d'identité quand une capture dans la bonne pose existe.
- Supprimer le logo de la source sans le remplacer par celui du sujet, ou laisser le visage, le nom ou la marque de l'autre créateur.
- Adapter une reprise au style ou à la palette de la chaîne.
- Montrer une image intermédiaire au créateur, ou lui faire trier des images qui n'ont pas eu leur passe qualité.
- Changer les traits du créateur : une retouche légère qui l'avantage (peau, rides, fatigue) est permise, un autre visage jamais.
- Donner au générateur une capture prise en pleine phrase, les yeux mi-clos, la bouche ouverte, une main ou un micro devant le visage, un casque sur la tête, ou une photo hors de la banque validée.
- Montrer une image que `yi ressemblance` dit « pas lui », « visage de la source gardé » ou « sans visage », ou dire « ressemblant » sans l'avoir mesuré.
- Réécrire le prompt de la personne quand le visage ne vient pas, au lieu de changer de captures ; redonner la photo du créateur aux étapes qui suivent le visage.
- Donner une capture que la banque marque « à éviter », ou s'arrêter à une seule paire de captures.
- Appeler une API d'image, même pour une seule image ou un essai ; saisir son mot de passe ; dépenser sans son accord.
- Corriger un texte faux dans un éditeur d'image au lieu de régénérer.
- Écrire un script ou un outil dans le dossier vidéo.
