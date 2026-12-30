# Référence des commandes YI Studio

Ce guide décrit la CLI `yi` telle qu'elle est implémentée dans `bin/yi` et `yi/`. Il donne les parcours courants et les groupes de commandes ; l'aide générée par le programme reste la référence pour toutes les options :

```powershell
python bin\yi --help
python bin\yi <commande> --help
python bin\yi monter <sous-commande> --help
```

La CLI est en français ; ses noms de commandes et options restent identiques quelle que soit la langue du README.

## Repères rapides

| Besoin | Commande |
|---|---|
| Créer et suivre un projet | `creer`, `etat`, `liste`, `version` |
| Préparer le poste et vérifier les outils | `installer`, `runtime etat`, `motion verifier` |
| Transcrire et dérusher une prise | `transcrire`, `derush analyser` |
| Préparer, assembler et contrôler un montage | `monter plan`, `monter valider`, `monter assembler`, `monter controler` |
| Faire la revue humaine | `monter revue`, `regie`, `repondre` ou l'interface |
| Examiner une référence de style | `reference analyser`, `reference lister`, `reference montrer` |
| Voir les options d'un groupe | `python bin\yi <groupe> --help` |

Les étapes qui utilisent des moteurs, modèles ou services externes peuvent exiger une installation, une clé ou une approbation. Vérifie le poste avec `installer --verifier` et les runtimes avec `runtime etat` ; ne déduis pas qu'un moteur est opérationnel simplement parce qu'il est répertorié.

## Parcours courant : d'un rush à la revue

Exemple PowerShell depuis la racine du dépôt. Remplace les chemins par ceux de ton poste ; copie les médias dans le dossier du projet avant de lancer les commandes qui attendent un chemin relatif.

```powershell
# Créer un dossier vidéo, puis y placer les rushes dans rushes\
python bin\yi creer C:\mes-videos\travail\demo --titre "Ma vidéo" --chaine "ma-chaine"

# Vérifier l'état et analyser les rushes (chemins relatifs au dossier vidéo)
python bin\yi etat C:\mes-videos\travail\demo
python bin\yi derush analyser C:\mes-videos\travail\demo rushes\prise.mp4

# Proposer les retraits, répondre à la carte dans la régie, puis livrer et contrôler le dérush
python bin\yi derush proposer C:\mes-videos\travail\demo
python bin\yi derush appliquer C:\mes-videos\travail\demo
python bin\yi derush controler C:\mes-videos\travail\demo

# Choisir un identifiant affiché par `monter formats`, écrire puis vérifier le plan
python bin\yi monter formats
python bin\yi monter plan C:\mes-videos\travail\demo --format face-camera-demos
python bin\yi monter valider C:\mes-videos\travail\demo

# Assembler, contrôler, créer la carte de revue, puis ouvrir la régie
python bin\yi monter assembler C:\mes-videos\travail\demo
python bin\yi monter controler C:\mes-videos\travail\demo
python bin\yi monter revue C:\mes-videos\travail\demo
python bin\yi regie C:\mes-videos\travail\demo
```

Ce parcours n'est pas entièrement automatique : le dérush et le montage peuvent ouvrir des cartes de décision ; réponds-y dans la régie ou avec `yi repondre` avant de poursuivre. La porte mesurée peut refuser la suite si un contrôle échoue. La revue exige que le passage courant soit prêt. Après les retours du créateur, utilise `monter suivante` pour ouvrir une nouvelle version, plutôt que d'écraser la précédente.

## Commandes de projet et de workflow

| Commande | Utilisation |
|---|---|
| `yi creer <dossier> --titre <titre> --chaine <slug>` | Crée un dossier de vidéo selon le contrat. La CLI actuelle accepte `--type video`. |
| `yi etat <dossier> [--json]` | Affiche l'état des étapes et les cartes ouvertes ; `--json` produit la représentation machine. |
| `yi liste [--travail <dossier>]` | Liste les vidéos du dossier de travail configuré ou indiqué. |
| `yi version <dossier> <etape> [--methode vN]` | Ouvre un nouveau passage versionné d'une étape ; les passages précédents sont conservés. |
| `yi methodes [--json]` | Liste les méthodes disponibles pour les skills concernés. `methodes choisir <dossier> <skill> [vN]` choisit une méthode ; `methodes verifier` contrôle le registre. |
| `yi etape <dossier> <etape> <statut> [message]` | Met à jour le statut (`a_venir`, `en_cours`, `a_toi`, `erreur`, `fait`). Une étape soumise à une porte ne peut pas être déclarée faite si sa porte manque ou échoue. |
| `yi carte <dossier> ...` | Crée une carte de décision pour le créateur. La commande exige un identifiant, une étape, une question et au moins une option ; consulte `yi carte --help` pour les cartes de revue/tri et leurs champs. |
| `yi repondre <dossier> <carte> <valeur> [--texte ...]` | Enregistre la réponse à une carte. Les cartes sont à réponse unique ; une réponse déjà enregistrée n'est pas écrasée. |
| `yi attendre <dossier> <carte> [--delai secondes]` | Attend une réponse et l'affiche ; le délai par défaut est 3600 secondes. |
| `yi retirer <dossier> <carte>` | Ferme une carte ouverte devenue sans objet, sans inventer de réponse. |
| `yi battement <dossier> <etape> [--fin]` | Signale à la régie qu'une étape effectue une opération longue ; `--fin` retire le signal. |
| `yi cout <dossier> <etape> <montant> [--devise USD] [--libelle ...]` | Note une dépense réelle hors abonnement. |

Pour une décision éditoriale, préfère la carte et sa réponse documentée à une modification manuelle des fichiers d'état. Le schéma complet est décrit dans [`CONTRAT.md`](CONTRAT.md).

## Installation, état du poste et configuration

```powershell
python bin\yi installer
python bin\yi installer --verifier
python bin\yi runtime etat
python bin\yi motion verifier
python bin\yi reglages
```

- `installer` prépare les composants gérés par le projet ; `--verifier` ne lance pas d'installation et indique ce qui manque.
- `runtime etat` inspecte les moteurs présents sur ce poste ; `runtime choisir --besoins <capacites>` demande un choix justifié. Les capacités sont des identifiants séparés par des virgules ; demande `--help` pour les options de préférence et d'enregistrement.
- `motion verifier` vérifie le démarrage de Playwright/Chromium pour le moteur Motion DOM.
- `reglages` affiche les paramètres effectifs et les valeurs par défaut.

N'installe pas un runtime candidat ou ne configure pas un service payant sans examiner les licences, la confidentialité et les règles du projet. Les dépendances et leur portabilité sont décrites dans [`OUTILS.md`](OUTILS.md).

## Transcription, médias et portes mesurées

| Commande | Utilisation |
|---|---|
| `yi transcrire <audio> <sortie> [--terme ...] [--lignes <fichier>]` | Produit une transcription horodatée mot par mot ; `--terme` peut être répété pour les noms propres/jargons ; `--lignes` écrit aussi une version lisible. |
| `yi mesurer <fichier>` | Affiche les informations de média et, si une piste audio existe, la mesure de sonie. |
| `yi extraire-voix <source> <sortie>` | Extrait une piste vocale mono FLAC destinée notamment à la transcription et au dérush. |
| `yi normaliser <source> <sortie>` | Normalise la sonie selon les réglages du projet. |
| `yi accelerer <source> <sortie> [--facteur x]` | Accélère l'image et le son ensemble ; sans facteur, utilise le réglage Shorts. |
| `yi controler <dossier> <etape> ...` | Lance des contrôles déclarés : fichiers attendus, sonie, synchronisation, durée ou dimensions/FPS. Voir `yi controler --help`. |

Codes de sortie : `0` succès ; `2` arguments, contrat ou entrée refusés ; `3` délai dépassé ; `4` porte ou prérequis fonctionnel fermé ; `5` outil/service requis indisponible. `yi attendre` renvoie aussi `6` lorsqu'une carte attendue a été remplacée ou retirée.

## Dérush

```powershell
python bin\yi derush analyser <dossier> <rush> [rush ...]
python bin\yi derush proposer <dossier>
python bin\yi derush appliquer <dossier>
python bin\yi derush controler <dossier>
```

- **`analyser`** ouvre un passage, transcrit et analyse les rushes. Ajoute `--script`, des `--terme` ou une transcription déjà disponible si nécessaire.
- **`proposer`** prépare la carte des retraits (répétitions, silences, faux départs) pour décision humaine.
- **`appliquer`** exécute les retraits acceptés et produit la sortie montée du dérush.
- **`controler`** retranscrit et mesure la voix livrée puis écrit la porte ; des compteurs ou redites ne sont acceptés qu'avec les options prévues et la validation du créateur.
- **`angle`** coupe un second rush synchronisé sur une plage de la sortie du dérush.
- **`extrait`** extrait une plage choisie de cette sortie à partir des rushes.

Les chemins des rushes sont relatifs au dossier vidéo. Consulte `python bin\yi derush <sous-commande> --help` avant d'utiliser les options avancées.

## Montage

La commande racine est `yi monter` (pas `yi montage`). Le format attendu se choisit parmi les formats affichés par `yi monter formats`.

| Sous-commande | Rôle |
|---|---|
| `plan <dossier> --format <id>` | Écrit un premier `scenes.json` depuis les mots du dérush ; `--derush` choisit le passage et `--forcer` permet de remplacer le plan initial selon les règles de la commande. |
| `valider <dossier>` | Vérifie le plan sans lancer de rendu. |
| `assembler <dossier>` | Construit la timeline et l'aperçu ; `--final`, `--variantes` et `--sans-rendu` modifient la sortie. |
| `palmier <dossier>` | Pose le plan dans Palmier Pro ; les options d'export sont explicites (`--apercu`, `--exporter`, `--montrer`). |
| `controler <dossier>` | Mesure la sortie du passage courant et ouvre/ferme sa porte. |
| `revue <dossier>` | Pose la carte de revue après ouverture de la porte. |
| `suivante <dossier>` / `recaler <dossier>` | Crée la version suivante après réponse, éventuellement recalée sur un nouveau dérush. |
| `exporter <dossier> [--sortie fichier]` | Produit un XML FCP7 pour un autre outil de montage. |
| `mots`, `autour`, `planche`, `energie` | Inspectent les mots, les éléments autour d'instants, les images du rendu et le niveau vocal. |
| `recettes`, `formats`, `references`, `verdict` | Parcourent les recettes, formats et références ; enregistrent le verdict après revue. |
| `regles`, `apprendre` | Proposent puis consignent, après réponse humaine, les règles tirées des retours de style. |

Exemple de boucle de montage : `plan` → `valider` → `assembler` → `controler` → `revue` → réponse du créateur dans `regie` → `suivante`. Les options détaillées sont générées par `python bin\yi monter --help` et l'aide de chaque sous-commande.

## Régie, motion et références

- **Revue locale :** `yi regie <dossier> [--port N] [--sans-ouverture]` sert l'interface sur `127.0.0.1`. Ne l'expose pas sur un réseau sans décision explicite et vérification de sécurité.
- **Motion DOM :** `yi motion verifier|preparer|rendre|palette|planche|determinisme|comparer`. La plupart des sous-commandes prennent des chemins et des données spécifiques ; lis leur `--help` avant exécution.
- **Références :** `yi reference verifier` vérifie REA-Video ; `yi reference analyser <video>` produit une fiche de style ; `lister` et `montrer` consultent la bibliothèque.
- **Moteur de composition :** `yi runtime etat` sonde les moteurs présents ; `yi runtime choisir --besoins ...` affiche le moteur choisi et sa justification. La détection ne prouve ni le test ni l'état opérationnel.

## Idées, images et miniatures

- **`yi idees`** gère la banque `idees.json` : `lister`, `ajouter`, `proposer`, `modifier`, `ordonner`, `garder`, `jeter`, `retablir` et `lancer`. `lancer` crée le dossier vidéo à partir d'une idée.
- **`yi image <prompt> --sortie <fichier>`** utilise le générateur Codex configuré ; `--reference` est répétable. L'accès peut dépendre d'un abonnement ou de crédits.
- **`yi flow`** pilote Google Flow dans le navigateur : `nouveau`, `importer`, `generer`, `telecharger`, `lister`, `etat`. Ses outils locaux `logos`, `flouter` et `planche` préparent ou examinent des images. L'interaction avec Flow peut envoyer des images à un service externe et consommer des crédits.
- **`yi identite`** examine et valide la banque personnelle de visages (`proposer`, `valider`) ; `visuel` gère le style de cartes animées.
- **`yi ressemblance <image...>`** vérifie la ressemblance d'images avec la banque validée ; `--empreinte` la reconstruit, `--source` ajoute le contrôle de la miniature d'origine.

Les fonctions d'image/visage portent des données personnelles : n'envoie aucune image à un fournisseur externe sans accord explicite. Pour les arguments complets : `python bin\yi flow --help`, `identite --help` et `ressemblance --help`.

## Diffusion

`yi diffuser` regroupe `valider`, `commandes`, `noter` et `controler` autour du plan dans `etapes/diffuser/v<N>/plan.json`. Les commandes valident les métadonnées, produisent des commandes pour la CLI de Postiz, enregistrent le résultat d'une publication et contrôlent la porte de diffusion. La publication réelle utilise la voie explicitement choisie ; ce groupe de commandes n'autorise pas une publication silencieuse.

```powershell
python bin\yi diffuser --help
python bin\yi diffuser valider <dossier>
python bin\yi diffuser controler <dossier>
```

## Orchestrateur d'agent (séparé de la CLI `yi`)

`yi_agent.py` est un programme distinct, pas une sous-commande :

```powershell
python yi_agent.py --travail C:\mes-videos\ma-chaine
```

Il orchestre les workflows avec le mode et le fournisseur configurés dans l'environnement. Pour les variables, le périmètre des outils et les précautions de confidentialité, voir [`INSTALLATION.md`](../INSTALLATION.md) et [`AGENTS.md`](../AGENTS.md).

## Aide et conventions

- `python bin\yi --version` affiche la version de la CLI.
- Chaque groupe fournit `--help` ; lance-le avant une commande qui modifie un dossier, installe un composant, utilise un service externe ou publie.
- `<dossier>`, `<video>`, `<image>` et `<audio>` sont des valeurs à remplacer, pas du texte littéral. Les chemins relatifs propres à un projet sont interprétés depuis son dossier vidéo.
- Les noms de commandes sont volontairement stables et en français ; ils ne changent pas selon la langue des README.
- Les contrats de fichiers sont dans [`CONTRAT.md`](CONTRAT.md), l'architecture dans [`ARCHITECTURE.md`](ARCHITECTURE.md), et l'état des capacités dans [`ETAT_ET_ROADMAP.md`](ETAT_ET_ROADMAP.md).
