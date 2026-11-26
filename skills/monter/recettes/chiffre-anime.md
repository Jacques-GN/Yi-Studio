---
id: chiffre-anime
titre: Chiffre et ordre de grandeur animés
famille: motion
statut: socle
element: motion
formats: [face-camera-demos, documentaire-enquete]
---

# Chiffre et ordre de grandeur animés

## Ce qu'elle apporte au récit
Un chiffre prononcé devient une masse visible : un volume qui converge, une part d'un tout, un avant et un après. Le spectateur retient l'ordre de grandeur et comprend ce qu'il représente, pas seulement le nombre.

## Quand l'utiliser
- Un chiffre choc dans une promesse ou une intro (volume de données analysées, nombre d'utilisateurs, corpus).
- Un pourcentage d'étude sourcée, un avant et un après tirés de vraies données, une comparaison d'échelles.
- Un jeu de données à matérialiser (corpus, tableau), présenté comme visuel de synthèse et non comme capture.

## Quand l'éviter
- Si le chiffre n'est pas vérifié, ou si sa période et son unité diffèrent de la phrase : chercher la bonne source ou reformuler.
- Pour une preuve financière personnelle : la capture authentique prime (voir `capture-preuve-sur-noir`).
- Un graphique simple tenu plus d'environ 10 s : il faut du mouvement ou un changement de plan.
- Pour redessiner une courbe sourcée : montrer l'image originale plutôt que des points redessinés.

## Réalisation
1. Vérifier la valeur, l'unité, la période et la source ; noter les écarts entre la voix et la donnée (valeur arrondie à l'oral, période différente).
2. Choisir la forme selon le sens : particules qui convergent vers le nombre pour un volume, camembert unique pour une part, deux barres ou deux états pour un avant et un après, tableau stylisé avec une ligne mise en évidence pour un corpus.
3. Un seul graphique par idée : jamais deux diagrammes superposés pour la même donnée.
4. Caler la révélation du nombre sur le mot qui le prononce et les intitulés sur leurs mots (voir `motion-cale-sur-voix`). Animation sans boucle, environ 4 s pour une part simple, tenue jusqu'à la fin de la phrase.
5. Grand nombre lisible sur téléphone, unité et période visibles, mention de source discrète en bas du cadre quand la donnée vient d'une étude.
6. Produire en module HTML Canvas (voir `motion-module-canvas`) ou en HTML/CSS capturé pour une forme très simple.

## Son associé
Accents internes sur les gestes réels : particules, convergence, révélation du chiffre, chaque intitulé. Un compteur pour un pourcentage qui monte. Pas de son d'argent ou de caisse pour suggérer des revenus que le chiffre ne prouve pas.

## Contrôles
- Valeur, unité et période identiques à la source, et cohérentes avec la phrase.
- Un seul graphique pour une donnée, sans doublon parasite.
- Le nombre apparaît sur son mot, et reste lisible à 390 px de large.
- Un visuel de synthèse n'imite pas une capture d'interface réelle.
- Les accents sonores internes existent ou un silence volontaire est écrit.