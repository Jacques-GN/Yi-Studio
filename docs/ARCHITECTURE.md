# Architecture du dépôt

Carte courte pour un agent qui reprend le projet sans l'historique. Le contrat des fichiers est dans `docs/CONTRAT.md` ;
les outils dans `docs/OUTILS.md` ; les références de style dans `docs/REFERENCES.md`.

## Dossiers

```
bin/yi               point d'entrée de la commande `yi`
yi/                  le code du studio (bibliothèque standard seulement)
  derush/            analyse de la prise : silences, hésitations, mots, passages
  montage/           scènes, réalisation, assembleur, équilibre, ateliers
  rendu/             moteur de motion DOM et rendu ffmpeg
  regie_statique/    l'écran de revue (HTML/CSS/JS servis en local)
  pilote/            l'orchestrateur (yi_agent.py, pont `short`/`page`)
  visage/            cadrage et suivi de visage
skills/              le pack : demarrer, derush, ecrire, monter, emballer, miniatures, finir, diffuser
  monter/bibliotheque/  fiches de style des vidéos de référence (versionnées)
tests/               tests Python et parcours Playwright
docs/                CONTRAT.md, ARCHITECTURE.md, OUTILS.md, REFERENCES.md
cycle_reel/          la vraie prise du créateur et ses versions (médias commités)
references/          dépôts et vidéos de référence, runtime (hors git)
test_video/          essais de synthèse (hors git)
```

## Le flux d'une vidéo

```
rush  →  dérush  →  scènes  →  montage  →  motion  →  revue  →  export 9:16 / 16:9
         (mots)     (scenes.json) (assembleur)  (motion_dom)  (régie)
```

1. **Dérush** : whisper.cpp transcrit, `yi derush` coupe silences, hésitations, répétitions.
2. **Scènes** : `scenes.json` décrit les plans, les textes, les éléments visuels.
3. **Montage** : `yi monter assembler` place caméra, inserts, calques, textes et motion sur les pistes V1–V5 / A1–A3.
4. **Motion** : chaque habillage est un module HTML/CSS/JS (`yi/rendu/motion_dom`) rendu image par image par Chromium, avec
   des sons calés sur la pose des éléments.
5. **Revue** : `yi regie <dossier>` sert la page de revue sur `127.0.0.1` ; le créateur commente au timecode, envoie après
   double confirmation, et l'assistant reçoit les retours dans sa session OpenCode.
6. **Export** : 9:16 et 16:9, master contrôlé (format, durée, synchro, LUFS, noirs/gels).

## Fichiers de contrat

- `etat.json` + `reponses/` : les cartes (décisions humaines), une seule réponse par carte ;
- `scenes.json` : le découpage et les éléments ;
- `realisation.json` : zooms, burns, références de style par passage ;
- `skills/monter/bibliotheque/<id>/fiche.json` : la fiche de style d'une référence.

## Commandes utiles

```powershell
python bin\yi etat <dossier>                 # où en est la vidéo
python bin\yi derush analyser <dossier>      # transcription et découpe
python bin\yi monter assembler <dossier>     # rendu du montage
python bin\yi regie <dossier> --port 8766    # revue dans le navigateur
python bin\yi reference analyser <vidéo>     # fiche de style d'une référence
```

## Règles d'architecture

- Une seule source de vérité par information (voir `AGENTS.md` §11).
- Le code `yi/` reste sans dépendance Python ajoutée sans accord ; le lourd vit dans le runtime local.
- Un outil clé manquant arrête le travail (code 5) ; jamais de repli dégradé (`AGENTS.md` §13).
- Les rendus sont cachés par empreinte : ne pas optimiser le Python, le temps est dans ffmpeg et Chromium.
