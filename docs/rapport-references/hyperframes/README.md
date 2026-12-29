# Composition HyperFrames — Download 4 (famille V2 « papier quadrillé »)

Composition HTML/CSS/GSAP autonome, rendue par **HyperFrames** (Apache-2.0,
`npx hyperframes`). Elle reproduit Download 4 (44,1 s, 720×1280, 30 i/s) :
grille 48 px, cartes UI, mascotte line-art SVG, captions mot à mot
(boîtes bleues + serif italique), compteurs, barres hachurées, comparatif
Vercel / Cloudflare et CTA « Commente CLOUDFLARE ».

## Fichiers

| Fichier | Rôle |
|---|---|
| `index.html` | Stage HyperFrames (`data-composition-id="download4"`) et 9 scènes `.clip` (`data-start`, `data-duration`, `data-track-index` 1 ou 2), `#captions` (rempli par `app.js`, track 3), audio commenté (tracks 4 et 5). |
| `styles.css` | Tokens de Download 4 (couleurs, grille, cartes, pills, captions), styles des scènes et **ordre d'empilement** (`z-index` : hook 12, compare 11, why/platform/cta 10, captions 30). |
| `data.js` | Groupes de captions mot à mot (timestamps absolus en secondes) — **la seule partie à réécrire** pour une autre vidéo. |
| `app.js` | Construit les clips de captions (track 3), les barres, les curseurs, puis la timeline GSAP en pause exposée sur `window.__timelines.download4`. |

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
  - tracks 1 et 2 : scènes (hook, why et platform sur le track 2 ; les autres sur le track 1),
    chevauchements de 0,05–0,15 s ou fondus croisés plus longs (Hook→Cara, Why,
    Compare→CTA), ordre de peinture fixé par `z-index` (l'index de track ne le fixe pas) ;
  - track 3 : captions (générées par `app.js`, découpées en morceaux de 22 caractères max) ;
  - tracks 4 et 5 : réservés à la voix et à la musique (bloc `<audio>` commenté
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

## Rendus de contrôle (29/12/2026)

- `npx -y hyperframes@latest lint .` (0.10.80) → **0 erreur, 10 avertissements**
  (`composition_file_too_large` et 9 × `nested_structure_needs_subcomposition`,
  suggestions de sous-compositions, non bloquants).
- `npx -y hyperframes@latest render .` → 44,1 s, 720×1280, 30 i/s, ≈ 2,0 Mo,
  ≈ 1 min 20–30 s (compile 3 s, capture 65 s, encodage 7 s), **sans audio** ;
  sortie écrite hors dépôt (`%TEMP%`) pendant les contrôles.
- Le CLI recrée un dossier de cache **`.hyperframes/`** à chaque lint/render :
  il n'est pas versionné et doit être supprimé avant tout commit (pas de
  `.gitignore` ici).
- Comparaison image par image à la référence locale (images indexées `n`,
  `t = n/30`, mesure pixel, pas de vignettes) et correctifs : `z-index` par scène
  (le Hook passait sous la grille sombre de Cara pendant le fondu 3,15→3,33) ;
  sortie du Hook en paliers 3,15→3,33 ; fondu Why 8,20→8,44 (`power3.out`) ;
  sortie floutée de Cloudflare (décor 23,33→23,58, facture 23,36→23,58) et papier
  Platform 23,40→23,55 ; comparatif (Vercel estompé à 0,60 dès 39,27, cadre +
  curseur 39,26→39,50, pilule 39,37→39,47) ; sortie croisée Compare→CTA (papier
  40,82→40,88, contenu 40,84→41,02 ; CTA papier 40,82→40,94, dégradé
  40,96→41,26, mascotte 40,96→41,18, « Commente » 40,86→40,94, boîte CLOUDFLARE
  41,10→41,18, prompt 42,22→42,46) ; sous-titres (« Et » 23,37→23,73, « Et
  surtout » 23,73→23,90, « stresser » 38,77, « Commente / Cloudflare » 40,87 /
  41,13). Détail et écarts résiduels : rapport §7.1.

## Limites connues

- Polices Inter / Playfair Display / JetBrains Mono non embarquées : repli
  système, largeurs différentes (« Pourquoi ? » reste à 72 px mais plus large).
- Mascotte SVG générique (approximation du portrait line-art), pas le visage réel.
- Sous-titres approximés : groupes découpés en morceaux de 22 caractères, un seul
  morceau à la fois, sans flou d'apparition/sortie ; ex. « pas de facture surprise. »
  est coupé en « facture surprise. ». Chronologies calées à ±1–2 images.
- Audio absent (rendus muets) ; GSAP chargé par CDN (le fallback `vendor/` n'est
  pas fourni) ; moteur non branché dans `yi/runtimes.py`, non testé sur un autre poste.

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
