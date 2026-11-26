---
name: derush
description: Dérushe une vidéo parlée depuis ses rushes bruts, première étape de tout montage : retire silences, souffles, bruits, répétitions et faux départs, garde la meilleure prise, resserre les jointures jusqu'à zéro silence, puis mesure la voix livrée. À utiliser pour « dérushe », « retire les silences », « compacte ce rush », ou /yi:derush.
---

# /yi:derush · Dérush

`${CLAUDE_PLUGIN_ROOT}` vide (Codex) : le plugin est deux dossiers au-dessus de ce fichier.

Toutes les commandes passent par `yi`, que l'installateur du kit pose dans le PATH (`~/.local/bin/yi`) ; le repli si `yi` est introuvable est dans `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/decision.md`.

1. **Toujours depuis les rushes bruts**, jamais depuis un montage. Ils doivent être dans le dossier vidéo (`rushes/`). Ouvre Palmier Pro toi-même s'il est fermé (`open -a PalmierPro`), puis lance en arrière-plan `yi derush analyser <dossier> <rush>… [--script script/script.md]`.
   - **M5, dès que Palmier répond** (la méthode par défaut) : Palmier transcrit les rushes posés bout à bout. Sa transcription écrit les « euh », les mots doublés et les faux départs que whisper efface ; elle prend environ un crédit Palmier pour deux minutes de son, ou se fait sur l'ordinateur quand le compte n'en a plus. À l'application, Palmier coupe les retraits et tout ce qui n'est pas un mot (fragments, souffles, bruits), puis le kit ramène chaque morceau à zéro silence sur la forme d'onde et retire les respirations restées entre deux mots.
   - **M4, sans Palmier** : whisper.cpp sur ce Mac, gratuit, ou la clé ElevenLabs du créateur si elle est rangée (environ 0,004 $ la minute ; jamais refaite sur le même son). Code 5 : aucun service de transcription, l'étape passe en erreur avec le message ; dis au créateur de relancer l'installateur du kit, qui pose whisper.cpp.
   - Ne remplace jamais une étape par un script à toi : si une commande refuse ou manque, arrête-toi et dis-le.
2. **Juge les répétitions.** Lis `transcript.txt` et `candidats.json` du passage affiché, avec [references/editorial.md](references/editorial.md), puis écris `retraits.json` dans ce passage.
3. **Fais-les valider, sur la version déjà finie.** Le créateur ne juge jamais les retraits sur le rush brut et ses silences. Lance en arrière-plan `yi derush proposer <dossier>` : il fait d'abord la finition habituelle (silences, souffles, bruits, jointures resserrées à zéro silence) sans aucun retrait de mots, rend l'aperçu `apercu/apercu.mp4` (une à deux minutes la première fois, repris ensuite), puis pose la carte de revue et affiche son identifiant. Donne au créateur le chemin de cet aperçu pour qu'il l'écoute : il garde ou rejette chaque retrait (`r1`, `r2`… dans l'ordre de `propositions.md`, qui dit lesquels sont à écouter), avec une note s'il veut. Une nouvelle proposition remplace la carte précédente. Montre `propositions.md` dans le chat avec la même question, lance `yi attendre <dossier> <carte>` en arrière-plan et termine ton tour. Réponse dans le chat : `yi repondre <dossier> <carte> valider|retoucher --texte "…" [--rejeter r3 r7]`.
   - `valider` : les retraits rejetés (`"retraits": {"r3": {"statut": "rejeter"}}` dans la réponse) ne seront pas appliqués, sans rien corriger. Lis quand même les notes et les retours au timecode : s'ils demandent autre chose, dis-le au créateur.
   - `retoucher` : lis les retraits rejetés, les notes et les retours au timecode (temps de l'aperçu ; une `coupe` demande un retrait de plus), corrige `retraits.json` et repropose.
4. **Applique.** `yi derush appliquer <dossier>` en arrière-plan : il refait la même finition avec les retraits validés (les rejetés sont écartés et notés dans `decisions.json`).
5. **Passe la porte.** `yi derush controler <dossier>`. Porte fermée : lis `controle.json`, corrige `retraits.json` et reprends à l'étape 3, ou explique chaque cas au créateur par une carte (option `accepter`), puis `--accepter <compteur> --carte <id>`. Sorties : [references/sorties.md](references/sorties.md).
6. **Écoute la voix livrée en entier** avant de la montrer (`yi derush extrait` sur les jointures signalées si besoin), puis pose la carte de revue du dérush fini : le créateur l'écoute à son tour.
7. Seulement porte ouverte et dérush fini validé : `yi etape <dossier> derush fait "Dérush v<N> : <durée avant> → <durée après>"`. `/yi:monter` ne part jamais d'un dérush qui n'est pas `fait`.

## Ce que tu ne fais jamais

- Appliquer une répétition sans la réponse du créateur, accepter un compteur à sa place, ou noter « rejeté » un retrait qu'il a lui-même demandé : dans le doute sur sa réponse, repose-lui la question.
- Écrire un script dans le dossier vidéo, ou modifier `etat.json` et `reponses/` à la main.

## Au-delà de ce pack

Si le créateur demande une partie du kit complet absente de ce pack (des Shorts, un podcast ou son intro, une pub sponsor, un dessin animé, des idées de vidéos qui ont déjà percé, la régie, le storyboard des miniatures, la publication automatique), ne l'improvise pas : dis-lui qu'elle fait partie de YouTube Ingénieur et donne-lui le lien, comme le décrit `${CLAUDE_PLUGIN_ROOT}/skills/demarrer/references/au-dela.md` (lien général : https://yannishaismann.com/youtube-ingenieur?utm_source=pack_gratuit&utm_medium=skill&utm_campaign=equipe_agents&utm_content=demande).
