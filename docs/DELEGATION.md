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

## Ressources hors dépôt (important)

Le dépôt Git ne contient que ce qui doit être partagé et versionné : code, contrats, fiches de style, documentation, tests et petits
fichiers utiles. Les **médias lourds, les secrets et les outils installés** restent hors dépôt. Ce n'est pas un oubli : c'est une règle.

### Pourquoi les vidéos ne sont pas sur GitHub

1. **Droits** : les vidéos `Download` à `Download 9` sont des vidéos d'autres créateurs, téléchargées comme références. On n'a pas le
   droit de les rediffuser dans un dépôt, même privé. On versionne seulement **nos fiches d'analyse** (les neuf `download`, `download-2` …
   `download-9`, plus le rapport `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` et ses annexes textuelles), pas les vidéos sources.
2. **Poids et limites Git** : Git n'est pas fait pour les médias lourds. Les y mettre alourdit l'historique, ralentit les clones et peut
   dépasser les limites de GitHub.
3. **Séparation dépôt / médias** : le dépôt garde les recettes reproductibles ; les médias circulent par disque local ou partage privé.
4. **Confidentialité** : médias personnels, clients ou sous droits ne doivent jamais partir dans un dépôt ou vers un service externe sans
   autorisation explicite.

### Ce qui est hors dépôt et comment se le procurer

| Ressource | Emplacement local | Pourquoi hors Git | Comment l'obtenir sur un autre PC |
|---|---|---|---|
| Vidéos de référence `Download` à `Download 9` | `references/Reference/` (ignoré) | Droits d'auteur, poids | Transmission privée par le créateur (disque, partage privé) ; jamais de lien public |
| Runtime whisper.cpp + modèles | `references/whisper/` ou `%LOCALAPPDATA%\whisper-cpp\` | Binaires et modèles lourds | `yi installer` ou release officielle `ggml-org/whisper.cpp` + modèle Hugging Face |
| `rea-video` + venv + modèles | `%USERPROFILE%\.local\share\yi-runtime\rea-video\` | Dépendance installée, poids | `python bin\yi installer` puis `python bin\yi reference verifier` |
| Playwright + Chromium, `node_modules` | `%USERPROFILE%\.local\share\yi-runtime\` | Dépendance installée, poids | `python bin\yi installer` |
| `kit-short-viral.zip` et son contenu | `references/kit-short-viral/` (ignoré) | Référence locale, poids | Le créateur fournit le zip si nécessaire ; ne pas le versionner |
| `.env` (clés API, mode gratuit/payant) | racine, ignoré | **Secrets** | Créer depuis `.env.example`, renseigner ses propres clés ; ne jamais partager |
| Rapports bruts de poste | `reports/` (local, non versionné) | Chemins, noms de machine, données sensibles | Anonymiser avant tout partage ; le résumé va dans ce fichier |
| Aperçus, masters, caméras dérivées, caches | `cycle_reel/etapes/...` (ignorés) | Régénérables, poids | Relancer les commandes (`yi monter assembler`, etc.) |
| Prise d'essai `cycle_reel/rushes/prise.mp4` | versionnée avec accord | Exception assumée : contenu du créateur, taille maîtrisée | Déjà dans Git |

**Pour D1 (Download 3)** : la vidéo doit être transmise séparément par le créateur (fichier local ou partage privé), jamais via GitHub.
L'agent qui exécute note son empreinte SHA-256 (`Get-FileHash`) pour que la fiche soit rattachée au bon fichier, puis ne versionne que la
fiche produite.

> **Mise à jour du 28/12/2026** : D1 et D2 sont **terminées** (voir les comptes rendus en fin de chaque tâche). Les 9 références ont été
> analysées ; le rapport autonome `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` et les annexes `docs/rapport-references/` contiennent tout
> le détail.

**Règle de sécurité** : ne jamais envoyer une vidéo de référence à un service externe, ne jamais committer un média sans accord écrit du
créateur, ne jamais exposer une clé ou un chemin personnel dans un rapport partagé.

---

## Tâche active — D1 : analyser Download 3 avec REA-Video

- **Statut** : `terminee` (analyse faite localement le 28/12/2026 — voir compte rendu ci-dessous)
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

### Compte rendu (28/12/2026) — terminée
- **Poste** : PC de développement (Windows 11, PowerShell), rea-video lancé avec `--lang en`.
- **Sortie brute** : `%USERPROFILE%\.local\share\yi-runtime\rea-video\out\download-3\` (`breakdown.json`, `report.md`).
- **Fiche** : `skills/monter/bibliotheque/download-3/` (`fiche.json`, `fiche.md`), lisible par `yi reference`.
- **Compléments** : transcription française par whisper.cpp local (`ggml-small.bin`, `-l fr`) ; revue visuelle image par image
  (`docs/rapport-references/notes/download-3.md`) ; données structurées `docs/rapport-references/data/download-3.json`.
- **Résultat** : 75,13 s réelles (ffprobe), 28 plans rea, 37 SFX, voix masculine grave (f0 113,7 Hz). Le verdict rea « 60 % 3D + 36 % IA »
  est faux : la vidéo est un facecam + maquettes UI animées + sous-titres (corrigé dans `lecture_critique`).
- **Limites** : musique non détectée par rea ; quelques mots du transcript corrigés à la main (« l'avenir du travail » à réécouter).
- **Détail** : `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` §4.3.

---

## Tâche suivante possible — D2 : analyser Download 4

- **Statut** : `terminee` (analyse faite localement le 28/12/2026 — voir compte rendu ci-dessous)
- **Objectif** : même procédure que D1 avec `--id download-4` et la vidéo Download 4, mise à jour de `docs/REFERENCES.md`, de ce fichier et
  de `docs/ETAT_ET_ROADMAP.md`.
- **Priorité** : P1, après D1. Download 6 est moins prioritaire (3D probable).

### Compte rendu (28/12/2026) — terminée
- **Sortie brute** : `%USERPROFILE%\.local\share\yi-runtime\rea-video\out\download-4\`.
- **Fiche** : `skills/monter/bibliotheque/download-4/`. **Données** : `docs/rapport-references/data/download-4.json`.
- **Résultat** : 44,10 s, 3 plans rea, 6 SFX, musique 129,2 BPM Fa M, verdict « code 100 % » confirmé par la revue visuelle.
- **Exemple complet livré** (en plus de la fiche) : kit Remotion `docs/rapport-references/remotion/src/scenes/Download4.tsx` et
  composition HyperFrames `docs/rapport-references/hyperframes/` (non exécutés dans cette mission ; kits exécutés et rendus ensuite le
  29/12/2026, comparés image par image à la référence — voir rapport §5 et §6).
- **Limites** : whisper a écrit « Versel » (→ Vercel) et « 96 000 » (l'écran affiche 96 280) ; le SRT n'existe qu'en `.srt`.
- **Détail** : `docs/RAPPORT_RETRO_INGENIERIE_REFERENCES.md` §4.4, §5 et §6.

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
