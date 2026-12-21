# YI Studio — délégation entre PCs et entre agents

Le dépôt Git est la source de vérité commune : aucun agent ne dépend de l'historique d'une conversation. Ce fichier liste les tâches qui ne
peuvent pas être faites (ou sont trop lentes) sur le PC de développement, et le workflow pour les reprendre, rendre compte et continuer.
Règles complètes dans `AGENTS.md` §7.

## Workflow de passation

1. **Prendre la tâche** : lire `AGENTS.md`, ce fichier et `docs/POSTE_DE_TRAVAIL.md`. Lancer le diagnostic en lecture seule sur le poste.
2. **Branche dédiée** : partir de `main` à jour, créer une branche `feat/<tache>` (ou un worktree). Ne pas mélanger deux tâches dans un même
   commit.
3. **Exécuter** avec les commandes de la tâche, sur des données autorisées. Consigner les mesures réelles (durée, ressources, erreurs).
4. **Mettre à jour le dépôt** : résultats, fiches, docs concernés, ce fichier (statut de la tâche, preuves, limites), tests pertinents.
5. **Committer et pousser** la branche, puis fusionner sur `main` après tests verts (identité du dépôt, aucun secret, aucun média lourd).
6. **Continuer** : s'il reste une tâche en attente dans ce fichier, la prendre. Sinon, choisir la priorité suivante dans
   `docs/ETAT_ET_ROADMAP.md` (P0 → P1 → P2 → P3) ou ouvrir une branche d'amélioration ciblée, sans attendre une nouvelle conversation.
   Ne jamais fusionner automatiquement deux changements incompatibles sur les mêmes fichiers.

Rapport standard : voir `docs/POSTE_DE_TRAVAIL.md` §4 et §5. Le rapport brut reste local (`reports/`, non versionné) et anonymisé ; le
résumé partageable va dans ce fichier ou `docs/ETAT_ET_ROADMAP.md`.

---

## Tâche active — D1 : analyser Download 3 avec REA-Video

- **Statut** : `en_attente` (à prendre par un collaborateur/PC plus performant)
- **Créée le** : 21/12/2026
- **Raison de la délégation** : REA-Video est trop lent sur le PC de développement (pas de GPU NVIDIA, Core Ultra 7 155H) ; l'analyse de
  Download 2 et Download 5 a déjà été faite sur ce PC. Download 3 est la référence prioritaire de la V1 (face caméra + animation).
- **Priorité** : P1 — débloque le motion design avancé de la V1 Shorts.

### Objectif

Analyser la vidéo de référence **Download 3** avec REA-Video, produire sa fiche de style versionnée, vérifier que la fiche est lisible par
le studio, et consigner ce qui est réellement exploitable pour `scenes.json` (éléments UI, titres, graphiques, inserts, transitions, sons).

### Prérequis sur le poste

- Windows 11 (ou Linux/macOS avec le runtime adapté), Python 3.11+, Git, ffmpeg/ffprobe.
- `rea-video` installé par `python bin\yi installer` (ou déjà présent dans le runtime local) ; vérifier `python bin\yi reference verifier`.
- La vidéo de référence Download 3, fournie localement (ne pas la versionner si elle n'est pas autorisée ; ne pas l'envoyer à un service
  externe).
- Diagnostic de poste (`docs/POSTE_DE_TRAVAIL.md`).

### Commandes indicatives (PowerShell)

```powershell
git checkout main
git pull
git checkout -b feat/analyse-download-3

python --version
python bin\yi reference verifier

# Remplacer le chemin par celui de la vidéo locale Download 3
python bin\yi reference analyser "references\Reference\Download 3.mp4" --id download-3

python bin\yi reference montrer download-3
python bin\yi reference lister
```

Si l'analyse échoue ou dépasse un délai raisonnable : consigner l'erreur exacte, la durée, la version de REA-Video et le matériel ; ne pas
inventer de fiche ni approximer.

### Résultats attendus

1. `skills/monter/bibliotheque/download-3/fiche.json` et `fiche.md` créés par `yi reference analyser` (ou justification explicite si
   impossible).
2. Mise à jour de `docs/REFERENCES.md` : entrée Download 3, ce que la fiche apporte, limites.
3. Mise à jour de `docs/DELEGATION.md` : statut `terminee`, durée mesurée, version/commit REA-Video, chemin des preuves locales, limites,
   suites.
4. Mise à jour de `docs/ETAT_ET_ROADMAP.md` : Download 3 analysée (ou bloquée avec raison), prochaine action P1.
5. Note courte sur les éléments structurés candidats à brancher dans `scenes.json` (motion/UI/insert/son) — sans modifier encore le contrat
   sans accord du créateur.
6. Tests : `python -m unittest discover -s tests` (noter le total réel) ; vérifier que `yi reference lister` montre `download-3`.

### Critères d'acceptation

- La fiche Download 3 existe, est relue par `yi/reference.py` (`lire_fiche`) et décrit la référence sans invention.
- Les limites (ce que REA-Video n'a pas su extraire) sont écrites noir sur blanc.
- Aucun média lourd, secret ou chemin personnel dans le commit.
- Commit poussé sur la branche puis fusionné sur `main` après tests verts.

### Si la tâche est impossible sur le poste

Le noter honnêtement (outil absent, licence, matériel, vidéo introuvable), indiquer ce qui a été tenté, et passer à la tâche suivante ci-dessous.

---

## Tâche suivante possible — D2 : analyser Download 4

- **Statut** : `en_attente` (optionnelle, après D1)
- **Objectif** : même procédure que D1 avec `--id download-4` et la vidéo Download 4, mise à jour de `docs/REFERENCES.md`, de ce fichier et
  de `docs/ETAT_ET_ROADMAP.md`.
- **Priorité** : P1, après D1. Download 6 est moins prioritaire (3D probable).

---

## Modèle pour une nouvelle délégation

```markdown
## Tâche — D<n> : <titre court>
- Statut : en_attente | en_cours | terminee | bloquee
- Créée le : AAAA-MM-JJ
- Raison de la délégation :
- Priorité : P0 | P1 | P2 | P3
### Objectif
### Prérequis sur le poste
### Commandes indicatives
### Résultats attendus (fichiers, docs, tests)
### Critères d'acceptation
### Compte rendu (à remplir par l'agent qui exécute)
- Poste (id anonyme), outils/versions, durée, résultats, limites, commit(s)
```
