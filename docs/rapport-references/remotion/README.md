# Kit Remotion — reproduction des références Yi-Studio

Projet Remotion autonome (720×1280, 30 i/s) contenant :

- `src/theme.ts` — tokens (couleurs des 9 références, polices, durées d'animation) ;
- `src/components/` — briques réutilisables :
  - `PaperGrid` (papier quadrillé 48 px, clair / sombre / dégradé CTA),
  - `KineticCaption` (sous-titre mot à mot, boîtes bleues, serif italique, surlignage),
  - `Card` (carte ressort + sortie flou), `Pill` / `Stamp`, `MascotLineArt` (SVG),
  - `CountUp`, `DataViz` (`LineChart`, `BarChart` hachuré, `Gauge`, `HBar`, `CheckPop`),
  - `BrandLogos` (Vercel, Cloudflare, Claude) ;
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
```

Node.js ≥ 18 (testé avec Node 24). `npx remotion browser ensure` installe
Chrome headless si besoin.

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
  `@remotion/google-fonts` pour un rendu identique.
- `MascotLineArt` est une approximation vectorielle du portrait line-art de
  Download 4 : remplacer par le SVG original du créateur pour une fidélité au pixel.
- Les maquettes (site « Know Your Honey », fenêtres Craft Anything, Claude Desktop,
  canvas n8n…) ne sont pas toutes implémentées ici : voir les notes par vidéo
  (`../notes/`) pour leur description et les reconstruire en JSX/CSS.
