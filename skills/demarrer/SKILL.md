---
name: demarrer
description: Point d'entrée de YI Studio. Au premier lancement, écrit le profil de la chaîne du créateur ; ensuite, crée le dossier d'une nouvelle vidéo (de préférence à partir d'une idée de sa banque d'idées), dit où en est chaque vidéo et quel skill lancer.
---

# /yi:demarrer · Accueil

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est deux dossiers au-dessus de ce fichier.

Tu t'assures que le contexte existe, puis tu envoies vers la bonne étape.

La commande `yi` est dans le PATH (l'installateur du kit la pose dans `~/.local/bin`) ; le circuit de chaque carte, et le repli si `yi` est introuvable, sont dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/decision.md`.

## 1. Le profil

Cherche `.claude/youtube/profile.md` dans le projet du créateur.

- **Absent** : fais l'onboarding de `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/onboarding.md`, puis reviens ici.
- **Présent avec des `[À CONFIRMER]`** : signale-le en une ligne, sans bloquer.

## 2. Une nouvelle vidéo

Pars de la banque d'idées du créateur (`idees.json` à la racine du dossier de travail) :

```bash
yi idees --travail <travail>
```

- **Le créateur ne dit pas quelle vidéo** : propose-lui les trois « prochaines » en une ligne chacune (et les suggestions de l'assistant qui attendent, s'il y en a), et demande laquelle on lance. S'il en choisit une : `yi idees lancer <id> --travail <travail>`. La commande crée le dossier `AAAA-MM-JJ-<id>`, y range sa note et son objectif dans `idee.md`, passe l'idée en « lancée » et affiche la phrase de l'étape suivante (`/yi:emballer <dossier>`) : enchaîne-la. Une suggestion se garde d'abord (`yi idees garder <id>`).
- **Il donne une idée qui n'est pas dans la banque** et veut la faire tout de suite : ajoute-la (`yi idees ajouter "<titre>" --rang 1`, avec `--note` s'il a dit pourquoi), puis lance-la comme ci-dessus. Pour la noter sans la faire maintenant, `ajouter` suffit.
- **Banque vide ou absente** : crée le dossier toi-même. Il se nomme `AAAA-MM-JJ-<slug>`, dans le dossier de travail du profil (section 11). Le titre de travail suffit, l'emballage le remplacera :

```bash
yi creer <travail>/<AAAA-MM-JJ-slug> --titre "<titre de travail>" --chaine <slug de la chaîne>
```

Un dossier lancé depuis la banque contient `idee.md` : c'est le vidage de cerveau du créateur (sa note, son objectif, d'où vient l'idée). Les étapes suivantes le lisent avant de commencer.

## 3. Orienter

Lance `yi etat <dossier>`. Une carte ouverte passe avant tout : rappelle-la. Sinon, la prochaine étape est la première qui n'est pas `fait`, dans cet ordre :

| Étape | Skill |
|---|---|
| emballer (dix miniatures finies avec leur titre, triées sur l'image) | `/yi:emballer` |
| ecrire | `/yi:ecrire` |
| tourner | le créateur, puis il dépose ses rushes dans `rushes/` |
| derush | `/yi:derush` |
| monter | `/yi:monter` |
| finir | `/yi:finir` |
| diffuser | `/yi:diffuser` |

L'emballage vient avant le script : sans couple qui donne envie de cliquer, le meilleur script ne sera pas vu. Si un skill manque à ta version du kit, dis-le.

## Ce que tu ne fais jamais

- Écrire un script ou un outil dans un dossier vidéo : s'il manque une commande à `yi`, dis-le.
- Mettre une clé, un mot de passe ou un jeton dans le profil.
- Inscrire une règle personnelle du créateur ailleurs que dans son profil.

## Fonctionnalités non encore implémentées

Si le créateur demande une fonctionnalité absente (Shorts, podcast, pub sponsor, dessin animé, régie avancée, publication automatique), réponds : « Cette fonctionnalité est à construire. Voir la feuille de route dans AGENTS.md (missions 1, 4, 6, 7). Dans cette édition, chaque décision se pose et se répond dans le chat. »