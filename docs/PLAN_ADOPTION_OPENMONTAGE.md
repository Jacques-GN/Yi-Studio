# Adoption ciblée des patterns OpenMontage

YI Studio adopte des **principes et des idées**, pas une copie du produit ni un framework lourd.

- Dépôt : https://github.com/OpenMontageInc/OpenMontage
- Commit observé : `4daa0566053be270ee6109dee0b0c940bcce7301`
- Licence : GNU AGPL-3.0
- Statut YI Studio : `reference_only` (source d'inspiration, aucune dépendance, aucun code copié)

## Ce qui est repris

Idées réimplémentées dans notre code et nos documents :

1. **Sélecteur de runtime** : registre unique des moteurs (motion DOM, Remotion, HyperFrames, FFmpeg), capacités déclarées par moteur,
   choix déterministe par scène, justification traçable, repli explicite seulement si un autre moteur couvre tous les besoins, sinon
   blocage. Implémenté dans `yi/runtimes.py` et testé dans `tests/test_runtimes.py`.
2. **Protocole d'extension des capacités** : une capacité stable avant un fournisseur ; évaluation, statut normalisé, test isolé, décision
   tracée dans `docs/REGISTRE_CAPACITES.md` (règles dans `AGENTS.md` §5).
3. **Manifeste de pipeline et checkpoint** : étapes versionnées avec entrées/sorties, statuts, critères, reprise et invalidation des
   dépendances ; repris comme contrat cible dans `docs/ARCHITECTURE_CIBLE_V1.md` en réutilisant `etapes/<etape>/v<N>/` existant.

## Ce qui est évité

- Orchestration lourde sans besoin, agents redondants, dépendances inutiles.
- Remplacer REA-Video par l'analyse d'OpenMontage par défaut.
- Copier des fichiers, skills ou blocs substantiels d'OpenMontage sans respecter les obligations AGPL-3.0 (distribution ou service réseau).
  Si un fichier devait être réellement copié, sa provenance et sa licence seraient tracées dans `THIRD_PARTY.md` ; ce n'est pas le cas
  aujourd'hui.

## Runtimes

Évaluer Remotion et HyperFrames avec des prototypes représentatifs (accord du créateur requis avant installation). Sélection automatique au
niveau projet ou scène selon le registre de capacités testées (`yi runtime`). FFmpeg reste une brique de traitement média, pas un runtime de
composition.

## Ordre d'implémentation

1. Audit statique et cartographie des points d'extension. *(fait)*
2. Tests REA-Video, Remotion et HyperFrames sur médias de test. *(REA-Video partiellement fait ; Download 3 délégué ; Remotion/HyperFrames à faire après accord)*
3. Contrats de pipeline et manifeste de capacités. *(documentés et versionnés dans les docs et le registre)*
4. Sélecteur de runtime avec tests et règles de fallback. *(fait le 21/12/2026)*
5. Intégration au pipeline existant. *(à faire)*
6. Tableau de production dans la Régie existante. *(à faire)*
7. QA complémentaire et affichage des constats. *(à faire)*
8. Cycle Short complet jusqu'à validation humaine. *(en cours : v4 rendu, revue humaine à faire ; motion avancé à démontrer)*

Chaque étape est testée et séparée. Pas de refonte globale.

## Acceptation

- REA-Video analyse réellement une référence (preuve à compléter avec Download 3).
- Son profil est consommé par l'EditPlan.
- Rushes et références ont des rôles distincts (`source_footage`, `style_reference`, `support_asset`).
- Le runtime est choisi selon des capacités vérifiées et le motif est traçable (`yi runtime choisir`).
- Les pannes sont bloquées explicitement (aucun repli dégradé silencieux).
- Les contrôles existants sont conservés ; les nouveaux ont des tests.
- La Régie affiche étapes et défauts QA avec timecodes.
- Validation humaine avant export.
- Les modifications passent par une branche dédiée, tests lancés, puis fusion sur `main` et push (voir `AGENTS.md` §13).
