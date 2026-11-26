---
id: demo-plein-ecran-camera-ronde
titre: Démo plein écran avec caméra arrondie en bas à droite
famille: demos
statut: candidate
element: insert
formats: [face-camera-demos]
---

# Démo plein écran avec caméra arrondie en bas à droite

## Ce qu'elle apporte au récit
L'application montrée remplit l'écran et reste lisible, tandis qu'une petite caméra aux coins arrondis garde la présence du présentateur. Le spectateur suit le geste sans perdre la personne qui l'explique.

## Quand l'utiliser
- Partage d'écran commenté (installation, configuration, démonstration d'un outil).
- Pendant toute la narration de la démo, dès qu'une prise caméra synchrone existe.

## Quand l'éviter
- Si aucune caméra synchrone n'existe : ne jamais emprunter une caméra qui parle d'autre chose ; laisser l'écran seul.
- Si la caméra masque un bouton, un champ ou un résultat utile : la déplacer ou la réduire ponctuellement.
- Retour à la face caméra plein écran pour combler un passage de démo sans image : préférer un insert pertinent.

## Réalisation
1. **Caméra** : recadrer un carré dans le plan caméra (1040×1040 dans un 1920×1080, centré sur le visage), le réduire à 480×480, arrondir les coins avec un rayon de 22 px par masque alpha, exporter en ProRes 4444.sh` produit ce fichier.
2. Dans la séquence : échelle 80 % (384 px de côté), centre à (1660, 840), soit environ 68 px de marge à droite et 48 px en bas ; sans bordure ni ombre.
3. **Écran** : l'application utile remplit autant que possible le cadre ; jamais une petite fenêtre perdue dans un grand cadre noir.
4. Terminal très large : garder toute la largeur des lignes et prolonger sa propre couleur de fond dans les marges ; ne jamais étirer ni couper les lignes.
5. Champs de saisie agrandis ; léger zoom de 100 à 102 % sur les pages qui le permettent.
6. Vrais extraits vidéo du partage d'écran synchronisés à la narration : pas de capture fixe ajoutée ni d'arrêt sur image pour combler.
7. Masquer clés, comptes et identités (voir `anonymisation-flou-integre`).

## Son associé
Voix seule, sans musique pendant les démos longues, avec quatre à six ponctuations discrètes sur les vraies étapes (clic, validation).

## Contrôles
- La caméra est présente sur toute la narration de la démo quand une prise synchrone existe.
- Aucune caméra empruntée à une autre phrase.
- La caméra ne cache aucun élément utile.
- L'écran utile remplit le cadre ; aucune vignette sur grand fond noir.
- Aucune ligne de terminal coupée ou étirée.
- Aucun bureau personnel, écran verrouillé ou fenêtre hors sujet, même une image.