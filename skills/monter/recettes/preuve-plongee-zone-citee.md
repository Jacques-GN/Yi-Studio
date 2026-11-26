---
id: preuve-plongee-zone-citee
titre: Preuve vue en entier puis plongée sur la zone citée
famille: preuves
statut: candidate
element: motion
formats: [face-camera-demos, documentaire-enquete]
---

# Preuve vue en entier puis plongée sur la zone citée

## Ce qu'elle apporte au récit
Le spectateur voit d'abord le document complet dans son contexte (un post dans sa fenêtre, avec ses vrais compteurs), puis la caméra plonge sur le détail au moment où la voix le nomme. La preuve reste authentique et devient lisible sans qu'on la redessine.

## Quand l'utiliser
- Posts de réseaux sociaux, pages ou tableaux dont on commente une partie précise : accroche, compteur, commentaire, bouton.
- Série de preuves du même type, pour garder une grammaire constante.

## Quand l'éviter
- Quand une capture simple sur noir suffit (un chiffre isolé).
- Quand il faudrait redessiner ou compléter la capture : la capture n'est jamais modifiée.
- Pour les posts du créateur si sa charte l'interdit.

## Réalisation
1. Capturer le document réel en haute définition (embed public, navigateur sans interface).
2. Plan d'ouverture : le document entier dans une fenêtre sobre (cadre de post, de navigateur ou de média), avec ses vrais compteurs et sa barre d'actions.
3. Pour chaque segment de phrase, une zone de focus en fractions de l'image, calée sur le mot prononcé (horodatage DTW) : cadrage, zoom maximal borné (environ 2×), mise en valeur par cadre, projecteur ou marqueur.
4. Plusieurs captures dans la même preuve s'enchaînent par un fondu de 0,4 s.
5. Continuité possible avec la preuve précédente (même dérive, pas de nouvelle entrée).
6. Rendu déterministe image par image par un présentateur canvas qui ne dessine la capture qu'en la recadrant et en la mettant à l'échelle ; toute la mise en scène est posée autour ou par-dessus. Implémentation de référence citée dans le profil du créateur.
7. Retirer tout calque qui afficherait un second chiffre différent de celui de la capture.

## Son associé
Burn aux deux bornes. Un léger bruitage d'interface (clic de souris, glissement) sur les focus quand l'image l'appelle, jamais sur chaque focus.

## Contrôles
- Le document entier est visible avant le premier focus.
- Chaque focus tombe sur le mot qui le nomme, à ±0,15 s.
- Les pixels de la capture ne sont pas modifiés.
- Aucun double chiffre à l'écran.
- Les chiffres dits correspondent aux compteurs visibles, ou l'écart est signalé.