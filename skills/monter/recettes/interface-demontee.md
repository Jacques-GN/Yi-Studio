---
id: interface-demontee
titre: Objet d'interface réaliste démonté pièce par pièce
famille: motion
statut: candidate
element: motion
formats: [face-camera-demos]
---

# Objet d'interface réaliste démonté pièce par pièce

## Ce qu'elle apporte au récit
Un objet que le public connaît (un post de réseau social, un e-mail, une fiche produit, une fenêtre d'outil) est montré tel qu'il apparaît, puis démonté élément par élément pendant l'explication. Le spectateur voit la méthode appliquée sur un cas concret au lieu d'une liste abstraite.

## Quand l'utiliser
- Une énumération de règles qui s'appliquent à un objet visible : accroche, bouton « voir plus », structure, appel à l'action.
- La présentation d'un format ou d'un gabarit que le spectateur pourra reproduire.
- Quand la vraie capture existe mais que l'explication demande de désigner ses parties une à une.

## Quand l'éviter
- Quand l'objet réel a des chiffres à prouver : montrer d'abord la vraie capture complète avec ses vrais compteurs (voir `preuve-plongee-zone-citee`), puis seulement la démonter.
- Pour fabriquer un faux résultat : les compteurs, noms et commentaires inventés ne doivent jamais passer pour réels.
- Avec un logo ou un pictogramme inventé : utiliser le vrai logo de la marque citée.

## Réalisation
1. Partir de l'objet réel ou d'une reproduction fidèle de l'interface (proportions, polices, couleurs, éléments), étiquetée comme reconstitution si elle n'est pas une capture.
2. Montrer l'objet entier et lisible avant de le décomposer.
3. Désigner chaque partie sur le mot qui la nomme : surlignage de l'accroche, curseur qui clique sur « voir plus », jauge pour une notion de temps de lecture, squelette du format qui se dessine à la fin.
4. Garder chaque partie visible jusqu'à la fin de sa phrase, puis passer à la suivante (voir `motion-cale-sur-voix`).
5. Produire en module HTML Canvas (voir `motion-module-canvas`) avec des éléments d'interface réalistes plutôt que des cartes abstraites.

## Son associé
Des bruitages d'interface calés sur les gestes : clic de souris sur un bouton, glissement pour un déplacement, notification courte pour une confirmation (« copié »), passage et impact grave sur la révélation du squelette final. Un son au plus toutes les 0,25 s.

## Contrôles
- L'objet est montré entier avant d'être démonté.
- Chaque élément désigné correspond au mot prononcé.
- Aucun chiffre, nom ou logo inventé ne passe pour réel ; les vrais logos sont utilisés.
- L'interface reproduite ressemble vraiment au produit cité.