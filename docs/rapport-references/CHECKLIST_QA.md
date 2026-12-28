# Checklist QA — reproduction d'une vidéo de référence Yi-Studio

À dérouler avant chaque rendu final. Chaque ligne « mesurable » peut être
vérifiée avec `ffprobe`, `ffmpeg` ou une capture d'image.

## A. Format et technique

- [ ] Résolution **720×1280** (ou 1080×1920 / 2160×3840 en multiple exact de 1,5 / 3).
- [ ] **30 i/s** (pas de 29,97 ; pas de 25/60 sauf décision explicite).
- [ ] Conteneur MP4, vidéo **H.264 yuv420p**, audio **AAC 44,1 kHz** stéréo.
- [ ] Durée dans la cible de la famille : Short 34–55 s (D1 40,7 / D2 40,7 / D4 44,1 / D5 51,2 / D6 55,2 / D7 53,2 / D8 34,3) ou tutoriel 74 s (D9 74,0 ; D3 75,1).
- [ ] Aucune image noire accidentelle, aucun flux gelé > 0,3 s hors plan fixe final voulu.
- [ ] Download 7 ou toute variante 16:9 : bande utile 720×405 centrée (y 437–842), barres noires pures.

## B. Design (tokens)

- [ ] Palette conforme à `design-tokens.json` → `couleurs.<famille>` (vérifier 5 pixels au hasard : fond, carte, accent, encre, gris).
- [ ] Grille éventuelle : maille 48 px à 720p, trait 1–2 px, contraste faible (D4 clair `#DDDDDD`, sombre `#1C1D20`).
- [ ] Rayons : cartes ≈ 20–26 px ; PiP ≈ 22–28 px ; boîtes de mots-clés 8–12 px.
- [ ] Ombres douces uniquement (`0 12px 32–40px rgba(16,24,40,0.08–0.10)`), pas de bordure dure sur les cartes papier.
- [ ] Hiérarchie typographique : caption 34–48 px gras ; titres de cartes 26–34 px ; labels 16–24 px ; chiffres géants 58–110 px. Jamais plus de 2 familles de polices (sauf mono pour code/terminal).
- [ ] Safe areas : rien d'important sous y = 1160 ni au-dessus de y = 90 (UI TikTok/Reels/Shorts).

## C. Captions et texte

- [ ] Captions en français, orthographe et accents corrects (relire le SRT, corriger « Versel » → Vercel, « Cloud Code » → Claude Code, « JETGPT » → ChatGPT, etc.).
- [ ] 1 ligne à l'écran (2 max), 1 à 4 mots par groupe, jamais de phrase complète.
- [ ] Synchronisation mot à mot : le mot-clé surligné apparaît au moment où il est prononcé (vérifier 3 timestamps au hasard, tolérance ± 2 images).
- [ ] Style des mots-clés conforme à la famille : boîte bleue (D4), encadré vert (D2), boîte rouge (D1), pilule bleue (D5), surlignage orange (D9), surlignage jaune (D7), boîte blanche (D6), violet souligné (D8).
- [ ] Mots déjà prononcés grisés (sauf boîtes/surlignages qui gardent leur style), mot courant contrasté.
- [ ] Les maquettes UI contiennent du texte net et lisible (pas de capture d'écran floue).
- [ ] Aucun texte ne chevauche la mascotte / le PiP de manière illisible.

## D. Structure narrative

- [ ] Hook 0–3 s : promesse claire + visuel fort + caption d'accroche.
- [ ] Preuve chiffrée dans les 8 premières secondes (facture 96 280 $, 650 000 utilisateurs, 1 000 000 tokens, 40 000 → 650 000, etc.).
- [ ] Corps en 2–5 blocs / étapes / numéros, un composant visuel par bloc.
- [ ] CTA commentaire explicite dans les 8 dernières secondes : « Commente <MOT> » + maquette de commentaire/DM.
- [ ] Signature ou appel à l'abonnement (1–3 s) si la référence en a un.
- [ ] Question ou relance d'engagement (« Lequel tu installes en premier ? ») si style D2.

## E. Motion

- [ ] Entrée de carte : opacity 0→1 + y +20–30 px + scale 0,96→1 en 0,4–0,55 s (ease power3.out / ressort).
- [ ] Sortie : opacity→0 + blur 8 px en 0,25 s, ou coupe franche (V3/V6).
- [ ] Aucune animation qui bloque la lecture : compteurs 0,6–2,6 s max, barres en cascade rapide (stagger 0,06–0,08 s).
- [ ] Transitions dominantes conformes : cut / jump (D2, D3, D5), dissolve 0,3 s (D4), slide + flash (D7), wipe/dissolve (D9), cartes qui défilent (D8).
- [ ] Mouvement des captions : hard in mot à mot, pop 5 images à l'apparition d'un mot dans une boîte.
- [ ] Pas de mouvement linéaire mou : eased partout (sauf défilement horloge/curseur).

## F. Audio

- [ ] Loudness global entre −16 et −17,5 dBFS (cible −17), crête ≤ −1 dBFS (références : −0,5 à −3,0).
- [ ] Voix off claire et intelligible, débit rapide 2,8–3,4 mots/s (sauf V5 posé ~2,3 mots/s).
- [ ] Musique instrumentale continue, niveau 0,15–0,2 sous la voix ; coupée net ou fondu 0,3 s à la fin.
- [ ] SFX : `pop`/`click` sur apparition de texte/carte/icône (≥ 50 % des événements), `whoosh` sur transitions majeures ; volume relatif −12 à −6 dB sous la voix.
- [ ] Aucun clic, souffle, silence > 0,3 s (sauf respiration voulue), saturation ou coupure de voix.
- [ ] Calage SFX/image : ± 2 images (vérifier 3 SFX).
- [ ] Pas de musique avec paroles qui concurrence la voix.

## G. Vérification finale sur le MP4 rendu

```powershell
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,sample_rate,channels -of default=noprint_wrappers=1 out.mp4
ffmpeg -i out.mp4 -af loudnorm=print_format=summary -f null - 2>&1 | Select-String "Input Integrated|Input True Peak"
ffmpeg -ss 2 -i out.mp4 -frames:v 1 out_002.png   # répéter à 5 timestamps (début, 25 %, 50 %, 75 %, fin)
```

- [ ] `ffprobe` : h264, 720×1280, 30/1, aac 44100, 2 canaux, durée attendue.
- [ ] `loudnorm` : Input Integrated ≈ −17 LUFS (ou −16 à −18), True Peak ≤ −1 dBTP.
- [ ] 5 captures relues visuellement : pas de chevauchement, pas de texte hors cadre, couleurs conformes.
- [ ] Relire le fichier SRT/JSON des captions en entier une dernière fois.
- [ ] Le MP4 final n'est pas versionné dans git (dossier `out/` ignoré) et les références ne sont jamais commitées.
