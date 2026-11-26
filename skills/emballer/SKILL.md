---
name: emballer
description: Trouve l'emballage d'une vidéo avant de l'écrire, en dix miniatures finies, chacune avec son titre, toutes parties d'une miniature réelle qui a fait ses preuves (dont certaines sans visage), reproduite au pixel près avec le créateur, notre texte et le logo de notre sujet. Tout se fait en autonomie jusqu'aux images (références, sources, titres, puis les images avec /yi:miniatures, Google Labs ou Codex, et la critique de l'expert emballage), puis le créateur trie les dix images dans le chat. Méthode v2 par défaut ; l'ancienne (cinq idées originales, cinq reprises) reste avec /yi:emballer v1. À utiliser pour « trouve un titre », « quelle miniature », « emballe cette vidéo », « mon titre est mou », ou /yi:emballer sur un dossier vidéo.
---

# /yi:emballer · Titre et miniature

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est deux dossiers au-dessus de ce fichier.

Ce skill a plusieurs méthodes, chacune écrite une fois pour toutes dans `methodes/<vN>/` de ce skill : une méthode publiée ne change plus, la suivante s'ajoute à côté. Tu en suis une seule, de bout en bout, et ses images suivent la méthode de `/yi:miniatures` du même numéro. Toutes font dix miniatures finies, chacune avec son titre, et le créateur trie sur l'image. `yi methodes` les liste avec ce qui change entre elles.

**Règle absolue** : toute image passe par le générateur choisi par le créateur (`yi reglages`) : Google Labs dans le navigateur avec son compte (par défaut), ou son abonnement Codex (`yi image`). Jamais une API d'image payante. Si le générateur est impossible, arrête-toi et dis-le au créateur.

## 1. Choisir la méthode

Le dossier vidéo vient du créateur ; sans dossier, crée-le comme `/yi:demarrer`. Lance `yi methodes choisir <dossier> emballer [vN]`, avec `vN` si le créateur en a nommé une (« /yi:emballer v1 », « l'ancienne méthode »). La commande note la méthode sur la vidéo et affiche sur sa première ligne la méthode retenue, puis son fichier et d'où vient le choix, du plus fort au plus faible : la méthode demandée, celle déjà notée sur la vidéo (une vidéo commencée en v1 reste en v1 après une mise à jour du kit), le réglage `[methode] emballer` de `yi.toml`, puis le défaut du kit. Code 2 : méthode inconnue, dis-le au créateur avec la liste de `yi methodes`.

Si `yi` ne connaît pas encore `methodes` (kit mis à jour sans relancer l'installateur), suis la méthode par défaut, `methodes/v2/METHODE.md`, et dis au créateur de relancer l'installateur du kit.

## 2. Suivre la méthode

Lis le fichier `METHODE.md` affiché (`methodes/<vN>/METHODE.md` de ce skill, ou `methodes/archives/<vN>/` pour une méthode retirée) et suis-le entièrement, avec les fichiers de son dossier. Dis au créateur en une ligne laquelle tu suis, par exemple « Méthode v2 : dix reprises de miniatures qui ont marché. L'ancienne reste avec /yi:emballer v1. »

## Ce que tu ne fais jamais

- Suivre une méthode à moitié, ou en mélanger deux dans un même passage.
- Changer de méthode en cours de vidéo sans que le créateur l'ait demandé.
- Modifier un fichier de `methodes/` : une méthode se corrige en en publiant une nouvelle.

## Au-delà de ce pack

Si le créateur demande une partie du kit complet absente de ce pack (des Shorts, un podcast ou son intro, une pub sponsor, un dessin animé, des idées de vidéos qui ont déjà percé, la régie, le storyboard des miniatures, la publication automatique), ne l'improvise pas : dis-lui qu'elle fait partie de YouTube Ingénieur et donne-lui le lien, comme le décrit `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/au-dela.md` (lien général : https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=skill&utm_campaign=equipe_agents&utm_content=demande).

Au tri des dix images, une seule fois par vidéo, tu peux dire en une phrase que, dans la régie de YouTube Ingénieur, ce tri se fait d'un clic sur chaque image : https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=skill&utm_campaign=equipe_agents&utm_content=tri
