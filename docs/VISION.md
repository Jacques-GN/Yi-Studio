# YI Studio — vision et décisions de référence

**Document de référence pour les humains et les agents IA.** Dernière mise à jour : 21 décembre 2026.

## 1. En une phrase

YI Studio est un studio de production vidéo assisté par IA qui transforme des rushes, scripts et références en productions montées,
habillées, sonorisées et exportées, avec validation humaine, en utilisant la meilleure combinaison disponible entre machine locale, workers
cloud et API spécialisées.

## 2. Priorité V1

La priorité est la production de **Shorts verticaux 9:16 (1080×1920) commercialisables** à partir de rushes existants, en service de
production interne. Le 16:9 reste supporté. Cible de référence : type « Download 3 » (face caméra + animation). Le montage long format,
la voix off, les preuves et la publication viennent après plusieurs livraisons payantes. Le SaaS n'est pas prévu à court terme.

## 3. Produit visé

YI Studio doit réunir deux usages complémentaires sur un même noyau :
- **Atelier de production YI** : espace interne pour que l'équipe/les opérateurs produisent, corrigent et supervisent les vidéos des clients.
- **Espace client** (cible différée) : interface limitée permettant de déposer des médias, préciser une demande, suivre l'avancement,
  commenter au timecode, valider et récupérer les livrables.

Ce sont deux interfaces et deux niveaux de permission, pas deux produits séparés. Le backend, les projets, les médias, les tâches, les
agents, les contrats et le suivi des coûts sont partagés.

## 4. Modèle d'exécution : local d'abord, hybride en cible

Le système doit fonctionner même si le client ne possède pas de PC puissant et même si le PC de l'opérateur est modeste. **Aujourd'hui, tout
est local** sur le PC de production. L'exécution hybride est une cible documentée, pas une fonctionnalité active :
- **Local** : lorsque les ressources et outils sont disponibles, que la confidentialité le justifie ou que le coût est meilleur.
- **Worker cloud/distant** (cible) : pour les calculs déterministes ou les rendus lourds (FFmpeg, Chromium, rendu motion, traitement média).
- **API externe** (cible) : pour les capacités fournies par un modèle/service spécialisé (LLM, transcription, génération d'image/vidéo, voix,
  analyse), selon disponibilité, licence, qualité et prix.

Le choix doit être explicable et traçable. Aucun appel payant ni transfert de média vers un fournisseur ne doit être silencieux. Le système
doit signaler un blocage et ne proposer un autre chemin que s'il respecte le niveau de qualité attendu.

## 5. Les outils sont des capacités, pas des dépendances visibles

Un outil tiers n'est pas ajouté parce qu'il est populaire. Il est évalué, puis exposé à YI Studio comme une capacité métier stable derrière un
adaptateur. Exemples : analyse visuelle de vidéos de référence (`reference_analysis`), génération d'images, voix, motion design
(`motion_rendering`), transcription, OCR, détection de plans, suivi de visage.

L'agent appelle une capacité via un contrat YI Studio, pas les commandes propres à chaque fournisseur dispersées dans le code. Chaque
adaptateur documente entrées/sorties, limites, versions, licence, coût estimé, authentification, disponibilité et tests.

**REA-Video** est l'adaptateur d'analyse de références : il aide à extraire des observations et une fiche de style. Il ne reconstruit pas
automatiquement une animation complexe. Les observations de l'outil restent distinctes des interprétations de l'IA.

## 6. Réalisme sur l'état actuel

Le dépôt possède des briques locales de dérush, transcription, montage, rendu motion DOM, régie et sélecteur de runtime. Cela ne signifie pas
que toutes les capacités de production visuelle avancée sont opérationnelles. Au 17 décembre 2026, le cycle réel v4 comporte 19 sous-titres
`texte` ; aucun élément motion, calque, insert, vignette ou bruitage n'y est appliqué. Le moteur motion DOM existe et le sélecteur de runtime
est implémenté, mais leur usage dans une production complète avec habillages avancés reste à démontrer. Voir `docs/ETAT_ET_ROADMAP.md`.

## 7. Principes de décision

1. **Inspecter avant d'implémenter.** Vérifier fichiers, tests, outils et matériel.
2. **Réutiliser avant de réécrire.** Évaluer les projets open source maintenus, leur licence et leur compatibilité.
3. **Un moteur principal par responsabilité.** Ne pas installer plusieurs moteurs concurrents sans test comparatif ; un second moteur n'est
   justifié que par un usage complémentaire démontré ou une résilience justifiée.
4. **Séparer orchestration et exécution.** L'interface et le backend décrivent les tâches ; des workers/moteurs les exécutent.
5. **Garder les fournisseurs remplaçables.** Les contrats internes ne dépendent pas des formats propriétaires.
6. **Mesurer l'économie.** Coût par tâche, durée, taux d'échec, qualité, stockage, transfert.
7. **Protéger les médias.** Accès par projet, pas d'envoi externe silencieux, conservation maîtrisée.
8. **Valider avec un humain.** Les décisions créatives importantes et la publication restent sous contrôle humain.

## 8. Ordre de construction

### Phase A — fiabiliser le socle multi-poste (en cours)
- diagnostic machine et outils reproductible (`docs/POSTE_DE_TRAVAIL.md`) ;
- manifeste de capacités et registre (`docs/REGISTRE_CAPACITES.md`, `yi runtime etat`) ;
- rapports normalisés et anonymisables ;
- procédure de reprise, de délégation (`docs/DELEGATION.md`) et de fusion Git.

### Phase B — prouver une vraie production avancée (priorité V1)
- analyser Download 3 (délégué à un PC plus performant) et éventuellement Download 4 ;
- convertir les observations en éléments structurés exploitables ;
- brancher au moins un vrai gabarit motion/UI/insert/son dans `scenes.json` ;
- produire une nouvelle vidéo, la comparer à la référence et faire valider par un humain ;
- documenter ce qui marche réellement et ce qui ne marche pas.

### Phase C — rendre le moteur interchangeable (amorcé)
- contrats de capacités et adaptateurs ;
- sélecteur de runtime (`yi/runtimes.py`) : choix traçable par scène, repli explicite, jamais silencieux ;
- routeur local / worker / API (cible) ;
- journal de coûts, délais, erreurs et provenance.

### Phase D — plateforme cloud (différée)
- stockage objet privé et uploads reprenables ;
- API, gestion des projets/utilisateurs, file de tâches et workers isolés ;
- suivi de progression, reprise, quotas, coûts et suppression ;
- atelier opérateur puis portail client restreint.

Ne pas construire l'infrastructure SaaS avant d'avoir validé les flux de production et l'économie unitaire.

## 9. Ce que YI Studio n'est pas

- Pas une collection de scripts tiers lancés sans orchestration.
- Pas un logiciel qui exige un GPU local chez chaque client.
- Pas une promesse de montage professionnel avancé tant que le rendu n'a pas été validé sur des cas réels.
- Pas une dépendance à un fournisseur unique (Google Flow, un modèle ou un moteur).
- Pas un système qui dépense de l'argent ou envoie des médias à un tiers sans information et autorisation.

## 10. Priorité en cas de contradiction documentaire

Décisions explicites les plus récentes du créateur → `AGENTS.md` → ce document → `docs/CONTRAT.md` (normatif pour les formats) →
`docs/ARCHITECTURE.md` → `docs/OUTILS.md` → `docs/ETAT_ET_ROADMAP.md` → `README.md` → notes anciennes.
