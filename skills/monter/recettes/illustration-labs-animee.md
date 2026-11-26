---
id: illustration-labs-animee
titre: Illustration générée puis animée légèrement
famille: illustrations
statut: socle
element: insert
formats: [face-camera-demos, documentaire-enquete]
---

# Illustration générée puis animée légèrement

## Ce qu'elle apporte au récit
Elle donne une image précise à une idée qui n'a ni preuve filmée ni démonstration : une concurrence, une orchestration, une peur, un bénéfice futur. Le spectateur voit le résultat ou le mécanisme au lieu d'entendre seulement le concept.

## Quand l'utiliser
- Une phrase abstraite qui porte un bénéfice ou une transformation (« tout le monde peut construire », « le meilleur code ne suffit pas », « recherche contre orchestration »).
- Un récit passé ou imaginé sans archive disponible.
- Un passage de promesse ou d'intro qui manque de matière visuelle distincte, après avoir vérifié qu'aucun vrai rush, capture ou démo ne convient mieux.
- Pour couvrir un moment où le créateur ne regarde pas l'objectif, quand aucune preuve ne correspond à la phrase.

## Quand l'éviter
- Dès qu'une source réelle existe : vrai rush, capture, logo officiel, document (voir `show-dont-tell`). Une illustration ne remplace jamais une preuve.
- Pour simuler un résultat chiffré, un tableau de bord, une citation, une interface ou une réussite financière.
- Pour remplir un vide sans idée : une image générique ou « jolie » est pire qu'un plan caméra (voir `motion-sans-reel`).
- Deux fois la même image pour deux idées différentes, ou une image fixe là où le mouvement était attendu.

## Réalisation
1. Écrire la phrase exacte, le résultat visible, le point focal et le mouvement voulu. Montrer le bénéfice, pas le thème : un site premier dans un moteur de recherche plutôt qu'une loupe, un outil cité en premier par une IA plutôt qu'une bulle de conversation.
2. Prompt d'image dans la direction artistique du film (voir `direction-artistique-film`) : scène, composition, matière, palette, marges libres, personnage récurrent décrit de la même façon à chaque prompt, et interdits explicites (pas de texte, pas de logo, pas de chiffres, pas de filigrane). Rédiger le prompt en anglais.
3. Générer avec le générateur choisi par le créateur : Google Labs (Flow, Whisk) dans le navigateur, ou l'abonnement Codex (`yi image`), jamais par une API d'image payante. Avec Codex, l'animation passe par Labs si le créateur y a accès, sinon par le moteur de motion. Si le générateur est impossible, s'arrêter et le dire au créateur. Une génération lancée ne se relance pas : reprendre son identifiant.
4. Examiner l'image réellement : lisibilité sur téléphone, pertinence, cohérence de style, visages, mains, textes parasites, protagoniste dupliqué. Corriger l'image avant d'animer.
5. Choisir entre un léger zoom natif (par exemple 106 → 100 %) et une animation de 4 s maximum issue de cette image examinée. Décrire une action simple qui souligne le bénéfice, caméra stable ou poussée douce, entrée et sortie propres. Les gestes très légers sur les personnages fonctionnent mieux que les grands mouvements.
6. Vérifier le début, le milieu et la fin de l'animation. Garder seulement la plage propre (une bouche inventée ou un geste confus en fin de génération se coupe) et consigner ses bornes. Retirer toujours l'audio généré.
7. Normaliser au format du projet (par exemple ProRes HQ 1080p à la cadence de la séquence, piste audio silencieuse) avant import.
8. Une scène longue s'enchaîne en plusieurs plans distincts, chacun fondé sur une idée et une nouvelle image. Ne jamais boucler, ralentir ni prolonger une animation pour remplir. Pour une séquence cohérente, la première image d'un plan peut être la dernière image du plan précédent.
9. Conserver prompt, références, fournisseur, identifiant de génération, image source et fichier intégré dans le manifeste.

## Son associé
Muet sous la voix par défaut. Une entrée discrète (glissement de papier, arrivée douce ou swoosh si le plan glisse réellement) selon la grammaire sonore du film. Jamais l'audio généré par l'outil.

## Contrôles
- L'image illustre la phrase prononcée à cet instant, et le bénéfice domine la composition.
- Aucune génération ne dépasse 4 s d'animation source, aucune n'est bouclée ni ralentie.
- Aucun texte parasite, visage déformé, protagoniste dupliqué ou artefact de fin dans la plage retenue.
- L'audio généré est absent du média intégré.
- Deux idées différentes n'utilisent jamais la même image.
- La provenance (prompt, identifiant, plage retenue) est écrite dans le manifeste.