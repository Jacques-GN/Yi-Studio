import React from 'react';
import {AbsoluteFill, Easing, interpolate, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {PaperGrid} from '../components/PaperGrid';
import {KineticCaption} from '../components/KineticCaption';
import {Card} from '../components/Card';
import {MascotLineArt} from '../components/MascotLineArt';
import {CountUp} from '../components/CountUp';
import {Pill} from '../components/Pill';
import {CloudflareMark, ClaudeLogo, ClaudeStar, VercelLogo, VercelMark} from '../components/BrandLogos';
import {BarChart, CheckPop, LineChart} from '../components/DataViz';
import {COLORS, FONTS, s} from '../theme';
import {captionGroupsFor} from '../data/download4Captions';

/**
 * DOWNLOAD 4 — exemple complet « Vercel vs Cloudflare » (44,1 s, 720x1280, 30 i/s)
 * Reproduit la famille V2 : papier quadrillé 48 px + cartes UI + mascotte line-art
 * + caption cinétique mot à mot (boîte bleue / serif italique bleu) + CTA commentaire.
 *
 * Le minutage des scènes et des mots est calé sur la cue sheet de
 * docs/rapport-references/notes/download-4.md et sur transcripts/download-4.srt.
 * Les textes sont des reformulations/transcriptions corrigées (le SRT whisper
 * contient quelques erreurs, p. ex. « Versel » -> « Vercel »).
 *
 * POUR AJOUTER LA VOIX ET LA MUSIQUE :
 *   1. déposer vo.mp3 et music.mp3 dans public/audio/
 *   2. décommenter <Audio .../> dans SceneAudio ci-dessous.
 * Les transcripts SRT sont fournis : pour un calage parfait, générer un JSON
 * mot-à-mot (whisper.cpp --output-json-full puis conversion) et remplacer les
 * tableaux `words` par ce JSON.
 */

const FONT = FONTS.sans;

/**
 * Captions par scène : chaque groupe de mots de data/download4Captions.ts est
 * attribué à la scène où il commence. Un seul groupe (découpé en morceaux d'une
 * ligne par KineticCaption) est visible à la fois.
 */
const GROUPS = {
  hook: captionGroupsFor(0, 3.15),
  cara: captionGroupsFor(3.15, 8.2),
  why: captionGroupsFor(8.2, 12.95),
  billing: captionGroupsFor(12.95, 15.4),
  cloudflare: captionGroupsFor(15.4, 23.25),
  et: captionGroupsFor(23.25, 23.9),
  platform: captionGroupsFor(23.9, 28.9),
  claude: captionGroupsFor(28.9, 36.6),
  compare: captionGroupsFor(36.6, 40.2),
  cta: captionGroupsFor(40.2, 44.1),
} as const;

// ---------------------------------------------------------------------------
// Briques partagées par les scènes (fidèles aux cartes de la référence)
// ---------------------------------------------------------------------------
const TILE_SHADOW = '0 8px 22px rgba(16,24,40,0.10)';
const WHITE_TILE: React.CSSProperties = {
  borderRadius: 16,
  background: '#FFFFFF',
  boxShadow: TILE_SHADOW,
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  flexShrink: 0,
};
const SOFT_PILL: React.CSSProperties = {
  display: 'inline-flex',
  alignItems: 'center',
  gap: 8,
  background: '#FFFFFF',
  border: '1.5px solid #E7EAEF',
  borderRadius: 999,
  boxShadow: '0 4px 12px rgba(16,24,40,0.06)',
  fontFamily: FONT,
  fontWeight: 600,
  color: COLORS.d4.ink,
  lineHeight: 1,
  whiteSpace: 'nowrap',
};

const PersonIcon: React.FC<{size?: number; color?: string}> = ({size = 18, color = '#3B424C'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={2.2} strokeLinecap="round">
    <circle cx={12} cy={8} r={4} />
    <path d="M4 21c1-5.5 4-7.5 8-7.5s7 2 8 7.5" />
  </svg>
);

const ReceiptIcon: React.FC<{size?: number; color?: string; strokeWidth?: number}> = ({size = 26, color = COLORS.d4.ink, strokeWidth = 2.2}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round">
    <path d="M6 3h12v18l-3-2-3 2-3-2-3 2Z" />
    <path d="M9 8h6M9 12h6" />
  </svg>
);

const GlobeIcon: React.FC<{size?: number}> = ({size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={COLORS.d4.ink} strokeWidth={2.1} strokeLinecap="round">
    <circle cx={12} cy={12} r={9} />
    <path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18" />
  </svg>
);

const DbIcon: React.FC<{size?: number}> = ({size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={COLORS.d4.ink} strokeWidth={2.1} strokeLinecap="round">
    <ellipse cx={12} cy={6} rx={7.5} ry={3} />
    <path d="M4.5 6v6c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3V6M4.5 12v6c0 1.7 3.4 3 7.5 3s7.5-1.3 7.5-3v-6" />
  </svg>
);

const FileIcon: React.FC<{size?: number}> = ({size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={COLORS.d4.ink} strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round">
    <path d="M6 3h8l4 4v14H6Z" />
    <path d="M14 3v4h4" />
  </svg>
);

const ImageIcon: React.FC<{size?: number}> = ({size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={COLORS.d4.ink} strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round">
    <rect x={3} y={4} width={18} height={16} rx={3} />
    <circle cx={8.5} cy={9.5} r={1.6} />
    <path d="M4 17l5-5 4 4 2.5-2.5L20 17" />
  </svg>
);

/** Carte Gratuit / Pro (Vercel) — réutilisée par WhyScene et BillingScene. */
const PlanCard: React.FC<{
  pro?: boolean;
  enterAt?: number;
  from?: 'bottom' | 'right';
  persoOpacity?: number;
  priceOpacity?: number;
}> = ({pro, enterAt = -100, from = 'bottom', persoOpacity = 1, priceOpacity = 1}) => (
  <Card enterAt={enterAt} from={from} style={{left: pro ? 362 : 84, top: 337, width: pro ? 258 : 262, height: 158}}>
    <div style={{padding: '18px 20px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <div style={{...WHITE_TILE, width: 48, height: 48}}>
          <VercelMark size={22} />
        </div>
        <div style={{fontSize: 28, fontWeight: 700, letterSpacing: '-0.02em'}}>{pro ? 'Pro' : 'Gratuit'}</div>
      </div>
      {pro ? (
        <div style={{marginTop: 14, display: 'flex', alignItems: 'baseline', gap: 6, opacity: priceOpacity}}>
          <span style={{fontSize: 36, fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1}}>20$</span>
          <span style={{fontSize: 21, fontWeight: 500, color: COLORS.d4.inkSoft}}>/ mois</span>
        </div>
      ) : (
        <div style={{...SOFT_PILL, marginTop: 14, padding: '8px 14px', fontSize: 19, opacity: persoOpacity}}>
          <PersonIcon /> Perso
        </div>
      )}
    </div>
  </Card>
);

// ---------------------------------------------------------------------------
// Audio optionnel
// ---------------------------------------------------------------------------
const SceneAudio: React.FC = () => {
  // const {staticFile} = require('remotion'); // ou import {staticFile} en tête
  // return (
  //   <>
  //     <Audio src={staticFile('audio/vo.mp3')} />
  //     <Audio src={staticFile('audio/music.mp3')} volume={0.18} />
  //   </>
  // );
  return null;
};

// ---------------------------------------------------------------------------
// 1. HOOK — 0,0 -> 3,2 s (plan clair)
// ---------------------------------------------------------------------------
const HookScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  // Mascotte : géante au centre (0 -> 0,85 s), puis file en bas à gauche (0,6 -> 1,0 s)
  const shrink = interpolate(t, [0.6, 1.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const introOut = interpolate(t, [0.75, 0.95], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const bigX = 360 + (101 - 360) * shrink;
  const bigY = 405 + (928 - 405) * shrink;
  const bigW = 260 + (103 - 260) * shrink;
  const bigH = 310 + (121 - 310) * shrink;

  // Logo Vercel : scale 1,1 -> 1 en 0,2 s à 0,75 s
  const logoIn = interpolate(t, [0.72, 0.95], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const logoScale = interpolate(logoIn, [0, 1], [1.1, 1]);

  // Curseurs flèches autour du logo (2,0 -> 2,6 s)
  const cursorsOpacity = interpolate(t, [1.95, 2.1, 2.75, 2.95], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const orbit = (t - 2.0) * 140;

  // Carte Facture + compteur (2,4 -> 3,2 s)
  const invoiceIn = interpolate(t, [2.38, 2.6], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});

  // Fondu de sortie croisé vers Cara : le papier blanc laisse place au fond sombre
  // dès ~3,33 s (réf : encore clair à 3,15, gris à 3,27, sombre à 3,33).
  const exitFade = interpolate(t, [3.15, 3.19, 3.24, 3.29, 3.33], [1, 0.9, 0.7, 0.2, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <>
    <div style={{position: 'absolute', inset: 0, opacity: exitFade}}>
    <PaperGrid variant="light">
      {/* Logo Vercel géant */}
      <div
        style={{
          position: 'absolute',
          top: 395,
          left: 0,
          width: 720,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: logoIn,
          transform: `scale(${logoScale})`,
        }}
      >
        <VercelLogo height={112} />
      </div>

      {/* Curseurs / flèches noires à contour blanc autour du logo */}
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
        const a = ((orbit + i * 45) * Math.PI) / 180;
        const cx = 360 + Math.cos(a) * 285;
        const cy = 462 + Math.sin(a) * 95;
        return (
          <svg key={i} width={36} height={36} viewBox="0 0 44 44" style={{position: 'absolute', left: cx - 18, top: cy - 18, opacity: cursorsOpacity, transform: `rotate(${(i % 2 === 0 ? -1 : 1) * 14}deg)`}}>
            <path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" strokeWidth={2.5} strokeLinejoin="round" />
          </svg>
        );
      })}

      {/* Carte Facture qui grimpe */}
      <div style={{position: 'absolute', left: 174, top: 660, width: 376, opacity: invoiceIn, transform: `translateY(${(1 - invoiceIn) * 26}px)`}}>
        <Card enterAt={-100} exitAt={9999}>
          <div style={{padding: '24px 26px', fontFamily: FONT}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <ReceiptIcon size={32} strokeWidth={2.4} />
              <span style={{fontSize: 26, fontWeight: 700, color: COLORS.d4.ink}}>Facture</span>
            </div>
            <div style={{fontSize: 54, fontWeight: 800, color: COLORS.d4.ink, letterSpacing: '-0.02em', marginTop: 10, lineHeight: 1.05}}>
              <CountUp fromFrame={s(2.4)} durationInFrames={s(0.9)} start={439} end={9999} suffix="$" ease="inOut" />
            </div>
          </div>
        </Card>
      </div>

      {/* Mascotte : grande puis coin bas-gauche */}
      {t < 1.0 && (
        <div style={{position: 'absolute', left: bigX, top: bigY, width: bigW, height: bigH, opacity: t < 0.75 ? 1 : introOut}}>
          <MascotLineArt width={bigW} height={bigH} strokeWidth={3.2} />
        </div>
      )}
      {t >= 1.0 && (
        <div style={{position: 'absolute', left: 50, top: 868}}>
          <MascotLineArt width={103} height={121} />
        </div>
      )}
    </PaperGrid>
    </div>
    <KineticCaption groups={GROUPS.hook} top={170} size={44} />
    </>
  );
};

// ---------------------------------------------------------------------------
// 2. CARA + FACTURE VERCEL — 3,2 -> 8,3 s (plan sombre)
// ---------------------------------------------------------------------------
const CaraScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const lineProgress = interpolate(t, [1.8, 3.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const badgeIn = interpolate(t, [0.2, 0.34], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pillIn = interpolate(t, [2.35, 2.55], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <PaperGrid variant="dark">
      {/* Badge 2024 : pilule blanche, texte encre (comme la référence) */}
      <div style={{position: 'absolute', left: 84, top: 323, opacity: badgeIn}}>
        <div style={{background: '#FFFFFF', color: COLORS.d4.ink, fontFamily: FONT, fontWeight: 700, fontSize: 24, padding: '8px 18px', borderRadius: 999, lineHeight: 1.1}}>2024</div>
      </div>

      {/* Carte Cara : carte blanche, texte encre */}
      <Card enterAt={s(1.2)} style={{left: 84, top: 375, width: 516, height: 226}}>
        <div style={{padding: '22px 28px', fontFamily: FONT, color: COLORS.d4.ink, display: 'flex', height: '100%', boxSizing: 'border-box'}}>
          <div style={{flex: 1}}>
            <div style={{fontSize: 32, fontWeight: 700, letterSpacing: '-0.02em', lineHeight: 1.1}}>Cara</div>
            <div style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft, marginTop: 2}}>Utilisateurs</div>
            <div style={{fontSize: 54, fontWeight: 600, letterSpacing: '-0.02em', marginTop: 6, lineHeight: 1.08, fontVariantNumeric: 'tabular-nums'}}>
              <CountUp fromFrame={s(1.75)} durationInFrames={s(1.1)} start={40000} end={650000} ease="inOut" />
            </div>
            <div style={{marginTop: 8, display: 'inline-block', background: COLORS.d4.blue, color: '#fff', fontFamily: FONT, fontWeight: 700, fontSize: 19, padding: '6px 14px', borderRadius: 999, lineHeight: 1.1, opacity: pillIn}}>
              En 1 semaine
            </div>
          </div>
          <div style={{display: 'flex', alignItems: 'flex-end'}}>
            <LineChart progress={lineProgress} color="#6EA8FF" />
          </div>
        </div>
      </Card>

      {/* Carte Facture Vercel */}
      <Card enterAt={s(3.12)} from="bottom" style={{left: 84, top: 617, width: 516, height: 153}}>
        <div style={{padding: '20px 28px', fontFamily: FONT, display: 'flex', alignItems: 'center', height: '100%', boxSizing: 'border-box', background: '#FFFFFF', borderRadius: 20}}>
          <div style={{flex: 1}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
              <ReceiptIcon size={28} />
              <span style={{fontSize: 26, fontWeight: 700, color: COLORS.d4.ink}}>Facture Vercel</span>
            </div>
            <div style={{fontSize: 56, fontWeight: 800, color: COLORS.d4.ink, letterSpacing: '-0.03em', marginTop: 2, fontVariantNumeric: 'tabular-nums'}}>
              <CountUp fromFrame={s(3.2)} durationInFrames={s(0.95)} start={0} end={96280} suffix="$" ease="inOut" />
            </div>
          </div>
        </div>
      </Card>

      {/* Mascotte blanche en bas à gauche */}
      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} color="#FFFFFF" />
      </div>

      <KineticCaption groups={GROUPS.cara} sequenceStart={3.15} top={170} size={44} dark />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 3. POURQUOI ? + GRATUIT vs PRO — 8,2 -> 12,0 s
// ---------------------------------------------------------------------------
const WhyScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  // Le fond papier (et les cartes) arrive en fondu sur le plan sombre Cara : rapide,
  // quasi blanc dès 8,37 s et opaque à 8,42 s (mesuré sur la référence).
  const paperIn = interpolate(t, [0, 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  // Grand « Pourquoi ? » (72 px, mesuré sur la référence) : 8,37 -> 8,50, tient jusqu'à 8,73, sort 8,73 -> 8,83
  const whyOpacity = interpolate(t, [0.17, 0.30, 0.53, 0.63], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const whyScale = interpolate(t, [0.17, 0.33], [0.94, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const whyBlur = interpolate(t, [0.53, 0.63], [0, 8], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const proIn = t >= 2.25;
  const persoOpacity = interpolate(t, [2.1, 2.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const priceOpacity = interpolate(t, [3.6, 3.85], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <>
      <div style={{position: 'absolute', inset: 0, opacity: paperIn}}>
        <PaperGrid variant="light">
          {/* Grand Pourquoi ? */}
          {t < 0.65 && (
            <div style={{position: 'absolute', top: 314, left: 0, width: 720, textAlign: 'center', opacity: whyOpacity, transform: `scale(${whyScale})`, filter: `blur(${whyBlur}px)`}}>
              <span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 72, lineHeight: 1, color: COLORS.d4.blue}}>Pourquoi</span>
              <span style={{fontFamily: FONTS.serif, fontWeight: 700, fontSize: 72, lineHeight: 1, color: COLORS.d4.ink}}>?</span>
            </div>
          )}

          {/* Gratuit + Pro (le prix de Pro n'arrive qu'à « tu passes à 20$ par mois ») */}
          <PlanCard enterAt={s(0.9)} persoOpacity={persoOpacity} />
          {proIn && <PlanCard pro enterAt={s(2.25)} from="right" priceOpacity={priceOpacity} />}

          <div style={{position: 'absolute', left: 50, top: 868}}>
            <MascotLineArt width={103} height={121} />
          </div>
        </PaperGrid>
      </div>
      <KineticCaption groups={GROUPS.why} sequenceStart={8.2} top={170} size={44} />
    </>
  );
};

// ---------------------------------------------------------------------------
// 3 bis. TA FACTURE (barres qui grimpent) — 13,0 -> 15,6 s
// ---------------------------------------------------------------------------
const BillingScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  return (
    <PaperGrid variant="light">
      {/* Les deux paliers restent affichés en haut */}
      <PlanCard enterAt={-100} />
      <PlanCard pro enterAt={-100} />

      {/* Grande carte Ta facture + barres hachurées qui poussent une à une */}
      <Card enterAt={s(0.15)} from="bottom" style={{left: 84, top: 535, width: 534, height: 275}}>
        <div style={{padding: '22px 26px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box', position: 'relative'}}>
          <div style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft}}>Ta facture</div>
          {t >= 2.32 && (
            <div style={{position: 'absolute', right: 22, top: 14, background: COLORS.d4.ink, color: '#FFFFFF', fontFamily: FONT, fontWeight: 700, fontSize: 24, lineHeight: 1, padding: '11px 20px', borderRadius: 999, transform: `scale(${interpolate(t, [2.32, 2.42, 2.5], [0.7, 1.06, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})})`, transformOrigin: '50% 50%'}}>
              ça grimpe
            </div>
          )}
          <div style={{position: 'absolute', left: 28, bottom: 16}}>
            <BarChart width={492} height={146} startFrame={s(0.50)} staggerFrames={s(0.20)} />
          </div>
        </div>
      </Card>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption groups={GROUPS.billing} sequenceStart={12.95} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 4. CLOUDFLARE — 15,5 -> 23,8 s
// ---------------------------------------------------------------------------
const CloudflareScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps; // 0 = 15,6 s

  const headIn = interpolate(t, [0.7, 1.05], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const pillIn = interpolate(t, [2.25, 2.42], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.5))});
  const chip1 = interpolate(t, [4.95, 5.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const chip2 = interpolate(t, [5.15, 5.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const unlimIn = interpolate(t, [5.85, 5.95, 6.08], [0, 0.4, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const unlimScale = interpolate(t, [5.85, 6.0, 6.15], [0.6, 1.08, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const surpriseIn = interpolate(t, [7.43, 7.51, 7.59], [0, 1, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const surpriseScale = interpolate(t, [7.43, 7.53, 7.63], [0.7, 1.06, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const surpriseOut = interpolate(t, [7.92, 8.02], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // Sortie en fondu/flou (réf : net à 23,30 ; décor ~35 % à 23,40 et fantômes à 23,50 ;
  // facture encore ~70 % à 23,40 et finie ~23,58 ; pilule « Pas de surprise » nette jusqu'à ~23,52)
  const fadeA = interpolate(t, [7.70, 7.93], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
  const fadeB = interpolate(t, [7.76, 7.98], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad)});
  const blurA = (1 - fadeA) * 8;
  const blurB = (1 - fadeB) * 6;

  return (
    <PaperGrid variant="light">
      <div style={{position: 'absolute', inset: 0, opacity: fadeA, filter: blurA > 0.05 ? `blur(${blurA}px)` : undefined}}>
      {/* En-tête : tuile logo à gauche, wordmark + pilule bleue à droite */}
      <div style={{position: 'absolute', left: 88, top: 330, width: 112, height: 112, borderRadius: 28, background: '#FFFFFF', boxShadow: '0 12px 34px rgba(16,24,40,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: headIn, transform: `translateY(${(1 - headIn) * 18}px)`}}>
        <CloudflareMark size={82} />
      </div>
      <div style={{position: 'absolute', left: 220, top: 360, fontFamily: FONT, fontWeight: 700, fontSize: 48, letterSpacing: '-0.035em', color: COLORS.d4.ink, lineHeight: 1, opacity: headIn, transform: `translateY(${(1 - headIn) * 18}px)`}}>Cloudflare</div>
      <div style={{position: 'absolute', left: 220, top: 410, opacity: headIn * Math.min(1, Math.max(0, pillIn)), transform: `scale(${0.85 + 0.15 * pillIn})`, transformOrigin: 'left center'}}>
        <span style={{display: 'inline-flex', alignItems: 'center', background: COLORS.d4.blue, color: '#FFFFFF', fontFamily: FONT, fontWeight: 600, fontSize: 19, lineHeight: 1, padding: '11px 16px', borderRadius: 999, whiteSpace: 'nowrap'}}>
          Gratuit bien plus&nbsp;<span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 22}}>longtemps</span>
        </span>
      </div>

      {/* Carte 100 000 visites (19,05 -> 23,7) */}
      {t >= 3.35 && (
        <Card enterAt={s(3.45)} style={{left: 88, top: 484, width: 530, height: 134}}>
          <div style={{padding: '18px 26px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{fontSize: 60, fontWeight: 800, letterSpacing: '-0.03em', lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>
              <CountUp fromFrame={s(3.55)} durationInFrames={s(0.58)} start={0} end={100000} ease="inOut" />
            </div>
            <div style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft, marginTop: 6}}>visites par jour, gratuites</div>
          </div>
        </Card>
      )}

      {/* Chips sous la carte : Tes images / Tes pages fixes, puis la pilule bleue ∞ Illimité */}
      <div style={{position: 'absolute', left: 88, top: 646, display: 'flex', gap: 26}}>
        <span style={{...SOFT_PILL, fontSize: 21, padding: '11px 18px 11px 14px', opacity: chip1, transform: `translateY(${(1 - chip1) * 10}px)`}}>
          <ImageIcon size={22} /> Tes images
        </span>
        <span style={{...SOFT_PILL, fontSize: 21, padding: '11px 18px 11px 14px', opacity: chip2, transform: `translateY(${(1 - chip2) * 10}px)`}}>
          <FileIcon size={22} /> Tes pages fixes
        </span>
      </div>
      <div style={{position: 'absolute', left: 88, top: 700, opacity: unlimIn, transform: `scale(${unlimScale})`, transformOrigin: 'left center'}}>
        <span style={{display: 'inline-flex', alignItems: 'center', gap: 8, background: COLORS.d4.blue, color: '#FFFFFF', fontFamily: FONT, fontWeight: 800, fontSize: 22, lineHeight: 1, padding: '11px 20px', borderRadius: 999, whiteSpace: 'nowrap'}}>
          <span style={{fontSize: 26, lineHeight: 0.8}}>∞</span> Illimité
        </span>
      </div>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>
      </div>

      {/* Carte Facture 0 $ + pilule « Pas de surprise » (sortie un peu plus tardive que le décor) */}
      <div style={{position: 'absolute', inset: 0, opacity: fadeB, filter: blurB > 0.05 ? `blur(${blurB}px)` : undefined}}>
      {t >= 6.6 && (
        <Card enterAt={s(6.65)} from="bottom" style={{left: 300, top: 705, width: 318, height: 148}}>
          <div style={{position: 'relative', padding: '20px 24px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <ReceiptIcon size={30} strokeWidth={2.4} />
              <span style={{fontSize: 26, fontWeight: 700}}>Facture</span>
            </div>
            <div style={{fontSize: 56, fontWeight: 800, letterSpacing: '-0.02em', color: COLORS.d4.blue, marginTop: 6, lineHeight: 1}}>0 $</div>
          </div>
        </Card>
      )}
      </div>

      {/* Pilule « Pas de surprise » : hors carte pour rester nette pendant le fondu de sortie */}
      {t >= 7.35 && (
        <div style={{position: 'absolute', right: 122, bottom: 447, background: COLORS.d4.ink, color: '#FFFFFF', fontFamily: FONT, fontWeight: 700, fontSize: 22, lineHeight: 1, padding: '12px 17px', borderRadius: 999, whiteSpace: 'nowrap', opacity: surpriseIn * surpriseOut, transform: `scale(${surpriseScale})`, transformOrigin: '80% 50%'}}>
          Pas de surprise
        </div>
      )}

      <KineticCaption groups={GROUPS.cloudflare} sequenceStart={15.6} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 5. UNE SEULE PLATEFORME — 23,8 -> 28,9 s
// ---------------------------------------------------------------------------
const PlatformScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps; // 0 = 23,4 s

  // Entrée rapide du plan : le papier (et la carte) est opaque à 23,5 s dans la référence,
  // en fondu par-dessus les fantômes de la scène Cloudflare qui s'efface.
  const enter = interpolate(t, [0, 0.10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  // Les pilules apparaissent sur place (fondu + pop), une à une : 24,93 / 25,45 / 26,25 s
  const chips = [
    {label: 'Ton site', at: 1.53, icon: <GlobeIcon size={22} />},
    {label: 'Ta base de données', at: 2.05, icon: <DbIcon size={22} />},
    {label: 'Tes fichiers', at: 2.85, icon: <FileIcon size={22} />},
  ];
  // Badge « 1 SEULE PLATEFORME » : absent à 26,90, pic à 27,00, en place à 27,12
  const badgePop = interpolate(t, [3.50, 3.60, 3.72], [0.5, 1.06, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const badgeOpacity = interpolate(t, [3.50, 3.55], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // Trait qui barre les 5 comptes : 28,32 -> 28,54 s
  const strike = interpolate(t, [4.92, 5.14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <div style={{position: 'absolute', inset: 0, opacity: enter}}>
    <PaperGrid variant="light">
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${(1 - enter) * 14}px)`}}>
      {/* Grande carte Cloudflare : logo + 3 pilules empilées */}
      <Card enterAt={-100} style={{left: 88, top: 327, width: 532, height: 276}}>
        <div style={{padding: '26px 28px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <CloudflareMark size={52} />
            <span style={{fontWeight: 700, fontSize: 38, letterSpacing: '-0.03em', lineHeight: 1}}>Cloudflare</span>
          </div>
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 12, marginTop: 19}}>
            {chips.map((c) => {
              const o = interpolate(t, [c.at, c.at + 0.12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
              return (
                <div key={c.label} style={{...SOFT_PILL, fontSize: 25, fontWeight: 600, padding: '10px 18px 10px 14px', gap: 8, opacity: o, transform: `scale(${0.9 + 0.1 * o})`, transformOrigin: 'left center'}}>
                  {c.icon}
                  {c.label}
                </div>
              );
            })}
          </div>
        </div>
      </Card>

      {/* Badge bleu qui déborde en bas à droite de la carte */}
      <div style={{position: 'absolute', left: 287, top: 577, opacity: badgeOpacity, transform: `scale(${badgePop})`, transformOrigin: '50% 50%'}}>
        <div style={{background: '#FFFFFF', border: `3px solid ${COLORS.d4.blue}`, borderRadius: 14, padding: '8px 16px', fontFamily: FONT, fontWeight: 800, fontSize: 27, lineHeight: 1.1, color: COLORS.d4.blue, letterSpacing: '0.01em', whiteSpace: 'nowrap', boxShadow: '0 8px 20px rgba(16,24,40,0.08)'}}>
          1 SEULE PLATEFORME
        </div>
      </div>

      {/* Carte « Ailleurs : 5 comptes » barrée */}
      <Card enterAt={s(4.38)} from="bottom" style={{left: 88, top: 665, width: 532, height: 130}}>
        <div style={{position: 'relative', padding: '22px 24px', fontFamily: FONT, height: '100%', boxSizing: 'border-box'}}>
          <div style={{fontSize: 21, fontWeight: 500, lineHeight: 1, color: COLORS.d4.inkSoft}}>Ailleurs : 5 comptes</div>
          <div style={{display: 'flex', gap: 14, marginTop: 26}}>
            {[0, 1, 2, 3, 4].map((i) => {
              const tileIn = interpolate(t, [4.44 + i * 0.055, 4.56 + i * 0.055], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(1.6))});
              return (
                <div key={i} style={{width: 87, height: 44, borderRadius: 10, background: '#F1F3F6', border: '1.5px solid #E1E5EA', display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: Math.min(1, tileIn), transform: `scale(${0.85 + 0.15 * tileIn})`}}>
                  <PersonIcon size={26} color="#7A828C" />
                </div>
              );
            })}
          </div>
          <div style={{position: 'absolute', left: 13, top: 61, width: 503, height: 7, borderRadius: 4, background: COLORS.d4.ink, transform: `scaleX(${strike})`, transformOrigin: 'left center'}} />
        </div>
      </Card>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>
      </div>

      <KineticCaption groups={GROUPS.platform} sequenceStart={23.4} top={170} size={44} />
    </PaperGrid>
    </div>
  );
};

// ---------------------------------------------------------------------------
// 6. CLAUDE + SKILLS CLOUDFLARE — 29,0 -> 36,6 s
// ---------------------------------------------------------------------------
const PROMPT_TEXT = 'Mets mon projet en ligne, avec une base de données.';

const ClaudeScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps; // 0 = 28,9 s

  // frappe du prompt : 3,32 -> 4,92 s locales (absolu 32,22 -> 33,82), mesuré sur la référence
  const typeProgress = interpolate(t, [3.32, 4.92], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const typed = PROMPT_TEXT.slice(0, Math.round(typeProgress * PROMPT_TEXT.length));
  const caret = Math.floor(t * 2.2) % 2 === 0;
  const skillIn = interpolate(t, [1.2, 1.42], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const installedIn = interpolate(t, [2.23, 2.43], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const checks = [5.22, 5.46, 6.38];
  const linkIn = interpolate(t, [6.55, 6.72], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const zeroIn = interpolate(t, [6.72, 6.90], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const zeroScale = interpolate(t, [6.72, 6.87, 6.99], [0.6, 1.08, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <PaperGrid variant="light">
      {/* Carte Claude : logo à gauche, pilules empilées à droite, prompt tapé en bas */}
      <Card enterAt={s(0.1)} style={{left: 90, top: 328, width: 530, height: 217}}>
        <div style={{padding: '22px 26px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between'}}>
            <ClaudeLogo height={42} />
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 8, marginTop: 2}}>
              <span style={{...SOFT_PILL, fontSize: 20, padding: '8px 14px', opacity: skillIn, transform: `translateY(${(1 - skillIn) * -8}px)`}}>
                <CloudflareMark size={26} /> Skills Cloudflare
              </span>
              <span style={{...SOFT_PILL, fontSize: 20, padding: '7px 14px', color: COLORS.d4.blue, background: COLORS.d4.blueBox, border: `1.5px solid ${COLORS.d4.blue}`, opacity: installedIn, transform: `translateY(${(1 - installedIn) * -8}px)`}}>
                <svg width={20} height={20} viewBox="0 0 24 24">
                  <circle cx={12} cy={12} r={11} fill={COLORS.d4.blue} />
                  <path d="M7 12.5l3.2 3.2L17 8.8" fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
                </svg>
                Installés
              </span>
            </div>
          </div>
          {t >= 3.1 && (
            <div style={{marginTop: 16, fontSize: 27, fontWeight: 600, lineHeight: 1.28, letterSpacing: '-0.03em'}}>
              {typed}
              <span style={{opacity: caret ? 1 : 0, color: COLORS.d4.blue, fontWeight: 400}}>|</span>
            </div>
          )}
        </div>
      </Card>

      {/* Carte Claude crée tout */}
      {t >= 4.9 && (
        <Card enterAt={s(4.98)} from="bottom" style={{left: 90, top: 575, width: 530, height: 215}}>
          <div style={{position: 'relative', padding: '20px 26px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft, marginBottom: 4}}>Claude crée tout</div>
            {['Ton site', 'Ta base de données', 'En ligne'].map((label, i) => (
              <div key={label} style={{display: 'flex', alignItems: 'center', gap: 12, height: 38}}>
                <CheckPop atFrame={s(checks[i])} size={28} />
                <span style={{fontSize: 26, fontWeight: 700, opacity: interpolate(frame, [s(checks[i]), s(checks[i]) + 5], [0.3, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{label}</span>
                {i === 2 && (
                  <span style={{...SOFT_PILL, marginLeft: 'auto', fontSize: 18, padding: '9px 14px', gap: 7, opacity: linkIn}}>
                    <GlobeIcon size={20} />
                    <span style={{fontFamily: FONTS.mono, fontWeight: 500, fontSize: 18}}>ton-site.workers.dev</span>
                  </span>
                )}
              </div>
            ))}
            <div style={{position: 'absolute', right: 26, bottom: -30, background: COLORS.d4.blue, color: '#fff', fontFamily: FONT, fontWeight: 800, fontSize: 28, borderRadius: 999, padding: '12px 20px', lineHeight: 1, opacity: zeroIn, transform: `scale(${zeroScale})`}}>
              0$
            </div>
          </div>
        </Card>
      )}

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption groups={GROUPS.claude} sequenceStart={28.9} top={140} size={42} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 7. COMPARATIF VERCEL / CLOUDFLARE — 37,2 -> 41,0 s
// ---------------------------------------------------------------------------
const CompareScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps; // 0 = 36,6 s

  // Mesures réf (images indexées à 30 i/s) : « Sans stresser » 38,68 -> 38,88 ;
  // cadre + curseur 39,27 -> 39,47 ; pilule « Prends Cloudflare » 39,38 -> 39,47 ;
  // Vercel s'estompe 39,27 -> 39,47 jusqu'à opacité 0,60.
  const frameIn = interpolate(t, [2.66, 2.90], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pillIn = interpolate(t, [2.77, 2.90], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const vercelDim = interpolate(t, [2.66, 2.88], [1, 0.60], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const vercelSubIn = interpolate(t, [0.55, 0.75], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cfTextIn = interpolate(t, [1.38, 1.52], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cfSubIn = interpolate(t, [2.08, 2.28], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // Sortie croisée vers le CTA (40,84 -> ~41,02) : le papier du comparatif s'efface très vite
  // (40,80 -> 40,84) pour ne pas voiler le titre « Commente » du CTA (réf : titre net dès 40,93),
  // pendant que cartes, cadre, pilule, curseur et mascotte s'effacent et se floutent jusqu'à 41,02.
  const paperOut = interpolate(t, [4.20, 4.24], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const contentOut = interpolate(t, [4.24, 4.42], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const contentBlur = (1 - contentOut) * 6;

  return (
    <div style={{position: 'absolute', inset: 0}}>
    <div style={{position: 'absolute', inset: 0, opacity: paperOut}}>
      <PaperGrid variant="light" />
    </div>
    <div style={{position: 'absolute', inset: 0, opacity: contentOut, filter: contentBlur > 0.05 ? `blur(${contentBlur}px)` : undefined}}>
      {/* Carte Vercel (s'estompe quand Cloudflare est encadrée) */}
      <Card enterAt={s(0.05)} from="left" style={{left: 90, top: 372, width: 256, height: 262}}>
        <div style={{padding: '24px 18px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', opacity: vercelDim}}>
          <div style={{...WHITE_TILE, width: 110, height: 110, borderRadius: 26}}>
            <VercelMark size={54} />
          </div>
          <div style={{fontSize: 30, fontWeight: 700, marginTop: 18, letterSpacing: '-0.03em'}}>Vercel</div>
          <div style={{fontSize: 23, fontWeight: 500, color: COLORS.d4.inkMuted, marginTop: 2, opacity: vercelSubIn}}>Très bien fait</div>
        </div>
      </Card>

      {/* Cadre bleu autour de la carte Cloudflare */}
      <div style={{position: 'absolute', left: 343, top: 355, width: 290, height: 292, borderRadius: 28, border: `3px solid ${COLORS.d4.blue}`, opacity: frameIn, transform: `scale(${0.96 + 0.04 * frameIn})`}} />

      {/* Carte Cloudflare */}
      <Card enterAt={s(1.30)} from="right" style={{left: 349, top: 361, width: 278, height: 280}}>
        <div style={{padding: '26px 18px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center'}}>
          <div style={{...WHITE_TILE, width: 110, height: 110, borderRadius: 26}}>
            <CloudflareMark size={74} />
          </div>
          <div style={{fontSize: 32, fontWeight: 700, marginTop: 18, letterSpacing: '-0.03em', opacity: cfTextIn}}>Cloudflare</div>
          <div style={{fontSize: 24, fontWeight: 600, color: COLORS.d4.blue, marginTop: 2, opacity: cfSubIn}}>Sans stresser</div>
        </div>
      </Card>

      {/* Curseur qui pointe la carte Cloudflare */}
      <svg width={42} height={42} viewBox="0 0 44 44" style={{position: 'absolute', left: 590, top: 638, opacity: frameIn, transform: `translate(${(1 - frameIn) * 14}px, ${(1 - frameIn) * 20}px) rotate(-12deg)`}}>
        <path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" strokeWidth={2.5} strokeLinejoin="round" />
      </svg>

      {/* Pilule bleue « Prends Cloudflare », calée sous la carte Cloudflare */}
      <div style={{position: 'absolute', left: 370, top: 668, opacity: pillIn, transform: `translateY(${(1 - pillIn) * 12}px)`}}>
        <Pill size={23} style={{padding: '12px 21px', fontWeight: 700}}>
          Prends <span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700}}>Cloudflare</span>
        </Pill>
      </div>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption groups={GROUPS.compare} sequenceStart={36.6} top={160} size={42} />
    </div>
    </div>
  );
};

// ---------------------------------------------------------------------------
// 8. CTA FINAL — 40,3 -> 44,1 s (dégradé bleu)
// ---------------------------------------------------------------------------
const CtaScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps; // 0 = 40,82 s (début du fondu croisé depuis le comparatif)

  // Mesuré sur la réf (images indexées) : « Commente » net dès 40,93 ; dégradé bleu 40,92 -> 41,20 ;
  // grande mascotte ~40,97 -> 41,18 ; boîte CLOUDFLARE 41,10 -> 41,17 ; carte prompt ~42,22.
  const gradIn = interpolate(t, [0.10, 0.36], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const mascotIn = interpolate(t, [0.09, 0.32], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const titleIn = interpolate(t, [0.0, 0.10], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const wordIn = interpolate(t, [0.28, 0.36], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const promptIn = interpolate(t, [1.40, 1.62], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  return (
    <div style={{position: 'absolute', inset: 0}}>
      {/* Deux couches de papier : la grille claire reste nette, le dégradé bleu monte en opacité. */}
      <PaperGrid variant="light" />
      <div style={{position: 'absolute', inset: 0, opacity: gradIn}}>
        <PaperGrid variant="blueFade" gradientStartY={560} />
      </div>
      <div style={{position: 'absolute', inset: 0}}>
        {/* Mascotte centrée bas */}
        <div style={{position: 'absolute', left: 270, top: 708, opacity: mascotIn, transform: `scale(${0.92 + 0.08 * mascotIn})`}}>
          <MascotLineArt width={260} height={300} strokeWidth={3.2} />
        </div>

        {/* Commente + boîte CLOUDFLARE */}
        <div style={{position: 'absolute', top: 305, left: 0, width: 720, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 70, color: COLORS.d4.ink, letterSpacing: '-0.03em', opacity: titleIn}}>
            Commente
          </div>
          <div
            style={{
              fontFamily: FONT,
              fontWeight: 700,
              fontSize: 71,
              letterSpacing: '-0.02em',
              color: COLORS.d4.blue,
              background: COLORS.d4.blueSoft,
              border: `3px solid ${COLORS.d4.blue}`,
              borderRadius: 22,
              padding: '12px 26px 16px',
              opacity: wordIn,
              transform: `scale(${0.86 + 0.14 * wordIn})`,
            }}
          >
            CLOUDFLARE
          </div>
        </div>

        {/* Carte Le prompt */}
        {t >= 1.38 && (
          <div style={{position: 'absolute', left: 115, top: 552, width: 490, opacity: promptIn, transform: `translateY(${(1 - promptIn) * 18}px)`}}>
            <Card enterAt={-100}>
              <div style={{display: 'flex', alignItems: 'center', gap: 16, padding: '20px 24px', fontFamily: FONT}}>
                <ClaudeStar size={46} />
                <div>
                  <div style={{fontSize: 32, fontWeight: 700, color: COLORS.d4.ink}}>Le prompt</div>
                  <div style={{fontSize: 21, color: COLORS.d4.inkSoft, marginTop: 2}}>Mettre en ligne ton premier projet</div>
                </div>
              </div>
            </Card>
          </div>
        )}

        <KineticCaption groups={GROUPS.cta} sequenceStart={40.82} top={160} size={42} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------------------
// ASSEMBLAGE
// ---------------------------------------------------------------------------
const Seq: React.FC<{from: number; to: number; children: React.ReactNode}> = ({from, to, children}) => (
  <Sequence from={s(from)} durationInFrames={Math.max(1, s(to - from))}>
    {children}
  </Sequence>
);

export const Download4: React.FC = () => {
  return (
    <AbsoluteFill style={{background: COLORS.d4.paper}}>
      <SceneAudio />
      <Seq from={3.15} to={8.6}>
        <CaraScene />
      </Seq>
      <Seq from={0} to={3.6}>
        <HookScene />
      </Seq>
      <Seq from={8.2} to={13.0}>
        <WhyScene />
      </Seq>
      <Seq from={12.95} to={15.6}>
        <BillingScene />
      </Seq>
      <Seq from={15.6} to={23.6}>
        <CloudflareScene />
      </Seq>
      <Seq from={23.4} to={29.0}>
        <PlatformScene />
      </Seq>
      {/* « Et » / « Et surtout » (23,37 -> 23,90) : hors du fondu d'entrée de PlatformScene,
          pour que « Et » soit net dès 23,40 comme dans la référence. */}
      <Seq from={23.4} to={23.9}>
        <KineticCaption groups={GROUPS.et} sequenceStart={23.4} top={170} size={44} />
      </Seq>
      <Seq from={28.9} to={36.8}>
        <ClaudeScene />
      </Seq>
      <Seq from={40.82} to={44.1}>
        <CtaScene />
      </Seq>
      <Seq from={36.6} to={41.08}>
        <CompareScene />
      </Seq>
    </AbsoluteFill>
  );
};

/** Durée totale : 44,1 s -> 1323 frames à 30 i/s. */
export const DOWNLOAD4_DURATION_IN_FRAMES = 1323;
