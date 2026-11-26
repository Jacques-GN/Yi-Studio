# Moteur motion DOM

Le seul moteur de motion du kit. Un module de motion est une page HTML animée par une horloge : Chromium sans interface (Playwright) la rend image par image, puis ffmpeg encode la vidéo. Le même module sert au montage long (`yi monter`), à la pub et aux Shorts.

## Un projet de motion

```
<racine>/
  theme.css         relie les variables du moteur à l'identité de la chaîne (copié de exemple/ à la création)
  commun.js         fonctions partagées par les modules du projet
  mots.js           window.WORDS = [{w, t, fin}], les mots de la voix sur l'horloge du film
  modules/<id>.js   un module par habillage
  assets/           images et captures réelles citées par les modules
  renders/<id>.mp4  (ou .mov ProRes 4444 si le module déclare alpha, .webm avec --webm)
  audio/<id>.wav    sons internes du module, même durée que la vidéo
  qa/logs/<id>.json journal du rendu
```

Dans un dossier vidéo, le montage tient son projet de motion dans `etapes/monter/motion/`, partagé entre les versions.

## Écrire un module

```js
E.module({
  id: 'p3-a', t0: 41.20, dur: 4.8, fps: 30, format: '1920x1080', alpha: false,
  build(S) { /* crée les éléments une fois, dans la scène S */
    this.ecran = E.son(E.el('div', 'carte', S), 'glisse', 'principal');      // le son suit l'animation de l'élément
    this.ligne = E.son(E.el('div', 'tag', S, 'ça marche aussi'), 'mot', 'secondaire'); },
  render(t) { /* t en secondes sur l'horloge des mots : pose chaque élément pour cet instant, sans état caché */ },
});
```

- `t0` est le départ du module sur l'horloge des mots ; `render(t)` reçoit des temps absolus, d'où `E.w('mot')` (début du mot) et `E.wf('mot')` (fin du mot) pour caler chaque entrée sur la voix.
- Outils : `E.prog`, `E.eo`, `E.eio`, `E.back`, `E.spring` (courbes), `E.el`, `E.css`, `E.tf`, `E.img` (éléments), `E.groupe` et `E.montrerMots` (mots qui apparaissent à leur instant, centrés), `E.papier`, `E.scotch`, `E.cercle`, `E.seq` (suite d'images), `E.rand` déterministe (`E.seed`).
- `window.mesure()` facultatif : renvoie des boîtes ou des drapeaux que `--mesurer N` contrôle sans capture.
- `exemple/modules/exemple.js` montre un module complet.

## L'identité visuelle de la chaîne

Le créateur choisit trois choses une fois pour toutes (`yi identite visuel`, fichier `.claude/youtube/identite/visuel.json` de son dossier de travail, `yi/visuel.py`) : l'accent, le fond (`creme`, `blanc`, `sombre`) et le duo de polices (`editorial`, `moderne`, `technique`, `doux`). Sans fichier, le style est celui d'origine : papier crème `#F3ECE2`, encre `#1A1A1A`, accent `#FF6A1A`, Instrument Serif et Inter.

Le moteur la donne à chaque carte, et un module la lit au lieu d'écrire une couleur ou une police en dur :

- `E.identite.couleurs` : `papier`, `encre`, `accent`, `blanc` (les cartes), `gris`, `filet`, `grain`, `ombre`, `ombre_nette`, `sur_accent` (texte posé sur l'accent) ;
- `E.identite.polices.titre` : `famille` (à mettre dans `font-family`), `graisse`, `interlettre`, `italique` (vrai si la police a une vraie italique) ; `E.identite.polices.texte.famille` ;
- les mêmes valeurs en variables CSS sur `:root` : `--id-papier`, `--id-accent`, `--id-police-titre`, `--id-police-texte`, `--id-titre-graisse`… ; les `@font-face` des familles `yi-titre` et `yi-texte` sont déjà déclarés (fichiers de `skills/shorts/engine/fonts/`, licences OFL dans `licences/`).

Un module qui garde ses valeurs en dur rend exactement comme avant. L'identité entre dans l'empreinte de l'image : changer de style refait les cartes au rendu suivant.

```js
const C = E.identite.couleurs, P = E.identite.polices;   // le socle d'un module
const titre = E.css(E.el('div', 'abs', S, 'Le montage qui <i>retient</i>'), { fontFamily: P.titre.famille, fontWeight: P.titre.graisse, color: C.encre });
```

## Le son : il vient de l'animation

Un module n'écrit ni instant de son ni fichier. Il marque l'élément animé, dans `build` : `E.son(element, role, poids)` ou, dans le HTML, `data-son="carte"` (et `data-poids="secondaire"`, `principal` par défaut ; `data-geste` pour le nommer au journal).

- `role` parmi `carte`, `glisse`, `transition`, `clic`, `trace`, `compteur`, `impact`, `coche`, `mot`, `tampon`, `frappe`, `entree`, `notif` ;
- `poids` : `principal` (un seul par temps fort, le plus gros mouvement à l'écran) ou `secondaire`.

À chaque image, le moteur relève l'état propre de chaque élément marqué : opacité calculée avec ses parents, transformation de l'élément, place et taille dans son parent, tracé (`stroke-dashoffset`) et texte. Le zoom d'un parent ne compte pas. Un mouvement finit quand l'élément est visible et au repos ; un élément qui disparaît ne sonne pas.

- **La pose** est la première image d'où l'élément reste à moins d'un pixel et de 2 % d'opacité de son repos : il est visible et ne bouge plus à l'œil. `carte`, `impact`, `tampon`, `mot`, `notif`, `coche`, `clic` et `entree` sonnent à la pose.
- **Le départ** est la première image où l'élément s'écarte à l'œil de son état d'avant. `glisse`, `transition`, `trace`, `frappe` et `compteur` sonnent au départ.
- `E.son(t, role, poids, geste)` (`t` local, en secondes) reste pour un son sans élément, rare : il est signalé, et c'est une erreur s'il tombe à plus de 2 images de toute pose d'un élément de son rôle.

Le moteur lit `palette.json` à la racine de la banque de sons (`[banques] sons`). Sans lui, il lit la palette livrée avec le kit, `palette/palette.json` de ce dossier (treize rôles, trois prises chacun, provenance dans `palette/LICENCES.md`) ; une palette de la banque passe toujours devant :

```json
{"version": 1,
 "roles": {"clic": {"gain_db": -14, "prises": [{"fichier": "palette/clic-1.wav", "attaque_s": 0.004, "licence": "CC0 Kenney"}]},
           "mot": {"muet": true}}}
```

- La prise tourne d'un son du rôle au suivant, dans un ordre fixe : jamais deux fois de suite le même fichier.
- Le son démarre à `t - attaque_s` : son attaque tombe pile sur l'image. Sans `attaque_s`, le moteur la mesure (premier dépassement de la crête moins 30 dB).
- Un son à la fois. Le moteur mesure la durée audible de chaque prise (`duree_s` : de l'attaque au dernier échantillon à 20 dB sous la crête, 0,03 s au moins) ; la durée d'un rôle est celle de sa plus longue prise. Entre deux rôles différents, un son est tu s'il tombe pendant qu'un son gardé s'entend encore (de 0,05 s avant son instant à la fin de sa durée) ; les principaux passent d'abord, dans l'ordre du temps, puis les secondaires. Quand un son gardé commence pendant que le précédent s'entend encore, la queue du précédent est coupée à son instant, avec un fondu de 20 ms (`fin_s`, `coupe` dans `events`). Dans un même rôle (une rafale : cascade de cartes, liste de coches), chaque pose sonne, à 0,12 s au moins de la précédente (une pose plus proche est tue), 1 dB plus bas que la précédente, jusqu'à 6 dB sous le gain du rôle.
- Gain du rôle, passe-haut à `[montage] son_passe_haut_hz` (100 Hz) sur chaque effet. Un rôle `"muet": true` ne sonne jamais ; un rôle absent de la palette ou une prise introuvable va dans `sons_manquants` et bloque la pose.
- Après chaque rendu, `qa/logs/<id>.json` donne les poses mesurées (`poses`), les sons joués (`events`), les tus avec leur raison (`sons_tus`) et le contrôle à l'image (`controle_sons` : écart de chaque son à sa pose, erreurs, alertes). Un son à plus de 2 images de la pose de son élément est une erreur : `yi motion rendre` échoue, `yi monter valider` la remonte et la pose refuse la carte. Un élément principal qui se pose sans son est une alerte. Les états relevés sont dans `qa/<id>-etats-sons.json`.
- L'ancienne forme `E.son(t, sample, gainDb, geste)` sonne encore, signalée « hors palette » dans `alertes_son`. Sans aucune palette (ni dans la banque, ni livrée), le moteur garde l'ancien comportement (fichier de la banque, gain de la carte, un son au plus toutes les 0,25 s) et le dit dans `note_palette`.
- `yi motion palette` montre la palette (rôles, prises, attaques, fichiers absents) ; `yi motion palette --squelette` affiche un fichier à remplir sans rien écrire.

Paramètres imposés par l'appelant (prioritaires sur ceux du module) : `ips`, `images`, `format`, `t0`, passés par l'adresse de la page.

## Les règles du rendu

- Rien n'apparaît avant d'être dit : chaque entrée part d'un mot de `mots.js`.
- Aucune image vide : la première et la dernière image montrent déjà quelque chose.
- Texte centré, une phrase importante à la fois, jamais un mot isolé.
- Le réel d'abord : captures, posts et chiffres du créateur, jamais de donnée inventée.
- Chaque module tiré d'une référence la cite (identifiant de la bibliothèque) en commentaire d'en-tête.
- Déterminisme : deux rendus du même instant sont identiques (`yi motion determinisme`).
- Images : Google Labs (Flow, Whisk) dans le navigateur, ou l'abonnement Codex si le créateur l'a choisi (`yi image`) ; jamais une API d'image payante. Méthode dans `skills/demarrer/references/images.md`.

## Commandes

```bash
yi motion verifier                                  # Playwright et Chromium démarrent-ils ?
yi motion palette [--banque dossier] [--squelette]  # la palette des sons de la banque
yi motion preparer <racine> --mots mots.json        # crée le projet, écrit mots.js
yi motion rendre <racine> <module> [--sortie f.mp4] [--images N --ips N --format 1920x1080 --t0 s] [--sons banque] [--webm] [--forcer]
yi motion planche <racine> <module> 0.5,1.2,3       # images de contrôle, secondes locales
yi motion determinisme <racine> <module> 0.5,2
yi motion comparer passages.json --refs <bibliothèque> --rendus <dossier> --sortie <dossier>
```

## Interface Python

```python
from yi.rendu import motion_dom as m

m.verifier(reglages=None)            # lève MotionIndisponible si Playwright ou Chromium manque
m.disponible(reglages=None) -> bool
m.preparer(racine, mots=None, reglages=None, jusqua=None) -> dict   # crée le projet, écrit mots.js
m.ecrire_module(racine, id_, code) -> Path
m.rendre(racine, module, sortie=None, *, images=None, ips=None, largeur=None, hauteur=None, debut_s=None,
         sons=None, clic=None, webm=False, sous_images=1, forcer=False, verrou=None, reglages=None) -> dict
m.planche(racine, id_, instants) ; m.determinisme(racine, id_, instants) ; m.comparer(...)
```

`mots` accepte un chemin de `mots.json`, le dict canonique de `yi.transcription`, sa liste `words` ou une liste `{w, t, fin}`.

`rendre` renvoie le journal du rendu complété par `video` (Path), `audio` (Path ou None si le module n'a pas de son), `images` (nombre d'images rendues, vérifié contre la durée demandée), `cache` (vrai si l'empreinte n'a pas changé : aucun rendu refait), `t0`, `duree_s`, `erreurs_js`, `alertes_son`. Avec `sortie`, la vidéo est copiée à cet endroit et le WAV à côté (`.wav`). Toute erreur lève une sous-classe de `yi.media.ErreurMedia` : `MotionIndisponible` (Playwright absent) ou `ErreurMotion`.

Différences avec l'interface demandée par la pub : `preparer` renvoie un dict (chemins créés) au lieu de None, et le journal renvoyé contient plus que les trois clés `video`, `audio`, `images`. Les signatures acceptent les appels de la pub tels quels.

## Priorité et verrou

Chaque rendu tourne à la priorité basse de `[machine] nice`. Un rendu lourd prend le verrou du noyau, `yi.media.verrou_lourd(reglages)` (fichier `[machine] verrou_lourd`, `/tmp/yi-rendu-lourd.lock` par défaut, le même que `/usr/bin/lockf -k`) : un seul rendu lourd à la fois sur la machine. Ce verrou n'est pas réentrant. Par défaut `rendre` le prend lui-même ; avec `sortie` (appel de la pub, qui tient déjà le verrou autour de l'appel), il ne le reprend pas, sauf `verrou=True`. Un appelant qui lance `yi motion rendre` sous `lockf` pose `YI_VERROU_LOURD_TENU=1`.

## Installer Playwright

Le moteur cherche Playwright dans `PLAYWRIGHT_PATH`, puis dans les modules de Node, puis dans `[montage] runtime_rendu` de yi.toml (`~/.local/share/yi-runtime` par défaut) :

```bash
mkdir -p ~/.local/share/yi-runtime && cd ~/.local/share/yi-runtime && npm init -y && npm i playwright && npx playwright install chromium
```

Sans Playwright, `yi motion verifier` le dit et l'assembleur écrit les textes avec ffmpeg (drawtext centré) en le signalant dans le rapport.
