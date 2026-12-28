# Notes d'analyse — Download 1 (« Download.mp4 », 40,67 s)

## Identité
- 720×1280, 30 fps, H.264, 40,67 s.
- Sujet : « Craft Anything » (repo `storytold/craft-anything`, licence MIT, ★ 43,2k) — l'équipe derrière les recréations d'apps Adobe/Microsoft sort une app gratuite de reverse engineering : on pointe un site, on demande de le recréer, l'agent explore chaque page/couleur/police/espacement, Claude Code reconstruit une nouvelle version, puis compare ta version à l'originale jusqu'à 93 % de ressemblance ; CTA : « commente CLONE et je t'envoie le lien directement ».
- Style : **« dark UI + mascotte cartoon + néon rouge »**. Fond charbon (#1A1B1D) avec grille de points et halo rouge sombre, énormes traces d'icônes d'apps (Photoshop, Illustrator, Premiere, After Effects, Lightroom…) floutées en arrière-plan ; la mascotte cartoon (homme bouclé barbu, pull rouge, main levée qui pointe le doigt vers le haut) est en bas au centre dans presque tous les plans ; au-dessus s'empilent des cartes UI (fenêtre ArtCraft/Craft Anything, cartes dépôt GitHub, éditeur de code, site « Know Your Honey », hélice d'ADN, graphe). Presque tout est dessiné/animé par code (HTML/CSS/SVG/JS), les maquettes sont des captures d'UI réelles stylisées (site busybeehoney.com, fenêtres d'app).

## Palette (à mesurer au pixel — measure_d1.py)
- Fond : #1A1B1D / #17181A, points de grille sombres, halo rouge bordeaux #3A0E14 derrière la mascotte.
- Accent principal : **rouge néon / cramoisi** (#E5344A / #EE2B4A à mesurer) pour les boîtes de surlignage des mots-clés dans les captions, les badges (« DANGER », « 100 % GRATUIT », « GRATUIT 0 € », « CLONE »).
- Accent secondaire : cyan/bleu (#38BDF8 / #2AA9F2) pour la 2ᵉ boîte du prompt et le lien GitHub, jaune moutarde pour les badges d'alerte.
- Encre : blanc #F5F5F5, gris #9CA3AF, cartes #232528 / #2A2C30, bordures #35383D.
- Mascotte : peau rose pêche, cheveux bruns bouclés, barbe brune, pull rouge #D62D3A, col et t-shirt noirs.

## Typographie
- Captions : sans (Inter/Manrope-like) 600–700, ~34–38 px, centrées vers y≈760–790 (juste au-dessus de la mascotte), en 1–2 lignes ; mots déjà prononcés gris clair, mot actif blanc, **mot-clé dans un rectangle rouge arrondi (rayon 4–6 px, padding 4–10 px) avec texte blanc** — parfois le mot est en rouge souligné (ex. « reverse engineering », « fou. », « n'importe quoi. »), parfois surligné jaune translucide.
- UI : sans 500–700 (titres de cartes 26–34 px), mono pour le code et les chemins, badges 700 12–16 px.
- Titre de la carte de départ : « ArtCraft » + sous-titre « Recréer un site, depuis son URL » ; icône PNG (oiseau) ; compteur GitHub ★ 43,2k ; licence MIT.

## Kit d'éléments
1. **Mascotte cartoon** (SVG/illustration) : buste, pull rouge, col noir ; 3–4 poses (main levée index, main ouverte, doigt sur la tempe, pouce, coudes au sol). Toujours centrée en bas, occupe y≈840–1230 (≈ 380 px de haut), fond transparent, contour fin sombre.
2. **Grille d'icônes d'apps** en arrière-plan : tuiles arrondies Adobe (Ps, Ai, Pr, Ae, Lr, etc.) + Microsoft (Word, Excel, PowerPoint…) floues, avec parfois une icône nette au 1er plan.
3. **Fenêtre Craft Anything** (app desktop) : barre de titre macOS (3 pastilles rouge/jaune/vert) « Craft Anything », onglets « Interface » / « … », formulaire :
   - « **Que voulez-vous recréer ?** » — « Choisissez quoi recréer, dites ce que vous voulez, puis appuyez sur Démarrer » ;
   - 4 modes en pilules : « Un site web » (actif, bleu), « Une appli », « Un jeu », « Rien — partir de zéro » ;
   - champ « Tapes l'adresse du site web : https://… » ;
   - zone « Dites ce que vous voulez » (textarea rouge) avec exemple « Re-crée ce site » ;
   - ligne « Construit par [Automatique (Claude Code) ▾] » + bouton blanc « ▷ Démarrer » ; mention « l'agent fait un nouveau dossier : ~/Documents/Craft Anything ».
   - Étapes : ① Étudier (barre de progression + liste de pages capturées) → ② Construire → ③ Vérifier (barre de ressemblance %) → ④ Prêt.
4. **Carte dépôt GitHub** (`storytold/craft-anything`) : icône, étoiles 43,2k, MIT, badge « GRATUIT 0 € » incliné en tampon rouge.
5. **Site cible « KNOW YOUR HONEY »** (busybeehoney.com) : hero beige/brun avec pot de miel en costume de cowboy (mascotte miel), titre serif « KNOW YOUR HONEY », ticker défilant, grille de produits (cartes colorées), page produit. Sert de « cobaye » de reverse engineering.
6. **Hélice d'ADN** horizontale (double hélice rouge/rose avec paires colorées) : chaque nœud = un attribut mesuré (page, couleur, espacement, typographie) ; se remplit au fil des pages analysées (compteur « 0/24 pages », « 9/24 pages », « 23/24 pages »).
7. **Éditeur de code** (VS Code-like sombre) : lignes `const…`, `import…`, `Write(index.html)`, `Write(src/App.tsx)`, `Write(src/styles.css)` avec coches vertes, log « ▷ Nouvelles ⇒ créer », « ▷ ▶ Prêt ».
8. **Comparateur** : deux vignettes côte à côte « ORIGINAL » / « TA VERSION » avec barre « Ressemblance 47 % → 68 % → 87 % → 91 % → 93 % » + tableau de différences (paires de bases).
9. **Panneau d'installation** : « Craft Anything v0.6.1 · License MIT », filtres Windows / macOS / Linux, bouton vert « Télécharger pour macOS », commandes `git clone`, `node`, `npm`, lien GitHub `github.com/storytold/craft-anything`, badge « GRATUIT 0 € ».
10. **Panneau commentaires / DM** : liste de commentaires (avatars, « CLONE »), champ « Ajouter un commentaire… [Publier] » ; bulle de message « voici le lien » avec carte dépôt + bouton « Télécharger ».

## Déroulé (repères 1 s)
- 0–2 s : carte GitHub « ArtCraft » en haut (x≈35–690, y≈120–185) ; grille d'apps Adobe au centre (Ai, Ps, Ae, Pr…) ; « L'équipe » (mascotte main levée) → « toutes » → « d'Adobe et de Microsoft » (boîtes rouges « d'Adobe » / « Microsoft »).
- 2–4 s : la grille d'apps se remplit (Ai, Ps, Pr, Ae + Microsoft Word/Excel/PowerPoint) ; un « X » rouge / éclair barre l'écran ; « vient de sortir » → « un truc de fou. » (boîte rouge « fou. »).
- 4–6 s : alerte « DANGER » (bandeaux jaunes + tampon rouge, éclair) sur la grille d'apps ; « Ils ont créé une appli gratuite » (boîte rouge « gratuite ») ; fenêtre noire avec cadre bleu qui s'ouvre.
- 6–9 s : site « KNOW YOUR HONEY » en carte (titre serif, pot de miel cow-boy, fond sombre) avec badge rouge « 100 % GRATUIT » ; « qui te permet de » ; puis vue inclinée en perspective ; « du reverse engineering » (surligné rouge) ; site en 3D + reflet ; « et de reconstruire ».
- 9–11 s : 2 fenêtres « Know Your Honey » côte à côte, panneaux « Données » (listes) + « Output » (logs verts) ; « n'importe quoi. » (boîte rouge).
- 11–12 s : médaillon central icône Craft Anything (oiseau sur fond bleu-violet) + titre « Craft Anything » + badge « storytold / craft-anything » + « ★ 43,2k · MIT · Apach… 2.0 » ; anneau rouge pointillé autour ; « Ça s'appelle **Craft** ».
- 12–15 s : fenêtre Craft Anything plein cadre (formulaire décrit ci-dessus) ; « Tu la pointes sur n'importe quel » (boîte rouge « pointes ») → « site, appli ou bien » (« appli ») → « jeu. » ; « tu lui dis ce que tu veux, genre » (« dis ») ; lien busybeehoney.com saisi ; le site apparaît dans le champ.
- 15–18 s : champ d'URL surligné rouge + vignette du site + bouton « Démarrer » avec curseur ; « recréer ce site » en rouge dans la zone « Dites ce que vous voulez » ; « et t'appuies sur **Démarrer.** » (« Démarrer » en boîte rouge) ; écran de progression (Étudier → Construire → Vérifier → Prêt ; barre Ressemblance).
- 18–23 s : vue « Étudier » : page « Know Your Honey » + vignettes de pages qui s'accumulent en grille (plusieurs captures du site) ; « Il parcourt tout le site d'origine » (« d'origine » boîte rouge) ; « et note chaque **page**, » (« page ») ; ADN + « 0/24 pages » ; « chaque **couleur**, chaque » ; « et chaque **espacement.** » ; ADN rempli (9/24 → 23/24 pages), paires colorées ; « Ensuite, ton ».
- 23–28 s : vue « Construire » : ADN au-dessus + éditeur de code VS Code (barre latérale, lignes Write(…), terminal) ; « prend le relais et en **construit** une toute nouvelle » ; fichier `index.html` ; site Know Your Honey reconstruit dans une fenêtre ; « dans le **langage** que tu veux. » + roue des langages (Rust, Ruby, Go, Swift, Kotlin, Python, Java, C#…, « Rust » surligné).
- 28–31 s : vue « Vérifier » : panneau progression (Étudier ✓, Construire ✓, Vérifier en cours) + pastille icône Craft ; « Une fois que c'est construit, **Craft Anything** … » ; « compare **ta version à l'originale** » ; comparateur double + « Ressemblance 47 % » (rouge), « 81 % », « 93 % » (rouge/vert).
- 31–35 s : comparateur 68 % → 87 % → 91 % → 93 % ; barres rouges/vertes, ADN ; « et continue **jusqu'à ce que les deux soient quasiment identiques.** » (« quasiment ») ; « C'est entièrement gratuit et open source ».
- 35–40 s : carte GitHub `storytold/craft-anything` (★ 43,2k, MIT, « Connecte comment marche l'organe tout logiciel, sans rien installer ») + tampon rouge « GRATUIT 0 € » ; « Donc si tu veux le tester **toi-même,** » ; panneau « Craft Anything v0.6.1 [Installé] » avec onglets OS (Windows, macOS actif, Linux), bouton vert « Télécharger pour macOS », tile « CLI » `git clone https://github.com/storytold/craft-anything.git` + « GRATUIT 0 € » ; « et je ».
- 40–41,7 s : panneau commentaires (avatars ronds, texte « CLONE ») + champ ; « et je t'envoie le **lien** directement. » ; 41 s : carte dépôt « Craft Anything » + panneau commentaires ; bulle « voici le lien » avec carte dépôt + bouton « Télécharger ».

## Audio (rea — `data/download.json`, `extraits-rea/download.md`)
- Voix française rapide (TTS ou voix-off) ; rea ne la détecte pas (f0 184,5 Hz). Musique de fond énergique non détectée (bed à caler ~130 BPM, non identifié).
- 31 SFX : pop ×20, other ×3, ding ×3, whoosh ×2, click ×3 ; 20 SFX sur texte (18 `label_in`, 1 `subtitle_in`).
- RMS −16,9 dBFS, crête −0,5 dBFS. 12 sous-titres OCR (médiane 2 mots), 593 cues OCR. Durée rea 41,9 s contre 40,67 s ffprobe (se fier à ffprobe).
- Captions : voir cues ; mots-clés souvent surlignés rouge (boîte `#C01824`).

## Règles de reproduction (style V4 « dark néon rouge + mascotte cartoon »)
- Fond #1A1B1D, grille de points, aplats d'icônes d'apps floutés, halo bordeaux derrière la mascotte.
- Mascotte cartoon en bas au centre (≈ 360–400 px de haut), toujours présente sauf gros plans UI ; 4 poses.
- Caption centrée y≈770, 34–38 px 600–700 ; mots clés en boîte rouge #E5344A ou texte rouge ; 1–2 lignes max.
- Les cartes UI sont des maquettes HTML/CSS réalistes (fenêtres macOS, cartes GitHub, captions du site cible) ; transitions par slide/scale + blur ; toujours un badge/tampon rouge incliné pour les moments « GRATUIT ».
- SFX + voix off ; musique énergique.
