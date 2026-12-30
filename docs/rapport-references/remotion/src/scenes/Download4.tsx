import React from 'react';
import {AbsoluteFill, Easing, interpolate, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {PaperGrid} from '../components/PaperGrid';
import {CaptionWord, KineticCaption} from '../components/KineticCaption';
import {Card} from '../components/Card';
import {MascotLineArt} from '../components/MascotLineArt';
import {CountUp} from '../components/CountUp';
import {Pill, Stamp} from '../components/Pill';
import {CloudflareMark, ClaudeLogo, ClaudeStar, VercelLogo, VercelMark} from '../components/BrandLogos';
import {BarChart, CheckPop, LineChart} from '../components/DataViz';
import {COLORS, FONTS, s} from '../theme';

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

  const words: CaptionWord[] = [
    {text: "Si", start: 0.02},
    {text: "t'as", start: 0.16},
    {text: 'mis', start: 0.28},
    {text: 'ton', start: 0.4},
    {text: 'site', start: 0.52},
    {text: 'sur', start: 0.72},
    {text: 'Vercel', start: 0.8, style: 'box'},
    {text: 'fais', start: 0.98},
    {text: 'gaffe.', start: 1.1, style: 'serif'},
    {text: 'Le', start: 1.5},
    {text: 'jour', start: 1.6},
    {text: 'où', start: 1.72},
    {text: 'il', start: 1.8},
    {text: 'marche,', start: 1.9},
    {text: 'ça', start: 2.0},
    {text: 'peut', start: 2.1},
    {text: 'te', start: 2.26},
    {text: 'coûter', start: 2.36},
    {text: 'une', start: 2.5},
    {text: 'fortune.', start: 2.58, style: 'box'},
  ];

  return (
    <PaperGrid variant={t > 2.95 ? 'light' : 'light'}>
      {/* Logo Vercel géant */}
      <div
        style={{
          position: 'absolute',
          top: 300,
          left: 0,
          width: 720,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: logoIn,
          transform: `scale(${logoScale})`,
        }}
      >
        <VercelLogo height={116} />
      </div>

      {/* Curseurs / flèches noires à contour blanc autour du logo */}
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const a = ((orbit + i * 60) * Math.PI) / 180;
        const cx = 360 + Math.cos(a) * 250;
        const cy = 390 + Math.sin(a) * 165;
        return (
          <svg key={i} width={44} height={44} viewBox="0 0 44 44" style={{position: 'absolute', left: cx - 22, top: cy - 22, opacity: cursorsOpacity, transform: `rotate(${(i % 2 === 0 ? -1 : 1) * 18}deg)`}}>
            <path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" strokeWidth={2.5} strokeLinejoin="round" />
          </svg>
        );
      })}

      {/* Carte Facture qui grimpe */}
      <div style={{position: 'absolute', left: 112, top: 560, width: 360, opacity: invoiceIn, transform: `translateY(${(1 - invoiceIn) * 26}px)`}}>
        <Card enterAt={-100} exitAt={9999}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '22px 26px'}}>
            <div style={{width: 54, height: 54, borderRadius: 14, background: COLORS.d4.blueBox, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <svg width={28} height={28} viewBox="0 0 24 24" fill="none" stroke={COLORS.d4.blue} strokeWidth={2.4} strokeLinecap="round">
                <path d="M6 3h12v18l-3-2-3 2-3-2-3 2Z" />
                <path d="M9 8h6M9 12h6" />
              </svg>
            </div>
            <div style={{flex: 1, fontFamily: FONT}}>
              <div style={{fontSize: 24, fontWeight: 600, color: COLORS.d4.ink}}>Facture</div>
              <div style={{fontSize: 44, fontWeight: 800, color: COLORS.d4.ink, letterSpacing: '-0.02em'}}>
                <CountUp fromFrame={s(2.4)} durationInFrames={s(0.85)} start={439} mid={9560} end={9999} suffix="$" />
              </div>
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

      <KineticCaption words={words} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 2. CARA + FACTURE VERCEL — 3,2 -> 8,3 s (plan sombre)
// ---------------------------------------------------------------------------
const CaraScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const lineProgress = interpolate(t, [1.0, 3.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const words: CaptionWord[] = [
    {text: 'En', start: 3.3, style: 'box'},
    {text: '2024,', start: 3.42, style: 'box'},
    {text: 'une', start: 3.72},
    {text: 'appli', start: 3.86},
    {text: 'Cara', start: 4.02, style: 'box'},
    {text: 'devient', start: 4.38},
    {text: 'virale', start: 4.56},
    {text: 'en', start: 4.76},
    {text: 'une', start: 4.88},
    {text: 'semaine.', start: 5.02, style: 'box'},
    {text: 'Résultat :', start: 5.6},
    {text: 'une', start: 5.92},
    {text: 'facture', start: 6.06, style: 'box'},
    {text: 'Vercel', start: 6.24},
    {text: 'à', start: 6.5},
    {text: '96 000', start: 6.62, style: 'box'},
    {text: '$.', start: 6.86, style: 'box'},
  ];

  return (
    <PaperGrid variant="dark">
      {/* Badge 2024 */}
      <div style={{position: 'absolute', left: 84, top: 323, opacity: interpolate(t, [0.05, 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <div style={{background: COLORS.d4.blue, color: '#fff', fontFamily: FONT, fontWeight: 700, fontSize: 24, padding: '8px 18px', borderRadius: 10}}>2024</div>
      </div>

      {/* Carte Cara */}
      <Card enterAt={s(0.1)} style={{left: 84, top: 375, width: 516, height: 226}}>
        <div style={{padding: '26px 28px', fontFamily: FONT, color: '#fff', display: 'flex', height: '100%', boxSizing: 'border-box'}}>
          <div style={{flex: 1}}>
            <div style={{fontSize: 30, fontWeight: 700, letterSpacing: '-0.02em'}}>Cara</div>
            <div style={{fontSize: 22, color: COLORS.d4.inkSoft, marginTop: 4}}>Utilisateurs</div>
            <div style={{fontSize: 62, fontWeight: 800, letterSpacing: '-0.03em', marginTop: 12, fontVariantNumeric: 'tabular-nums'}}>
              <CountUp fromFrame={s(1.25)} durationInFrames={s(2.6)} start={40000} mid={160000} end={650000} />
            </div>
            <div style={{marginTop: 10}}>
              <Pill background={COLORS.d4.blue} size={20}>En 1 semaine</Pill>
            </div>
          </div>
          <div style={{display: 'flex', alignItems: 'flex-end'}}>
            <LineChart progress={lineProgress} color="#6EA8FF" />
          </div>
        </div>
      </Card>

      {/* Carte Facture Vercel */}
      <Card enterAt={s(2.8)} from="bottom" style={{left: 84, top: 617, width: 516, height: 153}}>
        <div style={{padding: '22px 28px', fontFamily: FONT, display: 'flex', alignItems: 'center', height: '100%', boxSizing: 'border-box', background: '#FFFFFF', borderRadius: 20}}>
          <div style={{flex: 1}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
              <VercelMark size={24} />
              <span style={{fontSize: 26, fontWeight: 700, color: COLORS.d4.ink}}>Facture Vercel</span>
            </div>
            <div style={{fontSize: 56, fontWeight: 800, color: COLORS.d4.ink, letterSpacing: '-0.03em', marginTop: 2}}>
              <CountUp fromFrame={s(2.95)} durationInFrames={s(0.65)} start={0} mid={15435} end={96280} suffix="$" />
            </div>
          </div>
          <Stamp color={COLORS.d4.blue} rotate={-6} size={20}>
            En 1 semaine
          </Stamp>
        </div>
      </Card>

      {/* Mascotte blanche en bas à gauche */}
      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} color="#FFFFFF" />
      </div>

      {/* Mention discrète en bas */}
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 70, textAlign: 'center', fontFamily: FONT, fontSize: 20, color: '#5F6670'}}>
        Facture réelle d'un projet devenu viral en une semaine.
      </div>

      <KineticCaption words={words} sequenceStart={3.15} top={170} size={44} dark />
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

  // Grand « Pourquoi ? » 8,3 -> 9,0 s
  const whyOpacity = interpolate(t, [0.05, 0.22, 0.66, 0.8], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const whyScale = interpolate(t, [0.05, 0.3, 0.66, 0.8], [0.9, 1, 1, 1.04], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const whyBlur = interpolate(t, [0.66, 0.8], [0, 10], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const proIn = t >= 2.25;
  const words: CaptionWord[] = [
    {text: 'Pourquoi', start: 8.4, style: 'box'},
    {text: '?', start: 8.5, style: 'box'},
    {text: 'Chez', start: 8.62, style: 'box'},
    {text: 'Vercel,', start: 8.74, style: 'box'},
    {text: 'le', start: 8.98},
    {text: 'gratuit', start: 9.08, style: 'box'},
    {text: "c'est", start: 9.32},
    {text: 'que', start: 9.42},
    {text: 'pour', start: 9.52},
    {text: 'les', start: 9.64},
    {text: 'projets', start: 9.76},
    {text: 'persos.', start: 9.9, style: 'serif'},
    {text: 'Dès', start: 10.5},
    {text: 'que', start: 10.62},
    {text: 'tu', start: 10.72},
    {text: 'vends', start: 10.82},
    {text: 'quelque', start: 10.96},
    {text: 'chose,', start: 11.12},
    {text: 'tu', start: 11.9},
    {text: 'passes', start: 12.0},
    {text: 'à', start: 12.12},
    {text: '20$', start: 12.22, style: 'box'},
    {text: 'par', start: 12.42},
    {text: 'mois.', start: 12.52},
  ];

  return (
    <PaperGrid variant="light">
      {/* Grand Pourquoi ? */}
      {t < 0.85 && (
        <div style={{position: 'absolute', top: 320, left: 0, width: 720, textAlign: 'center', opacity: whyOpacity, transform: `scale(${whyScale})`, filter: `blur(${whyBlur}px)`}}>
          <span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 110, color: COLORS.d4.blue}}>Pourquoi</span>
          <span style={{fontFamily: FONTS.serif, fontWeight: 700, fontSize: 110, color: COLORS.d4.ink}}>?</span>
        </div>
      )}

      {/* Carte Gratuit */}
      <Card enterAt={s(0.8)} from="bottom" style={{left: 84, top: 340, width: 254, height: 155}}>
        <div style={{padding: '20px 22px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{width: 54, height: 54, borderRadius: 14, background: '#F4F6F9', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <VercelMark size={30} />
          </div>
          <div style={{fontSize: 30, fontWeight: 700, marginTop: 14}}>Gratuit</div>
          <div style={{display: 'inline-flex', alignItems: 'center', gap: 6, marginTop: 8, background: '#F4F6F9', borderRadius: 999, padding: '5px 12px', fontSize: 19, fontWeight: 600, color: '#555B63', opacity: interpolate(t, [2.2, 2.45], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
            <svg width={16} height={16} viewBox="0 0 24 24" fill="none" stroke="#555B63" strokeWidth={2.4}><circle cx={12} cy={8} r={4} /><path d="M4 21c1-5 4-7 8-7s7 2 8 7" /></svg>
            Perso
          </div>
        </div>
      </Card>

      {/* Carte Pro */}
      {proIn && (
        <Card enterAt={s(2.25)} from="right" style={{left: 364, top: 340, width: 250, height: 155}}>
          <div style={{padding: '20px 22px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{width: 54, height: 54, borderRadius: 14, background: '#F4F6F9', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <VercelMark size={30} />
            </div>
            <div style={{fontSize: 30, fontWeight: 700, marginTop: 14}}>Pro</div>
            <div style={{fontSize: 22, fontWeight: 600, color: COLORS.d4.inkSoft, marginTop: 6, display: 'flex', alignItems: 'baseline', gap: 6}}>
              <span style={{fontSize: 44, fontWeight: 800, color: COLORS.d4.ink, letterSpacing: '-0.03em'}}>20$</span>
              <span>/ mois</span>
            </div>
          </div>
        </Card>
      )}

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={8.2} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 3 bis. TA FACTURE (barres qui grimpent) — 13,0 -> 15,6 s
// ---------------------------------------------------------------------------
const BillingScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const words: CaptionWord[] = [
    {text: 'Et', start: 12.98},
    {text: 'au-delà,', start: 13.1},
    {text: 'chaque', start: 13.46, style: 'box'},
    {text: 'visite', start: 13.66},
    {text: 'se', start: 13.8},
    {text: 'paye.', start: 13.9},
    {text: 'plus', start: 14.0},
    {text: 'ça', start: 14.12},
    {text: 'grimpe.', start: 14.24, style: 'serif'},
  ];

  return (
    <PaperGrid variant="light">
      {/* Les deux paliers restent affichés en haut */}
      <Card enterAt={-100} style={{left: 84, top: 340, width: 254, height: 155}}>
        <div style={{padding: '20px 22px', fontFamily: FONT, color: COLORS.d4.ink}}>
          <div style={{width: 54, height: 54, borderRadius: 14, background: '#F4F6F9', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <VercelMark size={30} />
          </div>
          <div style={{fontSize: 30, fontWeight: 700, marginTop: 14}}>Gratuit</div>
        </div>
      </Card>
      <Card enterAt={-100} style={{left: 364, top: 340, width: 250, height: 155}}>
        <div style={{padding: '20px 22px', fontFamily: FONT, color: COLORS.d4.ink}}>
          <div style={{width: 54, height: 54, borderRadius: 14, background: '#F4F6F9', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <VercelMark size={30} />
          </div>
          <div style={{fontSize: 30, fontWeight: 700, marginTop: 14}}>Pro</div>
          <div style={{fontSize: 22, fontWeight: 600, color: COLORS.d4.inkSoft, marginTop: 6}}>20$ / mois</div>
        </div>
      </Card>

      {/* Grande carte Ta facture + barres hachurées */}
      <Card enterAt={s(0.15)} from="bottom" style={{left: 84, top: 535, width: 532, height: 277}}>
        <div style={{padding: '22px 26px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box', position: 'relative'}}>
          <div style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft}}>Ta facture</div>
          <div style={{marginTop: 12}}>
            <BarChart width={470} height={170} startFrame={s(0.1)} staggerFrames={2} />
          </div>
          <div style={{position: 'absolute', right: 30, top: 14, opacity: interpolate(t, [0.6, 0.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
            <Pill background="#111214" size={24} style={{transform: 'rotate(-4deg)'}}>
              ça grimpe
            </Pill>
          </div>
        </div>
      </Card>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={12.95} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 4. CLOUDFLARE — 15,5 -> 23,8 s
// ---------------------------------------------------------------------------
const CloudflareScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const words: CaptionWord[] = [
    {text: 'Cloudflare.', start: 15.55, style: 'box'},
    {text: "C'est", start: 15.98},
    {text: 'aussi', start: 16.12},
    {text: 'simple', start: 16.24, style: 'serif'},
    {text: 'que', start: 16.6, style: 'serif'},
    {text: 'gratuit', start: 16.74, style: 'serif'},
    {text: 'pour', start: 17.1},
    {text: 'beaucoup', start: 17.24},
    {text: 'plus', start: 17.44},
    {text: 'longtemps.', start: 17.58, style: 'box'},
    {text: '100 000', start: 18.2, style: 'box'},
    {text: 'visites', start: 18.62},
    {text: 'par', start: 18.78},
    {text: 'jour,', start: 18.9},
    {text: 'gratuites,', start: 19.08, style: 'box'},
    {text: 'tes', start: 19.8},
    {text: 'images,', start: 19.94},
    {text: 'tes', start: 20.36},
    {text: 'pages', start: 20.48},
    {text: 'fixes,', start: 20.64},
    {text: "c'est", start: 20.92},
    {text: 'illimité.', start: 21.06, style: 'box'},
    {text: 'Et', start: 21.3},
    {text: 'en', start: 21.42},
    {text: 'gratuit,', start: 21.52, style: 'box'},
    {text: 'pas', start: 21.9},
    {text: 'de', start: 22.02},
    {text: 'facture', start: 22.12},
    {text: 'surprise.', start: 22.3, style: 'box'},
  ];

  return (
    <PaperGrid variant="light">
      {/* Logo Cloudflare 15,6 */}
      <div style={{position: 'absolute', top: 322, left: 0, width: 720, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <div style={{width: 112, height: 112, borderRadius: 26, background: '#FFFFFF', boxShadow: '0 12px 36px rgba(16,24,40,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <CloudflareMark size={82} />
          </div>
          <span style={{fontFamily: FONT, fontWeight: 700, fontSize: 64, letterSpacing: '-0.035em', color: COLORS.d4.ink}}>Cloudflare</span>
        </div>
        <div style={{marginTop: 26, transform: `translateY(${interpolate(t, [1.5, 1.8], [14, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}px)`, opacity: interpolate(t, [1.5, 1.75], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
          <Pill size={24} style={{padding: '12px 24px'}}>
            Gratuit bien plus <span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700}}>longtemps</span>
          </Pill>
        </div>
      </div>

      {/* Grande carte 100 000 visites (18,0 -> 22,8) */}
      {t >= 2.5 && t < 7.4 && (
        <Card enterAt={s(2.5)} exitAt={s(7.3)} style={{left: 90, top: 485, width: 540, height: 150}}>
          <div style={{padding: '22px 28px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{display: 'flex', alignItems: 'baseline', gap: 12}}>
              <span style={{fontSize: 62, fontWeight: 800, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums'}}>
                <CountUp fromFrame={s(2.6)} durationInFrames={s(1.1)} start={0} end={100000} />
              </span>
              <span style={{fontSize: 24, fontWeight: 500, color: COLORS.d4.inkSoft}}>visites par jour, gratuites</span>
            </div>
            <div style={{display: 'flex', gap: 12, marginTop: 16}}>
              {[
                {label: 'Tes images', at: 4.8, badge: '∞ Illimité', badgeAt: 5.5},
                {label: 'Tes pages fixes', at: 5.6, badge: '∞ Illimité', badgeAt: 6.0},
              ].map((c) => {
                const o = interpolate(t, [c.at, c.at + 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
                const b = interpolate(t, [c.badgeAt, c.badgeAt + 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
                return (
                  <div key={c.label} style={{display: 'flex', alignItems: 'center', gap: 10, opacity: o, transform: `translateY(${(1 - o) * 10}px)`}}>
                    <span style={{background: '#fff', border: '1.5px solid #E7EAEF', borderRadius: 999, padding: '9px 16px', fontSize: 21, fontWeight: 600}}>{c.label}</span>
                    <span style={{opacity: b, background: COLORS.d4.blueBox, color: COLORS.d4.blue, border: `2px solid ${COLORS.d4.blue}`, borderRadius: 999, padding: '7px 14px', fontSize: 20, fontWeight: 800}}>{c.badge}</span>
                  </div>
                );
              })}
            </div>
          </div>
        </Card>
      )}

      {/* Carte Facture 0$ + Pas de surprise (21,0) */}
      {t >= 5.4 && t < 7.4 && (
        <Card enterAt={s(5.4)} exitAt={s(7.3)} from="bottom" style={{left: 360, top: 690, width: 252, height: 96}}>
          <div style={{padding: '14px 20px', fontFamily: FONT, display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: '100%', boxSizing: 'border-box'}}>
            <div>
              <div style={{fontSize: 20, fontWeight: 500, color: COLORS.d4.inkSoft}}>Facture</div>
              <div style={{fontSize: 40, fontWeight: 800, color: COLORS.d4.blue, letterSpacing: '-0.03em'}}>0$</div>
            </div>
            <Pill background="#111214" size={18} style={{padding: '8px 12px'}}>Pas de surprise</Pill>
          </div>
        </Card>
      )}

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={15.4} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 5. UNE SEULE PLATEFORME — 23,8 -> 28,9 s
// ---------------------------------------------------------------------------
const PlatformScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const chips = [
    {label: 'Ton site', at: 0.15, icon: 'globe'},
    {label: 'Ta base de données', at: 0.65, icon: 'db'},
    {label: 'Tes fichiers', at: 1.05, icon: 'file'},
  ];
  const badgePop = interpolate(t, [3.35, 3.5, 3.62], [0.4, 1.08, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const badgeOpacity = interpolate(t, [3.35, 3.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cardIn = interpolate(t, [3.1, 3.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const barFill = interpolate(t, [3.5, 4.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const strikethrough = interpolate(t, [4.3, 4.5], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const words: CaptionWord[] = [
    {text: 'Ton', start: 23.9},
    {text: 'site,', start: 24.0, style: 'box'},
    {text: 'tes', start: 24.4},
    {text: 'fichiers,', start: 24.52, style: 'box'},
    {text: 'ta', start: 24.9},
    {text: 'base', start: 25.02},
    {text: 'de', start: 25.16},
    {text: 'données,', start: 25.26, style: 'box'},
    {text: 'sur', start: 25.7},
    {text: 'une', start: 25.82},
    {text: 'seule', start: 25.94, style: 'box'},
    {text: 'plateforme', start: 26.12},
    {text: 'gratuite.', start: 26.42, style: 'serif'},
    {text: 'Pas', start: 27.55},
    {text: '5', start: 27.8, style: 'box'},
    {text: 'comptes', start: 27.92},
    {text: 'à', start: 28.1},
    {text: 'relier.', start: 28.2},
  ];

  return (
    <PaperGrid variant="light">
      {/* En-tête Cloudflare compact */}
      <div style={{position: 'absolute', left: 90, top: 110, display: 'flex', alignItems: 'center', gap: 12, opacity: interpolate(t, [0.05, 0.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
        <CloudflareMark size={48} />
        <span style={{fontFamily: FONT, fontWeight: 700, fontSize: 36, letterSpacing: '-0.03em', color: COLORS.d4.ink}}>Cloudflare</span>
      </div>

      {/* Chips empilées */}
      <div style={{position: 'absolute', left: 90, top: 380, display: 'flex', flexDirection: 'column', gap: 16}}>
        {chips.map((c) => {
          const local = t - c.at;
          const o = interpolate(local, [0, 0.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
          return (
            <div key={c.label} style={{display: 'flex', alignItems: 'center', gap: 14, opacity: o, transform: `translateX(${(1 - o) * -480}px)`}}>
              <div style={{width: 58, height: 58, borderRadius: 16, background: '#FFFFFF', boxShadow: '0 8px 24px rgba(16,24,40,0.10)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 800, color: COLORS.d4.blue, fontSize: 24}}>
                {c.icon === 'globe' ? '◎' : c.icon === 'db' ? '▤' : '▢'}
              </div>
              <div style={{background: '#fff', borderRadius: 16, padding: '14px 24px', boxShadow: '0 8px 24px rgba(16,24,40,0.08)', fontFamily: FONT, fontSize: 32, fontWeight: 700, color: COLORS.d4.ink, minWidth: 330}}>
                {c.label}
              </div>
            </div>
          );
        })}
      </div>

      {/* Badge 1 SEULE PLATEFORME */}
      <div style={{position: 'absolute', left: 0, top: 578, width: 720, display: 'flex', justifyContent: 'center', opacity: badgeOpacity, transform: `scale(${badgePop})`}}>
        <div style={{border: `3px solid ${COLORS.d4.blue}`, borderRadius: 12, padding: '12px 22px', fontFamily: FONT, fontWeight: 800, fontSize: 30, color: COLORS.d4.blue, letterSpacing: '0.01em', background: 'rgba(255,255,255,0.85)'}}>
          1 SEULE PLATEFORME
        </div>
      </div>

      {/* Carte Ailleurs : 5 comptes */}
      <div style={{position: 'absolute', left: 88, top: 675, width: 532, opacity: cardIn, transform: `translateY(${(1 - cardIn) * 20}px)`}}>
        <Card enterAt={-100}>
          <div style={{padding: '18px 24px', fontFamily: FONT, color: COLORS.d4.ink, height: 125, boxSizing: 'border-box', position: 'relative'}}>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              <span style={{fontSize: 22, fontWeight: 500, color: COLORS.d4.inkSoft}}>Ailleurs :</span>
              <span style={{fontSize: 26, fontWeight: 800, position: 'relative'}}>
                5 comptes
                <span style={{position: 'absolute', left: 0, top: '52%', height: 3, width: `${strikethrough * 100}%`, background: COLORS.d4.ink}} />
              </span>
              <span style={{fontSize: 26, fontWeight: 800, color: COLORS.d4.blue, opacity: strikethrough}}>1 compte</span>
            </div>
            <div style={{display: 'flex', alignItems: 'center', gap: 10, marginTop: 16}}>
              {[0, 1, 2, 3, 4].map((i) => (
                <div key={i} style={{width: 38, height: 38, borderRadius: 999, background: '#E9ECF1', border: '2px solid #fff', marginLeft: i ? -8 : 0}} />
              ))}
              <span style={{flex: 1, height: 12, borderRadius: 999, background: '#EEF1F5', overflow: 'hidden', marginLeft: 10}}>
                <span style={{display: 'block', height: '100%', width: `${barFill * 100}%`, background: COLORS.d4.ink, borderRadius: 999}} />
              </span>
            </div>
          </div>
        </Card>
      </div>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={23.7} top={170} size={44} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 6. CLAUDE + SKILLS CLOUDFLARE — 29,0 -> 36,6 s
// ---------------------------------------------------------------------------
const PROMPT_TEXT = 'Mets mon projet en ligne, avec une base de données.';

const ClaudeScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  // frappe du prompt : 3,4 -> 5,0 s locales (absolu 32,4 -> 34,0)
  const typeProgress = interpolate(t, [3.4, 5.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const typed = PROMPT_TEXT.slice(0, Math.round(typeProgress * PROMPT_TEXT.length));
  const caret = Math.floor(t * 2.2) % 2 === 0;

  const words: CaptionWord[] = [
    {text: 'Cloudflare', start: 29.0},
    {text: 'a', start: 29.3},
    {text: 'sorti', start: 29.4},
    {text: 'des', start: 29.52},
    {text: 'skills', start: 29.62, style: 'box'},
    {text: 'pour', start: 29.84},
    {text: 'Claude.', start: 29.96},
    {text: 'Mets', start: 32.4},
    {text: 'mon', start: 32.52},
    {text: 'projet', start: 32.62},
    {text: 'en', start: 32.78},
    {text: 'ligne,', start: 32.88},
    {text: 'avec', start: 33.1},
    {text: 'une', start: 33.22},
    {text: 'base', start: 33.32},
    {text: 'de', start: 33.44},
    {text: 'données…', start: 33.54, style: 'box'},
    {text: 'et', start: 34.6},
    {text: 'le', start: 34.7},
    {text: 'site', start: 34.8},
    {text: 'est', start: 34.92},
    {text: 'sur', start: 35.02},
    {text: 'Internet', start: 35.12},
    {text: 'gratuitement.', start: 35.32, style: 'box'},
    {text: 'en', start: 35.9},
    {text: 'deux', start: 36.0},
    {text: 'minutes.', start: 36.12},
  ];

  return (
    <PaperGrid variant="light">
      {/* Carte Claude */}
      <Card enterAt={s(0.05)} style={{left: 90, top: 328, width: 530, height: t < 3.1 ? 217 : 150}}>
        <div style={{padding: '26px 28px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
            <ClaudeLogo height={46} />
            <div style={{display: 'flex', gap: 10}}>
              <Pill background="#fff" color={COLORS.d4.ink} border="1.5px solid #E3E6EB" size={21} style={{opacity: interpolate(t, [1.1, 1.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
                <CloudflareMark size={28} /> Skills Cloudflare
              </Pill>
              <Pill background={COLORS.d4.blueBox} color={COLORS.d4.blue} border={`1.5px solid ${COLORS.d4.blue}`} size={21} style={{opacity: interpolate(t, [1.8, 2.05], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
                ✓ Installés
              </Pill>
            </div>
          </div>
          {t >= 3.1 && (
            <div style={{marginTop: 16, fontSize: 29, fontWeight: 600, lineHeight: 1.28, letterSpacing: '-0.01em'}}>
              {typed}
              <span style={{opacity: caret ? 1 : 0, color: COLORS.d4.blue, fontWeight: 400}}>|</span>
            </div>
          )}
        </div>
      </Card>

      {/* Carte Claude crée tout */}
      {t >= 4.5 && (
        <Card enterAt={s(4.5)} from="bottom" style={{left: 90, top: 545, width: 530, height: 214}}>
          <div style={{padding: '22px 28px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
            <div style={{fontSize: 26, fontWeight: 700, marginBottom: 10}}>Claude crée tout</div>
            {['Ton site', 'Ta base de données', 'En ligne'].map((label, i) => {
              const at = s(4.8 + i * 0.28);
              return (
                <div key={label} style={{display: 'flex', alignItems: 'center', gap: 12, marginTop: 8, fontSize: 25, fontWeight: 600}}>
                  <CheckPop atFrame={at} size={28} />
                  <span style={{opacity: interpolate(frame, [at, at + 5], [0.3, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>{label}</span>
                </div>
              );
            })}
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 14}}>
              <Pill background="#F4F6F9" color="#38404A" size={20}>
                <span style={{fontFamily: FONTS.mono, fontWeight: 500}}>ton-site.workers.dev</span>
              </Pill>
              <div style={{background: COLORS.d4.blue, color: '#fff', fontFamily: FONT, fontWeight: 800, fontSize: 24, borderRadius: 999, padding: '8px 18px', transform: 'rotate(-5deg)'}}>0$</div>
            </div>
          </div>
        </Card>
      )}

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={28.9} top={140} size={42} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 7. COMPARATIF VERCEL / CLOUDFLARE — 37,2 -> 41,0 s
// ---------------------------------------------------------------------------
const CompareScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const frameIn = interpolate(t, [1.8, 2.05], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pillIn = interpolate(t, [2.0, 2.25], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const words: CaptionWord[] = [
    {text: 'Vercel,', start: 37.28},
    {text: "c'est", start: 37.5},
    {text: 'très', start: 37.62},
    {text: 'bien', start: 37.74},
    {text: 'fait,', start: 37.86, style: 'box'},
    {text: 'mais', start: 38.18},
    {text: 'pour', start: 38.28},
    {text: 'lancer', start: 38.4},
    {text: 'ton', start: 38.54},
    {text: 'projet,', start: 38.64},
    {text: 'prends', start: 39.18},
    {text: 'Cloudflare,', start: 39.32, style: 'box'},
    {text: 'fais-moi', start: 39.7},
    {text: 'confiance.', start: 39.88, style: 'serif'},
  ];

  return (
    <PaperGrid variant="light">
      {/* Carte Vercel */}
      <Card enterAt={s(0.05)} from="left" style={{left: 90, top: 330, width: 255, height: 268}}>
        <div style={{padding: '24px 22px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{width: 96, height: 96, borderRadius: 22, background: '#F4F6F9', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <VercelMark size={54} />
          </div>
          <div style={{fontSize: 34, fontWeight: 700, marginTop: 22, letterSpacing: '-0.03em'}}>Vercel</div>
          <div style={{fontSize: 24, fontWeight: 500, color: COLORS.d4.inkSoft, marginTop: 4}}>Très bien fait</div>
        </div>
      </Card>

      {/* Carte Cloudflare + cadre bleu */}
      <div style={{position: 'absolute', left: 354, top: 320, width: 272, height: 288, borderRadius: 26, border: `3px solid ${COLORS.d4.blue}`, opacity: frameIn, transform: `scale(${0.96 + 0.04 * frameIn})`}} />
      <Card enterAt={s(0.45)} from="right" style={{left: 364, top: 330, width: 255, height: 268}}>
        <div style={{padding: '24px 22px', fontFamily: FONT, color: COLORS.d4.ink, height: '100%', boxSizing: 'border-box'}}>
          <div style={{width: 96, height: 96, borderRadius: 22, background: '#FFF6EC', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <CloudflareMark size={70} />
          </div>
          <div style={{fontSize: 34, fontWeight: 700, marginTop: 22, letterSpacing: '-0.03em'}}>Cloudflare</div>
          <div style={{fontSize: 24, fontWeight: 600, color: COLORS.d4.blue, marginTop: 4}}>Sans stresser</div>
        </div>
      </Card>

      {/* Pilule Prends Cloudflare */}
      <div style={{position: 'absolute', left: 0, top: 660, width: 720, display: 'flex', justifyContent: 'center', opacity: pillIn, transform: `translateY(${(1 - pillIn) * 12}px)`}}>
        <Pill size={26} style={{padding: '14px 26px'}}>Prends Cloudflare</Pill>
      </div>

      {/* Curseur qui pointe la carte Cloudflare */}
      <svg width={46} height={46} viewBox="0 0 44 44" style={{position: 'absolute', left: 560, top: 555, opacity: frameIn, transform: `translate(${(1 - frameIn) * 14}px, ${(1 - frameIn) * 20}px) rotate(-16deg)`}}>
        <path d="M8 6 L36 20 L23 24 L30 36 L24 39 L17 27 L8 36 Z" fill="#111" stroke="#fff" strokeWidth={2.5} strokeLinejoin="round" />
      </svg>

      <div style={{position: 'absolute', left: 50, top: 868}}>
        <MascotLineArt width={103} height={121} />
      </div>

      <KineticCaption words={words} sequenceStart={36.6} top={160} size={42} />
    </PaperGrid>
  );
};

// ---------------------------------------------------------------------------
// 8. CTA FINAL — 40,3 -> 44,1 s (dégradé bleu)
// ---------------------------------------------------------------------------
const CtaScene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const gradIn = interpolate(t, [0.6, 1.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const mascotIn = interpolate(t, [0.6, 1.0], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const promptIn = interpolate(t, [1.5, 1.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const words: CaptionWord[] = [
    {text: 'Fais-moi', start: 40.32},
    {text: 'confiance.', start: 40.46, style: 'serif'},
    {text: 'pour', start: 40.66},
    {text: 'mettre', start: 40.76},
    {text: 'en', start: 40.88},
    {text: 'ligne', start: 40.98},
    {text: 'ton', start: 41.1},
    {text: 'premier', start: 41.2},
    {text: 'projet,', start: 41.34},
  ];

  return (
    <div style={{position: 'absolute', inset: 0}}>
      <PaperGrid variant={t >= 0.6 ? 'blueFade' : 'light'} gradientStartY={560}>
        {/* Mascotte centrée bas */}
        <div style={{position: 'absolute', left: 270, top: 708, opacity: mascotIn, transform: `scale(${0.92 + 0.08 * mascotIn})`}}>
          <MascotLineArt width={260} height={300} strokeWidth={3.2} />
        </div>

        {/* Comment + boîte CLOUDFLARE */}
        <div style={{position: 'absolute', top: 305, left: 0, width: 720, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18}}>
          <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 66, color: COLORS.d4.ink, letterSpacing: '-0.03em', opacity: interpolate(t, [0.7, 0.9], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
            Comment
          </div>
          <div
            style={{
              fontFamily: FONT,
              fontWeight: 700,
              fontSize: 76,
              letterSpacing: '-0.02em',
              color: COLORS.d4.blue,
              background: COLORS.d4.blueSoft,
              border: `3px solid ${COLORS.d4.blue}`,
              borderRadius: 22,
              padding: '10px 32px 16px',
              opacity: interpolate(t, [0.82, 1.02], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
              transform: `scale(${interpolate(t, [0.82, 1.02], [0.86, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})})`,
            }}
          >
            CLOUDFLARE
          </div>
        </div>

        {/* Carte Le prompt */}
        {t >= 1.5 && (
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

        {/* Signature */}
        <div style={{position: 'absolute', top: 178, left: 0, width: 720, textAlign: 'center', fontFamily: FONT, fontWeight: 600, fontSize: 44, opacity: interpolate(t, [2.5, 2.8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})}}>
          <span style={{color: COLORS.d4.inkMuted}}>À </span>
          <span style={{fontFamily: FONTS.serif, fontStyle: 'italic', fontWeight: 700, color: COLORS.d4.blue}}>bientôt !</span>
        </div>
      </PaperGrid>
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
      <Seq from={0} to={3.3}>
        <HookScene />
      </Seq>
      <Seq from={3.15} to={8.45}>
        <CaraScene />
      </Seq>
      <Seq from={8.2} to={13.0}>
        <WhyScene />
      </Seq>
      <Seq from={12.95} to={15.6}>
        <BillingScene />
      </Seq>
      <Seq from={15.4} to={24.0}>
        <CloudflareScene />
      </Seq>
      <Seq from={23.7} to={29.0}>
        <PlatformScene />
      </Seq>
      <Seq from={28.9} to={36.8}>
        <ClaudeScene />
      </Seq>
      <Seq from={36.6} to={41.0}>
        <CompareScene />
      </Seq>
      <Seq from={40.2} to={44.1}>
        <CtaScene />
      </Seq>
    </AbsoluteFill>
  );
};

/** Durée totale : 44,1 s -> 1323 frames à 30 i/s. */
export const DOWNLOAD4_DURATION_IN_FRAMES = 1323;
