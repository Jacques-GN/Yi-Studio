---
id: direction-artistique-film
titre: Direction artistique unique par film, choisie sur planche
famille: illustrations
statut: socle
element: structure
formats: [face-camera-demos, documentaire-enquete]
---

# Direction artistique unique par film, choisie sur planche

## Ce qu'elle apporte au récit
Toutes les images générées et les motions d'un film parlent la même langue visuelle. Le spectateur reconnaît un univers d'auteur plutôt qu'une suite de visuels d'IA interchangeables, et une rupture volontaire de cet univers devient un événement narratif.

## Quand l'utiliser
- Avant de produire la première illustration ou le premier motion d'une vidéo.
- Quand le créateur rejette le style des visuels générés, ou qu'un nouveau sujet appelle une autre atmosphère que l'identité habituelle de la chaîne.
- Pour marquer un changement d'état du récit (souvenir, descente dans la peur, enquête) par une bascule d'univers.

## Quand l'éviter
- Ne pas changer de direction d'un plan à l'autre sans intention.
- Ne pas étendre automatiquement la direction d'un film aux suivants : l'identité de chaîne reste la base, la direction d'un film est une exception choisie.
- Ne pas habiller les captures de preuve avec la direction artistique : pas de cadre dessiné ni de décor autour d'une capture authentique.

## Réalisation
1. Partir de l'identité validée de la chaîne (palette, polices, matières) inscrite dans le profil du créateur.
2. Si une nouvelle direction est utile, préparer une planche comparative : trois ou quatre directions nettement différentes, appliquées chacune aux trois mêmes passages du film, sur une page HTML avec lecture et choix persistant. Une douzaine d'images suffit.
3. Écrire la direction retenue comme un bloc de prompt commun : médium (collage papier imprimé, roman graphique à l'encre, gravure, maquette 3D), traitement du trait, palette avec codes hexadécimaux, accent unique, lumière, personnage récurrent décrit précisément avec une image de référence de visage, et interdits (pas de photoréalisme si hors style, pas de bulles, pas de texte, pas de logos, pas de chiffres).
4. Réutiliser ce bloc mot pour mot dans chaque prompt d'image et de motion. Pour un motion HTML, transmettre palette, polices et matières, puis laisser le designer inventer les compositions.
5. Consigner la direction dans le dossier de la vidéo (`direction.json`) et dans le profil si le créateur la valide.
6. Pour une bascule d'univers, définir le point de bascule sur une phrase précise, le traitement visuel (couleurs vives, ou au contraire désaturation d'environ 40 %, vignette, palette nuit) et le traitement musical associé, puis le point de retour.

## Son associé
Aucun en soi. Une bascule d'univers s'accompagne d'un changement musical franc (voir `musique-par-intention`) : par exemple une musique féerique qui s'arrête sur un arrêt de bande au retour, ou un filtre passe-bas qui se referme avant une partition plus sombre.

## Contrôles
- Tous les prompts du film contiennent le même bloc de style.
- Le personnage récurrent garde la même apparence d'un plan à l'autre.
- Aucune capture authentique ne reçoit de cadre ou de décor de la direction artistique.
- La planche comparative a été vue par le créateur avant toute production en série quand la direction est nouvelle.
- Chaque bascule d'univers a un point d'entrée et un point de sortie écrits sur des phrases.