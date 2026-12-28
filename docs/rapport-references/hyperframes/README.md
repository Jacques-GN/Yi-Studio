# Composition HyperFrames — Download 4 (famille V2 « papier quadrillé »)

Composition HTML/CSS/GSAP autonome, rendue par **HyperFrames** (Apache-2.0,
`npx hyperframes`). Elle reproduit Download 4 (44,1 s, 720×1280, 30 i/s) :
grille 48 px, cartes UI, mascotte line-art SVG, captions mot à mot
(boîtes bleues + serif italique), compteurs, barres hachurées, comparatif
Vercel / Cloudflare et CTA « Comment CLOUDFLARE ».

## Fichiers

| Fichier | Rôle |
|---|---|
| `index.html` | Stage HyperFrames (`data-composition-id="download4"`) et 9 scènes `.clip` (`data-start`, `data-duration`, `data-track-index="1"`). |
| `styles.css` | Tokens de Download 4 (couleurs, grille, cartes, pills, captions) + styles des scènes. |
| `data.js` | Groupes de captions mot à mot (timestamps absolus en secondes) — **la seule partie à réécrire** pour une autre vidéo. |
| `app.js` | Construit les clips de captions (track 2), les barres, les curseurs, puis la timeline GSAP en pause exposée sur `window.__timelines.download4`. |

## Prérequis et lancement

- Node.js ≥ 22.19 et FFmpeg dans le `PATH` (voir `docs/OUTILS.md` / `docs/POSTE_DE_TRAVAIL.md`).
- GSAP est chargé depuis le CDN jsDelivr dans `index.html`. Pour un rendu
  hors-ligne : `npm i gsap`, copier `node_modules/gsap/dist/gsap.min.js` dans
  `vendor/gsap.min.js` et pointer le `<script>` dessus.

```powershell
# dans le dossier docs\rapport-references\hyperframes
npx hyperframes preview        # aperçu navigateur avec la timeline
npx hyperframes lint           # vérifie le contrat (clips, timeline, ids)
npx hyperframes render --output download4.mp4
```

Si `npx hyperframes` n'est pas encore installé : `npm i -g hyperframes` (ou
`npx -y hyperframes@latest …`). Les skills HyperFrames officiels s'installent
avec `npx hyperframes skills update` (cœur : `/hyperframes`, `/hyperframes-cli`).

## Contrat HyperFrames respecté

- Racine : `<div id="stage" data-composition-id="download4" data-start="0" data-width="720" data-height="1280">`.
- Chaque scène / caption : `.clip` avec `data-start`, `data-duration`, `data-track-index`.
  - track 1 : scènes (une à la fois, coupes franches ; légers chevauchements
    masqués par les fonds opaques) ;
  - track 2 : captions (générées par `app.js`) ;
  - tracks 3 et 4 : réservés à la voix et à la musique (bloc `<audio>` commenté
    dans `index.html`).
- Animation **seekable** : aucune animation CSS, aucun `setTimeout` ; tout passe
  par `gsap.timeline({paused: true})` enregistrée dans
  `window.__timelines['download4']`. Les compteurs utilisent `onUpdate` (rejoué
  correctement lors du seek avant/arrière).

## Audio

Le kit est livré sans audio. Déposer `vo.mp3` et `music.mp3` dans `assets/`,
décommenter les deux `<audio>` en bas de `index.html`, et caler les timestamps
de `data.js` sur le JSON mot-à-mot de whisper.cpp. Cibles : mix ≈ −17 dBFS RMS,
crête ≈ −1 à −3 dBFS, musique à 0,15–0,2, 129 BPM (comme Download 4).

## Réutiliser pour une autre famille de styles

Le moteur (`buildCaptions` + contrat timeline) est commun à toutes les
références. Pour changer de famille :

- **V3 Motion IDE (Download 2)** : remplacer les fonds `.paper` par
  `#0C0F18` + grille `#161B26` ; caption en haut avec encadrés verts (ajouter
  `.cap .w.box { border-color:#4EAE66; background:transparent; }`) ; ajouter un
  composant « timeline 6 pistes » en track 1.
- **V4 sombre néon (Download 1 / 8)** : fond `#0C0712` + halo violet, bandeau
  marque + pilule `GRATUIT`, mascotte cartoon, gros chiffres 90–110 px.
- **V5 éditorial (Download 7)** : bande 16:9 centrée (y 437–842) dans un fond
  noir, carte crème + photo N&B + serif italique + surlignage jaune `#E6EE2A`.
- **V6 workflow (Download 6)** : canvas bleu nuit + nœuds + badge horloge +
  captions sur étiquette blanche (voir `../notes/download-6.md`).
- **V7 tutoriel (Download 9)** : fond beige `#EFE9DF`, mockups macOS, PiP photo
  arrondi, captions surlignées orange `#F45C10`.

Voir `../notes/` pour le détail de chaque référence et le rapport principal
`../../RAPPORT_RETRO_INGENIERIE_REFERENCES.md`.
