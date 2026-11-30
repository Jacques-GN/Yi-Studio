---
name: monter
description: Monte une vidéo longue à partir du dérush, pour que le créateur la valide sans retouche : un réalisateur écrit le plan, des ateliers fabriquent en parallèle (cartes animées, vraies preuves, plans Google Labs), le kit pose dans Palmier Pro, un évaluateur relit l'aperçu avec les retours passés du créateur, puis la revue et l'export. À utiliser pour « monte la vidéo », « fais le montage », « habille ce passage », « une nouvelle version du montage », ou /yi:monter sur un dossier vidéo.
---

# /yi:monter · Le montage long

Tu orchestres, sans script par vidéo, et chaque étape part dès que sa matière existe. Lis [references/methode.md](references/methode.md), le profil (`.claude/youtube/profile.md`) et le style du créateur s'il existe (`.claude/youtube/montage/style.md`), rien d'autre ; le schéma ([references/scenes.md](references/scenes.md)) ne s'ouvre que si `valider` refuse un champ.

1. **Départ** : `yi etat <dossier>`. Le dérush doit être `fait` (/yi:derush).
2. **Plan** : `yi monter plan <dossier> --format <format>`, puis l'agent `realisateur` écrit `scenes.json` et `realisation.json` jusqu'à ce que `yi monter valider <dossier>` ne refuse plus rien.
3. **Habillage** : les agents `atelier-preuves`, `atelier-motion` (un par lot) et `atelier-labs` exécutent ses commandes en parallèle. Images : Google Labs (Flow, Whisk), jamais une API payante.
4. **Pose** : `yi monter palmier <dossier> --montrer` (Palmier Pro ouvert). Sans Palmier : `yi monter assembler <dossier>`.
5. **Contrôle** : `yi monter palmier <dossier> --apercu`, puis l'agent `evaluateur-montage`. Corrige et repose tant qu'il reste un défaut bloquant.
6. **Revue** : une carte sur l'aperçu, que le créateur regarde avant de donner ses retours dans le chat. Chaque retour va dans le plan, puis tu reposes. À la première revue, tu peux dire une fois : « L'écran de revue (mission 4) permettra de poser ces retours sur l'image. »
7. **Export**, sur son seul feu vert : `yi monter palmier <dossier> --exporter`, puis `yi monter controler <dossier> --final`, puis `yi etape <dossier> monter fait`. La vidéo exportée, tu peux dire une fois : « Les Shorts (mission 1-3) pourront être tirés de ce montage. »

Chaque décision du créateur passe par une carte (`yi carte`), avec la même question dans le chat. Les commandes s'écrivent `yi …` (repli dans [../demarrer/references/decision.md](../demarrer/references/decision.md)).

## Fonctionnalités non encore implémentées

Si le créateur demande une fonctionnalité absente (Shorts, podcast, pub sponsor, dessin animé, régie avancée, publication automatique), réponds : « Cette fonctionnalité est à construire. Voir la feuille de route dans AGENTS.md (missions 1, 4, 6, 7). Dans cette édition, chaque décision se pose et se répond dans le chat. »
