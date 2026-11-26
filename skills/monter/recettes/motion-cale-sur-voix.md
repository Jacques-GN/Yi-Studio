---
id: motion-cale-sur-voix
titre: Partition calée mot à mot sur la voix
famille: motion
statut: socle
element: motion
formats: [face-camera-demos, documentaire-enquete]
---

# Partition calée mot à mot sur la voix

## Ce qu'elle apporte au récit
Chaque élément apparaît sur le mot qui le dit, et le visuel dure exactement le temps de l'idée. Le spectateur lit ce qu'il entend, sans avance qui gâche la phrase ni fin anticipée qui laisse un trou.

## Quand l'utiliser
- Pour tout motion design, toute accumulation et toute animation d'élément réel posés sur une voix.
- À chaque changement de base de temps du dérush : la partition se recale sur les nouveaux mots.

## Quand l'éviter
- Sur une démonstration commentée en direct : l'écran du même instant fait foi, pas une partition.
- Ne pas accélérer ni ralentir une animation entière pour la faire tenir : recaler ses phases.

## Réalisation
1. Mots horodatés de la voix finale par une transcription alignée (DTW), précision d'environ ±0,2 s, en temps de la version courante du montage.
2. Découper le passage en idées. Ouvrir une fenêtre seulement pour une idée qui gagne à être montrée (mécanisme, document, comparaison, date, chiffre sourcé). Une fenêtre dure en général 4 à 20 s ; un passage long en contient deux ou trois. Laisser 30 à 70 % du passage en caméra (voir `respiration-face-camera`).
3. La fenêtre commence sur le mot qui ouvre l'idée. Elle finit environ 0,4 s après le dernier mot illustré, avec au moins 1 s de tenue après le dernier beat. Si cette fin tombe à moins de 1,5 s du média suivant, prolonger jusqu'à lui pour ne jamais montrer une fraction de seconde de caméra entre deux médias.
4. Un beat toutes les 1,5 à 4 s, posé au début du mot porteur. Chaque élément commence à entrer 0,1 à 0,2 s avant son beat et il est lisible au plus tard 0,4 s après. Tolérance ±0,15 s. Rien n'apparaît avant son beat.
5. Supprimer tout élément qui n'est pas prononcé dans la fenêtre. Un élément fidèle à ce qui est dit peut s'ajouter si la fenêtre devient longue et vide. Aucun chiffre ni fait inventé.
6. Aucun moment figé de plus d'environ 1,5 s : garder une vie discrète (poussée lente) entre deux temps forts.
7. Écrire la partition en JSON : fenêtres (début, fin, durée en temps absolu), beats (temps relatif, temps absolu, mots, action) et mots de la fenêtre. Les variantes A, B, C respectent toutes la même partition.
8. Contrôle : planche d'images aux beats confrontée aux mots, ou incrustation sur la vidéo avec la voix au timecode réel.

## Son associé
Les beats pilotent les bruitages internes : chaque son tombe sur son beat, pic du son sur l'instant visuel (voir `sonorisation-interne-motion`).

## Contrôles
- Aucun élément affiché avant d'être dit (entrée au plus 0,2 s avant le mot) : vérifié sur la planche, image du mot contre image d'avant.
- Aucune image vide : à la première image du passage, le fond et ses matières sont déjà posés (entrée en moins de 0,4 s), et aucun plan ne reste plus de 0,5 s sans élément.
- Chaque élément affiché correspond à un mot prononcé dans la fenêtre, à ±0,15 s.
- Aucun élément n'apparaît avant son mot.
- Le visuel ne s'arrête pas avant la fin de l'idée, et aucune caméra de moins de 1,5 s ne reste entre deux médias.
- La partition est exprimée dans la base de temps courante du montage.
- Aucune image figée de plus de 1,5 s à l'intérieur d'une fenêtre.