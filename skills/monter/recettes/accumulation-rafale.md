---
id: accumulation-rafale
titre: Accumulation et rafale d'éléments réels
famille: motion
statut: candidate
element: motion
formats: [face-camera-demos, documentaire-enquete]
---

# Accumulation et rafale d'éléments réels

## Ce qu'elle apporte au récit
Une série de vrais éléments (avis, titres de presse, miniatures, pages de produits) s'empile de plus en plus vite. Le spectateur ressent la masse, la répétition ou l'ampleur sans avoir à lire chaque élément.

## Quand l'utiliser
- Preuve sociale en nombre : avis clients, messages reçus.
- Un discours médiatique répété, une « fabrique » de contenus : titres, miniatures, tweets.
- Une énumération de produits ou de ressources : défilé rapide des vraies pages ou des vraies couvertures.
- Un moment de choc suivi d'une salve d'images réelles.

## Quand l'éviter
- Avec des éléments générés ou inventés : pas de faux titre, pas de faux avis, pas de fausse miniature.
- Si un élément précis doit être lu : le sortir de la rafale et le montrer seul, grand, avec son détail (voir `capture-preuve-sur-noir`).
- Pour présenter des titres comme preuves de ce qu'ils affirment.

## Réalisation
1. Rassembler les vrais éléments, avec leur provenance (URL, date, capture faite soi-même).
2. Accélérer : les premières apparitions laissent lire, les suivantes arrivent de plus en plus vite. Les cartes restent grandes et se chevauchent (papiers superposés, miniatures qui tombent sur un bureau, grille puis détail).
3. Caler le début sur le mot qui annonce la série et tenir le dernier visuel jusqu'à la fin de la phrase.
4. Pour un défilé de pages de produits : chaque page plein écran, enchaînées très vite avec la transition signature du créateur (voir `burn-bornes-insert`), puis retour à la caméra quand il regarde l'objectif.
5. Réaliser en module HTML Canvas avec les images réelles (voir `motion-module-canvas`) ou directement dans l'outil de montage pour un défilé simple.

## Son associé
Chaque élément marqué `carte` (le premier en principal, les autres en secondaire) : le moteur fait sonner chaque pose mesurée, à 0,12 s au moins de la précédente, une prise différente à chaque fois et un gain qui décroît doucement. Une montée qui se termine net sur la coupe suivante renforce l'effet.

## Contrôles
- Tous les éléments sont réels et leur provenance est notée.
- Les premières apparitions sont lisibles, l'accélération est perceptible.
- Le dernier visuel tient jusqu'à la fin de la phrase.
- Chaque son tombe sur la pose de son élément (`controle_sons` sans erreur), aucun son hors palette.