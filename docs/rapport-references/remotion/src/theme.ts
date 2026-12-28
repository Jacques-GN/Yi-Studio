/**
 * Design tokens des 9 références Yi-Studio (voir ../../design-tokens.json).
 * Toutes les valeurs sont exprimées pour un canvas 720x1280 @ 30 i/s.
 * Pour 1080x1920, créer un helper `scale = width / 720`.
 */
export const FPS = 30;
export const WIDTH = 720;
export const HEIGHT = 1280;

export const COLORS = {
  // Download 4 — papier quadrillé
  d4: {
    paper: '#FFFFFF',
    grid: '#DDDDDD',
    night: '#0E0F12',
    gridNight: '#1C1D20',
    ink: '#0B0C0E',
    inkSoft: '#8E9094',
    inkMuted: '#9A9A9A',
    blue: '#3283FE',
    blueBox: '#EEF5FF',
    blueBoxBorder: '#3283FE',
    blueSoft: '#EAF2FF',
    blueFadeBottom: '#C7DAFC',
    card: '#FFFFFF',
    cardShadow: '0 12px 40px rgba(16,24,40,0.10)',
    cloudflareA: '#FAAE3C',
    cloudflareB: '#F48120',
    claude: '#D97757',
    vercel: '#000000',
    check: '#2F80FF',
    chipBorder: '#E6E8EC',
  },
  // Download 3 — PiP + fonds par chapitre
  d3: {
    creme: '#F5F3ED',
    sombre: '#121212',
    grisFroid: '#E9EAED',
    bleuClair: '#DCE8F7',
    bleuRoi: '#1838C3',
    encre: '#0F0F0F',
    gris: '#7C7C7C',
    grisSurSombre: '#B9B9B9',
    orangeRouge: '#C63A18',
    rougeSurlignage: '#E0391E',
    pecheSurBleu: '#FFD3A8',
    bordPip: '#D9D9D9',
  },
  // Download 5 — noir + bleu électrique + PiP bord bleu
  d5: {
    fond: '#050608',
    halo: '#123C8C',
    bleu: '#2E8BE6',
    bleuClair: '#7FB6FF',
    blanc: '#FFFFFF',
    gris: '#8E97A6',
    orangeClaude: '#D97757',
  },
  // Download 2 — Motion IDE
  d2: {
    fond: '#0C0F18',
    grille: '#161B26',
    panneau: '#131A24',
    bord: '#252D3A',
    orange: '#D7775D',
    orangeVif: '#F6671D',
    vert: '#4EAE66',
    blanc: '#F3FAFA',
    gris: '#9BA1A6',
    grisCaption: '#70747C',
  },
  // Download 1 / 8 — sombre + néon + mascotte
  d1: {
    fond: '#141414',
    fondRouge: '#1C0C0C',
    rouge: '#C01824',
    rougeVif: '#F61206',
    bleu: '#4E7EF6',
    jaune: '#FFC64E',
    carte: '#232528',
    bord: '#35383D',
  },
  d8: {
    fond: '#0C0712',
    carte: '#150F1E',
    bord: '#3B2A5A',
    violet: '#8B5CF6',
    violetClair: '#C084FC',
    blanc: '#F8F5FF',
    gris: '#A79BB8',
    jaune: '#FBBF24',
    vert: '#4ADE80',
  },
  // Download 6 — workflow n8n
  d6: {
    fond: '#100F10',
    canvas: '#141C30',
    noeud: '#1E2748',
    bordNoeud: '#32407A',
    rougeActif: '#E8395A',
    roseSurlignage: '#F7B3C0',
    vertLien: '#3EB963',
    jauneBadge: '#F5C518',
    etiquette: '#FFFFFF',
    etiquetteTexte: '#0B0B0C',
  },
  // Download 7 — éditorial crème / jaune fluo
  d7: {
    creme: '#E5E1D8',
    cremeClair: '#F4F4F0',
    noir: '#111111',
    jauneFluo: '#E6EE2A',
    gris: '#8C8C8C',
  },
  // Download 9 — tutoriel clair surlignage orange
  d9: {
    beige: '#EFE9DF',
    carte: '#FBF9F5',
    orange: '#F45C10',
    orangeClair: '#FC8434',
    encre: '#16130F',
    gris: '#7A746C',
    bord: '#DCD6CC',
    vertIOS: '#34C759',
    bleuIOS: '#007AFF',
  },
} as const;

export const FONTS = {
  sans: "Inter, 'Manrope', -apple-system, 'Segoe UI', Arial, sans-serif",
  sansRounded: "Nunito, Inter, sans-serif",
  sansCondensed: "Anton, 'Arial Narrow', Impact, sans-serif",
  serif: "'Playfair Display', Georgia, 'Times New Roman', serif",
  serifItalic: "'Playfair Display', Georgia, serif",
  mono: "'JetBrains Mono', 'Courier New', monospace",
} as const;

/** Durées (en secondes) et easings recommandés, mesurés/observés sur les références. */
export const MOTION = {
  micro: 0.18,
  fast: 0.3,
  standard: 0.45,
  cardIn: 0.55,
  exit: 0.25,
  staggerWord: 0.08,
  dissolveD4: 0.3,
} as const;

export type StyleFamily =
  | 'V1_facecam_overlay'
  | 'V2_papier_quadrille'
  | 'V3_motion_ide'
  | 'V4_dark_neon_mascotte'
  | 'V5_editorial_jaune'
  | 'V6_workflow_canvas'
  | 'V7_tutoriel_orange';

/** Conversion secondes -> frames pour 30 i/s. */
export const s = (seconds: number): number => Math.round(seconds * FPS);
