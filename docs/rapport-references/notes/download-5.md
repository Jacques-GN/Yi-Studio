# Notes d'analyse — Download 5 (51,2 s)

## Identité
- 720×1280, 30 fps, H.264, 51,2 s.
- Sujet : « 10 dépôts GitHub gratuits pour monter tes vidéos avec Claude Code, du rush brut jusqu'à la 3D » — liste d'outils : FFmpeg (couper le rush), Whisper (transcrire), HyperFrames (le moteur de montage), GSAP + rough.js (animer/dessiner), claude-video (les yeux), earshot (les oreilles : vérifie les bruitages), RMBG (détourer), three.js + Blender (3D) ; CTA commentaire « MONTAGE ».
- ⚠️ rea (analyse antérieure) classe « 68 % 3D + 32 % IA » : c'est une erreur sans VLM. Visuel réel : tournage du créateur (homme, blouson noir sur t-shirt noir, micro sur pied, fond atelier éclairé en bleu/cyan) en **PiP arrondi en bas** (≈ y 925–1240, bordure bleue fine, halo bleu) + **plein cadre** pour les respirations (6 s–8,6 s ; 33 s ; 47 s–48,5 s), et au-dessus une **scène de motion design** sur fond noir (icônes, maquettes téléphone/cartes, graphiques) avec titre de chapitre en haut à gauche. C'est la référence V1 « face cam + overlays » (même famille que Download 3 mais avec des overlays plein cadre plus denses).
- Durée 51,2 s, débit très rapide, une idée toutes les 2–3 s, 10 outils + CTA.

## Mise en page
- **Fond** : noir profond (#050608 → #0A0C10), avec halo bleu nuit en haut à droite/derrière la zone d'overlay, et parfois un fin quadrillage de points. Le PiP est posé en bas sur un fond noir uni.
- **PiP créateur** : grand rectangle arrondi (rayon ≈ 24 px) occupant presque toute la largeur : x≈40–670, y≈925–1240 (à vérifier au pixel), **bordure bleue 2–3 px** (#2F7DF6) avec léger glow ; le créateur est cadré poitrine, regarde caméra, parle et gestue.
- **Zone overlay** (au-dessus du PiP) : x≈60–660, y≈210–830. Contenu centré (icônes, cartes, mockups téléphone, schémas).
- **En-tête de chapitre** en haut à gauche : petit label blanc 800 (≈26 px) avec le mot-clé dans une **pastille bleue arrondie** texte blanc (ex. « 10 dépôts **[gratuits]** », « Couper **[FFmpeg]** », « Caler **[chaque mot]** », « Transcrire **[Whisper]** », « Le moteur **[HyperFrames]** », « Animer **[GSAP + rough.js]** », « La liste **[dans tes DM]** », « Des yeux **[claude-video]** », « Des oreilles **[earshot]** », « Détourer **[rembg]** », « La 3D **[three.js + Blender]** »). À chaque nouvel outil, le label change (parfois en glissant).
- **Sous-titre** : centré au-dessus du PiP, y≈770–800, sans blanc 800, ~36–40 px, mot par mot (les mots non encore prononcés restent gris/atténués ou absents ; le mot-courant est blanc vif, parfois surligné d'une boîte bleue). ex. « les », « gratuits », « avec », « brut », « 3D », « installer ».
- **Icônes d'outils** : tuiles carrées arrondies (≈100–110 px) noires avec bord fin, logo au centre et nom en petit dessous (FFmpeg vert, Whisper nœud blanc, HyperFrames pellicule, GSAP vert, rough.js stylo, claude-video œil, earshot oreille, rembg, three.js, Blender orange).
- **Mascotte** : petit personnage orange brique « Claude » (carré à pattes et deux yeux, style mascotte Claude Code) qui apparaît en haut de la scène (0 s, 4 s, 22 s, 35–46 s).

## Palette (à mesurer — voir measure_d5.py)
- Fond #06070A ; halo bleu #0F2A5C → #123C8C ; bleu accent #2E7CF6 / #3B8BFF ; bleu clair texte #7FB6FF ; blanc #FFFFFF ; gris #8E97A6 ; orange Claude #D97757 / #E07850 ; FFmpeg vert #3CB44A ; Blender orange #F5792A ; three.js gris #9AA0A6.

## Typographie
- Sans grotesque (Inter / Manrope / Helvetica-like) : label chapitre 800 24–28 px, sous-titres 800 36–40 px, titres de cartes 700 26–34 px ; mono pour les lignes de code/terminal (`cat > skill.md`, `npx ...`).

## Déroulé (repères 1 s)
- 0–3 s : « 10 dépôts **[gratuits]** » ; grille d'icônes 5×2 (FFmpeg, Whisper, HyperFrames, GSAP, rough.js / claude-video, earshot, rembg, three.js, Blender) ; mascotte Claude orange + label « Claude Code » ; PiP ; caption « les / gratuits / avec » ; 2,5 s une carte « Rush brut » (vidéo verticale N&B du créateur, badge REC) glisse à droite ; 3 s tout glisse/sort.
- 3–6 s : « 10 dépôts gratuits » ; maquette téléphone verticale affichant le créateur + de la 3D filaire (« 3D »), puis scène 3D (téléphone en perspective avec vidéo du créateur dedans, label « 10 outils »), anneaux lumineux au sol, mascotte Claude à côté. Captions « 3D », « installer ».
- 6–8,6 s : **PLEIN CADRE créateur** (gros plan épaules/tête, fond atelier bleu, micro) ; captions « plus », « qui fait », « vidéo ». (respiration + promesse « le plus utile n'est pas celui qui fait le montage »).
- 8,6–12,6 s : « Couper **[FFmpeg]** » ; icône FFmpeg centrée ; schéma : bande de 5 clips arrondis (bleus et gris) sur une timeline, un clip est coupé (ciseaux animés) puis les clips se resserrent (ripple delete) : « FFmpeg enlève les blancs et recolle les reprises » ; caption « ton / FFmpeg / et / reprises ».
- 12,6–15,4 s : « Caler **[chaque mot]** » ; capture emploi du temps / grille horaire (calendrier blanc avec blocs) ; puis cercle qui tourne (chargement) ; caption « quand / mot ».
- 15,4–18,7 s : « Transcrire **[Whisper]** » ; icône Whisper ; waveform blanche animée ; mots qui s'affichent un par un « quand / tu / viens / mot » ; carte « 100 % en local » avec cadenas (fond bleu nuit, bord bleu).
- 18,7–24,6 s : « Le moteur **[HyperFrames]** » ; icône HyperFrames ; puis maquette de page web encodée (`<title>claude-video</title>`, `<meta name=…>`, `10 outils grat…`) dans un cadre vertical, avec bascule 2D→3D (la page se met en perspective). Captions « a / qui / Claude / comme / HyperFrames / vidéo ».
- 24,6–29,4 s : « Animer **[GSAP + rough.js]** » ; icône GSAP (vert) + carte maquette d'une page web blanche (titre « Claude Code », éléments) qui se compose ; icône rough.js (stylo) ; schéma dessiné à la main au trait blanc (cadre + flèche) sur fond noir ; captions « GSAP / au / rough.js / dessine / main ».
- 29,4–32,8 s : CTA intermédiaire — « La liste **[dans tes DM]** » ; « Commente » + bouton pilule bleu « « MONTAGE » » (animation pop, éclaircissement) ; carte GitHub « 10 dépôts GitHub » (icône GitHub, ligne « FFmpeg, Whisper, HyperFrames, GSAP… », pastille bleue « + le guide ») ; caption « la main ».
- 32,8–34,1 s : **PLEIN CADRE** « ne voit » (transition respiration).
- 34,1–38,1 s : « Des yeux **[claude-video]** » ; icône œil ; anneau/plateau de vignettes (captures de films) tournant autour d'une carte centrale « claude-video », la mascotte Claude orange au-dessus comme un chapeau ; caption « claude-video / regarde » ; puis 2 puces « 20 images » / « 30 s », badge bleu « Le plus utile des 10 ».
- 38,1–41,9 s : « Des oreilles **[earshot]** » ; icône earshot ; maquette d'un logiciel de montage (timeline multicolore : pistes Video, B-roll, Bruitages), waveform + bruitages bleus sur la piste bruitages ; caption « earshot / bruitage / sur » ; badge « 0 image d'écart ».
- 41,9–44,1 s : « Détourer **[rembg]** » ; carte verticale : vidéo du créateur seul, fond détouré ; le mot « TITRE » blanc géant apparaît **derrière** lui (il passe devant le titre) ; caption « rembg / derrière toi / titre ».
- 44,1–46,6 s : « La 3D **[three.js + Blender]** » ; mascotte Claude orange 3D (cube à pattes) en volume sur un socle à anneaux ; icônes three.js et Blender ; badge « piloté par Claude Code » ; caption « Blender / Code ».
- 46,6–48,5 s : **PLEIN CADRE** « et un » (sourire).
- 48,5–51,2 s : CTA final — « La liste **[dans tes DM]** » ; « Commente » / « « MONTAGE » » (pilule bleue) ; grille des 10 icônes ; carte commentaire avec avatar « Baptiste Simard » et champ ; PiP. Caption « Code » puis rien.

## Audio (d'après fiche rea antérieure)
- 15 plans, 16,4 coupes/min, plan le plus long 10,3 s. 43 lignes de sous-titres OCR (médiane 2 mots sur les lignes ≥2 mots ; 23 lignes d'un seul mot) ; entrées : hard in ×26, fade ×4, slide ×4, type-on ×4, pop ×1.
- 26 effets : click ×13, pop ×6, whoosh ×3, ding ×2, other ×2 ; 22 sur apparition de texte, 0 sur coupe. Transitions : blur ×3, cut ×6, jump ×4, wipe ×1. Musique non détectée par rea (à confirmer : probable beat électronique discret).
- Attention : « 171 étiquettes de texte » = OCR des maquettes (textes d'interface) et non des incrustations.

## Règles de reproduction (style V1 « face cam + overlay noir/bleu »)
- Format : haut = scène motion (noir, bleu électrique, icônes, maquettes) ; bas = PiP créateur (arrondi, bord bleu) sur noir ; bascule plein cadre aux moments de respiration (2–4 s max).
- Label de chapitre en haut à gauche = « mot1 mot2 **[mot-clé dans pilule bleue]** ».
- Captions mot-à-mot, blanc 800, positionnées juste au-dessus du PiP (y≈775) ; mot actif éventuellement sur fond bleu.
- Palette : noir + bleu #2E7CF6 + blanc ; accent orange Claude pour la mascotte ; jamais de couleur de fond claire sauf maquettes.
- SFX clics/pops sur chaque apparition d'icône/carte, cohérent avec le flux rapide.
