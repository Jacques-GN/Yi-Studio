/*
 * Données de la composition « download4 » (HyperFrames).
 * Les timings sont en SECONDES absolues depuis le début de la vidéo (44,1 s).
 * Source : docs/rapport-references/notes/download-4.md + transcripts/download-4.srt
 * (transcription corrigée : « Versel » -> Vercel, « Cara » -> Cara, etc.).
 *
 * Pour réutiliser ce moteur sur une autre référence :
 *   - remplacer CAPTIONS par les groupes de mots de la nouvelle vidéo
 *     (découper le SRT en groupes de 4–8 mots, un groupe = une entrée) ;
 *   - adapter app.js (scènes) ou ne garder que buildCaptions() pour un
 *     sous-titrage mot à mot réutilisable.
 */
window.DOWNLOAD4_DATA = {
  id: 'download4',
  duration: 44.1,
  fps: 30,
  /* styles : c = classe du mot (box = boîte bleue encadrée, serif = serif italique bleu) */
  captions: [
    {start: 0.02, end: 3.30, top: 170, words: [
      {t: 0.02, s: 'Si'}, {t: 0.16, s: "t'as"}, {t: 0.28, s: 'mis'}, {t: 0.40, s: 'ton'}, {t: 0.52, s: 'site'},
      {t: 0.72, s: 'sur'}, {t: 0.80, s: 'Vercel', c: 'box'}, {t: 0.98, s: 'fais'}, {t: 1.10, s: 'gaffe.', c: 'serif'},
      {t: 1.50, s: 'Le'}, {t: 1.60, s: 'jour'}, {t: 1.72, s: 'où'}, {t: 1.80, s: 'il'}, {t: 1.90, s: 'marche,'},
      {t: 2.00, s: 'ça'}, {t: 2.10, s: 'peut'}, {t: 2.26, s: 'te'}, {t: 2.36, s: 'coûter'}, {t: 2.50, s: 'une'},
      {t: 2.86, s: 'fortune.', c: 'box'},
    ]},
    {start: 3.30, end: 5.45, top: 170, dark: true, words: [
      {t: 3.30, s: 'En', c: 'box'}, {t: 3.42, s: '2024,', c: 'box'}, {t: 3.72, s: 'une'}, {t: 3.86, s: 'appli'},
      {t: 4.02, s: 'Cara', c: 'box'}, {t: 4.38, s: 'devient'}, {t: 4.56, s: 'virale', c: 'serif'}, {t: 4.76, s: 'en'},
      {t: 4.88, s: 'une'}, {t: 5.02, s: 'semaine.', c: 'box'},
    ]},
    {start: 5.60, end: 8.05, top: 170, dark: true, words: [
      {t: 5.60, s: 'Résultat :'}, {t: 5.92, s: 'une'}, {t: 6.06, s: 'facture', c: 'box'}, {t: 6.24, s: 'Vercel'},
      {t: 6.50, s: 'à'}, {t: 6.62, s: '96 000', c: 'box'}, {t: 6.86, s: '$.', c: 'box'},
    ]},
    {start: 8.40, end: 10.46, top: 170, words: [
      {t: 8.40, s: 'Pourquoi', c: 'box'}, {t: 8.50, s: '?', c: 'box'}, {t: 8.62, s: 'Chez', c: 'box'},
      {t: 8.74, s: 'Vercel,', c: 'box'}, {t: 8.98, s: 'le'}, {t: 9.08, s: 'gratuit', c: 'box'},
      {t: 9.32, s: "c'est"}, {t: 9.42, s: 'que'}, {t: 9.52, s: 'pour'}, {t: 9.64, s: 'les'}, {t: 9.76, s: 'projets'},
      {t: 9.90, s: 'persos.', c: 'serif'},
    ]},
    {start: 10.50, end: 12.95, top: 170, words: [
      {t: 10.50, s: 'Dès'}, {t: 10.62, s: 'que'}, {t: 10.72, s: 'tu'}, {t: 10.82, s: 'vends'}, {t: 10.96, s: 'quelque'},
      {t: 11.12, s: 'chose,'}, {t: 11.90, s: 'tu'}, {t: 12.00, s: 'passes'}, {t: 12.12, s: 'à'},
      {t: 12.22, s: '20$', c: 'box'}, {t: 12.42, s: 'par'}, {t: 12.52, s: 'mois.'},
    ]},
    {start: 12.98, end: 15.5, top: 170, words: [
      {t: 12.98, s: 'Et'}, {t: 13.10, s: 'au-delà,'}, {t: 13.46, s: 'chaque', c: 'box'}, {t: 13.66, s: 'visite'},
      {t: 13.80, s: 'se'}, {t: 13.90, s: 'paye.'}, {t: 14.55, s: 'Plus'}, {t: 14.66, s: "t'as"}, {t: 14.78, s: 'de'},
      {t: 14.90, s: 'monde,'}, {t: 15.20, s: 'plus'}, {t: 15.30, s: 'ça'}, {t: 15.42, s: 'grimpe.', c: 'serif'},
    ]},
    {start: 15.55, end: 18.15, top: 170, words: [
      {t: 15.55, s: 'Cloudflare.', c: 'box'}, {t: 15.98, s: "C'est"}, {t: 16.12, s: 'aussi'}, {t: 16.24, s: 'simple', c: 'serif'},
      {t: 16.60, s: 'que'}, {t: 16.74, s: 'gratuit'}, {t: 17.10, s: 'pour'}, {t: 17.24, s: 'beaucoup'}, {t: 17.44, s: 'plus'},
      {t: 17.58, s: 'longtemps.', c: 'box'},
    ]},
    {start: 18.20, end: 19.78, top: 170, words: [
      {t: 18.20, s: '100 000', c: 'box'}, {t: 18.62, s: 'visites'}, {t: 18.78, s: 'par'}, {t: 18.90, s: 'jour,'},
      {t: 19.08, s: 'gratuites,', c: 'box'},
    ]},
    {start: 19.80, end: 21.28, top: 170, words: [
      {t: 19.80, s: 'tes'}, {t: 19.94, s: 'images,'}, {t: 20.36, s: 'tes'}, {t: 20.48, s: 'pages'}, {t: 20.64, s: 'fixes,'},
      {t: 20.92, s: "c'est"}, {t: 21.06, s: 'illimité.', c: 'box'},
    ]},
    {start: 21.30, end: 23.36, top: 170, words: [
      {t: 21.30, s: 'Et'}, {t: 21.42, s: 'en'}, {t: 21.52, s: 'gratuit,', c: 'box'}, {t: 21.90, s: 'pas'}, {t: 22.02, s: 'de'},
      {t: 22.12, s: 'facture'}, {t: 22.30, s: 'surprise.', c: 'serif'},
    ]},
    {start: 23.36, end: 23.733, top: 170, chunk: 0, words: [
      {t: 23.37, s: 'Et'},
    ]},
    {start: 23.733, end: 23.90, top: 170, chunk: 0, words: [
      {t: 23.733, s: 'Et'}, {t: 23.76, s: 'surtout'},
    ]},
    {start: 23.90, end: 24.88, top: 170, words: [
      {t: 23.90, s: 'Ton'}, {t: 24.00, s: 'site,', c: 'box'}, {t: 24.40, s: 'tes'}, {t: 24.52, s: 'fichiers,', c: 'box'},
    ]},
    {start: 24.90, end: 26.85, top: 170, words: [
      {t: 24.90, s: 'ta'}, {t: 25.02, s: 'base'}, {t: 25.16, s: 'de'}, {t: 25.26, s: 'données,', c: 'box'},
      {t: 25.70, s: 'sur'}, {t: 25.82, s: 'une'}, {t: 25.94, s: 'seule', c: 'box'}, {t: 26.12, s: 'plateforme'},
      {t: 26.42, s: 'gratuite.', c: 'serif'},
    ]},
    {start: 27.55, end: 28.92, top: 170, words: [
      {t: 27.55, s: 'Pas'}, {t: 27.80, s: '5', c: 'box'}, {t: 27.92, s: 'comptes'}, {t: 28.10, s: 'à'}, {t: 28.20, s: 'relier.'},
    ]},
    {start: 29.00, end: 31.05, top: 140, words: [
      {t: 29.00, s: 'Cloudflare'}, {t: 29.30, s: 'a'}, {t: 29.40, s: 'sorti'}, {t: 29.52, s: 'des'},
      {t: 29.62, s: 'skills', c: 'box'}, {t: 29.84, s: 'pour'}, {t: 29.96, s: 'Claude.'},
    ]},
    {start: 32.40, end: 33.85, top: 140, words: [
      {t: 32.40, s: 'Mets'}, {t: 32.52, s: 'mon'}, {t: 32.62, s: 'projet'}, {t: 32.78, s: 'en'}, {t: 32.88, s: 'ligne,'},
      {t: 33.10, s: 'avec'}, {t: 33.22, s: 'une'}, {t: 33.32, s: 'base'}, {t: 33.44, s: 'de'}, {t: 33.54, s: 'données…', c: 'box'},
    ]},
    {start: 34.60, end: 36.55, top: 140, words: [
      {t: 34.60, s: 'et'}, {t: 34.70, s: 'le'}, {t: 34.80, s: 'site'}, {t: 34.92, s: 'est'}, {t: 35.02, s: 'sur'},
      {t: 35.12, s: 'Internet'}, {t: 35.32, s: 'gratuitement.', c: 'box'}, {t: 35.90, s: 'en'}, {t: 36.00, s: 'deux'},
      {t: 36.12, s: 'minutes.'},
    ]},
    {start: 36.85, end: 37.64, top: 160, chunk: 0, words: [
      {t: 36.85, s: 'Vercel,'}, {t: 37.00, s: "c'est"}, {t: 37.14, s: 'très'}, {t: 37.30, s: 'bien', c: 'serif'},
      {t: 37.46, s: 'fait,'},
    ]},
    {start: 37.64, end: 38.68, top: 160, chunk: 0, words: [
      {t: 37.64, s: 'mais'}, {t: 37.95, s: 'pour'}, {t: 38.08, s: 'lancer'}, {t: 38.28, s: 'ton'}, {t: 38.42, s: 'projet,'},
    ]},
    {start: 38.68, end: 39.32, top: 160, chunk: 0, words: [
      {t: 38.68, s: 'sans'}, {t: 38.77, s: 'stresser', c: 'serif'},
    ]},
    {start: 39.32, end: 40.12, top: 160, chunk: 0, words: [
      {t: 39.35, s: 'prends', c: 'box'}, {t: 39.55, s: 'Cloudflare.'},
    ]},
    {start: 40.12, end: 40.83, top: 160, chunk: 0, words: [
      {t: 40.15, s: 'Fais-moi'}, {t: 40.35, s: 'confiance.', c: 'serif'},
    ]},
    {start: 40.87, end: 43.64, top: 160, words: [
      {t: 40.87, s: 'Commente'}, {t: 41.13, s: 'Cloudflare', c: 'box'}, {t: 41.55, s: 'et'}, {t: 41.68, s: 'je'},
      {t: 41.80, s: "t'envoie"}, {t: 41.98, s: 'le'}, {t: 42.08, s: 'prompt'}, {t: 42.38, s: 'pour'},
      {t: 42.48, s: 'mettre'}, {t: 42.60, s: 'en'}, {t: 42.68, s: 'ligne'}, {t: 42.82, s: 'ton'},
      {t: 43.10, s: 'premier', c: 'serif'}, {t: 43.42, s: 'projet.'},
    ]},
    {start: 43.64, end: 44.08, top: 160, words: [
      {t: 43.64, s: 'À'}, {t: 43.78, s: 'bientôt !', c: 'serif'},
    ]},
  ],
};
