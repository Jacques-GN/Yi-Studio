---
id: couverture-par-le-regard
titre: Couverture par le regard
famille: cadrage
statut: socle
element: camera
formats: [face-camera-demos, documentaire-enquete]
---

# Couverture par le regard

## Ce qu'elle apporte au récit
Le visage n'apparaît que lorsque le présentateur regarde l'objectif, donc quand il parle au spectateur. Les moments où il lit un écran latéral sont couverts par un média utile, ce qui préserve le contrat de regard et évite l'impression de récitation.

## Quand l'utiliser
- Sur tout tournage où le présentateur lit un script ou un écran hors de l'axe de la caméra.
- Comme audit systématique de toute la durée, avant de placer les visuels, pour savoir où il faut couvrir.

## Quand l'éviter
- Quand le présentateur regarde la caméra : on garde son visage, même si une carte « preuve à fournir » était prévue à cet endroit.
- Pour justifier un média hors sujet ou du motion qui remplit le vide : la couverture doit servir la phrase.

## Réalisation
1. Extraire les images de la voix montée à 4 i/s (1 i/s suffit pour un premier audit).
2. Détecter le regard avec un détecteur de repères du visage (Apple Vision sur macOS) : position de la pupille dans l'œil, normalisée sur la largeur de l'œil.swift`) sort les plages hors objectif en images et peut remplir `plages_a_couvrir` dans une copie de `scenes.json`.
3. Lisser par une médiane glissante sur 5 échantillons, puis appliquer un seuil horizontal calibré sur la prise (0,06 dans le cas de référence, où l'écran de lecture est à droite de l'objectif). Vérifier une dizaine d'images à l'œil avant de faire confiance au seuil.
4. N'admettre un plan caméra que si le regard est dans l'axe ET que le plan dure au moins 2 s.
5. Pour chaque besoin restant : s'il touche un visuel et dure au plus 3 s, prolonger ce visuel ; sinon, créer une fenêtre à couvrir. Fusionner les fenêtres séparées de moins de 2 s, puis les regrouper en passages avec les mots prononcés sur ±6 s pour les producteurs de visuels.
6. Choisir la couverture dans cet ordre : preuve réelle, extrait de démonstration, B-roll qui montre l'action dite, puis illustration ou motion calé sur les mots.

## Son associé
Celui du média de couverture. Aucun son spécifique à la recette.

## Contrôles
- Aucune image où le visage est visible avec le regard hors axe (audit à 4 i/s, puis vérification visuelle des cas limites).
- Aucun plan caméra de moins de 2 s.
- Aucune carte d'attente pendant un regard caméra.
- Le seuil du détecteur a été vérifié sur des images de la prise concernée.