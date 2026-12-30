<div align="center">
  <h1>YI Studio</h1>
  <p><strong>Un studio local de production vidéo, conçu pour transformer des rushes en vidéos montées, contrôlées et validées par un humain.</strong></p>
  <p>
    <a href="README.md">Français</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">简体中文</a> ·
    <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.ar.md">العربية</a>
  </p>
  <p>
    <img alt="Statut : développement actif" src="https://img.shields.io/badge/status-active%20development-f59e0b?style=flat-square">
    <img alt="Plateforme : Windows 11" src="https://img.shields.io/badge/platform-Windows%2011-0078D4?style=flat-square">
    <img alt="Documentation en six langues" src="https://img.shields.io/badge/README-6%20languages-2563EB?style=flat-square">
  </p>
  <p>
    <a href="#installation">Démarrer</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> ·
    <a href="docs/ETAT_ET_ROADMAP.md">État et roadmap</a> · <a href="AGENTS.md">Contribuer</a>
  </p>
</div>

> **État du projet : développement actif.** YI Studio est un outil de production local pour Windows 11, pas un service SaaS. La priorité est le montage de Shorts verticaux 9:16 ; le 16:9 est également pris en charge. Certaines briques sont opérationnelles, d'autres restent candidates ou à construire : les statuts ci-dessous distinguent ces cas.

## Présentation

YI Studio aide un créateur à passer d'une prise vidéo brute à un montage révisable : transcription et dérush, plan de montage, sous-titres et éléments visuels, rendu, contrôles qualité, puis revue humaine. Le créateur garde les décisions éditoriales et créatives. L'export final et toute publication nécessitent sa validation.

Le dépôt réunit deux parties complémentaires :

- **Le pack de workflows** (`skills/`, `agents/`) : procédures et rôles pour les étapes de production.
- **Le studio `yi`** (`bin/yi`, `yi/`) : commandes locales, contrats de données, montage, rendu, revue et contrôles.

Ce n'est pas encore une plateforme cloud, un éditeur vidéo généraliste ou un système de publication automatisée. La cible immédiate est un workflow local, reproductible et vérifiable pour des vidéos courtes.

## Ce que le dépôt fournit

| Composant | Rôle et état |
|---|---|
| Workflows (`skills/`, `agents/`) | Procédures de production, du démarrage à la diffusion. |
| CLI `yi` (`bin/yi`, `yi/`) | Gestion de projet, dérush, montage, rendu et contrôles locaux. |
| Contrats vidéo | État, décisions humaines, transcriptions, scènes et réalisation ; voir [`docs/CONTRAT.md`](docs/CONTRAT.md). |
| Rendu et runtimes | Motion DOM et FFmpeg disponibles/testés ; kits Remotion et HyperFrames rendus sur le poste de développement, mais moteurs toujours candidats et non intégrés. |
| Régie locale | Prévisualisation et retours au timecode sur `127.0.0.1`. |
| Orchestrateur API (facultatif) | Modèles pour certaines tâches d'agent, configurés explicitement par variables d'environnement. |

### Outils utilisés

YI Studio privilégie le traitement local : `whisper.cpp` transcrit les rushes, FFmpeg traite et exporte les médias, et le moteur Motion DOM
(HTML/CSS/JS avec Playwright et Chromium) compose les éléments visuels. RapidOCR et `rea-video` servent respectivement à l'OCR et à
l'analyse des vidéos de référence ; l'installateur prépare ces composants.

Motion DOM et FFmpeg sont disponibles et testés. Remotion et HyperFrames ont été rendus sur le poste de développement, mais restent des
candidats non intégrés et non validés sur d'autres postes. Blender et three.js ne sont requis que lorsqu'une vidéo déclare ces extensions.
Un outil clé manquant bloque l'étape concernée au lieu de produire un résultat dégradé.

Commandes utiles pour préparer et diagnostiquer le poste :

```powershell
# Installe les composants gérés par YI Studio
python bin\yi installer

# Affiche les composants requis qui manquent, sans rien installer
python bin\yi installer --verifier

# Indique les moteurs de composition détectés sur ce poste
python bin\yi runtime etat

# Vérifie que le moteur Motion DOM et son navigateur peuvent démarrer
python bin\yi motion verifier
```

Les versions, licences, emplacements d'installation et conditions de portabilité sont détaillés dans [`docs/OUTILS.md`](docs/OUTILS.md) ;
le catalogue complet des commandes est dans [`docs/COMMANDES.md`](docs/COMMANDES.md), et le parcours d'installation pas à pas dans
[`INSTALLATION.md`](INSTALLATION.md).

### Flux de production

<p align="center">
  <strong>Rushes</strong> → <strong>Analyse</strong> → <strong>Montage</strong><br>
  <strong>Contrôles</strong> → <strong>Revue humaine</strong> → <strong>Export validé</strong> (9:16 / 16:9)
</p>

1. **Préparer le projet.** `yi` lit et met à jour l'état du dossier vidéo.
2. **Analyser la prise.** La transcription locale avec whisper.cpp et les outils de dérush aident à repérer les mots et les passages à revoir. Les décisions éditoriales restent vérifiables.
3. **Décrire le montage.** `scenes.json` porte les scènes et éléments ; les cartes dans `etat.json` et `reponses/` consignent les décisions humaines.
4. **Assembler et rendre.** L'assembleur prépare les pistes et éléments. Le sélecteur de runtime tient compte des besoins de la scène et des moteurs réellement disponibles/testés ; il ne doit pas masquer un moteur manquant par un repli dégradé.
5. **Contrôler et revoir.** Les contrôles techniques mesurent le rendu ; la régie permet une revue au timecode. Un contrôle automatique ne remplace pas l'approbation créative.
6. **Exporter.** Le workflow peut produire des formats 9:16 et 16:9. L'approbation humaine reste le passage obligé avant livraison ou publication.

### Contrats et organisation des projets vidéo

Un dossier de travail suit un contrat versionné, pas une suite de fichiers improvisés :

- `projet.json` décrit le projet.
- `etat.json` et `reponses/` suivent les étapes et les décisions/cartes.
- `mots.json` peut contenir la transcription mot par mot.
- `scenes.json` décrit le plan de montage, les temps, les formats, les sons et les éléments.
- `realisation.json` peut contenir des choix de réalisation associés.
- Les étapes et versions conservent leurs sorties afin de faciliter la reprise et la revue.

Les structures détaillées et leurs règles sont dans [`docs/CONTRAT.md`](docs/CONTRAT.md).

## Contrôles qualité et revue humaine

Le projet sépare la validation mesurable de la décision créative :

- **Technique :** présence et propriétés du fichier, format, codec, dimensions, fréquence d'images, durée et pistes.
- **Audio :** synchronisation, sonie, crêtes, écrêtage et coupures.
- **Visuel :** noirs, gels, flashs, débordements, lisibilité et zones de sécurité.
- **Créatif :** rythme, cohérence, fidélité à la référence et pertinence des choix ; ces points nécessitent une revue humaine.

La régie locale réunit le lecteur, le transcript et les retours au timecode. Le créateur peut valider une version ou la retourner pour retouche, distinguer un retour sur cette vidéo d'un retour sur le style, puis confirmer l'envoi. La revue est ainsi une étape de décision du workflow, pas seulement un lecteur vidéo. Un contrôle automatique réussi ne signifie pas que le montage est approuvé.

<a id="installation"></a>
## Installation

**Plateforme documentée :** Windows 11 avec PowerShell. Prérequis : Python 3.11 ou plus, Node.js, Git, `ffmpeg` et `ffprobe` accessibles depuis le `PATH`.

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

L'installateur prépare les outils gérés par le projet. Le résumé des outils ci-dessus donne leurs rôles et statuts ; pour les versions et
les étapes d'installation, consulte [`docs/OUTILS.md`](docs/OUTILS.md) et [`INSTALLATION.md`](INSTALLATION.md). Les temps d'installation
dépendent du poste et des modèles nécessaires.

## Démarrage rapide

Depuis la racine du dépôt, quelques commandes courantes :

```powershell
# Crée un dossier de travail pour une nouvelle vidéo
python bin\yi creer .\travail\demo --titre "Démo" --chaine "ma-chaine"

# Affiche les étapes et décisions encore ouvertes dans le projet
python bin\yi etat .\travail\demo

# Transcrit et analyse le rush placé dans le dossier du projet
python bin\yi derush analyser .\travail\demo rushes/prise.mp4

# Affiche les formats de montage disponibles ; choisis un identifiant affiché
python bin\yi monter formats

# Prépare un premier plan de montage à partir du dérush
python bin\yi monter plan .\travail\demo --format <id-format>

# Vérifie le plan avant de lancer le rendu
python bin\yi monter valider .\travail\demo

# Assemble les scènes et rend un aperçu
python bin\yi monter assembler .\travail\demo

# Mesure le rendu et vérifie les critères techniques
python bin\yi monter controler .\travail\demo

# Ouvre la régie locale pour prévisualiser et laisser des retours
python bin\yi regie .\travail\demo
```

Ce parcours donne l'ordre général, mais n'est pas entièrement automatique : place d'abord le rush dans `rushes/`, puis réponds aux cartes
de décision et valide les étapes quand la CLI ou la régie le demande. `<id-format>` doit être un identifiant affiché par `monter formats`.
`monter controler` vérifie les conditions d'accès à la revue ; `regie` démarre le serveur local et ouvre la page de revue.
Pour voir toutes les options d'une commande, utilise `python bin\yi <commande> --help`. Les parcours détaillés sont dans
[`docs/COMMANDES.md`](docs/COMMANDES.md).

Dans la régie, le créateur peut prévisualiser le rendu, naviguer dans le transcript et associer des retours à un timecode. Les retours sont confirmés avant leur envoi. Le serveur est conçu pour rester local ; ne l'expose pas sur un réseau sans avoir vérifié les implications.

### Orchestrateur API (facultatif)

L'orchestrateur peut être lancé séparément :

```powershell
# Lance l'orchestrateur facultatif pour piloter les workflows par API
python yi_agent.py --travail machaine
```

Il accepte un mode gratuit ou payant configuré avec les variables prévues par le projet. Exemple de configuration fictive dans un `.env` local :

```dotenv
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=votre-modele:free
OPENROUTER_API_KEY=votre-cle
```

Choisis un seul mode et un seul fournisseur à la fois. Une requête vers un fournisseur externe peut transmettre le contenu nécessaire à cette requête : n'envoie aucun média, texte ou renseignement sensible sans autorisation explicite. Ne mets jamais de clé réelle dans le dépôt.

## Vérification et tests

Les tests disponibles comprennent des tests Python et des parcours de navigateur. Depuis la racine :

```powershell
# Exécute les tests unitaires Python
python -m unittest discover -s tests

# Exécute le parcours de test de la régie dans un navigateur
node --test tests/test_regie_navigateur.cjs
```

Le second parcours nécessite les outils de navigateur et dépendances correspondants. Lance les tests sur le poste concerné avant d'affirmer
qu'ils passent : les résultats peuvent varier selon les runtimes installés et la machine.

Pour inspecter les runtimes :

```powershell
# Affiche les moteurs détectés et leur état sur le poste
python bin\yi runtime etat

# Demande un moteur adapté aux capacités nécessaires
python bin\yi runtime choisir --besoins module_dom,sous_titres_mots
```

## État, limites et feuille de route

- **Présent dans le dépôt :** pack de workflows, commande Python `yi`, contrat de dossier vidéo, transcription/dérush, assemblage, contrôles et régie locale.
- **Rendu :** le moteur motion DOM du studio et FFmpeg sont disponibles et testés. Des kits de démonstration Remotion et HyperFrames ont été rendus, mais ces moteurs ne sont pas branchés au sélecteur de runtime et ne sont pas vérifiés sur d'autres postes.
- **Limite importante :** un cycle réel ne démontre pas encore tout le motion design avancé (interfaces animées, inserts et compositions élaborées). Ne pas confondre sous-titres et preuve de ce niveau de production.
- **À construire ou à prouver :** plusieurs capacités figurant dans la vision et la roadmap, notamment des adaptateurs d'images/veille et un cycle réel avec motion design avancé.

Dans la documentation, **détecté** signifie qu'un outil a été repéré, **disponible** qu'il peut être appelé sur le poste, **testé** qu'un cas concret a été exécuté, et **opérationnel** que sa qualité et sa stabilité conviennent au cas d'usage. La présence d'un outil ne prouve pas les statuts suivants.

L'état détaillé et les priorités évoluent : voir [`docs/ETAT_ET_ROADMAP.md`](docs/ETAT_ET_ROADMAP.md), [`docs/VISION.md`](docs/VISION.md) et [`docs/REGISTRE_CAPACITES.md`](docs/REGISTRE_CAPACITES.md).

## Confidentialité et principes de production

- **Local d'abord :** l'objectif est de traiter les médias sur le poste local. Une intégration ou un appel externe n'est pas automatiquement sans risque.
- **Consentement avant transfert :** demander une autorisation explicite avant d'envoyer des médias, données personnelles ou contenus de projet à un service externe, et vérifier les coûts et règles du fournisseur.
- **Secrets :** garder les clés dans un `.env` local ignoré par Git ; utiliser `.env.example` comme modèle sans valeur réelle.
- **Validation humaine :** les décisions éditoriales, créatives, l'export final et toute publication restent sous le contrôle du créateur.
- **Sources et licences :** attribuer les ressources utilisées et vérifier les licences des composants tiers dans [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Carte du dépôt

```text
bin/yi                 Point d'entrée CLI
yi/                    Noyau du studio : dérush, montage, rendu, régie, runtimes
yi_agent.py            Orchestrateur API facultatif
skills/                Workflows de production et fiches de style
agents/                Rôles spécialisés du pack
tests/                 Tests unitaires et tests navigateur
docs/                  Vision, architecture, contrats, outils, état et références
cycle_reel/            Exemple de cycle vidéo versionné
```

## Documentation et contribution

| Document | Ce qu'on y trouve |
|---|---|
| [Vision et principes](docs/VISION.md) | Objectifs du studio, périmètre et principes de production. |
| [Commandes CLI](docs/COMMANDES.md) | Parcours courants, groupes de commandes et précautions d'usage. |
| [Architecture](docs/ARCHITECTURE.md) · [contrat vidéo](docs/CONTRAT.md) | Organisation du dépôt, flux de production et structure des dossiers vidéo. |
| [Installation](INSTALLATION.md) · [outils et portabilité](docs/OUTILS.md) | Mise en route, dépendances, versions, licences et vérification sur un autre poste. |
| [État et feuille de route](docs/ETAT_ET_ROADMAP.md) · [registre des capacités](docs/REGISTRE_CAPACITES.md) | Capacités vérifiées, limites, candidats et priorités à construire. |
| [Consignes pour agents et contributeurs](AGENTS.md) | Règles de travail, critères d'intégration et gouvernance du dépôt. |
| [Attribution et licences tierces](THIRD_PARTY.md) | Provenance, réutilisations et licences des composants tiers. |

Avant de modifier le projet, lis [`AGENTS.md`](AGENTS.md), puis les documents qui correspondent au changement. Garde les capacités réellement vérifiées distinctes des candidats et de la feuille de route ; mets à jour la documentation et les tests associés à toute évolution.
