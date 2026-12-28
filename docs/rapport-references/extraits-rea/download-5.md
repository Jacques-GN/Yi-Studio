# Extraction rea-video — download-5

- fichier : Download 5.mp4 — 720x1280, 30.0 fps, 51.2 s, h264, ratio 9:16
- encoder/container : AVC Coding / mov,mp4,m4a,3gp,3g2,mj2
- verdict rea : Mixed production: 3D render 68% + AI-generated video 32% (32% of the duration lacks evidence for live action vs AI, to confirm); overlays: styled text, text labels, static graphics, subtitles, title (composited in code / an editor); audio: 26 sound effects; packaging: 46 subtitle lines, styled text ×7, text labels ×166, 23 sound effects land on text / sticker pops
- confiance : 0.506 ; plan moyen 3.41 s ; 15 plans
- production : cg_3d 68% (34.93 s) ; ai_video 32% (16.27 s)
- overlays : huazi, label, static_graphic, subtitle, title
- transitions : {"blur": 3, "cut": 6, "jump": 4, "start": 1, "wipe": 1}

## Résumé packaging (rea)
- 46 subtitle lines (middle/top, up to 2 rows): white text, line height 3.0%; entrance: hard in×29, fade in×4, slide in×4, type-on×4, scale pop×1; keywords change colour as they are spoken
- styled text ×7 (multi-colour / gradient, pop-in entrance, large size, blue fill): "HyperFrames", "threejs", "MONTAGE", "T", "RE", "roughjs" …
- text label ×166 (2 of them follow an object): "Voici", "FFmpeg", "Claude Code", "10", "Q9", "rembg" …
- SFX hits on: text label in ×14, subtitle in ×9
- Placed by spoken line ×9 (with new wording they follow the line, not the old second): text label "FFmpeg" → 0.7s into "FFmpeg", on "ffmpeg", text label "chaque" → 2.2s into "chaque mot", on "chaque", styled text "HyperFrames" → 0.8s into "10 depots" …
- 1 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): text label "Q9" 9.0–41.1s (3 spans)

## Plans
| # | début | fin | durée | transition | type rea | événements motion |
|---|---|---|---|---|---|---|
| 1 | 0.0 | 3.067 | 3.067 | start | ai_video | 0 |
| 2 | 3.067 | 4.433 | 1.367 | jump | cg_3d | 0 |
| 3 | 4.433 | 6.0 | 1.567 | jump | cg_3d | 5 |
| 4 | 6.0 | 8.6 | 2.6 | cut | ai_video | 0 |
| 5 | 8.6 | 14.367 | 5.767 | cut | cg_3d | 10 |
| 6 | 14.367 | 24.667 | 10.3 | jump | cg_3d | 9 |
| 7 | 24.667 | 27.367 | 2.7 | wipe | ai_video | 0 |
| 8 | 27.367 | 32.8 | 5.433 | jump | cg_3d | 5 |
| 9 | 32.8 | 34.1 | 1.3 | cut | ai_video | 0 |
| 10 | 34.1 | 38.133 | 4.033 | cut | cg_3d | 4 |
| 11 | 38.133 | 41.9 | 3.767 | blur | cg_3d | 8 |
| 12 | 41.9 | 44.133 | 2.233 | blur | ai_video | 0 |
| 13 | 44.133 | 46.6 | 2.467 | blur | ai_video | 0 |
| 14 | 46.6 | 48.5 | 1.9 | cut | ai_video | 0 |
| 15 | 48.5 | 51.2 | 2.7 | cut | cg_3d | 0 |

## Textes OCR par plan (dédupliqués, horodatés)
- plan 1 (0.0–3.067) : Voici [0.0] | 10 depots [0.5] | gratuits [0.5] | FFmpeg [0.5] | Claude Code [0.5] | 10 [0.5] | Q9 [0.5] | Whisper [1.0] | HyperFrames [1.0] | GSAP [1.0] | roughjs [1.0] | claude-video [1.0] | earshot [1.0] | rembg [1.0] | GitHub [1.0] | threejs [1.5] | Blender [1.5] | tes [2.0] | BO [2.0] | avec [2.5] | Code [3.0]
- plan 2 (3.067–4.433) : 10 depots [3.5] | gratuits [3.5] | Rush brut [3.5] | REC 00:00:03 [3.5] | brut [3.5] | Monte+ 3D [4.0] | REC00:00:04 [4.0] | 10 oubils [4.0] | jusqu'a [4.0] | Q9 [4.0]
- plan 3 (4.433–6.0) : 10 depots [4.5] | gratuits [4.5] | Monte + 3D [4.5] | 10 outils [4.5] | Ia3D [4.5] | 3D [4.5] | Q9 [4.5] | tous les installer [5.0] | tous [5.0] | installer [5.5]
- plan 4 (6.0–8.6) : et le [6.0] | utile [6.5] | ce n'est [7.0] | qui fait [7.5] | le montage [8.0] | video [8.5]
- plan 5 (8.6–14.367) : Couper [9.0] | FFmpeg [9.0] | ton [9.5] | Q9 [10.0] | enleve [11.0] | Reprise ratee [11.5] | et [11.5] | tes [12.0] | reprises [12.5] | Caler [13.0] | chaque mot [13.0] | Branche sur [13.0] | ton Claude [13.0] | tu le branches [13.0] | les sous-titres [13.0] | caler [13.0] | PC [13.5] | directement a [13.5] | sous-titres [13.5] | Mac [14.0] | Claude [14.0] | doit [14.0]
- plan 6 (14.367–24.667) : Caler [14.5] | chaque mot [14.5] | quand [14.5] | tu [14.5] | Q9 [14.5] | tu  dis chaque [15.0] | chaque [15.0] | Trans [15.5] | Whisper [15.5] | mot [15.5] | Transcrire [16.0] | venir [16.5] | ta [17.0] | 16,70 s [17.5] | 17,02 s [17.5] | ng [18.0] | dis [18.0] | 16,70 [18.0] | S [18.0] | 17,18 s [18.0] | 17,34 [18.0] | 17,57 s [18.0] | 100 % en local [18.5] | ordinateur [18.5] | Le moteur [19.0] | Hype [19.0] | HyperFrames [19.0] | Ensuite [19.0] | a [19.5] | le moteur [20.0] | qui [20.5]
- plan 7 (24.667–27.367) : Animer [25.0] | GSAP + roughjs [25.0] | GSAP [25.0] | Q9 [25.0] | Claude Code [25.5] | gere ba prospection [25.5] | Trouver [25.5] | Trnr [25.5] | Contacter [25.5] | toute [25.5] | gere ta prospection [26.0] | Trrnrer [26.0] | Trier [26.0] | Contactera [26.0] | grace [26.0] | chaque [26.0] | Contacterd [26.5] | cet [26.5] | au [26.5] | qui [27.0] | ta [27.0]
- plan 8 (27.367–32.8) : Animer [27.5] | GSAP + roughjs [27.5] | roughjs [27.5] | Q9 [27.5] | dessine [28.5] | Rush [29.0] | schemas [29.0] | BO [29.0] | La Ii [29.5] | Commente [29.5] | D'ailleurs [29.5] | La liste [30.0] | dans tes DM [30.0] | MONTAGE [30.5] | 10 depots GitHub [31.5] | FFmpeg,Whisper, HyperFrames, GSAP.. [31.5] | + Ie guide [31.5] | + le guide [32.0] | FFmpeg, Whisper, HyperFrames, GSAP.. [32.5]
- plan 9 (32.8–34.1) : Sauf [33.0] | ne voit [33.5] | monte [34.0]
- plan 10 (34.1–38.133) : Des yeux [34.5] | claude-video [34.5] | Q9 [34.5] | des [35.0] | regarde [35.5] | image 358 / 1 556 [36.0] | video [36.0] | image 747 / 1 556 [36.5] | par [36.5] | Commente [37.0] | COPI [37.0] | sotal plun [37.0] | image 1318 / 1 556 [37.0] | et [37.0] | BQ [37.0] | OpenWorker [37.5] | Leplus utile des 10 [37.5] | utile [37.5] | OpenWorke [38.0] | Le plus utile des 10 [38.0] | 10 [38.0]
- plan 11 (38.133–41.9) : Des oreilles [38.5] | earshot [38.5] | Q9 [38.5] | 08:01 [39.0] | Video [39.0] | Bruitages [39.0] | des [39.0] | 00:00 [39.5] | 00:01 [39.5] | 00:02 [39.5] | 00:03 [39.5] | 00:04 [39.5] | 0:03 [40.0] | que [40.0] | 02 [40.5] | bruitage [40.5] | Bruitagese [41.0] | image d'ecart [41.0] | pile [41.0] | 0:00 [41.5] | sur [41.5] | BQ [41.5]
- plan 12 (41.9–44.133) : Detour [42.0] | rembg [42.0] | BO [42.0] | Detourer [42.5] | te [42.5] | pour [43.0] | Q9 [43.0] | T [43.5] | RE [43.5] | titre [43.5] | toi [44.0] | BQ [44.0]
- plan 13 (44.133–46.6) : La 3D [44.5] | threejs + Blender [44.5] | 3D [44.5] | threejs [45.0] | three.js [45.0] | threejs. [45.5] | Blender [45.5] | Q9 [45.5] | pilote [46.0] | pilote par Claude Code [46.5] | Code [46.5]
- plan 14 (46.6–48.5) : 10 outils [47.0] | et un [47.5] | moteur [48.0]
- plan 15 (48.5–51.2) : FFmpeg [48.5] | Whisper [48.5] | HyperFrames [48.5] | La liste [49.0] | dans tes DM [49.0] | GSAP [49.0] | roughjs [49.0] | claude-video [49.0] | earshot [49.0] | rembg [49.0] | threejs [49.0] | Blender [49.0] | pas [49.0] | BQ [49.0] | Commente [49.5] | MONTAGE [49.5] | three.js [49.5] | rough.js [50.0] | Q9 [50.0] | Baptiste Simard [50.5] | Tictadee [50.5] | La liste des 10 depots + le guide [51.0]

## Pistes de texte (packaging.text_cues) — indices par bande
- ('label', 'middle', 0) : 61 cues ; 0.0–49.2 ; ex. « Voici » (fill #f7fbfc, anim_in None, anim_out cut_out, reveal False)
- ('label', 'bottom', 5) : 19 cues ; 0.5–51.1 ; ex. « Q9 » (fill #a4987c, anim_in None, anim_out None, reveal False)
- ('label', 'middle', 15) : 13 cues ; 4.0–51.2 ; ex. « jusqu'a » (fill #030303, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'top', 1) : 12 cues ; 0.2–51.2 ; ex. « 10 depots » (fill #f8f9fb, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 16) : 9 cues ; 17.5–24.7 ; ex. « quand » (fill #4f5253, anim_in fade, anim_out None, reveal False)
- ('label', 'middle', 3) : 9 cues ; 0.4–51.2 ; ex. « Claude Code » (fill #f7fbfc, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'top', 2) : 8 cues ; 0.3–51.2 ; ex. « gratuits » (fill #f1fbfd, anim_in fade, anim_out cut_out, reveal False)
- ('label', 'bottom', 18) : 7 cues ; 7.5–48.1 ; ex. « qui fait » (fill #f8f8f8, anim_in cut, anim_out None, reveal False)
- ('label', 'middle', 4) : 7 cues ; 0.5–41.6 ; ex. « FFmpeg » (fill #050d11, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'middle', 6) : 7 cues ; 1.0–42.1 ; ex. « roughjs » (fill #b3b8bd, anim_in fade, anim_out cut_out, reveal False)
- ('label', 'middle', 17) : 6 cues ; 14.5–42.5 ; ex. « quand » (fill #f7fbfc, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'bottom', 17) : 4 cues ; 6.0–8.6 ; ex. « utile » (fill #fafafa, anim_in None, anim_out None, reveal False)
- ('label', 'middle', 19) : 4 cues ; 13.5–41.6 ; ex. « PC » (fill #8fa7ae, anim_in cut, anim_out None, reveal False)
- ('subtitle', 'middle', 7) : 4 cues ; 1.0–27.1 ; ex. « GSAP » (fill #020d11, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'middle', 8) : 4 cues ; 1.0–29.5 ; ex. « Whisper » (fill #f7fbfc, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'top', 22) : 4 cues ; 15.8–44.2 ; ex. « Whisper » (fill #f1fbfd, anim_in cut, anim_out cut_out, reveal False)
- ('scene', 'middle', 29) : 3 cues ; 25.5–41.6 ; ex. « Claude Code » (fill #c7dae2, anim_in cut, anim_out pop_out, reveal False)
- ('scene', 'middle', 31) : 3 cues ; 25.5–41.6 ; ex. « Trier » (fill #67908f, anim_in cut, anim_out None, reveal False)
- ('subtitle', 'middle', 20) : 3 cues ; 14.5–29.3 ; ex. « quand » (fill #f8fbfa, anim_in cut, anim_out cut_out, reveal False)
- ('huazi', 'middle', 33) : 2 cues ; 30.5–51.2 ; ex. « MONTAGE » (fill #e9f2f6, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 24) : 2 cues ; 18.0–38.1 ; ex. « S » (fill #1b6bba, anim_in cut, anim_out None, reveal False)
- ('label', 'middle', 25) : 2 cues ; 18.0–51.2 ; ex. « S » (fill #3577af, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 27) : 2 cues ; 19.5–51.1 ; ex. « a » (fill #fcfcfc, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 28) : 2 cues ; 22.8–35.2 ; ex. « <video src="rush.mp4"> » (fill #547a8a, anim_in pop, anim_out cut_out, reveal False)
- ('label', 'middle', 30) : 2 cues ; 25.5–41.6 ; ex. « Contacter » (fill #abcacf, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 34) : 2 cues ; 31.5–51.1 ; ex. « FFmpeg,Whisper, HyperFrames, GSAP.. » (fill #060f16, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 35) : 2 cues ; 31.5–51.2 ; ex. « + le guide » (fill #e6f8fc, anim_in fade, anim_out cut_out, reveal False)
- ('subtitle', 'middle', 10) : 2 cues ; 41.0–46.6 ; ex. « image d'ecart » (fill #0d2841, anim_in cut, anim_out cut_out, reveal False)
- ('subtitle', 'middle', 11) : 2 cues ; 36.0–46.6 ; ex. « image 1318 / 1 556 » (fill #d6f6fd, anim_in cut, anim_out cut_out, reveal False)
- ('huazi', 'middle', 14) : 1 cues ; 1.5–3.1 ; ex. « threejs » (fill #666a70, anim_in pop, anim_out cut_out, reveal False)
- ('huazi', 'middle', 39) : 1 cues ; 43.4–44.2 ; ex. « T » (fill #255a82, anim_in pop, anim_out cut_out, reveal False)
- ('huazi', 'middle', 40) : 1 cues ; 43.4–44.2 ; ex. « RE » (fill #f9fcfd, anim_in pop, anim_out cut_out, reveal False)
- ('huazi', 'middle', 41) : 1 cues ; 48.9–51.2 ; ex. « roughjs » (fill #7d8187, anim_in pop, anim_out None, reveal False)
- ('huazi', 'middle', 9) : 1 cues ; 1.0–3.1 ; ex. « HyperFrames » (fill #22292f, anim_in pop, anim_out cut_out, reveal False)
- ('label', 'middle', 12) : 1 cues ; 1.0–3.1 ; ex. « rembg » (fill #050d11, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 13) : 1 cues ; 1.5–3.1 ; ex. « Blender » (fill #bec2c9, anim_in pop, anim_out cut_out, reveal False)
- ('label', 'middle', 23) : 1 cues ; 16.5–18.4 ; ex. « Whisper » (fill #f5f7fb, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 32) : 1 cues ; 49.5–51.2 ; ex. « Commente » (fill #fbfcfd, anim_in pop, anim_out None, reveal False)
- ('label', 'middle', 36) : 1 cues ; 37.0–37.1 ; ex. « sotal plun » (fill #88939c, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 37) : 1 cues ; 37.5–38.2 ; ex. « Le plus utile des 10 » (fill #90a4b4, anim_in cut, anim_out cut_out, reveal False)
- ('label', 'middle', 38) : 1 cues ; 39.5–41.6 ; ex. « 00:04 » (fill #4a545c, anim_in fade, anim_out fade_out, reveal False)
- ('label', 'middle', 42) : 1 cues ; 49.0–51.1 ; ex. « GSAP » (fill #091016, anim_in reveal, anim_out None, reveal False)
- ('label', 'middle', 43) : 1 cues ; 49.0–51.2 ; ex. « threejs » (fill #4b5156, anim_in fade, anim_out None, reveal False)
- ('label', 'middle', 44) : 1 cues ; 49.0–51.2 ; ex. « earshot » (fill #71777d, anim_in cut, anim_out None, reveal False)
- ('label', 'middle', 45) : 1 cues ; 49.0–51.2 ; ex. « claude-video » (fill #6a7076, anim_in cut, anim_out None, reveal False)
- ('label', 'middle', 46) : 1 cues ; 50.5–51.1 ; ex. « Baptiste Simard » (fill #020d11, anim_in fade, anim_out None, reveal False)
- ('label', 'middle', 47) : 1 cues ; 50.5–50.6 ; ex. « Tictadee » (fill #010c10, anim_in cut, anim_out cut_out, reveal False)
- ('scene', 'middle', 10) : 1 cues ; 1.0–3.1 ; ex. « claude-video » (fill #060e12, anim_in pop, anim_out cut_out, reveal False)
- ('scene', 'middle', 11) : 1 cues ; 1.0–3.1 ; ex. « earshot » (fill #9a9ea5, anim_in reveal, anim_out cut_out, reveal False)
- ('scene', 'middle', 16) : 1 cues ; 4.5–6.0 ; ex. « tous les installer » (fill #bdbab9, anim_in cut, anim_out cut_out, reveal False)
- ('scene', 'middle', 20) : 1 cues ; 31.5–32.8 ; ex. « 10 depots GitHub » (fill #f5fafd, anim_in fade, anim_out cut_out, reveal False)
- ('scene', 'middle', 21) : 1 cues ; 14.5–15.2 ; ex. « tu  dis chaque » (fill #737272, anim_in reveal, anim_out cut_out, reveal True)
- ('scene', 'middle', 26) : 1 cues ; 19.0–21.4 ; ex. « HyperFrames » (fill #f7f9fd, anim_in cut, anim_out cut_out, reveal False)
- ('scene', 'middle', 32) : 1 cues ; 29.5–32.8 ; ex. « Commente/MONTAGE » (fill #fbfcfd, anim_in None, anim_out cut_out, reveal True)
- ('scene', 'middle', 6) : 1 cues ; 24.0–27.1 ; ex. « Claude Code » (fill #bed0da, anim_in slide, anim_out pop_out, reveal False)
- ('scene', 'middle', 8) : 1 cues ; 15.5–16.1 ; ex. « Whisper » (fill #070d10, anim_in cut, anim_out fade_out, reveal False)

### Cues « subtitle / scene / huazi » (texte, t0–t1, anim_in, anim_out, style)
- 0.2–6.0 « 10 depots » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 0.3–6.0 « gratuits » [subtitle/top in:fade out:cut_out fill:#f1fbfd]
- 1.0–3.1 « roughjs » [subtitle/middle in:fade out:cut_out fill:#b3b8bd]
- 1.0–3.1 « GSAP » [subtitle/middle in:cut out:cut_out fill:#020d11]
- 1.0–3.1 « Whisper » [subtitle/middle in:cut out:cut_out fill:#f7fbfc]
- 1.0–3.1 « HyperFrames » [huazi/middle in:pop out:cut_out fill:#22292f]
- 1.0–3.1 « claude-video » [scene/middle in:pop out:cut_out fill:#060e12]
- 1.0–3.1 « earshot » [scene/middle in:reveal out:cut_out fill:#9a9ea5]
- 1.5–3.1 « threejs » [huazi/middle in:pop out:cut_out fill:#666a70]
- 3.5–4.3 « Rush brut » [subtitle/middle in:cut out:fade_out fill:#edf2f5]
- 4.0–4.1 « Monte+ 3D » [subtitle/middle in:cut out:cut_out fill:#0a2943]
- 4.5–4.7 « Monte + 3D » [subtitle/middle in:cut out:cut_out fill:#196dc0]
- 4.5–6.0 « tous les installer » [scene/middle in:cut out:cut_out fill:#bdbab9]
- 5.0–5.7 « 10 outils » [subtitle/middle in:cut out:pop_out fill:#ebfbfe]
- 8.8–12.6 « FFmpeg » [subtitle/top in:slide out:cut_out fill:#f8f9fb]
- 8.8–12.6 « Couper » [subtitle/top in:cut out:cut_out fill:#f1fbfd]
- 9.0–12.6 « FFmpeg » [subtitle/middle in:fade out:cut_out fill:#010c10]
- 12.8–15.5 « chaque mot » [subtitle/top in:slide out:cut_out fill:#f8f9fb]
- 12.8–15.5 « Caler » [subtitle/top in:None out:cut_out fill:#f1fbfd]
- 13.0–14.1 « ton Claude » [subtitle/middle in:pop out:cut_out fill:#b1fbf4]
- 13.0–14.1 « Branche sur » [subtitle/middle in:cut out:cut_out fill:#bdcdd6]
- 14.5–15.5 « quand » [subtitle/middle in:cut out:cut_out fill:#f8fbfa]
- 14.5–15.2 « tu  dis chaque » [scene/middle in:reveal out:cut_out fill:#737272]
- 15.5–18.8 « Transcrire » [subtitle/top in:None out:cut_out fill:#f8f9fb]
- 15.5–16.1 « Whisper » [scene/middle in:cut out:fade_out fill:#070d10]
- 15.8–18.8 « Whisper » [subtitle/top in:cut out:cut_out fill:#f1fbfd]
- 19.0–24.7 « HyperFrames » [subtitle/top in:reveal out:cut_out fill:#f1fbfd]
- 19.0–24.7 « Le moteur » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 19.0–21.4 « HyperFrames » [scene/middle in:cut out:cut_out fill:#f7f9fd]
- 20.0–21.4 « le moteur » [subtitle/middle in:cut out:cut_out fill:#091d2a]
- 22.0–23.4 « <div class="titre"/data-start="2.4"> » [subtitle/middle in:reveal out:cut_out fill:#96b9c5]
- 24.0–27.1 « Claude Code » [scene/middle in:slide out:pop_out fill:#bed0da]
- 25.0–29.5 « GSAP + roughjs » [subtitle/top in:cut out:cut_out fill:#f1fbfd]
- 24.8–29.5 « Animer » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 25.5–27.1 « gere ta prospection » [subtitle/middle in:cut out:None fill:#4dc5b1]
- 25.5–27.1 « Claude Code » [scene/middle in:cut out:pop_out fill:#c7dae2]
- 25.5–26.1 « Trier » [scene/middle in:cut out:None fill:#67908f]
- 25.5–26.6 « Trouver » [scene/middle in:cut out:None fill:#8fcac4]
- 26.5–26.6 « Trouver » [scene/middle in:cut out:cut_out fill:#64a29d]
- 27.5–29.5 « roughjs » [subtitle/middle in:cut out:None fill:#010c10]
- 28.9–29.3 « Rush » [subtitle/middle in:cut out:fade_out fill:#505050]
- 29.5–32.8 « Commente/MONTAGE » [scene/middle in:None out:cut_out fill:#fbfcfd]
- 29.5–32.8 « La liste » [subtitle/top in:None out:cut_out fill:#f8f9fb]
- 29.7–32.8 « dans tes DM » [subtitle/top in:slide out:cut_out fill:#f1fbfd]
- 30.5–30.6 « MONTAGE » [huazi/middle in:cut out:cut_out fill:#e9f2f6]
- 31.5–32.8 « 10 depots GitHub » [scene/middle in:fade out:cut_out fill:#f5fafd]
- 34.3–38.2 « Des yeux » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 34.4–38.2 « claude-video » [subtitle/top in:cut out:cut_out fill:#f1fbfd]
- 36.0–37.1 « image 1318 / 1 556 » [subtitle/middle in:cut out:cut_out fill:#d6f6fd]
- 38.4–41.9 « Des oreilles » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 38.5–41.9 « earshot » [subtitle/top in:None out:cut_out fill:#f1fbfd]
- 38.5–41.9 « earshot » [subtitle/middle in:reveal out:cut_out fill:#020d11]
- 39.5–41.6 « 00:00 » [scene/middle in:fade out:None fill:#5d666d]
- 39.5–41.6 « 00:03 » [scene/middle in:pop out:pop_out fill:#535c62]
- 41.0–41.9 « image d'ecart » [subtitle/middle in:cut out:cut_out fill:#0d2841]
- 42.0–44.2 « Detourer » [subtitle/top in:reveal out:cut_out fill:#f8f9fb]
- 42.0–42.1 « rembg » [subtitle/middle in:cut out:cut_out fill:#080c11]
- 42.3–44.2 « rembg » [subtitle/top in:cut out:cut_out fill:#f1fbfd]
- 43.4–44.2 « T » [huazi/middle in:pop out:cut_out fill:#255a82]
- 43.4–44.2 « RE » [huazi/middle in:pop out:cut_out fill:#f9fcfd]
- 44.3–46.6 « La 3D » [subtitle/top in:cut out:cut_out fill:#f8f9fb]
- 44.4–46.6 « threejs + Blender » [subtitle/top in:slide out:cut_out fill:#f1fbfd]
- 45.0–46.6 « threejs » [subtitle/middle in:cut out:cut_out fill:#5f656a]
- 45.5–46.6 « Blender » [subtitle/middle in:cut out:cut_out fill:#010c10]
- 48.8–51.2 « dans tes DM » [subtitle/top in:fade out:None fill:#f1fbfd]
- 48.7–51.2 « La liste » [subtitle/top in:cut out:None fill:#f8f9fb]
- 48.9–51.2 « roughjs » [huazi/middle in:pop out:None fill:#7d8187]
- 49.5–51.2 « MONTAGE » [huazi/middle in:cut out:None fill:#7b838d]

## Audio
- rms -17.6 dBFS ; peak -3.0 dBFS ; silence 0.0 ; tempo None ; cut_sur_beat None (hasard None) ; beat_synced_edit False
- voix : present False ; part 0.0 ; f0 163.3 Hz ; genre suggéré uncertain ; style speech ; sung False ; détecté par speech_recognition
- musique : present False ; part 0.0 ; BPM None (alt. None) ; tonalité None ; beat_strength None ; segments None–None ; section_changes None
- SFX : 26 événements ; types {'ding': 2, 'click': 13, 'pop': 6, 'whoosh': 3, 'other': 2} ; groupes 10
  - t=0.49 type=ding dur=0.73 niveau=-28.9 dB groupe=F1 conf=medium clip=sfx/sfx_01.wav
  - t=2.71 type=click dur=0.05 niveau=-30.9 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=3.29 type=click dur=0.04 niveau=-49.7 dB groupe=F3 conf=medium clip=sfx/sfx_03.wav
  - t=3.74 type=click dur=0.04 niveau=-33.5 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=4.48 type=click dur=0.05 niveau=-35.1 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=12.68 type=click dur=0.03 niveau=-48.3 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=14.07 type=click dur=0.04 niveau=-38.4 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=14.54 type=pop dur=0.4 niveau=-27.1 dB groupe=F4 conf=medium clip=sfx/sfx_04.wav
  - t=15.9 type=pop dur=0.06 niveau=-29.4 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=17.34 type=whoosh dur=0.27 niveau=-36.4 dB groupe=F5 conf=medium clip=sfx/sfx_05.wav
  - t=18.39 type=pop dur=0.06 niveau=-35.7 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=24.66 type=other dur=0.08 niveau=-55.7 dB groupe=F6 conf=medium clip=sfx/sfx_06.wav
  - t=25.04 type=click dur=0.05 niveau=-41.2 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=25.43 type=whoosh dur=0.37 niveau=-38.2 dB groupe=F7 conf=medium clip=sfx/sfx_07.wav
  - t=26.49 type=other dur=0.2 niveau=-33.8 dB groupe=F8 conf=medium clip=sfx/sfx_08.wav
  - t=27.09 type=whoosh dur=1.43 niveau=-23.8 dB groupe=F9 conf=medium clip=sfx/sfx_09.wav
  - t=28.86 type=click dur=0.03 niveau=-27.0 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=30.03 type=pop dur=0.11 niveau=-33.2 dB groupe=F10 conf=medium clip=sfx/sfx_10.wav
  - t=31.18 type=pop dur=0.06 niveau=-33.7 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=34.13 type=pop dur=0.09 niveau=-25.2 dB groupe=F10 conf=medium clip=sfx/sfx_10.wav
  - t=35.24 type=click dur=0.05 niveau=-26.2 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=37.46 type=click dur=0.05 niveau=-31.8 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=39.4 type=click dur=0.05 niveau=-34.7 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=42.34 type=click dur=0.05 niveau=-45.6 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
  - t=44.73 type=ding dur=0.32 niveau=-27.4 dB groupe=F1 conf=medium clip=sfx/sfx_01.wav
  - t=46.05 type=click dur=0.04 niveau=-45.5 dB groupe=F2 conf=medium clip=sfx/sfx_02.wav
- alignement SFX : {"sfx_on": {"label_in": 14, "subtitle_in": 9}, "sfx_on_possible": {}, "events_with_sfx": {"label_in": {"with_sfx": 37, "total": 166}, "subtitle_in": {"with_sfx": 12, "total": 46}, "huazi_in": {"with_sfx": 0, "total": 7}}}
- sfx_anchored (extrait) : [{"t": 0.627, "type": "ding", "dur": 0.104, "centroid_hz": 2868, "hf_ratio": 0.316, "strength": 1.7, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"FFmpeg\" appears"}, {"t": 1.498, "type": "pop", "dur": 0.824, "centroid_hz": 1169, "hf_ratio": 0.06, "strength": 1.9, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"Blender\" appears"}, {"t": 2.403, "type": "hit", "dur": 0.58, "centroid_hz": 2125, "hf_ratio": 0.123, "strength": 1.8, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"avec\" appears"}, {"t": 2.786, "type": "pop", "dur": 0.197, "centroid_hz": 1918, "hf_ratio": 0.141, "strength": 2.2, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"Code\" appears"}, {"t": 4.017, "type": "pop", "dur": 1.509, "centroid_hz": 2275, "hf_ratio": 0.169, "strength": 2.9, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"10 outils\" appears"}, {"t": 4.505, "type": "pop", "dur": 0.116, "centroid_hz": 2185, "hf_ratio": 0.169, "strength": 1.9, "source": "deterministic_anchored", "confidence": "medium", "anchor": "text label \"3D
- sound_sources : {"format_context": {"format": null, "music_mv": false, "vocal_style": "speech", "music_mv_maybe": false, "ai_picture_share": 0.318, "live_picture_share": 0.0, "video_type": "other", "video_type_zh": "other"}, "sfx": {"source": "library_editor", "source_zh": "added in post from an SFX library / editor", "leaning": "library_editor", "probs": {"library_editor": 0.571, "ai_native": 0.286, "live_sync": 0.143}, "evidence": ["Cartoon SFX in 3D / animated videos are also often procedurally synthesised or added from a library (e.g. the capsule-cinema plush recipe synthesises them)"]}, "summary_zh": "Video type: other → SFX: added in post from an SFX library / editor (leaning, to confirm)"}
- speech rea : ok=True engine=sensevoice-small-int8 (sherpa-onnx) lang= lignes=0

## Couleurs (palettes par plan, motion.palette / features.palette95)
- plan 1 : palette=None palette95=107
- plan 2 : palette={'background': '#010308', 'colours': [{'hex': '#010308', 'share': 0.65}, {'hex': '#191d26', 'share': 0.12}, {'hex': '#31353f', 'share': 0.08}, {'hex': '#5b5454', 'share': 0.04}, {'hex': '#0c82cb', 'share': 0.04}, {'hex': '#1b4d7f', 'share': 0.03}, {'hex': '#a47161', 'share': 0.02}, {'hex': '#84b4dc', 'share': 0.02}]} palette95=88
- plan 3 : palette={'background': '#000204', 'colours': [{'hex': '#000204', 'share': 0.62}, {'hex': '#12151d', 'share': 0.13}, {'hex': '#2b2f3c', 'share': 0.08}, {'hex': '#294a71', 'share': 0.05}, {'hex': '#1d7fc7', 'share': 0.04}, {'hex': '#ba785e', 'share': 0.03}, {'hex': '#725950', 'share': 0.02}, {'hex': '#8cb1d1', 'share': 0.02}]} palette95=121
- plan 4 : palette=None palette95=125
- plan 5 : palette={'background': '#000204', 'colours': [{'hex': '#000204', 'share': 0.57}, {'hex': '#121319', 'share': 0.13}, {'hex': '#262c3c', 'share': 0.11}, {'hex': '#1d4d7b', 'share': 0.05}, {'hex': '#1785ce', 'share': 0.05}, {'hex': '#aa725e', 'share': 0.04}, {'hex': '#6d4b40', 'share': 0.03}, {'hex': '#7fb8e5', 'share': 0.02}]} palette95=105
- plan 6 : palette={'background': '#000206', 'colours': [{'hex': '#000206', 'share': 0.69}, {'hex': '#cde2e8', 'share': 0.07}, {'hex': '#353b4c', 'share': 0.07}, {'hex': '#1b202b', 'share': 0.06}, {'hex': '#215d95', 'share': 0.03}, {'hex': '#2393db', 'share': 0.03}, {'hex': '#9d6854', 'share': 0.02}, {'hex': '#72848f', 'share': 0.02}]} palette95=82
- plan 7 : palette=None palette95=137
- plan 8 : palette={'background': '#020409', 'colours': [{'hex': '#020409', 'share': 0.7}, {'hex': '#1f2531', 'share': 0.08}, {'hex': '#394457', 'share': 0.07}, {'hex': '#2a95e1', 'share': 0.04}, {'hex': '#0b67b3', 'share': 0.04}, {'hex': '#956b5c', 'share': 0.03}, {'hex': '#a0b7cd', 'share': 0.02}, {'hex': '#d5e5f2', 'share': 0.02}]} palette95=90
- plan 9 : palette=None palette95=125
- plan 10 : palette={'background': '#010308', 'colours': [{'hex': '#010308', 'share': 0.61}, {'hex': '#1b1f2b', 'share': 0.08}, {'hex': '#2e3f5b', 'share': 0.07}, {'hex': '#d1dae0', 'share': 0.07}, {'hex': '#605a5d', 'share': 0.05}, {'hex': '#297fc4', 'share': 0.05}, {'hex': '#8fafc7', 'share': 0.04}, {'hex': '#cb8061', 'share': 0.03}]} palette95=151
- plan 11 : palette={'background': '#000206', 'colours': [{'hex': '#000206', 'share': 0.51}, {'hex': '#0b161f', 'share': 0.22}, {'hex': '#30394b', 'share': 0.09}, {'hex': '#278ad7', 'share': 0.04}, {'hex': '#315b87', 'share': 0.04}, {'hex': '#927065', 'share': 0.03}, {'hex': '#98abbc', 'share': 0.03}, {'hex': '#d6e6ec', 'share': 0.03}]} palette95=122
- plan 12 : palette=None palette95=126
- plan 13 : palette=None palette95=102
- plan 14 : palette=None palette95=129
- plan 15 : palette=None palette95=120

## Moments / narrative (rea)
- genre  ; status pending ; hints [{"t": 1.25, "score": 0.44, "why": ["a fast move stops dead"]}, {"t": 9.75, "score": 0.12, "why": ["a fast move stops dead"]}, {"t": 13.0, "score": 0.13, "why": ["a fast move stops dead"]}, {"t": 25.75, "score": 0.39, "why": ["a fast move stops dead"]}, {"t": 27.5, "score": 0.4, "why": ["a fast move stops dead"]}, {"t": 31.75, "score": 0.13, "why": ["a fast move stops dead"]}, {"t": 39.25, "score": 0.57, "why": ["a fast move stops dead"]}, {"t": 45.25, "score": 0.1, "why": ["a fast move stops de