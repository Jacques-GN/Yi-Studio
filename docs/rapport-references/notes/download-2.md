# Notes d'analyse — Download 2 (40,67 s)

## Identité
- 720×1280, 30 fps, H.264, 40,67 s. Audio AAC.
- Sujet : « Cinq repos GitHub gratuits qui font de Claude un vrai motion designer » — liste numérotée (Cinétique, Reanimate, Motion Maxing / Lookmaxxing, Librosa, WhisperX), puis « tu mets les cinq ensemble et Claude te sort une vidéo complète », question d'engagement « Lequel tu installes en premier ? », signature « Moi c'est Barthélemy (?) — abonne-toi pour des astuces IA ».
- Style : fausse interface de développement / éditeur de motion design sur fond nuit, typo blanche + accent orange Claude + vert « terminal », maquettes de cartes de dépôts GitHub, panneaux de code et timeline structurée en 6 pistes. 100 % motion code (HTML/CSS/JS ou Remotion), aucune image réelle.
- L'analyse rea antérieure (fiche `download-2`) donne : 12 plans, 74 % code, 28 sous-titres (médiane 3 mots), hard in ×18, type-on ×2, fade ×1, scale pop ×1 ; 35 effets (whoosh ×21, other ×6, click ×4, pop ×3, ding ×1) ; musique 141,6 BPM ; 18 % coupes sur beat ; transitions cut ×4, flash ×1, jump ×4, wipe ×2.

## Fonds & palette (à mesurer sur PNG via measure_d2.py)
- Fond principal : bleu nuit très sombre (≈ #0C0F14 / #0E1117), avec grille discrète (lignes verticales/horizontales ~1 px, contraste faible) et quelques points/étoiles (scène 1–3 s : champ d'étoiles / particules).
- Accent primaire : orange Claude (#D97757 / #E0714C) — l'astérisque à 12 branches est le motif central.
- Accent UI : vert menthe « terminal » (#3DD68C / #5FD08A) pour les mots-clés encadrés, les onglets actifs, les barres de beats/Gantt.
- Accent secondaire : orange vif (#F26B1D / #FF7A1A) pour les gros blocs « dans / ton / style » et anciens mots-clés.
- Encre : blanc #FFFFFF (titres), gris #9BA1A6 (mots déjà dits), gris foncé #5A6068 (labels de pistes).
- Cartes : #14181F / #171B22, bord 1 px #262C36, radius 14–20 px ; ombres douces.
- Badges/langages : jaune/bleu/vert (JavaScript jaune, Python bleu, etc. discrets).

## Typographie
- Captions/voix : sans geometric/grotesque (Inter / Geist / SF-like), ~42–48 px à 720p, poids 600–700. Les mots déjà prononcés sont gris, le mot courant est blanc gras ; le mot-clé en cours est blanc gras dans une **boîte contour vert** (bord 2 px, radius 8 px, padding ~4–8 px) avec 2 petits points verts aux coins (haut-gauche / bas-droite), plus rarement l'orange.
- Méta-UI (très petite) : mono/ sans condensé 11–14 px : labels de pistes « FILE / ref / copie / courbes / beats / mots », noms de dépôts, codes.
- Notes de dépôt : cartes GitHub blanches avec avatar, nom du dépôt (`Leonxlnx/cinetic`, `tejasphalkeawasthi/motionmaxxing`, `librosa/librosa`), ligne d'étoiles (« 3.8k », « 2.7k », « 28.2k », « 136 »), texte descriptif, badge de langage coloré.
- Gros titres de démo « Your launch video » / « motion » en sans black italique/gras (référence au dépôt), et « in any style » en énorme sans sur blocs orange (2 lignes).

## Motifs graphiques récurrents (kit)
1. **Panneau « dépôt »** : carte blanche (parfois carte sombre pour le code) façon README GitHub, avec en-tête avatar + chemin, titre, description, stats.
2. **Panneau « timeline/éditeur »** en bas de cadre (x≈36–684, y≈855–1095 environ) : 6 pistes empilées libellées `FILE`, `ref / copie`, `courbes`, `beats`, `mots` (+ parfois `subagents`) avec :
   - piste FILE : lignes de code / commandes (`> Fais-moi une vidéo de lancement`, `Write (BEATS.md)`, `npx skills add Leonxlnx/cinetic`);
   - piste ref/copie : vignettes empilées côte à côte (mini-cartes, barres);
   - piste courbes : courbes de lissage (easing) bleues/vertes avec points d'inflexion ;
   - piste beats : peigne de ticks verticaux (beats de la musique) + blocs Gantt orange/vert ;
   - piste mots : blocs Gantt gris/vert (durée des mots) ;
   - tête de lecture verticale verte avec étiquette temporelle (`00:02.25`, `00:48.24`, etc.).
3. **Astérisque Claude orange** (12 branches arrondies) : logo plein utilisé seul (5 s, grand au centre avec particules en orbite) et en médaillon.
4. **Cubes 3D sombres** (motif « design » / resend.com) : cube subdivisé type Rubik noir/gris, animation de rotation, dans une fenêtre de navigateur (barre d'adresse `resend.com`, onglet terminal `~/reanimate le cube de resend.com`).
5. **Fenêtre navigateur/terminal** : barre de titre avec 3 pastilles, URL ou prompt, menu déroulant de complétion (`/reanimate`, `/cinetique`, `/motionmaxxing`), curseur.
6. **Barres/heatmap de beats** (Librosa) : waveform + ticks de beats + heatmap « 0–1 » verte (WhisperX alignement des mots).
7. **Mots géants sur blocs orange** (« dans / ton / style ») : aplats orange vif #F26B1D, texte noir, balayage/wipe.

## Déroulé (repères à 1 s, à affiner)
- 0–3 s : champ étoilé + 3 grosses cartes projets (motif « dispositifs » noirs) ; « Cinq repos GitHub gratuits » (mot-clé encadré vert) → « qui font de Claude un vrai motion designer. » ; les 5 cartes dépôts (cinetic, reanimate, motionmaxxing, librosa, whisperX) apparaissent en orbite autour de l'astérisque orange géant ; badge « MOTION DESIGNER ».
- 3–4 s : astérisque orange géant centré, panneau timeline en bas, « un vrai motion designer. ».
- 4–8 s : **Numéro 1 : Cinétique** — carte dépôt `Leonxlnx/cinetic` (« 3.8k · MIT · Write code that moves »), lecteur vidéo noir avec bouton play, panneau Claude Code (`> Fais-moi une vidéo de lancement`), puis `Write (BEATS.md)` : lignes « 0–8s  Brain  What the viewer sees / Who does it », « 8–14  Boucle  la demande se tape », « 14–40  l'histoire s'écrit », « 40–90  la scène se pose », « 90–120 le texte monte ». Captions : « Numéro un : Cinétique. », « Tu demandes une vidéo de lancement », « et Claude l'anime direct ». Blocs orange « in / any / style » + `4. Write (Film.tsx)` avec lignes de code Remotion (`import { Sequence } from "remotion"; export frame (4) durationInFrames={216}`) ; caption « dans le style que tu veux. ».
- 8–11 s : Reanimate — carte GitHub `reanimate` (1.8k), lecteur « Morning Light » (mini-page blanche avec photo bleue, titre serif, compteur 0:40, avatars) ; prompt `/reanimate le cube de resend.com` ; « Numéro deux : Reanimate. » ; « Tu lui montres une [animation trouvée en ligne] » ; « et il la [recopie] » ; cube 3D dans la fenêtre resend.com ; légende « image par image. », code `Write (Frame.tsx)` ; badges `ref 0.82` `copie 0.82`; « 14 frames 0,11 % d'écart ».
- 12–15 s : « Numéro trois : » + plan « Your launch video » blanc sur noir (site motionmaxxing) — caption grise.
- 15–22 s : Motion Maxing — carte noire `lookmaxxing for motion graphics`, grand mot « motion » (serif) dans un canvas, panneaux courbes (courbe linéaire puis ease-out), réglages `slop 60 / mid 60 / maxxed 60`, `4 px`, `softland 65.0°`, `weight 680`, `-0.045 em`, checklist (dir, splitlang, tags, caméra, 4K, release, linear, snapshot) ; code `const motion = new Motion(); ease: [0.34, 1.56, 0.64, 1] drop: 1.2px vinyl: 0.6 opacity: 0.03 width: 2.2 ; mesh: 0.004 skew: 1.6deg` ; « Il ajuste [le timing] de chaque mouvement et ton animation a l'air faite par un [vrai designer] ». Puis cube 3D (transition 22 s).
- 22–27 s : Librosa — carte `librosa/librosa ★ 9.3k`, onglet `librosa.librosa/librosa` ; panneau code `tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")`, waveform + ticks de beats à 136 BPM, `beats_round(3) [0.07, 0.48, 0.929, 1.37, 1.811, 2.229, 2.694...]` ; « Numéro quatre : Librosa. » ; « Il trouve les [beats] de ta chanson et Claude cale les animations dessus. » (whisper a écrit « bits » et « calme »).
- 27–29 s : WhisperX — `Numéro cinq : WhisperX.` ; blocs orange wipe « dans / ton / style » (retour), panneau barres orange « npx skills add whisperX » ; badge `bzh-beats/whisperX ★ 23.8k`.
- 29–34 s : WhisperX (suite) — panneau `01:52.22` avec pistes `Fil de coupe`, `Whisper Phonèmes`, `Alignement`, « Il ajoute les sous-titres calés à la milliseconde près. » ; boîtes code `npx skills add whisperX` ; heatmap verte `Aligned, 240 ms / 30.456 s` ; « Tu mets les cinq ensemble, et Claude te sort une [vidéo complète] » ; 5 barres/piles colorées.
- 34–38 s : résultat — lecteur vidéo noir avec cube 3D et sous-titre « Voici ta vidéo de lancement, faite en code. », puis carte blanche « motion » (logo) ; panneaux timeline 6 pistes avec toutes les pistes remplies (ref/copie + courbes + beats + mots en vert), curseur `npx skills add Leonxlnx/cinetic` ; « Lequel tu installes en premier ? » (mot-clé encadré vert) ; blocs orange « dans / ton / style ».
- 38–40,67 s : signature — cube 3D en fond, « Moi c'est Barthélemy. » (à confirmer, whisper : « Bartelomiu ») ; « abonne-toi pour des astuces IA. » (mot-clé vert « abonne-toi » puis « IA ») ; panneau final code `npx skills add ...` + timeline, 4,67 s de plan final.

## Audio (d'après fiche rea)
- Voix masculine française rapide + musique stock ≈141,6 BPM (à confirmer), 35 effets : whoosh ×21, other ×6, click ×4, pop ×3, ding ×1 ; 11 sons calés sur apparition de texte, 3 sur coupes.
- Rythme : 12 plans, 16,2 coupes/min, plan le plus long 16,17 s (séquence continue avec mutations d'UI).

## Règles de reproduction (style V3 « Motion IDE »)
- Toujours partir d'un canvas 720×1280 fond nuit #0C0F14, grille 48 px très discrète, jamais d'aplat clair plein écran sauf carte blanche de dépôt.
- La caption est en haut (y≈170–230) mots gris → blanc, mot-clé encadré vert 2 px + points aux coins.
- Les maquettes sont des « scènes dans la scène » : carte dépôt + lecteur + panneau code + timeline en bas ; chaque scène change un élément à la fois (échange de carte, apparition de panneau).
- L'astérisque orange et le cube noir sont les deux mascottes ; l'orange plein #F26B1D est réservé aux blocs « dans ton style ».
- Timeline 6 pistes à garder comme composant signature (donne le côté « fait en code »).
