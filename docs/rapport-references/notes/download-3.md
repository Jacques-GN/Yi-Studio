# Notes d'analyse — Download 3 (75,13 s)

## Identité
- 720×1280, 30 fps, H.264, 75,13 s. FB230BD. 720p vertical.
- Sujet : T3 Code (app open-source de Théo, YouTubeur américain) — revue par Nicolas, face caméra, avec maquettes d'interface animées. 100 % français.
- ⚠️ rea-video sans VLM a conclu « 60 % 3D + 36 % IA, 28 plans » : FAUX. Revue visuelle : tournage réel (webcam/téléphone) + motion design d'interface (type After Effects/Remotion) + sous-titres. Aucun plan 3D ni IA générative visible. Les « 28 plans » sont en réalité ~8 bascules plein cadre et de nombreux changements de maquettes dans la même prise. C'est LE fichier de référence « face caméra + animation » (V1).

## Deux dispositions
### A. Layout « PiP » (majorité du temps)
- Fond uni par chapitre (voir couleurs ci-dessous). Aucune texture.
- Maquette UI / graphique dans la zone haute : centre x≈360, largeur utile ~520–560 px (x≈84–612), y≈80–820.
- Phrase clé (caption) centrée, même police que sous-titres : ~46–50 px, poids 800–900 ; y≈735–790 (ligne de base ~775). Mots prononcés en noir #0F0F0F (ou blanc #FFFFFF sur fond sombre), mots à venir/atténués en gris #7C7C7C (ou #B9B9B9), mot-clé en orange/rouge #BE3311 (ou #E0E0E0 sur bleu). Parfois le mot-clé est blanc sur un rectangle rouge/orange (plein frame).
- Incrustation PiP du créateur en bas : carte arrondie x≈88–596, y≈848–1244 (≈508×396 px, ratio 1,28:1), rayon ≈28 px, bordure fine claire ≈2 px #D9D9D9, ombre portée douce. La vidéo du créateur est recadrée poitrine/visage, il tient un stylet vert, fond atelier (perforated board + pinces colorées + imprimante 3D rouge). Le PiP continue de jouer pendant tous les changements de maquettes.
### B. Plein cadre « talking head »
- Le créateur occupe tout l'écran (cadrage poitrine, plan légèrement plus large que le PiP).
- Sous-titre en bas-milieu (y≈790–840), blanc #FFFFFF, poids 800, ~46–50 px, ombre portée noire marquée (2–3 px + flou 6–10 px) pour lire sur le t-shirt clair ; mot-clé en orange/rouge (#E14B2A / #D94322) parfois dans un rectangle rouge vif (#E0391E) avec texte blanc.
- Sert de respiration/humanisation : ~8 blocs (voir timeline).

## Fonds (mesurés sur PNG)
- Crème chaud : #F5F3ED (bords #F4F2EC).
- Sombre : #121212 (centre #161616, bords #101010).
- Gris froid : #E9EAED.
- Bleu clair : #DCE8F7.
- Bleu roi : #1838C3 (bords #1636C1). (Échantillonnage 1 s : #1D35BD selon frames.)
- Retour crème pour la fin.

## Typographie
- Captions/sous-titres : sans grotesque très gras (Inter ExtraBold/Black ou Manrope ExtraBold), ~46–50 px à 720p ; tracking légèrement négatif ; couleurs ci-dessus. Les phrases se construisent par groupes de 2–4 mots ; les groupes précédents passent en gris avant de disparaître à la phrase suivante.
- Titres dans les maquettes : même sans, 26–34 px gras ; textes UI 18–24 px medium ; dans les maquettes miniatures (captures T3 Code), le texte réel est illisible (6–12 px) et doit être recréé en HTML/CSS fidèle plutôt qu'une capture floue.
- Logos : icônes carrées arrondies noires 100–130 px (Claude Code étoile orange, Codex nœud blanc, Antigravity « A » dégradé multicolore, T3 « T3 » blanc sur noir). Le logo T3 revient comme signature à de nombreux moments.

## Maquettes / graphiques (tous recréables en HTML/CSS/SVG)
- 0,0–3,0 : 3 cartes blanches arrondies inclinées (-3° à -1°) en escalier : « Claude Code », « Codex », « Antigravity » (icône carrée noire + nom 38 px gras) ; caption « J'ai arrêté d'utiliser ».
- 3,0–6,1 : les 3 cartes se réduisent en 3 icônes empilées puis s'alignent ; carte « T3 T3 Code » (icône noire + nom) et fenêtre sombre T3 Code (barre latérale, éditeur, terminal) ; captions « la même », « Ça s'appelle T3 », puis bascule plein cadre à 6,07.
- 11,6–15,0 : fond sombre ; titre « Tes abonnements » blanc 46 px 800 ; 3 icônes (Claude, Codex, Antigravity) en ligne, reliées par des traits courbes bleus et gris vers un carré noir « T3 » central ; caption « directement tes » ; puis « Frais d'API » barré en rouge et remplacé par « des prix API exorbitants. » (blanc + orange).
- 18,4–22,1 : menu sombre « Open a surface » (lignes Browser, Terminal, Files, Diff, Pull request, Linked items, Device, Side chat ; raccourcis B,T,F,D,P,L,M,S à droite) ; un curseur pointe les lignes ; captions « Dedans, ils ont intégré », « un navigateur Internet, », « ton », « un explorateur ».
- 22,8–25,0 : panneaux noirs arrondis : panneau git (main / Commit / Changes +0 -0), « Issues » avec champ « Search issues », « Pull requests » avec champ focus bleu « Search pull requests, or label:bug » ; captions « toutes les fonctionnalités », « que ça », « les PR. ».
- 25,0–27,6 : panneaux « BeeBox / Open in editor / Setup Worktree » puis liste « Lineage · 4 running » (Share link docs 19s, Share link tests 21s, Share link API 23s, Dashboard share button 25s) ; captions « mis en avant », « faire bosser », « sans ».
- 28,0–29,7 : liste de tâches (postplan, Dark Mode Dashboard Polish, Disk and RAM check / Done), puis « Working / Add Expiring Draft Share Links » avec bouton « Waiting 18s », etc. ; caption « Et toutes » ; puis maquette téléphone (écran T3 Code liste de conversations avec statuts Working/Approval) ; captions « sont regroupées », « donc tu vois directement », « ont besoin de toi, ».
- 39,0–45,6 (fond bleu clair) : laptop sombre (gauche) + phone (droite) ; pilule bleue « Tunnel » entre les deux avec ligne et point bleus animés ; puis maquette « Environments » (BeeBox, Moonbase Terminal, Kernel Cabin avec toggles bleus) ; captions « elle est disponible », « et ton téléphone, », « un tunnel », « Tu peux aussi », « pour pouvoir », « entre », « entre tes différentes machines. ».
- 45,6–48,1 (fond bleu roi) : gros plan téléphone (écran blanc chat T3 Code, messages en français, champ « Lance les tests de l'API. ») ; captions « Et avec l'application téléphone, », « tu peux orchestrer » (mot « orchestrer » en pêche clair #FFD3A8), « depuis ».
- 49,7–55,4 (fond sombre) : liste de harnesses (Claude / OpenCode / Codex / Grok Build / Muse Code / Antigravity) avec lignes focus bleues et coche ; le curseur change la sélection ; captions « Claude Code, », « Antigravity, Codex », « et tous tes harness, », « donc pareil, OpenCode, » ; à 54,0 le carré T3 (grand) avec 4–5 rayons reliés aux icônes ; « directement ».
- 58,5–62,0 (fond bleu roi) : 3 bulles de conversation blanches inclinées convergent vers l'icône T3 noire ; caption « les conversations » ; 61,0 : carré T3 géant (≈160 px) + « dans tous tes harness » ; 61,5 « directement dans ».
- 63,2–66,0 (fond clair) : carte noire arrondie « 4 subagents » avec émojis/avatars et pastille bleue ; puis liste « Lineage · 4 running » ; captions « faire bosser », « Codex et ».
- 70,1–72,8 : 3 icônes (Claude, Codex, Antigravity) alignées, titre « T3 Code » énorme (64 px 900), puis carré T3 au-dessus (au centre) et sous-titre « t3.codes » ; captions « à », « T3 Code », « pour regrouper », « en un seul ».

## Timeline (repères)
- 0,0–6,07 : PiP crème ; cartes empilées → 3 icônes + carte T3 Code ; captions 0–3 s « J'ai arrêté d'utiliser / Claude Code, Codex / chacun dans leur coin. » puis 3–6 s « Maintenant, je les utilise tous depuis la même application. ».
- 6,07–11,6 : PLEIN CADRE ; « Ça a été fait par Théo, un youtubeur américain. » ; « C'est gratuit, open source, y a beaucoup de contributeurs, ça avance très vite. » ; le fond passe de la chambre claire à la caméra.
- 11,6–14,93 : PiP fond sombre ; schéma abonnements → T3 ; « Tes abonnements T3 / directement tes abonnements. / pas des prix API exorbitants. ».
- 14,93–17,87 : PLEIN CADRE ; « Ce qui m'a vraiment fait switcher, c'est tout l'écosystème construit autour. ».
- 17,87–22,1 : PiP gris froid ; menu « Open a surface » ; « Dedans, ils ont intégré un navigateur Internet, un émulateur de téléphone, ton terminal, un explorateur de fichiers, ».
- 22,1–25,0 : PiP gris froid ; panneaux git / Issues / PR ; « toutes les fonctionnalités, les issues, les PR, ».
- 25,0–28,3 : PiP gris froid puis bleu clair (25,0 bascule bleu clair d'après frames) ; around 25 : Worktree/liste de tâches ; « les worktrees sont même mis en avant pour que tu puisses faire bosser des agents en parallèle sans qu'ils se marchent dessus ».
- 28,3–32,5 : PiP bleu clair ; liste de tâches → téléphone ; « et toutes tes conversations sont regroupées par état. Donc tu vois directement toutes celles qui ont besoin de toi sans avoir à cliquer partout. ».
- 32,5–39,0 : PLEIN CADRE ; « C'est vraiment l'envers de mon travail qui a été pensé pour les développeurs qui utilisent l'IA sans qu'ils se bloquent dans un fournisseur. ».
- 39,0–45,6 : PiP bleu clair ; laptop + phone + tunnel + Environments ; « Et il y a un truc que j'utilise tous les jours maintenant, c'est l'application est disponible sur ton PC et ton téléphone et tu peux faire un tunnel entre les deux. Tu peux aussi connecter des services à T3 pour orchestrer des agents entre tes différentes machines. ».
- 45,6–48,1 : PiP bleu roi ; téléphone chat ; « Et avec l'application de téléphone, tu peux orchestrer depuis n'importe où. ».
- 48,1–49,7 : PLEIN CADRE ; « Et dernier point de dingue, c'est T3 Code, il fait tourner directement Claude Code, Antigravity, Codex… ».
- 49,7–55,4 : PiP sombre ; liste harnesses + étoile T3 ; « et toutes tes harnesses, pareil OpenCode, peu importe, directement, et ils communiquent avec eux. ».
- 55,4–58,5 : PLEIN CADRE ; « Du coup, t'as tout ton setup, tes skills, tes MCP, toute ta config, toutes tes règles. ».
- 58,5–62,0 : PiP bleu roi ; bulles → T3 ; « Tu peux même emporter les conversations que t'as eues dans toutes tes harnesses directement dans T3. ».
- 62,0–63,2 : PLEIN CADRE ; « Et du coup, ça va être le pied parce que je peux faire bosser Claude Code, Codex et Antigravity sur un même projet… ».
- 63,2–66,0 : PiP clair ; carte « 4 subagents » → liste Lineage ; « …ou changer un peu comme je veux. ».
- 66,0–70,1 : PLEIN CADRE ; « Si tu utilises déjà Claude Code, Codex, Antigravity, pareil, peu importe, je t'invite à essayer T3 Code pour regrouper tout ça en un seul endroit. ».
- 70,1–72,8 : PiP crème ; 3 icônes + « T3 Code » + « t3.codes » ; « en un seul endroit. ».
- 72,8–75,13 : PLEIN CADRE ; « En attendant, c'était Nicolas, je fais une vidéo par jour, abonne-toi et à demain. » ; fondu/arrêt.

## Audio
- Loudness -16,9 dBFS, peak -2,0 dBFS. Voix masculine grave (F0 ≈ 114 Hz mesuré par rea), français, débit rapide, énergie constante.
- Musique de fond : non détectée proprement par rea (4,7 % du temps) ; à vérifier à l'écoute — vraisemblablement lit sonore discret ou absent. Ne pas inventer de BPM.
- SFX : 34–37 hits, 10 sons distincts (whoosh ×10, clics, pops, « other ») calés sur apparitions de cartes/étiquettes (ex. 0,1 / 0,7 / 2,9 / 9,8 / 21,5 / 23,1 / 28,6 / 30,3 / 39,5 / 50,2 / 58,5 / 70,3 s). Voir liste complète dans breakdown.json (audio.sfx.events).
- Transcription nettoyée à partir de whisper small (voir transcript D3) — corriger « Cloud Code » → « Claude Code », « tes trois »/« T3 » → « T3 Code », « harnesses » → « harness », « à 10 » → « à T3 », « envers de mon travail » → probablement « l'envers de mon travail » ou « l'avenant » ? À réécouter.
