---
id: anonymisation-flou-integre
titre: Anonymisation par flou intégré au média
famille: preuves
statut: socle
element: insert
formats: [face-camera-demos, documentaire-enquete]
---

# Anonymisation par flou intégré au média

## Ce qu'elle apporte au récit
La preuve ou la démonstration reste montrée en entier, mais les identités et les secrets disparaissent. Le spectateur fait confiance au document sans que personne ne soit exposé.

## Quand l'utiliser
- Noms, photos, emails ou adresses de personnes tierces (prospects, clients, proches).
- Clés d'API, jetons, identifiants, tableaux internes.
- Visage d'une personne privée dans une photo ou un B-roll.

## Quand l'éviter
- Sur l'information qui fait la preuve (le chiffre, l'accroche) : on floute autour, pas le cœur.
- Avec un simple rectangle ou cadre posé par-dessus, qui attire l'œil et paraît bricolé.

## Réalisation
1. Repérer toutes les zones sensibles image par image sur la plage retenue, y compris pendant les défilements.
2. Flou gaussien fort appliqué dans le média lui-même (suivi de la zone si elle bouge), pas un cadre posé dessus.
3. Pour une clé ou un secret dans une démonstration, un aplat opaque de la couleur de l'interface est acceptable s'il suit exactement le champ.
4. Une flèche ou une courte mention peut désigner la personne floutée quand la voix la nomme.
5. Ne jamais laisser apparaître le bureau personnel ou ses fichiers, même quelques images lors d'un changement de fenêtre : couvrir de façon opaque jusqu'au retour à l'application.

## Son associé
Aucun.

## Contrôles
- Aucune identité tierce lisible sur une seule image de la plage.
- Aucun secret lisible, y compris pendant les transitions et les défilements.
- Le cœur de la preuve reste net.
- Aucun bureau personnel visible.