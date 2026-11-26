---
id: sonorisation-interne-motion
titre: Sonorisation des gestes internes et grammaire sonore du film
famille: son
statut: candidate
element: son
formats: [face-camera-demos, documentaire-enquete]
---

# Sonorisation des gestes internes et grammaire sonore du film

## Ce qu'elle apporte au récit
Chaque geste visible d'une animation ou d'un insert (un clic, un impact, une convergence, un surlignage, un tampon) a son son, choisi dans une grammaire constante sur tout le film. Le spectateur ressent le rythme et la matière des images, et une animation muette ne paraît plus pauvre.

## Quand l'utiliser
- Pour chaque motion design, chaque animation générée et chaque insert qui a des gestes internes.
- Pour tout le film, via une grammaire de familles de sons à sens constant.

## Quand l'éviter
- Sur les mots d'un texte animé : c'est le rôle du son de mot de `mots-progressifs-voix`, pas d'une grammaire de gestes.
- Avec des souffles d'air génériques ou des synthèses pauvres (voir `bruitages-generiques`).
- À intervalle fixe, ou avec le même son deux fois de suite.
- Quand un silence volontaire sert mieux le moment : l'écrire alors dans le plan.

## Réalisation
1. Relever les événements réels de chaque animation (apparition, convergence, impact, révélation, sortie) à partir des beats de sa partition ou des événements déclarés par le module.
2. Définir la grammaire du film : quelques familles à sens constant. Exemple : documents (papier réel, pose de fiche, crayon, surligneur, tampon, obturateur), machines (blips accordés, rafales de données, écran qui s'allume, frappe numérique), menace (impact grave, chute sub, montée, battement), révélation (scintillement, carillon, nappe), humain (note feutrée, respiration), plus les souffles de mouvement et les sons d'interface.
3. Les sons viennent de la palette du créateur (`palette.json` de la banque) : quelques prises par rôle (`carte`, `glisse`, `clic`, `trace`, `compteur`, `impact`, `coche`, `mot`, `tampon`, `frappe`, `entree`, `notif`, `transition`), choisies une fois à l'oreille, avec leur gain. Un module marque l'élément animé, `E.son(element, role, poids)`, et n'écrit jamais ni instant ni fichier : le moteur mesure l'instant où l'élément se pose.
4. Déduire le rôle du texte des beats : « surligné » donne `trace`, « tampon » `tampon`, un pourcentage `compteur`, un résultat qui se pose `impact`.
5. Un seul `principal` par temps fort, le plus gros mouvement à l'écran ; le reste est `secondaire`. Le moteur cale l'attaque de la prise sur la pose mesurée, ne fait jamais entendre deux sons à la fois (un son ne tombe pas pendant qu'un autre s'entend encore ; une rafale d'un même rôle sonne pose par pose, à 0,12 s au moins), tourne entre les prises et passe chaque effet au passe-haut.
6. Contrôler dans le mix avec la voix, pas seulement dans les fichiers isolés : audibilité, collisions, consonnes masquées. `yi monter valider` donne la densité et refuse les chevauchements.

## Son associé
C'est la recette elle-même. Elle s'articule avec la transition signature aux bornes des inserts et avec la musique (voir `mix-voix-musique`).

## Contrôles
- Chaque animation intégrée a une sonorisation interne ou une décision de silence écrite.
- Aucun son hors palette, aucun chevauchement dans `yi monter valider`.
- L'attaque de chaque son tombe sur son instant visuel.
- Les sons restent audibles dans le mix sans masquer les consonnes de la voix.
- Les familles gardent le même sens d'un bout à l'autre du film.