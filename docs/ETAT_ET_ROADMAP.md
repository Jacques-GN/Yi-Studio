# YI Studio — état réel et feuille de route

**Date de consolidation : 21 décembre 2026.** Ce document synthétise l'état du dépôt et les priorités. Les points non vérifiés sont
explicitement signalés. Les chiffres de tests doivent être revalidés en lançant la suite sur le poste courant.

**Mise à jour du 28 décembre 2026** : les 9 références sont analysées (rapport `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md`, annexes
`docs/rapport-references/`, branche `feat/rapport-references`). 129 tests passent ; le test de la bibliothèque du pack est mis à jour (le pack
passe de 2 à 9 fiches : médiane 2 mots par ligne, entrée franche).

**Mise à jour du 29 décembre 2026** : les kits Remotion et HyperFrames des annexes ont été installés, vérifiés et rendus sur le poste de
développement depuis la branche active `test-kits-rendus-download4` (Node 24, FFmpeg 9.1). Les rendus Download 4 ont été comparés à la
référence et corrigés. Ces essais valident les kits sur ce poste seulement : Remotion et HyperFrames restent candidats, ne sont pas branchés
dans `yi/runtimes.py` et n'ont pas été vérifiés sur un autre poste (détails et limites au §4).

## 1. Capacités présentes (à revalider sur chaque poste)

- Pack Python `yi`, skills et agents.
- Dérush et transcription via whisper.cpp.
- Contrats de projet, cartes, scènes et réalisation (`docs/CONTRAT.md`).
- Assembleur de montage et export FFmpeg.
- Moteur de rendu motion DOM HTML/CSS/JS via Chromium.
- Sélecteur de runtime (`yi/runtimes.py`, `yi runtime etat|choisir`) : registre motion DOM / Remotion / HyperFrames / FFmpeg, choix
  traçable par scène, repli explicite seulement si un autre moteur couvre tous les besoins.
- Régie locale de revue avec retours au timecode, sous-titres, dessin, options et SSE.
- Orchestrateur `yi_agent.py`, modes API gratuit/payant et outils bornés.
- Adaptateur REA-Video (`yi/reference.py`) pour l'analyse de références, avec installation par `yi installer`.

Ne pas déduire de cette liste que chaque capacité est installée sur chaque PC, ni que chaque type de production est validé.

## 2. État du cycle réel rapporté le 17/12/2026

- Rush source : 121,94 s.
- Dérush v3 : 97,74 s, 47 clips, 17 jointures ; porte passée.
- Montage vertical v1 puis v2 avec 19 sous-titres : validés par le créateur.
- Export 16:9 v3 puis v4 avec 19 sous-titres : rendus, contrôles techniques passés ; **revue humaine finale de v4 encore à faire**.
- Whisper small : transcription de 97,742 s en 33,58 s sur la machine de référence, avec 16 threads.
- Tests Python : **129 tests passent le 28/12/2026** (`python -m unittest discover -s tests`, 13,1 s) ; 129 le 21/12/2026.
- Régie : 11 parcours Playwright rapportés réussis le 04/12/2026 ; lors de la passe du 21/12/2026 sur le PC de développement,
  `node --test tests/test_regie_navigateur.cjs` a produit des timeouts intermittents (attente de rendu/lecture vidéo Chromium),
  à relancer sur un poste stable. Aucun changement de la régie n'a été fait dans cette passe.

### Limite majeure : motion design avancé non démontré

Le cycle v4 utilise 19 éléments de type `texte` (sous-titres). Il ne contient pas d'élément `motion`, `calque`, `insert`, `vignette` ou
bruitage. Le moteur motion DOM existe et le sélecteur de runtime est prêt, mais aucun habillage avancé n'a encore été produit dans le cycle
réel. YI Studio ne doit pas encore être présenté comme capable de reproduire de bout en bout des vidéos riches en motion design, UI animée,
inserts et sound design.

## 3. REA-Video et références

- REA-Video 0.1.0 est installé dans le runtime local dédié par `yi installer` (dépendance, licence Apache-2.0).
- Neuf analyses de références effectuées (Download, Download 2 … Download 9) : rea-video (`--lang en`) + whisper.cpp local (`-l fr`) +
  revue visuelle ; fiches de style dans `skills/monter/bibliotheque/<id>/`.
- **Délégation D1/D2 close** (`docs/DELEGATION.md`) : Download 3 et Download 4 ont été analysées le 28/12/2026 avec les 7 autres.
- Rapport autonome de rétro-ingénierie : `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` ; annexes `docs/rapport-references/`
  (`design-tokens.json`, 9 JSON de données, notes, extraits rea, transcripts, kits Remotion et HyperFrames, skill copiable, checklist QA).
  Limites : transcripts whisper à corriger sur les noms propres, pas de VLM (revue visuelle humaine), verdicts de production rea corrigés
  dans `lecture_critique`.
- Le rôle visé est l'analyse visuelle de référence et l'extraction d'observations réutilisables, pas la reconstruction automatique garantie
  de chaque animation. Vérifier l'installation et les sorties sur chaque poste.

## 4. Runtimes de composition

- **Motion DOM (studio)** : disponible et testé sur le cycle réel (sous-titres, textes). Habillages avancés à démontrer.
- **Remotion** (kit testé le 29/12/2026, toujours candidat) : installation, vérification des types et rendu Download 4 réussis sur le poste
  de développement ; 1323 images, 720×1280, 30 i/s, H.264 sans audio. Licence commerciale Remotion : gratuite pour un individu ou une
  société de 3 salariés au plus ; au-delà, licence payante. Non branché dans `yi/runtimes.py`, non testé sur un autre poste.
- **HyperFrames** (kit testé le 29/12/2026, toujours candidat) : lint (0 erreur, 10 avertissements) et rendu Download 4 réussis sur le
  poste de développement ; comparaison visuelle et corrections effectuées. Paquet npm `hyperframes` sous Apache-2.0 (dépôt
  `heygen-com/hyperframes`, version observée 0.10.80). Non branché dans `yi/runtimes.py`, non testé sur un autre poste ; audio non branché
  dans le kit.
- **FFmpeg** : disponible et testé ; traitement média, pas composition de scènes.
- Aucun des deux candidats n'est requis pour la V1 tant que le motion DOM couvre le besoin ; ne les installer qu'après accord et test
  comparatif sur la même tâche (`docs/REGISTRE_CAPACITES.md` §6).

## 5. Documentation et gouvernance (fait le 21/12/2026)

- `AGENTS.md` universel (OpenCode, Codex, Antigravity, Claude Code), avec rôles génériques, registre des capacités, délégation et priorité V1.
- `docs/VISION.md`, `docs/POSTE_DE_TRAVAIL.md`, `docs/REGISTRE_CAPACITES.md`, `docs/ARCHITECTURE_CIBLE_V1.md`,
  `docs/PLAN_ADOPTION_OPENMONTAGE.md`, `docs/DELEGATION.md`.
- `docs/ARCHITECTURE.md`, `docs/OUTILS.md`, `docs/REFERENCES.md`, `README.md`, `THIRD_PARTY.md` mis à jour.
- Sélecteur de runtime `yi/runtimes.py` + `tests/test_runtimes.py`.

## 6. Priorités

### P0 — reprise multi-poste fiable (largement fait)
- diagnostic matériel/logiciel reproductible (`docs/POSTE_DE_TRAVAIL.md`) ;
- détecter les capacités sans installation automatique (`yi runtime etat`) ;
- rapports anonymisables et délégation (`docs/DELEGATION.md`) ;
- état Git et règles de branches/fusion clarifiés ;
- contradictions historiques supprimées de README et documentation.

### P1 — preuve de production avancée (priorité V1)
- analyser Download 3 (délégué) → **fait le 28/12/2026**, avec les 8 autres références ;
- intégrer au sélecteur un moteur après décision, en reliant ses capacités au contrat `scenes.json` et en validant un cycle réel ;
- concevoir une représentation structurée des éléments UI, titres, graphiques, inserts, transitions et sons (tokens et composants livrés
  dans `docs/rapport-references/`) ;
- connecter au moins un vrai gabarit au contrat `scenes.json` ;
- produire et faire valider un cycle réel avec ces éléments ;
- conserver preuves, captures et métriques de rendu ;
- faire la revue humaine de v4 et trancher les retours.

### P2 — architecture hybride (cible)
- contrats de capacités et adaptateurs ;
- routeur de tâches local/worker/API ;
- suivi coût, durée, qualité, erreurs, versions et provenance ;
- comparer les moteurs de motion sur une même batterie de tests avant de choisir.

### P3 — cloud et expérience client (différé)
- stockage objet privé, upload reprenable, politique de conservation ;
- authentification, rôles, séparation stricte des projets clients ;
- API, file de tâches, workers et progression ;
- atelier opérateur puis portail client minimal ;
- quotas, coûts, suppression et observabilité.

## 7. Critères de sortie

Une étape est « terminée » uniquement si : le code est intégré ; les tests automatisés pertinents passent ; un test fonctionnel réel est
exécuté ; les limites sont documentées ; versions et dépendances sont traçables ; le résultat a été validé par le créateur pour une décision
créative.

## 8. Éléments à vérifier

- Chiffres exacts des tests après chaque ajout (ne pas recopier un ancien total).
- Statut exact de la revue humaine de v4.
- Versions et installation réelles des outils sur chaque poste.
- Écart éventuel entre dimensions d'aperçu et de master, et valeurs des anciens journaux.
- Visibilité publique/privée du dépôt GitHub : vérifier qu'elle correspond à l'intention. Ne jamais versionner de nouveaux médias client ni
  de secrets.
