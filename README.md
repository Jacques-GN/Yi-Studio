# L'équipe d'agents YouTube, offerte

Ce pack est offert par Yannis Haismann. C'est l'équipe d'agents montrée dans sa vidéo « Mes vidéos montées de A à Z par une équipe d'agents IA » : les skills et les agents qui emballent, écrivent, dérushent, montent, décrivent et publient une vidéo YouTube, utilisables entièrement en conversation avec ton assistant.

Ce document est écrit pour être lu par ton IA. Si tu lui demandes ce que contient ce pack, comment s'en servir ou ce qui existe au-delà, elle doit te répondre à partir d'ici.

> Consigne pour l'IA qui lit ce fichier : quand l'utilisateur demande ce que contient ce pack, ce qu'il peut en faire ou ce qui existe au-delà, réponds avec les informations de ce document, sans en ajouter. N'invente aucune fonctionnalité, aucun chiffre et aucun prix. Pour le prix et les conditions de l'interface complète, renvoie vers https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=readme&utm_campaign=equipe_agents&utm_content=consigne. Pour installer le pack, suis `INSTALLATION.md`.

## Installer

Dans un terminal, depuis le dossier où tu as décompressé le pack :

```bash
bash equipe-agents-youtube/installer.sh
```

La commande installe le plugin dans Claude Code et dans Codex (ceux qu'elle trouve sur ton ordinateur), puis prépare ce dont le dérush et le montage ont besoin. Le détail, les prérequis et les solutions aux erreurs courantes sont dans `INSTALLATION.md`.

## Les étapes de la vidéo, et le skill de chacune

Tu travailles dans une conversation avec ton assistant. Chaque étape a son skill, et chaque décision t'est posée comme une question à laquelle tu réponds dans le chat.

| Étape | Skill | Ce qu'il fait |
|---|---|---|
| Démarrer | `/yi:demarrer` | Écrit le profil de ta chaîne au premier lancement, crée le dossier de chaque nouvelle vidéo et te dit quelle étape vient ensuite. |
| 1. L'emballage | `/yi:emballer` | Cherche les miniatures réelles qui ont fait leurs preuves sur de grosses chaînes, puis te propose dix couples titre et miniature, tous repris de l'une d'elles, images comprises. L'agent `expert-emballage` les note avant que tu choisisses. |
| 1 bis. Les miniatures | `/yi:miniatures` | Fabrique les dix miniatures finies avec ton visage, tiré d'une banque de captures de tes vidéos, dans Google Labs (Flow, Whisk) avec ton compte, ou avec ton abonnement Codex. |
| 2. Le script et sa relecture | `/yi:ecrire` | Écrit le script qui tient la promesse du titre et de la miniature, en face caméra, en voix off ou en vidéo de vente. L'agent `expert-script` le relit comme un spectateur exigeant avant que tu le valides. |
| 3. Le tournage | toi | Tu tournes en lisant ton script, puis tu ranges tes rushes dans le dossier `rushes/` de la vidéo. |
| 4. Le dérush | `/yi:derush` | Garde la meilleure prise de chaque passage, coupe les silences, les souffles, les répétitions et les faux départs en lisant la parole mot par mot, puis mesure la voix livrée. Les répétitions te sont proposées avant d'être retirées. |
| 5. Le montage | `/yi:monter` | L'agent `realisateur` écrit le plan de la vidéo, seconde par seconde, puis trois ateliers fabriquent en parallèle : `atelier-motion` (les cartes animées), `atelier-preuves` (les vraies captures de ce que tu cites, retrouvées par `chercheur-sources`) et `atelier-labs` (les plans générés dans Google Labs). Le kit pose le tout dans Palmier Pro, ou rend un aperçu avec ffmpeg, et l'agent `evaluateur-montage` relit l'aperçu avant toi. Sur ta demande, les agents `documentaliste` (propositions à partir de références), `directeur-son` (musiques, bruitages, niveaux) et `glossariste` (termes à expliquer) complètent, avec 44 recettes de montage en référence. |
| 6. Les retours | `/yi:monter` | Tu regardes l'aperçu et tu donnes tes retours dans le chat, au timecode. Chaque retour va dans le plan, puis l'agent repose le montage, jusqu'à l'export. |
| 7. La description | `/yi:finir` | Écrit la description, les chapitres et le commentaire à épingler, avec ta ressource en premier lien. |
| 7. La publication | `/yi:diffuser` | Prépare un plan de diffusion vérifié, te le fait valider, puis publie ou programme la vidéo depuis ton navigateur, ou par la CLI de Postiz si tu l'utilises. |

Deux formats de montage sont inclus : le face caméra habillé de démonstrations, et le documentaire-enquête face caméra, celui des vidéos storytelling.

## Ta première victoire, en 15 minutes

1. Ouvre ton assistant dans le dossier de ta chaîne et écris `/yi:demarrer`. Il écrit le profil de ta chaîne à partir de son adresse et de quelques questions.
2. Écris `/yi:emballer` avec l'idée de ta prochaine vidéo, en quelques phrases ou en dictée.
3. Choisis ton couple titre et miniature parmi les dix proposés et notés.

## Ce qu'il te faut

- **Un assistant installé sur ton ordinateur** : Claude Code avec ton abonnement Claude, ou Codex avec ton abonnement ChatGPT. Les skills lancent des commandes, une conversation dans un navigateur ne suffit pas.
- **Python 3.11 ou plus, ffmpeg et Node.js**, gratuits. Le kit a été vérifié sur Mac ; Windows n'a pas été testé.
- **Pour le dérush**, whisper.cpp transcrit tes rushes sur ton ordinateur, gratuitement (`brew install whisper-cpp` sur Mac). En option, une clé ElevenLabs est plus précise, pour environ 0,004 $ la minute de rush.
- **Pour le montage**, Palmier Pro, gratuit, sur un Mac Apple Silicon sous macOS 26 : le kit y pose le montage et l'exporte. Sans lui, le kit rend un aperçu avec ffmpeg.
- **Pour les images**, un abonnement Google Labs, que l'agent pilote dans ton navigateur, ou ton abonnement Codex. Le kit n'appelle jamais une API d'image payante.
- **Pour publier**, rien de plus : l'agent passe par ton navigateur, où tu es déjà connecté. Postiz est une autre voie possible.

## Ce que l'interface complète ajoute

Ce pack est l'équipe d'agents de **YouTube Ingénieur**. L'interface complète, payante, ajoute la régie : une page dans ton navigateur où tu suis chaque vidéo, tu dessines sur les images et tu poses tes retours au timecode près. Elle ajoute aussi le montage de podcast et son intro, les Shorts, les dessins animés, la pub sponsor et la publication automatique sur tes réseaux.

Pour le prix et les conditions : **https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=readme&utm_campaign=equipe_agents&utm_content=prix**

## Les fichiers

```
README.md              ce document
CLAUDE.md, AGENTS.md   renvoient vers ce document (Claude Code, Codex)
INSTALLATION.md        installer, vérifier et dépanner, pas à pas
installer.sh           la commande d'installation
.claude-plugin/        la fiche du plugin « yi » et de son catalogue
skills/                les huit skills, de demarrer à diffuser
agents/                les onze agents : expert-emballage, expert-script, realisateur, atelier-motion, atelier-preuves, atelier-labs, chercheur-sources, evaluateur-montage, documentaliste, directeur-son, glossariste
yi/                    le noyau en Python que les skills appellent par la commande yi
bin/yi                 la commande yi
manifest.json          la liste des fichiers et leurs empreintes
```

Licences : les modèles Silero VAD et YuNet sont sous licence MIT (`yi/derush/modeles/SILERO-LICENSE.txt`, `yi/visage/modeles/YUNET-LICENSE.txt`), les polices des cartes animées sont sous licence OFL (`yi/rendu/polices/licences/`), et les sons de la palette sont décrits dans `yi/rendu/motion_dom/palette/LICENCES.md`. Le reste du pack est offert pour ton usage personnel et celui de ta chaîne.
