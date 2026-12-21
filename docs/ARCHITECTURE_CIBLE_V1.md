# Architecture cible YI Studio — V1 Shorts

**Document de décision. Ce n'est pas une description de fonctionnalités toutes implémentées.**

## Objectif

V1 doit produire des Shorts verticaux livrables à des clients, à partir de rushes existants. YI Studio est d'abord un outil interne de
production de service, pas un SaaS.

Sortie principale : MP4 9:16, 1080×1920. Le 16:9 reste supporté. Le flux couvre import, analyse, dérush, plan de montage, sous-titres
synchronisés, motion design, inserts, transitions, son, rendu, QA, revue humaine et export.

Hors V1 : montage long format, génération vidéo IA complète, 3D complexe systématique, marketplace, publication automatique et orchestration
multi-agents disproportionnée. En cas de contradiction avec l'ancien périmètre, la priorité V1 Shorts prévaut.

## Rôles des médias

Chaque média reçoit un rôle explicite :
- `source_footage` : rushes du client, matière première ;
- `style_reference` : vidéo montée, guide créatif obligatoire ;
- `support_asset` : image, capture, logo, musique ou autre élément.

Une référence n'est pas un rush. Son contenu n'est pas copié littéralement : son langage visuel et ses caractéristiques de montage guident la
réalisation. Sans référence, proposer un style par défaut ou demander une orientation. Si plusieurs références se contredisent sur un point
déterminant, demander une clarification ciblée. Si la référence contient une voix off absente des rushes, signaler le besoin d'un script ou
d'une voix off autorisée ; ne pas inventer silencieusement.

**État :** rôles documentés et décidés ; l'extension formelle des contrats de médias (champ de rôle dans les fichiers du projet) reste à
faire de façon versionnée (`docs/CONTRAT.md`) lors du prochain cycle.

## Pipeline cible

```text
Projet → Régie → Orchestrateur
  → qualification des médias (rôles)
  → analyse référence (REA-Video) → profil créatif
  → analyse rushes / transcription / dérush → segments retenus
  → EditPlan
  → sélecteur runtime (motion DOM, Remotion ou HyperFrames selon besoins)
  → opérations média FFmpeg
  → rendu
  → QA technique + audio + visuel + créatif
  → correction / rerendu ciblé si possible
  → revue humaine obligatoire
  → export
```

Chaque étape produit des artefacts versionnés, un statut, des logs, des métriques et une raison explicite en cas d'échec. Réutiliser le
principe existant `etapes/<etape>/v<N>/`.

## REA-Video

REA-Video reste le composant obligatoire d'analyse des vidéos de référence. Ne pas le remplacer par l'analyse d'OpenMontage par défaut.
`yi/reference.py` lit un `breakdown.json` et produit une fiche. L'audit doit prouver la chaîne complète : exécutable disponible, invocation
réelle, sortie valide, transformation en fiche, puis consommation de cette fiche par l'EditPlan. La présence du module ou de la commande CLI
ne suffit pas.

États à distinguer : `detected` (exécutable repéré), `available` (version et dépendances vérifiées), `tested` (commande exécutée sur un média
de test), `operational` (sortie consommée dans le pipeline réel). Une panne bloque l'analyse de référence avec une erreur explicite, sans
analyse approximative.

## Motion DOM, Remotion, HyperFrames et FFmpeg

Le studio possède son moteur **motion DOM** (`yi/rendu/motion_dom`), déjà testé sur les sous-titres et textes du cycle réel. **Remotion** et
**HyperFrames** sont deux runtimes candidats ; leur intégration réelle reste à démontrer.

Le sélecteur (`yi/runtimes.py`, commande `yi runtime`) est la source unique du registre. Il choisit automatiquement selon les primitives de
l'EditPlan, les capacités installées/testées, les contraintes de rendu et les dépendances déclarées.

- **Motion DOM** : HTML/CSS/JS du studio, sous-titres mot à mot, textes, sons calés.
- **Remotion** : compositions React réutilisables, scènes et composants structurés, UI et habillage.
- **HyperFrames** : compositions HTML/CSS/GSAP, typographie cinétique et motion design web libre.
- **FFmpeg** : découpe, transcodage, muxage, audio, filtres et sous-titres. Ce n'est pas un runtime de composition concurrent.

Le moteur et sa justification sont enregistrés (`yi runtime choisir --enregistrer …`), visibles dans la Régie et modifiables avant rendu. Ne
pas exiger les deux moteurs pour chaque vidéo. N'utiliser deux runtimes que si des scènes le justifient. Si le moteur sélectionné manque,
utiliser l'autre uniquement si ses capacités couvrent réellement le besoin (`secours: true`, raison explicite) ; sinon bloquer. Aucun
fallback silencieux dégradé.

## Contrat d'étape

Chaque étape déclare `id`, `version`, `status`, `inputs` avec empreintes, `outputs`, exigences et versions d'outils, dates/durée, critères de
réussite, warnings/errors/logs, politique de reprise et comportement d'échec.

Statuts recommandés : `pending`, `ready`, `running`, `succeeded`, `warning`, `failed`, `blocked`, `needs_review`, `approved`. Une nouvelle
version ne remplace pas les artefacts précédents. Une entrée modifiée invalide ses dépendances, pas les étapes indépendantes.

## Régie

Conserver le lecteur, la timeline et le système de feedback existants. Étendre progressivement la Régie vers un tableau de production inspiré
du Backlot d'OpenMontage, sans reproduire sa complexité.

- Vue projet : progression, médias et rôles, profil de référence, versions, runtime choisi et motif, artefacts, erreurs/logs, temps et coûts
  mesurables.
- Vue étape : statut, entrées/sorties, versions d'outils, critères, alertes, actions de relance/correction.
- Vue revue : lecteur/timeline existants, retours timecodés, constats QA, comparaison de versions et validation humaine.

## QA

Quatre couches :
1. Technique : fichier lisible, codec/conteneur, dimensions, ratio, FPS, durée, pistes et export complet.
2. Audio : synchronisation, sonie, crêtes, clipping, coupures, silences anormaux et transitions.
3. Visuel : noirs, gels, flashs, éléments coupés, débordements, lisibilité et zones de sécurité des sous-titres, chevauchements.
4. Créatif : rythme, cohérence, continuité, fidélité au profil de référence, pertinence des inserts et cohérence sonore.

Réutiliser `yi/controles.py` et `yi/montage/controles.py` ; ne pas dupliquer. Chaque problème inclut identifiant, catégorie, sévérité
(`info`, `warning`, `error`, `critical`), timecode/intervalle, preuve, statut et correction proposée.

Un contrôle technique réussi ne signifie pas réussite créative. Revue humaine obligatoire avant export final. Le rerendu ciblé est recommandé
si les dépendances le permettent ; sinon annoncer un rendu complet.

## Mesures de succès

Mesurer temps total et humain, temps de correction, taux d'acceptation à la première revue, défauts détectés, coût par vidéo, fidélité au
style évaluée par un humain et reproductibilité sur un autre PC. Ne pas complexifier avant plusieurs livraisons payantes.
