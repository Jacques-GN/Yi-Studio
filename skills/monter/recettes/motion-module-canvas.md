---
id: motion-module-canvas
titre: Motion design en module HTML Canvas déterministe
famille: motion
statut: socle
element: motion
formats: [face-camera-demos, documentaire-enquete]
---

# Motion design en module HTML Canvas déterministe

## Ce qu'elle apporte au récit
Le mouvement organise une information que la caméra ne montre pas : un chiffre, un mécanisme, une chronologie, une interface démontée. Le spectateur comprend la structure de l'idée au moment où elle est dite, dans une esthétique premium cohérente avec le film.

## Quand l'utiliser
- Chiffres et volumes, comparaisons, schémas, frises, formats de contenus, titres de moments forts, présentation d'un objet réel (document, post, capture) mis en valeur.
- Quand une animation sur mesure sert mieux la phrase qu'une illustration générée ou qu'une capture seule.
- Pour habiller une vraie preuve (la faire entrer, zoomer sur le détail, la surligner) sans la redessiner.

## Quand l'éviter
- Pour animer du vide : métaphores abstraites, pictogrammes, bonshommes bâtons, schémas sans contenu (voir `motion-sans-reel`).
- Plusieurs minutes de motion d'affilée sans élément réel : alterner avec la caméra, le b-roll et les captures (voir `densite-rythme`).
- Pour remplacer une capture de preuve par une interface redessinée.

## Réalisation
1. Brief d'identité, pas de composition : phrase exacte et mots horodatés, contexte avant et après, fonction narrative, palette, polices, matières, références de niveau fournies par le créateur. Laisser le designer (Claude Opus dans l'interface Claude Design, ou Claude en mode sans interface) inventer concepts, compositions et mouvements. Les briefs trop contraints donnent des propositions fades.
2. Partition d'abord : fenêtres et beats calés sur la voix (voir `motion-cale-sur-voix`).
3. Trois variantes A, B, C qui montrent les mêmes idées aux mêmes instants, avec un traitement visuel nettement différent (composition, mouvement de caméra, matière, typographie). Pas de simple recoloration.
4. Contrat technique : un `narrative.html` autonome, canvas 1920×1080, `window.windows`, `window.ready`, `window.renderAt(t, variante, fenetre)` déterministe, mode `?embed=1`, et `notes.json`.md`.
5. Boucle d'inspection par le designer lui-même : planche d'images à chaque beat et en fin de fenêtre, regardée réellement, corrections des textes coupés, chevauchements, écrans vides, erreurs JavaScript. Aperçu à 390 px de large pour le téléphone.
6.cjs` (Playwright et ffmpeg, H.264 CRF 14, bt709, muet). Durée en images entières égale à la fenêtre du plan.
7. Déclarer les gestes sonores internes du module (voir `sonorisation-interne-motion`).
8. Présenter les variantes incrustées plein cadre sur la vraie vidéo avec la voix, au timecode réel. L'agent choisit la variante par défaut et la note dans la revue (voir `variantes-abc`).
9. Conserver prompt, modèle observé, fichiers générés, retouches locales et rendu dans la provenance.

## Son associé
Le module est rendu muet. Ses gestes (apparitions, impacts, convergences, révélations, clics d'interface) reçoivent une sonorisation interne déclarée dans le module et placée par la direction sonore. Le son d'une transition aux bornes ne sonorise pas l'intérieur.

## Contrôles
- Deux rendus du même instant donnent la même image.
- Aucune erreur JavaScript pendant le rendu.
- Aucun texte coupé ni élément hors cadre non voulu, lisible à 390 px de large.
- Aucun chiffre, titre, citation ou interface inventés : seuls les éléments prononcés ou sourcés apparaissent, les schémas portent une étiquette discrète.
- Le rendu a la durée exacte de sa fenêtre, sans image caméra entre lui et le média suivant.
- Les événements sonores internes sont déclarés ou un silence volontaire est écrit.