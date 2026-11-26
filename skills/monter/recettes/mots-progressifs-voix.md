---
id: mots-progressifs-voix
titre: Mots progressifs synchronisés à la voix
famille: typographie
statut: socle
element: texte
formats: [face-camera-demos, documentaire-enquete]
---

# Mots progressifs synchronisés à la voix

## Ce qu'elle apporte au récit
Quelques mots clés apparaissent un par un, exactement quand ils sont prononcés. La phrase importante est soulignée et reste lisible sur téléphone, sans ralentir la parole ni la recopier.

## Quand l'utiliser
- Promesse, chiffre, concept nommé, contraste fort, chute d'une phrase.
- Chiffres d'autorité posés en grands mots sur un B-roll.
- Introduction bande-annonce d'un podcast, sur les répliques retenues.

## Quand l'éviter
- Pour recopier la voix en continu (voir `texte-paraphrase-voix`) : garder un texte seulement s'il est indispensable ou s'il est le sujet du plan.
- Sur deux lignes de même niveau, en bloc ou en bandeau rectangulaire.
- Sous un motion qui affiche déjà l'information : le retirer avec son clic.
- Pendant une démonstration, où l'interface porte déjà le texte.

## Réalisation
1. Groupes courts de 2 à 5 mots, 3 à 7 mots maximum à l'écran.
2. Sans-serif grasse claire (environ 84 px à 1080p, tracking −1,5 px), un mot d'emphase en serif gras italique environ 18 % plus grand (tracking −4 px) ou dans la couleur d'accent. Espace entre mots de 20 px, ombre floutée à environ 22 %.
3. Entrée : chaque mot monte de 20 px et se pose en environ 0,4 s, taille constante, sans zoom ni flou. Courbe mesurée sur 13 images à 30 i/s : 20, 20, 16, 12, 9, 7, 5, 3, 2, 1, 1, 1, 0 px.
4. Instant d'apparition : l'horodatage du mot dans la voix finale, obtenu par alignement DTW. Un espacement uniforme (par exemple 67 ms entre mots) paraît affiché en bloc.
5. Une seule ligne visible ; le groupe précédent sort en 4 à 8 images avant le suivant ; le texte s'éteint à la fin de la parole.
6. Lignes de base alignées entre la sans-serif et la serif sur une même ligne.
7. Placement bas centré ou dans une zone libre du cadre, sans masquer le visage.
8. Rendu en PNG par mot ou en ProRes 4444 alpha, animé ensuite dans l'outil de montage.

## Son associé
Un microclic très court (environ 12 ms) sur chaque mot animé, avec sa crête 7 ms avant l'apparition du mot. Gain entre −8 et 0 dB, soit environ 2,6 dB au-dessus du niveau moyen local de la voix ; −4 dB s'il tombe sur un burn ; un seul clic si plusieurs mots apparaissent ensemble. Jamais de pop ni de souffle feutré. Mesurer le clic dans le mix, pas dans son fichier isolé. Certains formats (introduction de podcast) peuvent se passer de son si le créateur le demande.

## Contrôles
- Texte toujours centré horizontalement : sur la caméra en bas, ou phrase capitale seule au centre d'un écran noir (`phrase-forte-sur-noir`). Jamais aligné à gauche, sur le côté ni en haut.
- Réservé aux phrases vraiment importantes, et toujours une phrase ou un groupe qui se comprend seul : jamais un mot isolé hors contexte. La ligne reste centrée sur les mots déjà dits (pas de mot seul à gauche qui attend la suite).
- Aucun mot affiché avant d'être dit.
- Une seule ligne de même niveau visible à la fois.
- Chaque mot affiché correspond exactement au mot entendu (orthographe comprise), aucun mot non prononcé.
- Apparition à ±2 images du mot dans la voix finale.
- Lignes de base alignées entre polices.
- Aucun tiret cadratin dans un texte français à l'écran.
- Lisible sur un aperçu de 390 px de large.
- Le clic est audible dans le mix et placé avant le mot, pas après.