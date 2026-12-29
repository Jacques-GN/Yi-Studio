# Kit Remotion — reproduction des références Yi-Studio

Projet Remotion autonome (720×1280, 30 i/s) contenant :

- `src/theme.ts` — tokens (couleurs des 9 références, polices, durées d'animation) ;
- `src/components/` — briques réutilisables :
  - `PaperGrid` (papier quadrillé 48 px, clair / sombre / dégradé CTA),
  - `KineticCaption` (sous-titre mot à mot, boîtes bleues, serif italique, surlignage),
  - `Card` (carte ressort + sortie flou), `Pill` / `Stamp`, `MascotLineArt` (SVG),
  - `CountUp`, `DataViz` (`LineChart`, `BarChart` hachuré, `Gauge`, `HBar`, `CheckPop`),
  - `BrandLogos` (Vercel, Cloudflare, Claude) ;
- `src/data/download4Captions.ts` — groupes de sous-titres de Download 4 (temps absolus
  en secondes, styles `box` / `serif`) et `captionGroupsFor(from, to)` ;
- `src/scenes/Download4.tsx` — **exemple complet de 44,1 s** reproduisant Download 4
  (Vercel vs Cloudflare) : 9 scènes, captions calées sur la voix, compteurs,
  barres, comparatif et CTA « Commente CLOUDFLARE » ;
- `src/scenes/StyleShowcase.tsx` — planche de 9 s montrant les briques des
  familles V2, V3, V4 et V5/V7.

## Démarrer

```powershell
cd docs\rapport-references\remotion
npm install
npm run studio          # aperçu interactif
npm run render:download4
npm run render:showcase
npm run still:download4 # PNG de l'image 150
```

Node.js ≥ 18 (testé avec Node 24.17 / npm 11.13). `npx remotion browser ensure`
installe Chrome headless si besoin.

## Rendus de contrôle (29/12/2026)

- `npm install` → Remotion 4.0.552 (versions verrouillées dans `package-lock.json`) ;
- `npm run typecheck` → OK ; `npm run render:download4` → `out/download4.mp4`,
  1323 images, 720×1280, 30 i/s, 44,1 s, H.264 `yuv420p`, ≈ 1,5 Mo, 1 à 2 min,
  **sans audio** ; `npm run render:showcase` (planche 9 s, ≈ 0,3 Mo) et
  `npm run still:download4` (PNG image 150) → OK. Les images intermédiaires
  sont en PNG dans `remotion.config.ts` : avec le format JPEG, l'encodeur
  sortait en `yuvj420p` (plage complète) malgré `yuv420p` demandé.
- `out/`, `node_modules/` et `public/audio/` sont ignorés par `.gitignore` et ne
  sont jamais versionnés.
- Le rendu a été comparé image par image à la référence locale (images indexées
  `n`, `t = n/30`, mesure pixel, pas de vignettes) et corrigé : ordre de rendu
  des scènes (Hook au-dessus de Cara, comparatif au-dessus du CTA), fondus
  papier (Hook 3,15→3,33 ; Why 8,20→8,45 ; Compare→CTA 40,80→41,02), minutages du
  comparatif (Vercel estompé à 0,60 dès 39,30 ; cadre 39,27→39,50 ; pilule
  39,38→39,47), CTA (titre 40,82→40,92 ; boîte CLOUDFLARE 41,10→41,17 ; mascotte
  40,95→41,18 ; prompt 42,22), sous-titres (« Et » hors du fondu de Platform dès
  23,40, « Et surtout » 23,73→23,90, « stresser » 38,77, « Commente / Cloudflare »
  40,87 / 41,13). Détail et écarts résiduels : rapport §7.1.

## Audio (voix + musique)

Le kit est livré **sans audio** (les fichiers de référence ne sont pas versionnés).
Pour la bande-son :

1. générer la voix off FR (ElevenLabs, Minimax, Fish Audio, ou voix du créateur) ;
2. télécharger une musique instrumentale 120–145 BPM (ou 83 BPM pour un ton
   éditorial comme Download 7) ;
3. déposer `vo.mp3` et `music.mp3` dans `public/audio/` ;
4. décommenter le bloc `<Audio>` dans `SceneAudio` (en tête de `Download4.tsx`) ;
5. caler les timestamps des mots sur le JSON mot-à-mot de whisper.cpp
   (`--output-json-full`) : chaque entrée `{text, start}` du tableau `words`
   correspond à un mot.

Niveaux mesurés sur les références : mix global ≈ −17 dBFS RMS, crête ≈ −1 à −3 dBFS ;
musique ≈ −24 à −20 dBFS sous la voix (volume 0,15–0,2 dans Remotion).

## Adapter à une autre référence

1. Copier `scenes/Download4.tsx` en `scenes/DownloadN.tsx`.
2. Récupérer les timestamps dans `../data/download-N.json` (champs `packaging.text_cues`,
   `audio.sfx_events`) et `../transcripts/download-N.srt`.
3. Remplacer les tableaux `words` par le texte corrigé de la référence (voir `../transcripts/`).
4. Choisir les couleurs dans `theme.ts` (`COLORS.dN`).
5. Déclarer la nouvelle `<Composition>` dans `src/Root.tsx`.

## Limites connues

- Les polices sont celles du système si Inter / Playfair Display / JetBrains Mono
  ne sont pas installées. Installer les polices (Google Fonts) ou utiliser
  `@remotion/google-fonts` pour un rendu identique. Sans elles, les largeurs
  changent (« Pourquoi ? » reste à 72 px mais plus large, la boîte CLOUDFLARE
  du CTA est plus étroite que dans la référence).
- `MascotLineArt` est une approximation vectorielle du portrait line-art de
  Download 4 : remplacer par le SVG original du créateur pour une fidélité au pixel.
- Les sous-titres sont approximés : groupes découpés en morceaux d'au plus 22
  caractères, un seul morceau à la fois, sans flou d'apparition/sortie ; l'algorithme
  exact de la référence n'est pas répliqué (ex. « pas de facture surprise. » est
  coupé en « facture surprise. »). Les chronologies sont calées à ±1–2 images.
- L'audio n'est pas branché (`SceneAudio` renvoie `null`) : les rendus sont muets.
- Le kit n'est pas branché dans `yi/runtimes.py` et n'a pas été testé sur un autre
  poste que le poste de développement.
- Les maquettes (site « Know Your Honey », fenêtres Craft Anything, Claude Desktop,
  canvas n8n…) ne sont pas toutes implémentées ici : voir les notes par vidéo
  (`../notes/`) pour leur description et les reconstruire en JSX/CSS.
