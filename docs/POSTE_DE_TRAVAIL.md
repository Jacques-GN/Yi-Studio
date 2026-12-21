# YI Studio — diagnostic de poste, capacité et rapport de travail

Ce document définit comment un agent IA doit évaluer un PC, préparer son environnement et rendre compte de son travail. Le but est qu'un
dépôt cloné sur une autre machine soit compréhensible sans l'historique de conversation. Il s'applique à tout outil d'agent (OpenCode,
Codex, Antigravity, Claude Code, autre).

## 1. Règle de sécurité

Le diagnostic initial est en lecture seule. Il peut lire les caractéristiques système et exécuter des commandes de version ou des tests
légers. Il ne doit pas installer, désinstaller, télécharger de gros modèles, modifier les réglages système, envoyer des médias à une API
payante ou lancer un rendu long sans accord explicite.

L'agent ne doit jamais confondre :
- **détecté** : information lue (ex. GPU listé par le système) ;
- **disponible** : outil trouvé et appelable ;
- **testé** : outil exécuté avec succès sur un test précis ;
- **apte** : la tâche cible a été exécutée avec qualité et temps acceptables.

Un GPU détecté n'implique pas que CUDA, les pilotes, la mémoire vidéo ou le logiciel soient compatibles.

## 2. Diagnostic initial

Exécuter les sondes disponibles, en adaptant les commandes au système. Sur Windows, privilégier PowerShell. En cas d'échec, consigner
l'échec plutôt que deviner.

### Système et matériel
- OS, version, architecture, version PowerShell.
- CPU : nom, cœurs/threads logiques.
- RAM totale et disponible.
- GPU : nom, mémoire dédiée/partagée si lisible, pilote ; préciser si inconnu.
- stockage : espace libre sur le volume de travail.
- réseau : connectivité générale et débit seulement si un test autorisé est disponible.
- alimentation/portable : ne pas lancer de benchmark lourd automatiquement.

### Logiciels
- Python et chemins d'interpréteur, Node, Git, FFmpeg/ffprobe, Chromium/Playwright.
- whisper.cpp et modèles présents.
- OCR, REA-Video et autres outils de référence.
- moteurs de motion détectés (`python bin\yi runtime etat` ; ne pas installer tous les candidats).
- versions exactes, chemins d'installation et résultat de tests légers.

### Dépôt
- branche, commit, état Git et fichiers modifiés ;
- présence des dossiers et modules attendus ;
- tests existants et derniers résultats ;
- secrets : vérifier seulement la présence des variables attendues, ne jamais afficher leur valeur ;
- gros fichiers/médias : vérifier leur présence et leur statut Git, ne pas les envoyer.

### Compatibilité de tâche
Pour chaque tâche demandée, classer :
- **local immédiat** : outils présents et capacité validée ;
- **local après installation** : matériel compatible, dépendances absentes ;
- **worker cloud/distant** : tâche exécutable hors du PC, sous réserve d'un worker configuré ;
- **API externe** : capacité disponible chez un fournisseur configuré ;
- **bloqué** : prérequis absent, coût non autorisé, ou qualité insuffisante.

Ne pas fixer un seuil universel de RAM/GPU pour toutes les tâches. Les exigences dépendent du modèle, de la résolution, du codec, de la
durée, du moteur et du niveau de qualité.

## 3. Routage des tâches

Le futur routeur YI Studio prend en compte : capacité et compatibilité ; qualité attendue ; coût total estimé ; délai et disponibilité ;
confidentialité et consentement de transfert ; quotas et limites fournisseur ; possibilité de reprise en cas d'échec.

Ordre de préférence non obligatoire : local si fiable et économique ; worker géré pour rendu/traitement déterministe ; API pour modèles
spécialisés. Ce n'est pas une règle fixe : comparer le coût et le résultat.

## 4. Rapport standard

Chaque poste produit un fichier JSON conforme au modèle ci-dessous, plus un résumé Markdown lisible. Utiliser des valeurs inconnues
explicites (`null` ou `"unknown"`), ne pas inventer. Nom recommandé : `reports/workstation-<id-anonyme>-<YYYYMMDD-HHmm>.json` et fichier
Markdown correspondant. Le rapport brut reste local par défaut (`reports/` n'est pas versionné). Avant de le committer ou de le partager,
anonymiser chemins personnels, nom de machine, nom de compte, adresses IP, identifiants et toute donnée sensible.

```json
{
  "schema_version": 1,
  "report_id": "workstation-anon-20261220-1615",
  "created_at": "2026-12-20T16:15:00+01:00",
  "workstation": {
    "id": "anon",
    "os": "Windows 11",
    "architecture": "x64",
    "cpu": {"name": null, "logical_threads": null},
    "ram_gb": {"total": null, "available": null},
    "gpu": [{"name": null, "dedicated_vram_gb": null, "driver": null}],
    "storage": [{"volume": null, "free_gb": null}]
  },
  "repository": {
    "branch": null,
    "commit": null,
    "git_clean": null,
    "modified_files": []
  },
  "tools": [
    {
      "id": "ffmpeg",
      "detected": false,
      "version": null,
      "path": null,
      "tested": false,
      "test_result": null
    }
  ],
  "capabilities": [
    {
      "id": "video_render",
      "status": "blocked",
      "execution": "unknown",
      "reason": "Worker/API non configuré",
      "quality_test": null
    }
  ],
  "tasks": [],
  "tests": {"run": [], "passed": null, "failed": null, "not_run": []},
  "costs": {"currency": null, "estimated": null, "actual": null},
  "warnings": [],
  "next_actions": []
}
```

## 5. Rapport de tâche

Chaque tâche indique : identifiant et objectif ; fichiers touchés ; machine/environnement d'exécution (identifiant anonymisé) ; outils et
versions ; durée, ressources et coût si mesurables ; statut, résultat, tests ; limites, erreurs et étapes de reproduction. Le résumé
partageable va dans `docs/DELEGATION.md` ou `docs/ETAT_ET_ROADMAP.md` ; jamais de secret, chemin personnel ou donnée client.

## 6. Collaboration et fusion

- Le dépôt Git est la source de vérité du code et de la documentation.
- Les rapports décrivent les résultats d'une machine ; ils ne remplacent pas les contrats ou les tests.
- Chaque collaborateur travaille sur une branche ou un worktree dédié lorsque possible.
- Avant de fusionner : vérifier le commit de base, comparer les changements, exécuter les tests concernés et résoudre les conflits.
- Ne jamais fusionner automatiquement deux changements incompatibles dans les mêmes fichiers.
- Les médias lourds, modèles, caches, secrets et rendus régénérables ne doivent pas être ajoutés au dépôt.
- Un rapport ne doit pas exposer de clé, jeton, donnée client, chemin personnel ou identifiant privé.

## 7. Commandes PowerShell indicatives

Exemples de sondes non destructives ; adapter selon la machine et vérifier leur disponibilité :

```powershell
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsArchitecture
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfCores, NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory
Get-CimInstance Win32_VideoController | Select-Object Name, AdapterRAM, DriverVersion
Get-PSDrive -PSProvider FileSystem | Select-Object Name, Free, Used
python --version
node --version
git --version
ffmpeg -version
ffprobe -version
nvidia-smi
python bin\yi runtime etat
```

Les commandes absentes doivent être notées « non disponible » ; elles ne justifient pas de déclarer toute la machine incompatible.
