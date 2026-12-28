# Notes d'analyse — Download 4 (44,1 s)

## Identité
- 720×1280, 30 fps, H.264, 44,10 s. Audio AAC stéréo 44,1 kHz. FB230BD.
- Sujet : Vercel vs Cloudflare pour lancer un projet (voix off TTS/humaine FR, ton explicatif).
- Style : « papier quadrillé + UI cards + mascotte » ; 3 plans seulement (0–3,27 / 3,27–8,27 / 8,27–44,1). Dissolves 0,3 s entre les plans (3,17–3,47 et 8,17–8,47).

## Grille & fonds (mesuré au pixel sur PNG)
- Fond clair : #FFFFFF. Grille : traits fins 1–2 px #DDDDDD (centre #DCDCDC), maille 48 px à 720p (x = 0/48/96/…/672 ; y idem) → 72 px à 1080p (échelle 1,5).
- Plan 2 (3,27–8,27) : fond #0E0F12, grille #1C1D20 (même maille 48 px).
- Fond final (41,3–44,1) : haut #FFFFFF → bas #C7DAFC (dégradé vertical doux, transition vers y≈650), grille toujours visible (#D5E0F5 environ).
- Cartes : #FFFFFF, coins ≈ 20 px (à 720p), ombre diffuse très douce (halo gris #EBEBEB ~8–16 px, pas de bordure), padding ~28 px.

## Palette mesurée
- Encre : #0B0C0E / #111214.
- Gris texte secondaire : #8E9094 / #9A9A9A.
- Bleu accent : #3283FE (pilules, badges, courbe, cases). Bleu clair fond de boîte : #EEF5FF. Bordure boîte : #3283FE (2 px).
- Orange Cloudflare : #F48120 → #FAAE3C (dégradé logo) ; Claude : #D97757 (étoile) ; Vercel : #000000.
- Vert/bleu coche : #2F80FF.

## Typographie (à 720p)
- Titre/voix (caption kinésique) : sans géométrique humaniste (Inter / Manrope / SF Pro-like), ~44–48 px, poids 600–700, centré, y≈180–230. Mots déjà dits : gris #9A9A9A, poids 500–600. Mot courant : noir #0B0C0E, poids 700. Mot-clé actif : boîte arrondie (rayon 10 px, padding 2 px 8 px, fond #EEF5FF, bord 2 px #3283FE), texte noir 700. Mots « stylés » : serif italique (Georgia/Times/Playfair-like) bleu #3283FE sans boîte : « gaffe. », « simple », « gratuit », « confiance », « bientôt ! ». « Pourquoi ? » d'ouverture : grand serif ~96 px, « Pourquoi » bleu italique + « ? » noir, apparaît 8,3–8,6 s.
- CTA final : « Comment » sans 700 ~66 px noir ; « CLOUDFLARE » sans 700 ~72 px bleu #3283FE dans boîte fond #EAF2FF, bord 2–3 px #3283FE, rayon 20 px.
- UI : sans (Inter-like) 600–700 pour les titres de cartes (Cara, Facture Vercel, Gratuit, Pro, Cloudflare, Claude : 28–34 px) ; chiffres 700 (96 px pour « 100 000 », 58–62 px pour « 650 000 », « 96 280$ », « 20$ ») ; labels secondaires 400–500 gris #8A8A8E 22–24 px ; pilules 22–24 px 600.
- Logos : Vercel = triangle plein + mot-symbole noir (repris du logo officiel) largeur 464 px, y 434–525 ; Cloudflare = nuage orange dégradé + mot noir 44 px ; Claude = étoile orange 12 branches + « Claude » 44 px.

## Mascotte
- Portrait line-art noir d'un homme bouclé barbu (probablement l'avatar/logo du créateur), fond transparent.
- Petit format (« bug ») : x 50–152, y 868–988 (≈103×121 px), fixe en bas à gauche pendant tout le film ; inversé en blanc sur le plan sombre.
- Intro : grand au centre (≈ 260×310 px, x≈205–420, y≈250–560), apparaît en fondu gris→noir 0–0,25 s, puis rétrécit et file en bas à gauche entre 0,6 et 1,0 s.
- Final : quitte le coin, grossit et se centre (≈ 260×300 px, x≈270–457, y≈708–930) entre 40,8 et 41,3 s.

## Cue sheet visuel (à 0,25 s près)
- 0,00–0,75 : grille blanche, mascotte géante centre, caption « Si t'as mis ton site » (mot à mot, gris→noir).
- 0,75 : « sur Vercel » (boîte bleue) ; logo Vercel géant apparaît (échelle ~1,1→1,0, ~0,2 s).
- 0,75–1,00 : mascotte rétrécit vers coin bas-gauche.
- 1,00–1,25 : « fais gaffe. » (« gaffe. » serif italique bleu).
- 1,50–2,00 : « Le jour où il marche ».
- 2,00–2,25 : « ça peut » ; 6 curseurs flèches noirs à contour blanc orbitent autour du logo Vercel.
- 2,40–2,50 : carte « Facture » (icône reçu) + compteur 439$ qui grimpe (5535$ à 2,75 ; 9560$ à 3,00 ; 9999$ à 3,25).
- 2,50–2,75 : « ça peut te coûter » puis « fortune. » (boîte bleue).
- 3,17–3,47 : dissolve vers fond sombre ; logo Vercel/curseurs/carte s'effacent en blur ; « fortune. » reste encadré ; « En 2024 » puis badge « 2024 » en haut à gauche de la zone cartes.
- 3,3–4,4 : fond sombre ; badge 2024 (x≈84–176, y≈323–366) ; carte « Cara / Utilisateurs / 40 000 » glisse depuis la gauche (x≈84–600, y≈375–600) ; caption « En 2024 / une appli / Cara / devient virale en une / semaine. » (Cara et certains mots encadrés).
- 4,5–6,2 : compteur 40 000 → 160 000 → 450 000 → 650 000 ; courbe bleue se trace (stroke-dashoffset) à droite de la carte ; badge bleu « En 1 semaine » apparaît sous le chiffre ; label « Utilisateurs ». Clic sonore à 4,6 (sous-titre OCR).
- 6,0–6,3 : 2e carte « Facture Vercel » glisse en dessous (x≈84–600, y≈617–770) ; compteur 0$ → 15 435$ → 96 280$ ; devient 96 280$ à 6,6.
- 6,3–8,0 : caption « une facture Vercel à 96 000$. » (boîte sur « facture »).
- 8,17–8,47 : dissolve vers blanc ; cartes et badge s'effacent ; grand « Pourquoi ? » serif (8,3–8,9) avec « Pourquoi? » italique bleu au-dessus (8,3–9,0), puis disparaît en blur.
- 8,6–9,25 : caption « Pourquoi? Chez Vercel ».
- 9,0–9,3 : carte « Gratuit » (x≈84–338, y≈340–495) monte en fondu ; logo triangle dans carré arrondi blanc ; 9,25–9,75 mot « gratuit » encadré.
- 9,3–10,5 : « c'est que pour les » ; 10,4–10,8 « persos. » (serif italique bleu) ; petit label « Perso » avec icône personne apparaît dans la carte Gratuit (≈10,4).
- 10,5–11,3 : « Dès que tu vends quelque chose, » ; carte « Pro » (x≈364–614, y≈340–495) glisse à droite de Gratuit ; « 20$ / mois ».
- 11,9–12,6 : « tu passes à 20$ par mois. » (boîte sur « 20$ »).
- 12,3–13,0 : grande carte « Ta facture » (x≈84–616, y≈535–812) monte sous les deux cartes ; label gris « Ta facture ».
- 13,0–13,6 : « mois. Et au-delà, » ; 13,5–14,0 « chaque visite se paye. » (boîte « chaque ») ; barres verticales arrondies apparaissent une à une dans la carte (8 barres, hauteur croissante, contour noir 3 px, hachures diagonales grises) ; pilule noire « ça grimpe » (13,6–15,5).
- 14,0–15,0 : « plus ça grimpe. » ; barres montent en cascade (stagger) ; pic à ~15,3.
- 15,0–15,6 : tout sort en blur/fondu ; caption « Cloudflare. » 15,6.
- 15,6–16,5 : apparition logo Cloudflare (carré blanc arrondi 110×110 avec nuage orange x≈90–200,y≈328–430 + mot « Cloudflare » à droite) ; « C'est aussi simple » (simple en serif italique bleu).
- 17,0–18,0 : pastille bleue « Gratuit bien plus longtemps » (pilule arrondie, texte blanc, « longtemps » en serif italique) glisse sous le mot Cloudflare.
- 18,0–19,3 : grande carte blanche « 100 000 / visites par jour, gratuites » (x≈90–620, y≈485–620) ; chiffre qui compte 0→100 000 ; 2 chips « Tes images » et « Tes pages fixes » (pilules blanches bord très léger, icônes) apparaissent vers 20,3 et 21,1 ; caption « Gratuit bien plus longtemps » (boîte) puis « visites par jour, gratuites ».
- 21,0–22,0 : chip bleue « ∞ Illimité » sous « Tes images » ; carte « Facture » (x≈420–612, y≈690–780) monte avec « 0$ » bleu et pilule noire « Pas de surprise » ; caption « Et en gratuit, pas de facture surprise. » (boîte sur « gratuit »).
- 22,8–23,7 : tout sort en blur ; arrive le bloc « Cloudflare » + liste de chips empilées : « Ton site » (globe), « Ta base de données » (base), « Tes fichiers » (fichier) — chacune glisse depuis la gauche en cascade (≈24,8–26,2).
- 25,0–28,9 : caption « Ton site / Tes fichiers / une seule plateforme » ; badge bleu « 1 SEULE PLATEFORME » (x≈290–630, y≈578–632, bord 3 px, radius 12, texte bleu 30 px 800) pop à 27,2 ; puis carte « Ailleurs : 5 comptes » (x≈88–620, y≈675–800) avec 5 avatars gris et une barre noire (compteur) se remplit ; à 27,8 caption « pas 5 comptes à relier. » avec « 5 » encadré bleu ; à 28,1+ la ligne « 5 comptes » est barrée / remplacée par « 1 compte ».
- 28,8–29,2 : sortie blur ; nouvelle carte « Claude » (étoile orange + mot, x≈90–620, y≈328–545) ; chips à droite « Skills Cloudflare » (icône nuage) puis « Installés » (coche bleue dans cercle) ; caption « Cloudflare / a sorti des skills pour Claude ».
- 32,4–34,0 : carte Claude s'agrandit : texte tapé « Mets mon projet en ligne, avec une base de données. » (2 lignes, 30 px 600, zone basse de la carte) ; en dessous, 2e carte « Claude crée tout » (x≈90–620, y≈575–785) avec 3 lignes à coche bleue « Ton site », « Ta base de données », « En ligne » + chip « ton-site.workers.dev » (globe) ; mini pastille bleue « 0$ » (x≈506–590, y≈778–830) ; caption « Mets mon projet en ligne, avec une base de données… » / « le site est sur Internet gratuitement. » (box « gratuitement. »).
- 36,6–37,2 : sortie blur ; cartes comparatives : carte Vercel (x≈90–345, y≈372–640) avec grand triangle dans carré blanc, « Vercel », « Très bien fait » ; puis carte Cloudflare (x≈364–616) avec nuage, « Cloudflare », « Sans stresser » en bleu ; caption « Vercel c'est très bien fait / mais pour lancer ton projet / prends Cloudflare, fais-moi confiance. » ; pilule bleue « Prends Cloudflare » sous la carte Cloudflare (≈39,2) ; cadre bleu 3 px qui entoure la carte Cloudflare (≈39,0–39,5) et flèches/cursor pointant.
- 40,2–41,0 : sortie blur ; caption « Fais-moi confiance. » ; puis « pour mettre en ligne ton premier projet » (mots).
- 40,8–41,6 : fond blanc → dégradé bleu bas ; la mascotte quitte le coin et vient au centre (taille ≈270×300, y≈708–930) ; « Comment » (y≈335), boîte « CLOUDFLARE » (y≈410–500, x≈115–605).
- 41,8–42,4 : carte blanche « Le prompt » (x≈115–605, y≈552–670) : étoile Claude orange à gauche, titre « Le prompt » 34 px 700, sous-titre gris « Mettre en ligne ton premier projet » 22 px.
- 43,0–44,1 : « À bientôt ! » top (y≈180–220 ; « À » gris, « bientôt ! » serif italique bleu) ; plan fixe final.

## Audio
- Voix : française, claire, débit rapide (≈ 15 lignes en 44 s), timbre masculin jeune ; rea : TTS voice-over (64 %) / humain (27 %), F0 médian 175 Hz ; à confirmer à l'oreille.
- Musique : bed continue 0–43,43 s, 129,2 BPM (alt. 64,6/258,4), F majeur, beat_strength 0,08, coupée net à la fin ; source stock probable (non identifiée).
- Loudness -16,9 dBFS, peak -2,3 dBFS, silence 0 %.
- SFX (rea, 6 hits / 4 sons) : 3,92 click ; 4,60 click ; 5,00 click (ou 4,6 « Utilisateurs ») ; 8,60 pop ; 41,60 click ; 42,00 click. (Cohérent avec : apparition cartes, clics UI, fin CTA.)
- Transcription FR (whisper small, à corriger légèrement) : voir transcript D4.
