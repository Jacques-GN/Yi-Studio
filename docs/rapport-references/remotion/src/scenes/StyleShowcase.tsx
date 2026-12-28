import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig} from 'remotion';
import {PaperGrid} from '../components/PaperGrid';
import {KineticCaption} from '../components/KineticCaption';
import {MascotLineArt} from '../components/MascotLineArt';
import {Card} from '../components/Card';
import {CountUp} from '../components/CountUp';
import {Pill, Stamp} from '../components/Pill';
import {Gauge, HBar, CheckPop} from '../components/DataViz';
import {COLORS, FONTS} from '../theme';

/**
 * StyleShowcase — planche de démonstration (9 s) des briques réutilisables :
 * 0–2,4 s : V2 papier quadrillé + caption boîte/serif (Download 4)
 * 2,4–4,8 s : V3 Motion IDE (caption encadrée verte) (Download 2)
 * 4,8–7,2 s : V4 dark violet + jauge + barres + mascotte (Download 8)
 * 7,2–9 s : V5 éditorial jaune / V7 surlignage orange (Download 7 / 9)
 */
const SansSlide: React.FC = () => {
  const words = [
    {text: 'Cinq', start: 0.05},
    {text: 'repos', start: 0.25},
    {text: 'gratuits', start: 0.45, style: 'box' as const},
    {text: 'qui', start: 0.8},
    {text: 'font', start: 0.95},
    {text: 'de', start: 1.05},
    {text: 'Claude', start: 1.15, style: 'serif' as const},
    {text: 'un', start: 1.4},
    {text: 'vrai', start: 1.5},
    {text: 'motion', start: 1.62},
    {text: 'designer.', start: 1.8, style: 'serif' as const},
  ];
  return (
    <PaperGrid variant="light">
      <Card enterAt={8} style={{left: 90, top: 420, width: 540, height: 260}}>
        <div style={{padding: 28, fontFamily: FONTS.sans}}>
          <div style={{fontSize: 28, fontWeight: 700}}>Card + CountUp</div>
          <div style={{fontSize: 72, fontWeight: 800, marginTop: 10}}>
            <CountUp fromFrame={20} durationInFrames={40} start={0} end={96280} suffix="$" />
          </div>
        </div>
      </Card>
      <KineticCaption words={words} top={170} size={44} />
    </PaperGrid>
  );
};

const IdeSlide: React.FC = () => {
  const frame = useCurrentFrame();
  const words = [
    {text: 'Il', start: 0.05},
    {text: 'trouve', start: 0.18},
    {text: 'les', start: 0.32},
    {text: 'beats', start: 0.46, style: 'highlight' as const, color: COLORS.d2.vert},
    {text: 'de', start: 0.8},
    {text: 'ta', start: 0.9},
    {text: 'chanson', start: 1.02},
    {text: 'et', start: 1.3},
    {text: 'Claude', start: 1.42, style: 'highlight' as const, color: COLORS.d2.orangeVif},
    {text: 'cale', start: 1.75},
    {text: 'les', start: 1.88},
    {text: 'animations', start: 2.0},
    {text: 'dessus.', start: 2.2},
  ];
  return (
    <AbsoluteFill style={{background: COLORS.d2.fond}}>
      <div style={{position: 'absolute', left: 36, top: 900, width: 648, height: 220, background: COLORS.d2.panneau, borderRadius: 16, border: `1px solid ${COLORS.d2.bord}`}} />
      {['FILE', 'ref / copie', 'courbes', 'beats', 'mots'].map((l, i) => (
        <div key={l} style={{position: 'absolute', left: 56, top: 922 + i * 32, width: 90, fontFamily: FONTS.mono, fontSize: 14, color: COLORS.d2.gris}}>{l}</div>
      ))}
      {[0, 1, 2, 3, 4].map((i) => (
        <div key={i} style={{position: 'absolute', left: 160 + i * 30, top: 922 + i * 32, height: 14, width: 180 + i * 60, borderRadius: 4, background: i === 3 ? COLORS.d2.vert : i === 2 ? COLORS.d2.orange : '#3A4452', opacity: 0.9}} />
      ))}
      <div style={{position: 'absolute', left: 320 + Math.min(300, frame * 10), top: 900, width: 2, height: 220, background: COLORS.d2.vert}} />
      <KineticCaption words={words} top={170} size={44} dark accent={COLORS.d2.vert} boxBackground="transparent" />
    </AbsoluteFill>
  );
};

const VioletSlide: React.FC = () => {
  const words = [
    {text: 'Une', start: 0.05},
    {text: 'IA', start: 0.15},
    {text: '100 %', start: 0.3, style: 'highlight' as const, color: '#8B5CF6'},
    {text: 'open', start: 0.65},
    {text: 'source', start: 0.8},
    {text: 'et', start: 1.05},
    {text: 'gratuite.', start: 1.15, style: 'highlight' as const, color: '#8B5CF6'},
    {text: '5,9×', start: 1.6, style: 'highlight' as const, color: '#8B5CF6'},
    {text: 'plus', start: 1.95},
    {text: 'rapide.', start: 2.05},
  ];
  return (
    <AbsoluteFill style={{background: `radial-gradient(circle at 80% 0%, rgba(139,92,246,0.35), transparent 55%), ${COLORS.d8.fond}`}}>
      <div style={{position: 'absolute', left: 40, top: 50, display: 'flex', alignItems: 'center', gap: 12, fontFamily: FONTS.sans}}>
        <span style={{fontWeight: 900, fontSize: 26, color: COLORS.d8.blanc}}>NEMOTRON 3 ULTRA</span>
        <span style={{background: COLORS.d8.violet, color: '#fff', fontWeight: 800, fontSize: 18, padding: '7px 14px', borderRadius: 999}}>GRATUIT</span>
      </div>
      <div style={{position: 'absolute', left: 60, top: 340, width: 600, height: 380, background: COLORS.d8.carte, border: `1.5px solid ${COLORS.d8.bord}`, borderRadius: 22, boxShadow: '0 0 60px rgba(139,92,246,0.25)'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 30, padding: 30, fontFamily: FONTS.sans}}>
          <Gauge value={59} size={170}>
            <span style={{color: COLORS.d8.violetClair, fontSize: 48}}>5.9×</span>
          </Gauge>
          <div style={{flex: 1, display: 'flex', flexDirection: 'column', gap: 16}}>
            <HBar label="GLM-5.1" value={1.0} max={6} delayFrames={4} color="#5B6478" />
            <HBar label="Kimi K2.6" value={1.2} max={6} delayFrames={9} color="#5B6478" />
            <HBar label="Nemotron 3 Ultra" value={5.9} max={6} delayFrames={14} color={COLORS.d8.violet} />
          </div>
        </div>
      </div>
      <div style={{position: 'absolute', left: 250, top: 880}}>
        <MascotLineArt width={220} height={260} color={COLORS.d8.blanc} strokeWidth={4} />
      </div>
      <div style={{position: 'absolute', right: 40, top: 760}}>
        <Stamp color={COLORS.d8.violetClair} size={20}>open weights</Stamp>
        <div style={{marginTop: 14}}><CheckPop atFrame={10} color={COLORS.d8.violet} /></div>
      </div>
      <KineticCaption words={words} top={150} size={36} dark accent={COLORS.d8.violetClair} boxBackground="rgba(139,92,246,0.18)" activeColor={COLORS.d8.blanc} />
    </AbsoluteFill>
  );
};

const EditorialSlide: React.FC = () => {
  const frame = useCurrentFrame();
  const words = [
    {text: 'Non.', start: 0.05, style: 'highlight' as const, color: COLORS.d7.jauneFluo},
    {text: 'Vous', start: 0.5},
    {text: "n'avez", start: 0.64},
    {text: 'pas', start: 0.78},
    {text: 'le', start: 0.9},
    {text: 'temps.', start: 1.0, style: 'highlight' as const, color: COLORS.d7.jauneFluo},
  ];
  // bande 16:9 letterboxée (720x405) centrée : y 437..842
  const bandTop = 437;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: bandTop, width: 720, height: 405, background: COLORS.d7.creme, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 44, top: 40, width: 300, height: 325, background: 'linear-gradient(135deg,#3A3A3A,#BDBDBD)', filter: 'grayscale(1) contrast(1.05)'}}>
          <div style={{position: 'absolute', left: 118, top: 60, width: 66, height: 82, borderRadius: '50% 50% 46% 46%', background: '#8E8E8E'}} />
          <div style={{position: 'absolute', left: 70, top: 150, width: 162, height: 175, borderRadius: '80px 80px 0 0', background: '#5C5C5C'}} />
        </div>
        <div style={{position: 'absolute', left: 380, top: 150, fontFamily: FONTS.serif, fontStyle: 'italic', fontSize: 38, color: COLORS.d7.noir, lineHeight: 1.08}}>
          parce que vous êtes
          <br />
          concentré sur votre
          <br />
          <span style={{fontFamily: FONTS.sans, fontStyle: 'normal', fontWeight: 900}}>travail</span>
          <br />
          et vous n'avez
          <br />
          <span style={{fontFamily: FONTS.sans, fontStyle: 'normal', fontWeight: 900, background: COLORS.d7.jauneFluo, padding: '0 8px'}}>pas le temps.</span>
        </div>
        <div style={{position: 'absolute', left: 44, top: 24, fontFamily: FONTS.sans, fontWeight: 800, fontSize: 16, color: COLORS.d7.noir, opacity: 0.55}}>BLINK — spot 16:9</div>
      </div>
      {/* Caption V7 orange dans la zone letterbox basse, à titre de démonstration */}
      <div style={{position: 'absolute', left: 0, top: 870, width: 720, textAlign: 'center', fontFamily: FONTS.sans}}>
        <span style={{fontWeight: 800, fontSize: 34, color: '#fff'}}>Captions V7 (exemple) : </span>
        <span style={{fontWeight: 800, fontSize: 34, background: COLORS.d9.orange, color: '#fff', padding: '2px 12px', borderRadius: 6}}>surlignage orange</span>
      </div>
      <span style={{display: 'none'}}>{frame}</span>
    </AbsoluteFill>
  );
};

export const StyleShowcase: React.FC = () => {
  const {fps} = useVideoConfig();
  const f = (sec: number) => Math.round(sec * fps);
  return (
    <AbsoluteFill>
      <Sequence from={f(0)} durationInFrames={f(2.4)}><SansSlide /></Sequence>
      <Sequence from={f(2.4)} durationInFrames={f(2.4)}><IdeSlide /></Sequence>
      <Sequence from={f(4.8)} durationInFrames={f(2.4)}><VioletSlide /></Sequence>
      <Sequence from={f(7.2)} durationInFrames={f(1.8)}><EditorialSlide /></Sequence>
    </AbsoluteFill>
  );
};
