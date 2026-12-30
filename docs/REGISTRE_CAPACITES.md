# YI Studio — registre des capacités et outils externes

**Rôle :** registre fonctionnel de référence pour les agents et le créateur.
**Statut :** structure initiale, complétée au fil des évaluations.
**Dernière mise à jour :** 21 décembre 2026.

Ce document répond à trois questions : quelle capacité YI Studio doit fournir ? quels outils, dépôts ou fournisseurs peuvent la fournir ?
quel est leur statut réel, sur quelles preuves et avec quelles limites ? Il ne remplace pas `THIRD_PARTY.md` (provenance/licences) ni
`docs/REFERENCES.md` (vidéos et inspirations créatives).

## 1. Règle fondamentale

Une capacité est une fonction stable du produit. Un outil ou fournisseur est une implémentation remplaçable de cette capacité. Le code
métier dépend du contrat de capacité et non du SDK, de la CLI ou du format propriétaire d'un fournisseur.

Exemple : capacité `voice_generation` ; implémentations possibles : moteur local, worker distant, API fournisseur ; contrat YI : texte,
paramètres de voix, format de sortie, métadonnées et erreurs normalisées ; adaptateurs : traduction du contrat YI vers chaque implémentation.

Un outil peut fournir plusieurs capacités et une capacité peut avoir plusieurs implémentations. Ne pas créer d'adaptateur si l'outil n'est
qu'une référence d'étude.

## 2. Statuts normalisés

| Statut | Signification |
|---|---|
| `candidate` | Découvert, pas encore évalué. |
| `evaluating` | Diagnostic ou test en cours. |
| `accepted` | Retenu pour une intégration ou un usage défini, avec preuves. |
| `rejected` | Écarté, avec justification. |
| `reference_only` | Source d'inspiration ou d'apprentissage, pas une dépendance. |
| `deprecated` | Ancien choix à remplacer ou ne plus utiliser. |
| `blocked` | Évaluation impossible pour le moment (licence, accès, matériel, coût, etc.). |

Les statuts ne sont pas des notes de qualité. Un outil `accepted` peut rester limité à un cas d'usage précis.

## 3. Identifiants initiaux de capacités

| ID | Capacité | Résultat attendu |
|---|---|---|
| `reference_analysis` | Analyse de vidéos de référence | Observations temporelles et fiche de style structurée. |
| `speech_to_text` | Transcription | Texte horodaté et segments normalisés. |
| `voice_generation` | Génération de voix | Fichier audio et métadonnées de voix. |
| `image_generation` | Génération d'images | Images, paramètres et provenance. |
| `video_generation` | Génération de séquences vidéo | Clips et métadonnées de génération. |
| `motion_rendering` | Motion design | Séquences animées rendues selon un contrat YI. |
| `video_rendering` | Assemblage et export | Vidéo finale, rapport technique et pistes. |
| `audio_processing` | Traitement audio | Audio nettoyé/mixé et mesures. |
| `subtitle_generation` | Création/synchronisation de sous-titres | Sous-titres horodatés et format exportable. |

Ajouter une capacité seulement si le besoin métier ne peut pas être décrit proprement par une capacité existante.

## 4. Fiche obligatoire pour chaque candidat

Pour chaque dépôt, outil, modèle ou fournisseur, consigner au minimum : ID interne ; nom et URL officielle ; type (dépôt source,
application, bibliothèque, modèle, API, service hébergé ou référence) ; capacité(s) visée(s) ; version/commit observé et date de
vérification ; statut ; licence et conditions (vérifiées dans les sources officielles) ; maintenance (activité, dernières versions, issues,
communauté) ; compatibilité (OS, CPU/GPU, RAM/VRAM, stockage) ; exécution (local, worker distant, API ou hybride) ; dépendances et modèles ;
coûts (installation, calcul, API, stockage, transfert, quotas) ; qualité et tests (cas, entrée, sortie, mesures, limites) ; chevauchements
avec les capacités/outils existants ; sécurité/confidentialité ; décision et justification ; prochaine action / responsable.

Ne jamais remplir une information inconnue par une supposition : indiquer `inconnue`, `non vérifiée` ou `à mesurer`.

## 5. Registre initial — éléments évalués ou cités

Les lignes ci-dessous sont des points de départ issus de la documentation disponible ; revalider versions, licences et états sur les
sources officielles avant toute intégration.

| Outil / projet | Capacité pressentie | Statut | Note / vérification |
|---|---|---|---|
| REA-Video (`JuneYaooo/rea-video`) | `reference_analysis` | `accepted` (dépendance) | Licence Apache-2.0 (vérifiée). Installé par `yi installer` dans le runtime dédié ; adaptateur `yi/reference.py`. Analyses Download 2 et Download 5 faites ; Download 3/4 déléguées (`docs/DELEGATION.md`). |
| whisper.cpp (`ggml-org/whisper.cpp`) | `speech_to_text` | `accepted` | Build b5907, licence MIT. Modèle par défaut `ggml-small` ; 97,7 s transcrites en 33,6 s sur le PC de référence (16 threads, sans GPU). |
| FFmpeg | `video_rendering` / `audio_processing` | `accepted` | Dépendance déjà utilisée ; distinguer disponibilité, version et test fonctionnel. |
| Motion DOM (studio) | `motion_rendering` | `evaluating` | Moteur interne présent (`yi/rendu/motion_dom`), testé sur sous-titres/texte du cycle réel ; habillages avancés à démontrer. |
| Remotion (`remotion-dev/remotion`) | `motion_rendering` / `video_rendering` | `candidate` | Kit de démonstration exécuté le 29/12/2026 sur le poste de développement (typecheck + rendu Download 4, version installée 4.0.552) ; moteur non branché dans `yi/runtimes.py`, non testé sur un autre poste. Licence commerciale Remotion : gratuite pour un individu ou une société de 3 salariés au plus, payante au-delà (pas open source standard). |
| HyperFrames (`heygen-com/hyperframes`, paquet npm `hyperframes`) | `motion_rendering` | `candidate` | Kit de démonstration exécuté le 29/12/2026 sur le poste de développement (lint 0 erreur / 10 avertissements + rendu Download 4 avec 0.10.80 via `npx`, GSAP par CDN) ; moteur non branché dans `yi/runtimes.py`, non testé sur un autre poste. Version npm observée 0.10.58 le 21/12/2026 ; licence Apache-2.0. Comparer avec le motion DOM sur un même brief. |
| OpenMontage (`OpenMontageInc/OpenMontage`) | `motion_rendering` / orchestration | `reference_only` | Commit observé `4daa0566053be270ee6109dee0b0c940bcce7301`, licence AGPL-3.0. Idées reprises (sélecteur de runtime, extension de capacités, manifeste/checkpoint) et réimplémentées dans `yi/runtimes.py` et les contrats ; aucun code copié, pas de dépendance. |
| Piper TTS | `voice_generation` | `candidate` | Exemple de moteur local ; vérifier projet exact, maintenance et licence. |
| ElevenLabs | `voice_generation` | `candidate` | Service/API payant potentiel ; aucun appel ni dépense sans accord. |
| ComfyUI | `image_generation` | `candidate` | Vérifier compatibilité machine, modèles, ressources et coûts. |

**Attention :** la présence dans ce tableau ne signifie ni installation, ni adoption, ni recommandation définitive hors statut indiqué.

## 6. Protocole de comparaison

Quand plusieurs outils visent la même capacité : définir un brief et un jeu d'entrées identiques ; fixer les critères de qualité avant le
test ; utiliser autant que possible les mêmes formats et paramètres ; mesurer qualité, durée, RAM, CPU, GPU/VRAM, erreurs et coût ; noter
les différences de licence, confidentialité, portabilité et maintenance ; recommander un outil principal et, si nécessaire, un second
complémentaire ; conserver les résultats et la version/commit testés. Un test isolé est reproductible et ne modifie pas le noyau YI Studio.

## 7. Règles d'intégration

Un outil retenu passe par : un adaptateur isolé ; un contrat d'entrée/sortie stable et versionné ; une détection de disponibilité et un
diagnostic explicite ; une gestion des erreurs, timeouts et annulations ; une configuration sans secrets dans Git ; des tests unitaires et
d'intégration ; des métadonnées de provenance, version et coût ; une documentation de repli ou de blocage si l'outil est absent. Les
workflows métier n'appellent pas directement les commandes propres à un fournisseur ; les exceptions temporaires sont documentées et
planifiées pour suppression.

## 8. Articulation des documents

- `docs/REFERENCES.md` : références vidéo et observations créatives.
- `docs/REGISTRE_CAPACITES.md` : capacités, candidats, comparaisons et décisions techniques.
- `THIRD_PARTY.md` : licences, attribution et composants réellement incorporés/utilisés.
- `docs/OUTILS.md` : installation et vérification des outils effectivement retenus.
- `docs/ARCHITECTURE.md` / `docs/ARCHITECTURE_CIBLE_V1.md` : architecture réelle et cible.
- `AGENTS.md` : règles impératives de travail et d'autorisation.

À chaque décision, mettre à jour uniquement les documents concernés et éviter les copies contradictoires.
