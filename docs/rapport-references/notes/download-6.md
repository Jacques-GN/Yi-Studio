# Notes d'analyse — Download 6 (55,23 s)

## Identité
- 720×1280, 30 fps, H.264, 55,23 s.
- Sujet : automatisation SEO multi-agents (style n8n) — « À 2h du matin, mon agent de recherche scanne tous les concurrents de ma ville… » : agents recherche → stratégie → rédacteur → correcteur → publication ; « à 7h tout est fait et ce soir à 2h ça recommence » ; CTA commentaire « SEO » pour recevoir l'automatisation.
- Style : **« canvas de workflow n8n » animé** — fond noir/brun très sombre avec grille, scène centrale = grand canvas bleu nuit (graphe de nœuds reliés par des courbes vertes/jaunes, nœuds principaux entourés de rouge/rose avec coche verte, curseur qui voyage), en-tête fixe en haut « VOLE MON ÉQUIPÉ D'AGENTS IA SEO » (blanc, gras, dernier bloc surligné rose/rouge), horloge centrale en haut (badge sombre arrondi avec lune/soleil + heure qui défile « 02:00 → 07:05 »), et **sous-titre en bas à gauche sur étiquette blanche arrondie à texte noir** (style « subtitle card ») y≈770–800, avec mots-clés surligné vert/rose.
- Aucune caméra, aucune voix incarnée : 100 % capture/maquette d'écran + motion code. rea (antérieurement, sans VLM) l'a classé « 3D/IA » : c'est faux, c'est du screen recording d'un workflow n8n + habillage.

## Mise en page
- **En-tête** (y≈50–75) : « VOLE MON ÉQUIPÉ D'AGENTS IA SEO » — sans 900 blanc ~26 px, tracking serré ; « AGENTS IA SEO » sur fond rose-rouge (#E8395A) angles vifs/légèrement arrondis, padding 4 px 8 px.
- **Badge heure** (centré y≈130–155) : pilule noire bord fin #2A2D33, icône lune jaune/soleil + texte « 02:00 » en blanc 800 ~24 px + petites icônes ; change à chaque plan (02:09, 02:16, 02:23, 02:29, 02:36, 02:42… 07:05) et passe en badge jaune à 07:01–07:05.
- **Canvas workflow** : grand rectangle bleu marine (#141C3A → #1B2448), x≈35–685, y≈170–740 (parfois plein cadre plus bas), avec grille de points ; nœuds = petites cartes (#1E2748, bord #2C3866, icône colorée, titre 11–13 px, sous-titre gris) ; nœuds actifs = bord rose/rouge 2–3 px + halo + coche verte ; liens = courbes de Bézier vertes (#3DDC84 / #2ECC71) ou jaunes (#F5C542) avec points de passage ; curseur blanc.
- **Sous-titre** : carte blanche arrondie (rayon 10 px, padding 6 px 12 px) ou parfois texte blanc sans carte selon le plan ; texte noir 800 ~26–28 px ; mots clés surlignés saumon/rose ou vert ; ancré à gauche (x≈70) ou centré ; ponctue la phrase mot par mot (« À 2h du » / « de recherche scanne » / « tous les concurrents »…).
- **Zoom/pan** : la caméra virtuelle zooms sur les nœuds actifs (ex. « Agent de recherche », « Agent stratégie », « Agent rédacteur », « Agent correcteur », « Publication ») ; les plans larges montrent tout le graphe (48 s).

## Palette (à mesurer — measure_d6.py)
- Fond général : #0A0908 / #0D0B0A (brun noir), halo bordeaux/brique très sombre en bas (#2A0F10).
- Canvas : bleu nuit #141C3A / #18224A.
- Nœuds : #1D2749, bord #32407A, texte blanc #EEF1F8, sous-titre #98A2C0.
- Actif : bord #F04E6E / #E8395A + glow rouge, coche #2ECC71.
- Liens : vert #3DDC84, jaune #F0B429.
- Accents : rose-rouge #E8395A (surlignage en-tête et mots), jaune #F5C518 (badge 07:01, surlignages), vert #2ECC71 (badges ✓), bleu #3B82F6 (nœud Comment / tag).
- Étiquette de sous-titre : #FFFFFF, texte #0B0B0C.

## Typographie
- En-tête : sans condensed/grotesque 900 (Anton/Inter Black-like) 24–28 px, blanc.
- Sous-titres : sans arrondi/géométrique 800 (Nunito/Inter-like) 26–28 px noir sur blanc.
- Nœuds : sans 600–700 11–13 px + sous-titres 9–10 px gris.
- Horloge : sans 800 tabulaire 22–24 px.

## Déroulé (repères 1 s)
- 0–3 s : en-tête + canvas n8n plein (plusieurs nœuds), puis zoom sur « Agent de recherche » (bord rouge, coche verte, « 02:03 ») relié à Lamba, Avisto Google, Fiches Maps ; captions « À 2h du » / « de recherche scanne » / « tous les concurrents ».
- 3–6 s : zoom : « Agent de recherche » → « Il lit leurs sites, » (02:16–02:23) ; liens vers « Sites », « Avis Google », « Fiches Maps » ; « leurs avis Google » / « et leurs fiches Maps ».
- 6–9 s : dézoom, plan large ; le curseur passe sur le nœud « Comparer » ; « Ensuite, il les compare » / « à mon site ».
- 9–12 s : zoom « Comparer » → « site » + « 6 recherches que je ne référence pas » → « nouvelles pages » ; « Il trouve six recherches » / « sur lesquelles ils apparaissent » / « je n'ai aucune page. ».
- 12–16 s : zoom « Agent stratégie » (bord rouge, « Recherche / mois », « Concurrence », « Monétisation ») ; « Mon agent stratégie » / « regarde combien de personnes » / « font chacune » / « de ces recherches ».
- 16–19 s : suite : « et choisit la meilleure. » ; zoom « Agent rédacteur » (icône main/crayon, « Rédige le page », branches « Mots-clés », « Ma voix », « Mes villes », « FAQ ») ; « Mon agent rédacteur » / « écrit cette page » / « de mon entreprise ».
- 19–24 s : zoom « Agent rédacteur » : nœuds « Mots-clés », « Ma voix », « Mes villes », « FAQ » ; « et le ton de ma marque. » / « Il ajoute les villes » / « où je travaille » / « aux questions ».
- 24–29 s : document « Rédige le page sur votre métier de la ville » (carte texte) ; zoom « Agent correcteur » (coche verte, « Vérifie la page ») + « Bonnes pratiques » relié à Google et ChatGPT ; « que mes clients me posent. » / « Ensuite, mon agent correcteur » / « la vérifie par rapport » / « aux bonnes pratiques » / « de Google et ChatGPT. ».
- 29–32 s : zoom « Agent correcteur » → « 2 choses à corriger » → « Corriger le titre » / « Ajouter une ville »/ « Ajouter une section FAQ » ; « Il trouve deux choses » / « à corriger » / « donc il renvoie la page ».
- 32–35 s : retour au « Agent rédacteur » ; le correcteur revient avec coche verte ; « au rédacteur. » / « Le rédacteur les corrige » / « elle passe. ».
- 35–40 s : zoom « Publication » (icône crayon, « Met la page en ligne ») relié à « En ligne sur mon site » ; nœuds « Ancienne page » / « Mise à jour » ; « Mon agent de publication » / « met la page en ligne » / « sur mon site. » / « Ensuite, il revient » / « sur une ancienne page » / « avec de nouvelles infos. ».
- 40–45 s : nœud central « Question à un LLM / demande » (icône bulle) connecté à Google, ChatGPT, « Mon entreprise » (logo) ; badges « Ils l'ont recommandée » / « Online est dans la réponse » ; « à côté demande » / « à Google ou à ChatGPT » / « qui appeler, mon entreprise est » / « dans la réponse. ».
- 45–49 s : zoom « Agents de nuit » (?) → nœud « Recommandation » ; « à 7h, tout est fait et ce soir, à 2h, ça recommence. » ; badge jaune « 07:01 » → « 07:05 » ; panneau « ✓ Tout est fait à 07:00 » ; plan large du workflow complet (48–49 s) ; caption « et ce soir, » / « ça recommence. ».
- 49–55,2 s : CTA — carte commentaire n8n-like (fond gris #2A2D31, « Tu veux cette automatisation ? », champ « 💬 Ajouter un commentaire… » avec bouton rouge « Publier ») ; « Si tu veux tester » / « cette automatisation » / « le mot « SEO » » (burne « SEO ») ; le texte « et je t'envoie tout le système ⬇ » ; « et je te l'envoie. ».

## Audio (rea — `data/download-6.json`, `extraits-rea/download-6.md`)
- RMS −17,0 dBFS, crête −1,3 dBFS, silence 3,6 %. Voix présente 0,75 du temps, f0 146 Hz (homme). Musique non détectée (5,4 % du temps) : bed discret probable, à définir (~110–125 BPM dub/tech).
- 32 SFX : click ×20, pop ×8, ding ×4 ; 15 sur entrée de sous-titre (ex. 2,24 / 2,98 / 4,02 / 4,51 / 5,27 … 45,51 / 49,66 s).
- 78 sous-titres OCR (médiane 4 mots, 62 lignes ≥ 2 mots), 311 cues.

## Règles de reproduction (style V6 « workflow canvas »)
- Fond noir brun, en-tête titre fixe avec bloc surligné, badge horloge centré qui défile, canvas bleu nuit en graphe, sous-titres sur étiquette blanche à texte noir en bas.
- Animer : zoom/pan du canvas vers chaque nœud actif (transitions cut ou léger blur), coches vertes qui pops, liens qui se tracent (stroke-dashoffset), curseur.
- Surligner dans les sous-titres : mots clés en saumon (#F7B3B3) ou vert ; « SEO » dans la barre de commentaire.
- CTA : maquette de champ de commentaire avec bouton rouge « Publier ».
