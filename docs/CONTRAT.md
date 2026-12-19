# Contrat du dossier vidéo — YI Studio (version 1)

Ce document décrit **exactement** les formats attendus par le code du noyau `yi/` (Python, stdlib + ffmpeg/onnxruntime).
Il est reconstitué depuis les validateurs (`yi/contrat.py`, `yi/montage/scenes.py`, `yi/montage/realisation.py`,
`yi/transcription.py`, `yi/idees.py`, `yi/projet.py`, `yi/cartes.py`) et ne contient aucune invention.

> **Règle** : chaque fonction lève `ContratInvalide` au premier défaut ; rien n'est réparé en silence.

---

## 1. Arborescence d'un dossier vidéo

```
<dossier-video>/
├─ projet.json              # identité de la vidéo (contrat, type, titre, chaîne, créé)
├─ etat.json                # étapes, cartes, version de contrat
├─ journal.jsonl            # lignes {quand, type, …}
├─ reponses/
│  ├─ <carte-id>.json       # réponse finale (écriture atomique, création exclusive)
│  └─ brouillons/
│     └─ <carte-id>.json    # travail en cours (tri, lecture), pas une réponse
├─ etapes/
│  ├─ derush/
│  │  └─ v<N>/
│  │     ├─ voix.wav         # piste audio mono 48 kHz (dérush)
│  │     ├─ mots.json        # transcription mot par mot
│  │     ├─ plan.json        # plan de dérush (coupes, jointures, retraits)
│  │     └─ retraits.json    # retraits proposés (répétitions, silences, faux départs)
│  ├─ monter/
│  │  └─ v<N>/
│  │     ├─ scenes.json      # plan de montage (seul fichier écrit par l'assistant)
│  │     ├─ realisation.json # facultatif : parties, zooms, burns, gestes, références
│  │     ├─ timeline.json    # clips posés (écrit par l'assembleur)
│  │     ├─ rapport.json     # alertes du rendu
│  │     ├─ apercu.mp4       # aperçu 720p (ou final.mp4 avec --final)
│  │     └─ variantes/       # propositions A/B/C pour la revue
│  └─ …                      # autres étapes (emballer, ecrire, diffuser, …)
└─ idee.md                   # note d'origine (écrite au lancement depuis idees.json)
```

- Écriture **atomique** : fichier temporaire `.part` dans le même dossier, puis `os.replace` (Windows : réessaie 1 s sur `PermissionError`).
- **Verrou** : `.yi.lock` (exclusif, 10 s max) pour `etat.json` ; `.idees.lock` pour `idees.json`.
- Passages : `etapes/<etape>/v<N>/` où `N` incrémente à chaque `nouvelle_version` (démarre à 1).

---

## 2. `projet.json`

```json
{
  "contrat": 1,
  "type": "video",              // "video" | "shorts" | "pub"
  "titre": "Mon sujet",
  "chaine": "maslug",           // identifiant minuscules/chiffres/-/_
  "cree": "2026-11-27T10:00:00Z"
}
```

- `contrat` : version du contrat (entier, actuellement `1`, lu depuis `yi.CONTRAT`).
- `chaine` : slug, 80 caractères max, commence par lettre/chiffre minuscule.

---

## 3. `etat.json`

```json
{
  "contrat": 1,
  "maj": "2026-11-27T10:30:00Z",
  "etapes": {
    "derush":   {"statut": "fait", "version": 1, "message": "", "methode": "v1"},
    "monter":   {"statut": "en_cours", "version": 3, "message": "", "methode": "v2"}
  },
  "cartes": [
    {
      "id": "monter-v3-revue",
      "etape": "monter",
      "question": "Choisis les passages à habiller",
      "options": [{"valeur": "A", "libelle": "Version A"}, {"valeur": "B", "libelle": "Version B"}],
      "libre": false,
      "montre": ["etapes/monter/v3/apercu.mp4"],
      "statut": "ouverte",
      "creee": "2026-11-27T10:30:00Z",
      "type": "revue",
      "recommande": "A",
      "revue": { … },
      "sujet": "monter-revue"
    }
  ]
}
```

### 3.1 Statuts d'étape
`"a_venir" | "en_cours" | "a_toi" | "fait" | "erreur"`

### 3.2 Cartes — structure commune
| Champ | Type | Requis | Description |
|---|---|---|---|
| `id` | str | oui | identifiant unique (minuscules/chiffres/-/_, 80 car.) |
| `etape` | str | oui | nom de l'étape |
| `question` | str | oui | texte affiché au créateur |
| `options` | list[{valeur, libelle, montre?, detail?}] | oui | au moins une |
| `libre` | bool | non | note libre autorisée (défaut `false`) |
| `montre` | list[str] | non | fichiers à afficher (chemins relatifs) |
| `statut` | str | oui | `"ouverte" | "repondue" | "remplacee" | "retiree"` |
| `creee` | str | oui | ISO 8601 UTC |
| `type` | str | non | `"choix" | "revue" | "storyboard" | "tri" | "visuel"` (défaut `"choix"`) |
| `recommande` | str | non | valeur d'option recommandée |
| `sujet` | str | non | sujet logique (v1.2) ; une carte ouverte par étape+sujet |
| `remplacee_par` | str | non | si `statut == "remplacee"` |
| `fermee` | str | non | horodatage si fermée sans réponse |

### 3.3 Types de cartes et sections spécifiques

#### `type: "choix"` (défaut)
- `libre: true` → accepte un complément `lecture` (texte dicté par le créateur).
- Pas de section `revue`, `tri`, `visuel`.

#### `type: "revue"`
Section `revue` obligatoire (voir §3.4).

#### `type: "tri"`
Section `tri` obligatoire (voir §3.5). `libre` doit être `true`.

#### `type: "visuel"`
Section `visuel` obligatoire (voir §3.6).

#### `type: "storyboard"`
Obsolète (22/10/2026), conservé pour lecture seulement.

### 3.4 Section `revue` (carte de type `revue`)

```json
{
  "video": "etapes/monter/v3/apercu.mp4",
  "transcription": "etapes/derush/v1/mots.json",
  "affiche": "etapes/monter/v3/planche.jpg",
  "format": "16:9",
  "duree_s": 42.5,
  "scenes": [{"t_s": 0.0, "libelle": "Accroche"}, {"t_s": 6.2, "libelle": "Promesse"}],
  "passages": [
    {
      "id": "p01",
      "t_s": 0.4,
      "fin_s": 6.0,
      "libelle": "Premier chiffre",
      "options": [
        {"lettre": "A", "libelle": "Chiffre animé", "image": "medias/chiffre-a.png"},
        {"lettre": "B", "libelle": "Capture d'écran", "image": "medias/capture-b.png"}
      ],
      "recommande": "A",
      "multiple": false
    }
  ],
  "avis": [{"id": "q1", "t_s": 10.0, "question": "Le rythme est-il bon ?"}],
  "retours": [
    {"id": "r1", "t_s": 5.2, "type": "commentaire", "note": "Trop lent ici", "statut": "ouvert"}
  ],
  "sources": [
    {"video": "rushes/cam1.mp4", "debut_s": 0, "duree_s": 42.5, "son": "rushes/cam1.wav", "depart_son_s": 0}
  ],
  "retraits": [
    {"id": "rt1", "t_s": 12.0, "fin_s": 14.5, "texte": "Répétition", "confiance": "sure", "type": "repetition"}
  ],
  "portees": [{"cle": "video", "libelle": "Cette vidéo"}, {"cle": "style", "libelle": "Le style"}],
  "valider": "valider",
  "envoyer": "reprendre"
}
```

Champs détaillés : voir `yi/contrat.py:valider_revue`.

La revue est servie par **`yi regie <dossier>`** (`yi/regie.py`, page `yi/regie_statique/`), sur `127.0.0.1` seulement :
contrôle de `Host` (boucle locale + port) et d'`Origin`, aucun en-tête CORS, médias servis par chemin relatif validé
avec plages HTTP (`Range`), types limités à la vidéo, l'image et le son. `GET /api/revue` donne la carte, les mots du
transcript (`t`, `fin`, `texte`), `ouverture_s` (décalage aperçu/voix) et la réponse éventuelle ; `POST /api/repondre`
appelle `cartes.repondre` avec `source: "regie"`, donc une seule réponse possible (409 ensuite). Après une deuxième
confirmation dans la page, la route transmet aussi le détail à la session OpenCode (`OPENCODE_SESSION_ID` ou
`YI_OPENCODE_SESSION`) et renvoie `notification: {envoye, raison?}` à côté de `reponse` ; un échec de notification
n'annule jamais la réponse écrite. Le brouillon de la
revue reste dans le navigateur (`localStorage`) ; seules les images de référence déposées sont écrites avant la
décision, comme médias de travail sous `medias/revue/<carte>/`. `POST /api/image?carte=…` accepte PNG/JPEG/WebP de
10 Mo au plus, vérifie la signature des octets et choisit le nom. `GET /api/onde?version=…` renvoie les niveaux RMS
réels du mix (`{duree_s, niveaux}`, `yi/onde.py`, cache mémoire). `GET /api/evenements?version=…` est un flux SSE de
300 s qui signale les changements de réponse, plan, rendu, rapport ou versions, sans pousser de donnée sensible.

La page est celle du wireframe du créateur (`wirefram.html`, suivi par git) ; Tailwind et les polices sont servis
depuis `yi/regie_statique/tiers/` par `/statique/<chemin>` (borné à ce dossier), donc la revue marche hors ligne. Le
front est découpé en modules ES sous `/statique/js/` (`revue`, `etat`, `api`, `lecteur`, `timeline`, `transcript`,
`feedback`, `sidebar`, `format`, `toast`, `dessin`, `options`, `fichiers`, `evenements`). La page est responsive : les
trois zones s'empilent sous `lg` (mobile et tablette), avec défilement de la page ; à partir de `lg`, elles retrouvent
les trois colonnes à hauteur fixe. Le suivi du transcript ne défile que dans son encadré, jamais la page. Le zoom
partage sa fenêtre entre MOTION, SUBS, onde, playhead et scrub. Draw enregistre des traits normalisés `[0..1]` et une
zone en pourcentages ; Options produit des commentaires ciblés pour la version suivante, sans réécrire `scenes.json`.
`GET /api/revue?version=v1` sert une version déjà revue (lecture seule si elle a une réponse) ; la réponse ne contient
que des versions ayant un `apercu.mp4` et leur carte `revue`, avec leur `valeur` de réponse (`valider` / `retoucher` /
absente). Le contexte (`transcription`, `scenes`, `format`, `duree_s`, `cadre` `{largeur, hauteur}`, `nom_format`,
`elements`, `motion`, `sous_titres` et `son`) est recalculé au chargement (`montage.revue.contexte`), même pour une
carte posée avant ces champs. `motion` regroupe les éléments qui ne sont pas des sous-titres (motion design, images,
cartons…) ; `sous_titres` reprend les éléments `texte` marqués `sous_titre: true`, avec le `texte` de leur scène. Un
clic sur un bloc de la piste SUBS préremplit une correction manuelle, envoyée comme un retour `type: "sous_titre"` :
`note` est le nouveau texte, `citation` l'ancien, `t_s`/`fin_s` les bornes du sous-titre.

### 3.5 Section `tri` (carte de type `tri`)

```json
{
  "elements": [
    {
      "id": "elem-1",
      "titre": "Capture 1",
      "media": "medias/cap1.png",
      "affiche": "medias/cap1-thumb.png",
      "depart_s": 12.3,
      "texte": "Description",
      "badges": ["choix"]
    }
  ],
  "explication": "Choisis les images à garder",
  "fini": "fini"
}
```

Réponse attendue : `elements` = `{id: {statut: "garder"|"retirer", note: "..."}}`.

### 3.6 Section `visuel` (carte de type `visuel`)

```json
{
  "choix": {"accent": "#E85D04", "fond": "f1", "polices": "p2"},
  "fonds": [{"id": "f1", "nom": "Noir"}, {"id": "f2", "nom": "Blanc"}],
  "polices": [{"id": "p1", "nom": "Inter"}, {"id": "p2", "nom": "Nunito"}],
  "accents": ["#E85D04", "#00A8E8", "#FFFFFF"]
}
```

Réponse attendue : `visuel` = `{accent, fond, polices}` parmi les options proposées.

---

## 4. `reponses/<carte-id>.json`

```json
{
  "carte": "monter-v3-revue",
  "valeur": "A",
  "texte": "",
  "source": "chat",                    // "chat" | "regie"
  "quand": "2026-11-27T10:35:00Z",
  "retours": [{"id": "r-new", "t_s": 8.1, "type": "coupe", "fin_s": 9.5, "note": "Couper ici", "portee": "video"}],
  "passages": {"p01": "A"},
  "avis": {"q1": "oui"},
  "resolus": ["r1"],
  "retraits": {"rt1": {"statut": "garder", "note": "Oui, c'est une répétition"}}
}
```

- Écriture **exclusive** (`os.link` + `FileExistsError` → déjà répondue).
- Compléments autorisés selon `type` de la carte : `retours`, `passages`, `avis`, `resolus`, `retraits` (revue) ; `elements` (tri) ; `lecture` (choix libre) ; `visuel` (visuel).

---

## 5. `mots.json` (transcription mot par mot)

```json
{
  "duration_seconds": 42.5,
  "language_code": "fr",
  "text": "En un mois j'ai lancé deux podcasts",
  "service": "whisper",
  "empreinte": "sha256…",
  "words": [
    {"text": "En", "start": 0.12, "end": 0.28, "type": "word", "speaker_id": 0},
    {"text": "un", "start": 0.28, "end": 0.41, "type": "word", "speaker_id": 0},
    {"text": " ", "start": 0.41, "end": 0.43, "type": "spacing", "speaker_id": 0}
  ]
}
```

- `type` : `"word" | "spacing" | "audio_event"`.
- `speaker_id` : entier (diarization optionnelle).
- `empreinte` : SHA-256 de l'audio + réglages ; évite de refaire la même transcription.
- Services : `whisper` (local, whisper.cpp), `elevenlabs`, `replicate`, `auto` (clé dispo → elevenlabs/replicate, sinon whisper).

---

## 6. `scenes.json` (plan de montage)

Fichier unique écrit par l'assistant ; lu par l'assembleur, le validateur, la revue, l'export.

```json
{
  "contrat_scenes": 1,
  "format": "face-camera-demos",
  "derush": "etapes/derush/v1",
  "ips": 30,
  "largeur": 1920,
  "hauteur": 1080,
  "motion": "etapes/monter/motion",
  "camera": {
    "punch_in": true,
    "angles": {
      "invite": {"fichier": "rushes/invite.mp4", "decalage": 0.0, "nom": "Lou"}
    },
    "angle_defaut": "invite",
    "disposition": "plein"
  },
  "scenes": [
    {
      "id": "s01-accroche",
      "debut": 0,
      "fin": 6.2,
      "fonction": "accroche",
      "intention": "Le spectateur comprend l'enjeu",
      "camera": "visible",
      "plages_a_couvrir": [[1.2, 2.0]],
      "passages": [
        {
          "id": "p01",
          "debut": 0.4,
          "fin": 6.0,
          "intention": "Montrer le premier chiffre",
          "decision": "habiller",
          "raison": "Chiffre clé à animer",
          "references": ["ref-123"],
          "propositions": {"a": "e-p01-a", "b": "e-p01-b", "c": "e-p01-c"},
          "choisie": "a"
        }
      ]
    }
  ],
  "elements": [
    {
      "id": "e-p01-a",
      "type": "motion",
      "debut": {"mot": "Trois", "n": 0, "fin": false, "decalage": -0.1},
      "fin": 6.0,
      "scene": "s01-accroche",
      "passage": "p01",
      "proposition": "a",
      "raccord": "glisse",
      "module": "p01-a"
    },
    {
      "id": "e-cap-1",
      "type": "insert",
      "debut": 10.0,
      "fin": 15.0,
      "scene": "s02",
      "fichier": "medias/capture.png",
      "entree": 0.0,
      "vitesse": 1.0,
      "zoom": [1.0, 1.0],
      "marge": 0.06,
      "surligne": "le texte exact cité",
      "raccord": "glisse"
    }
  ],
  "son": [
    {"id": "m1", "type": "musique", "fichier": "medias/musiques/neon.mp3", "debut": 0, "fin": 42.0, "entree": 0.0, "gain_db": -20, "fondu_entree": 0.5, "fondu_sortie": 1.5}
  ],
  "ouverture": {"fichier": "etapes/monter/intro/versions/A/APERCU-A-720.mp4", "intention": "Teaser"},
  "voix": {"nivellement": true, "gains_db": {"invite": 2.0}}
}
```

### 6.1 Temps
Un **nombre** (secondes sur l'horloge de la sortie du dérush) **ou** un **mot de la voix** :
```json
{"mot": "virales", "n": 0, "fin": false, "decalage": -0.1}
```
- `n` : n-ième occurrence après le début de la scène (ou de la vidéo).
- `fin` : `true` → fin du mot, `false` → début.
- `decalage` : secondes (peut être négatif).

### 6.2 Types d'éléments
| Type | Description | Champs clés |
|---|---|---|
| `insert` | média opaque plein cadre (vidéo/image) | `fichier`, `entree`, `vitesse`, `zoom`, `marge`, `surligne` |
| `calque` | média transparent posé sur l'image | `fichier`, `entree`, `vitesse`, `zoom` |
| `motion` | module du moteur DOM (`modules/<module>.js`) | `module` |
| `texte` | phrase centrée en bas, mot à mot sur la voix | `texte`, `accent` (liste de mots), `mots`, `sous_titre`, `entree`, `mots_par_groupe`, `son_entree` |
| `carton` | phrase centrée seule sur noir | `texte`, `accent` |
| `vignette` | angle caméra en vignette (haut-droite) | `angle` |
| `plan` | angle caméra plein cadre (multicaméra) | `angle` |

Champs d'un élément `texte` (sous-titres) :
- `mots: "exacts"` : ne prendre que les mots **commencés** dans `[debut, fin[`, sans la marge de 0,3 s, et ne pas
  resserrer l'élément sur ses mots. À utiliser quand `debut`/`fin` sont déjà des bornes exactes (sous-titres calés sur
  les scènes) : deux éléments qui se suivent ne se chevauchent alors jamais, donc pas de doublon à la frontière.
- `sous_titre: true` : police de **texte** de l'identité (sans empattement, lisible en petit) au lieu de la police de
  titre. Un sous-titre se lit, un titre se regarde. Suit les fiches de style (`download-2`, `download-5`) : 3 mots par
  ligne au plus (2 à 3 après répartition), placé plus haut (`POSITION_SOUS_TITRE_PART = 0,76` contre 0,833 pour un
  texte), entrée franche (`hard in`) par défaut.
- `entree` (texte, carton) : `"monte"` (défaut hors sous-titre), `"franche"` (hard in), `"machine"` (type-on, lettre à
  lettre). Un sous-titre prend `"franche"` par défaut.
- `mots_par_groupe` (texte, carton) : mots par ligne, de 1 à 6 (défaut : 3 pour un sous-titre ou un carton, 4 sur la
  caméra).
- `son_entree: true` (texte, carton) : un souffle court (rôle `transition` de la palette, secondaire) au départ de
  chaque ligne.
- Sans `texte`, les mots affichés sont ceux de la voix sur l'intervalle ; avec `texte`, c'est le texte écrit qui prime.

### 6.3 Raccords (champ facultatif `raccord`)
`"glisse" | "zoom" | "continuite" | "burn"` — s'applique aux éléments visuels (`insert`, `calque`, `motion`, `texte`, `carton`).
Durée : `[montage] raccord_s` (réglages). Sans `raccord` : `glisse` par défaut.

### 6.4 Formats
Définis dans `skills/monter/formats/` : `face-camera-demos`, `documentaire-enquete`. Le format 9:16 (`vertical-short`) est à ajouter (mission 8).

### 6.5 Sons
`type: "musique" | "bruitage"` ; `gain_db`, `fondu_entree`, `fondu_sortie` en secondes.

---

## 7. `realisation.json` (facultatif, à côté de `scenes.json`)

```json
{
  "parties": [
    {"id": "P1", "titre": "Accroche et promesse", "debut_s": 0.0, "fin_s": 64.75, "musique": "medias/musiques/neon.mp3", "gain_db": -26, "densite": "tres-dense"}
  ],
  "passages": [
    {
      "id": "p001", "debut_s": 0.0, "fin_s": 2.03, "texte": "En un mois, j'ai lancé deux podcasts.",
      "geste": "chiffre-choc",
      "atelier": "motion",
      "elements": ["e-p001"],
      "raison": "…",
      "reference": "SamouraiDansant-h369b5S5OhY-08942",
      "pourquoi_pas_reel": "…"
    }
  ],
  "zooms": [{"debut_s": 17.73, "fin_s": 20.05, "echelle": 1.1}],
  "burns": [64.75, 182.5],
  "commandes": {"motion": […], "labs": […], "preuves": […], "ecran": […]}
}
```

- `parties` : bornes de parties → burns de pellicule + musique.
- `passages` : geste + atelier (`motion|preuves|labs|ecran|pose`) + éléments de `scenes.json` + référence obligatoire pour `motion` / `labs`.
- `zooms` : zooms d'appui caméra (échelle 1.1 par défaut, max 1.5).
- `burns` : instants (secondes) pour les burns de pellicule aux bornes de partie.

---

## 8. `idees.json` (banque d'idées, racine du dossier de travail)

```json
{
  "version": 2,
  "note": "Banque d'idées…",
  "idees": [
    {
      "id": "mon-sujet-tech",
      "titre": "Mon sujet tech",
      "format": "video",
      "note": "Note du créateur",
      "objectif": "Expliquer X",
      "statut": "idee",
      "source": {"par": "yannis", "skill": "reperer", "pourquoi": "…", "lien": "https://…"},
      "creee": "2026-11-20",
      "dossier": "2026-11-27-mon-sujet-tech",
      "rang": 1
    }
  ]
}
```

- `statut` : `"suggestion" | "idee" | "prete" | "lancee" | "jetee"`.
- `rang` : 1 = prochaine à lancer ; seules les actives (`idee`, `prete`) ont un rang.
- `source.par` : `"yannis" | "assistant"`.
- Migration v1 → v2 automatique à la première écriture (ajoute `rang`, `source`, `version`).

---

## 9. `retours.json` (dans la section `revue` de la carte)

Chaque retour horodaté envoyé depuis l'écran de revue :

```json
{
  "id": "r-123",
  "t_s": 12.5,
  "type": "commentaire",      // "commentaire" | "coupe" | "dessin" | "sous_titre"
  "fin_s": 14.0,              // requis si type="coupe" ou présent (bornes du sous-titre corrigé)
  "note": "Couper le silence", // obligatoire pour "commentaire" et "sous_titre" (nouveau texte)
  "citation": "mot exact",     // pour "sous_titre" : le texte avant correction
  "fichier": "medias/revue/monter-v2-revue/ab12.png", // image jointe facultative, chemin relatif PNG/JPEG/WebP
  "portee": "video",          // ou "style"
  "seulement_ici": true,
  "propositions": 3,
  "traits": [[[0.1, 0.2], [0.3, 0.4]]],  // type="dessin" : points normalisés [0..1]
  "zone": {"x0": 10, "x1": 90, "y0": 20, "y1": 80}  // pourcentages
}
```

---

## 10. Règles transverses

| Règle | Description |
|---|---|
| **Identifiants** | `^[a-z0-9][a-z0-9_-]{0,79}$` (minuscules, chiffres, `-`, `_`). |
| **Chemins relatifs** | Jamais absolus, jamais `..`, relatifs au dossier vidéo. |
| **Verrous** | `.yi.lock` (10 s) pour `etat.json` ; `.idees.lock` pour `idees.json` ; Windows : réessaie 1 s sur `PermissionError`. |
| **Écriture atomique** | Fichier `.part` → `os.replace` (Windows : réessaie 1 s). |
| **Versions de contrat** | `projet.contrat`, `etat.contrat`, `scenes.contrat_scenes` : entiers. Un fichier v1 reste valide ; les champs facultatifs sont ignorés. |
| **Passages `v<N>`** | `etapes/<etape>/v<N>/` où `N` incrémente à chaque `nouvelle_version`. |
| **Journal** | `journal.jsonl` : lignes `{quand, type, …}` (projet, etape, carte, reponse, carte_remplacee, carte_retiree, cout). |
| **Couleurs** | `#RRGGBB` (6 hexadécimales). |
| **Devises** | 3 lettres majuscules (ISO 4217). |

---

## 11. Fichiers cités mais non encore documentés dans le code

| Fichier | Contenu attendu | Où il est lu |
|---|---|---|
| `plan.json` (dérush) | Coupes, jointures, retraits du dérush | `yi/derush/*` |
| `retraits.json` (dérush) | Retraits proposés (répétitions, silences) | `yi/derush/*` |
| `timeline.json` | Clips posés par l'assembleur (images entières) | `yi/montage/assembleur.py`, `xml_fcp7.py` |
| `rapport.json` | Alertes du rendu | `yi/montage/assembleur.py` |
| `palmier.json` | Projet Palmier Pro (macOS) | `yi/montage/palmier.py` |

---

## 12. Évolutions connues (champs facultatifs ajoutés après v1)

| Version | Date | Ajout |
|---|---|---|
| v1.1 | 31/10/2026 | `tri`, `visuel`, `revue` enrichie (passages A/B/C, avis, sources, retraits), `cout`, `lecture`, `ouvrage` |
| v1.2 | 08/11/2026 | `sujet` sur les cartes, `remplacee`/`retiree`, `remplacee_par`, `fermee`, `methode` sur les étapes |

Un lecteur v1 ignore les champs qu'il ne connaît pas ; un fichier v1 reste lisible par un lecteur v1.2.

---

## 13. Fiche de style d'une référence (`skills/monter/bibliotheque/`)

Une vidéo de référence analysée donne une fiche versionnée avec le pack :

```
skills/monter/bibliotheque/<id>/
  fiche.json    données structurées
  fiche.md      résumé lisible
```

`<id>` est stable (par exemple `download-2`). Ces fiches décrivent les vidéos de référence du pack. Elles ne remplacent
pas la bibliothèque de moments du créateur (`[montage] references`, `yi/montage/references.py`) que cite `reference` dans
`realisation.json` (lu par `yi/montage/realisation.py`, `reference_id` ; `yi/montage/equilibre.py` refuse un passage motion
sans référence). La fiche de style est lue par l'agent (`yi reference montrer <id>`) au moment d'écrire les modules de
motion.

`fiche.json` (version 1) :

| Champ | Contenu |
|---|---|
| `version` | `1` |
| `id` | identifiant stable de la référence |
| `source` | `fichier`, `sha256`, `duree_s`, `largeur`, `hauteur`, `ips`, `ratio` |
| `production` | `[{type, secondes, part}]` : `code_render`, `screen_capture`, `cg_3d`, `ai_video`, `footage` |
| `rythme` | `plans`, `coupes_par_minute`, `duree_mediane_s`, `plus_court_s`, `plus_long_s` |
| `plans` | `[{n, debut_s, fin_s, duree_s, transition}]` |
| `textes` | `lignes_sous_titre`, `mots_par_ligne_median` (lignes de 2 mots et plus), `lignes_d_un_mot`, `entrees` (hard in, type-on, fade, pop), `couleurs` |
| `son` | `bpm`, `coupes_sur_beat`, `effets`, `familles` (whoosh, clic, pop…), `effets_sur_texte` |
| `regles` | phrases courtes réutilisables par le monteur |

La fiche ne remplace pas `scenes.json` : elle **guide** le motion (gabarits de sous-titres, palette de sons, rythme) et ne
décrit jamais le contenu d'une vidéo du créateur. Une fiche se régénère à partir du `breakdown.json` de rea-video ; les
médias lourds restent dans le runtime local, jamais dans git.

---

*Document reconstitué depuis `yi/contrat.py`, `yi/projet.py`, `yi/cartes.py`, `yi/montage/scenes.py`, `yi/montage/realisation.py`, `yi/transcription.py`, `yi/idees.py`, `yi/reglages.py` — 27/11/2026 ; section 13 ajoutée le 17/12/2026.*