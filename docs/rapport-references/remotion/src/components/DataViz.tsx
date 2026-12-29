import React from 'react';
import {Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONTS} from '../theme';

/**
 * Petite courbe bleue qui se trace (stroke-dashoffset) à droite d'une carte.
 * Reproduit la courbe « Utilisateurs » de Download 4 (Cara : 40 000 -> 650 000).
 */
export const LineChart: React.FC<{
  width?: number;
  height?: number;
  progress: number; // 0..1
  color?: string;
  strokeWidth?: number;
}> = ({width = 150, height = 96, progress, color = COLORS.d4.blue, strokeWidth = 5}) => {
  const d = 'M4 86 C 28 84, 40 66, 58 64 S 88 52, 104 38 S 130 12, 146 8';
  const len = 190;
  const clamped = Math.max(0, Math.min(1, progress));
  return (
    <svg width={width} height={height} viewBox="0 0 150 96">
      <path d={d} fill="none" stroke="#E8EEF9" strokeWidth={strokeWidth} strokeLinecap="round" />
      <path
        d={d}
        fill="none"
        stroke={color}
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeDasharray={len}
        strokeDashoffset={len * (1 - clamped)}
      />
    </svg>
  );
};

/**
 * Barres verticales « Ta facture » (Download 4) : 9 barres arrondies à contour
 * noir 3 px, hachures diagonales grises, qui montent en cascade (≈ 0,2 s d'écart).
 */
export const BarChart: React.FC<{
  bars?: number[];
  width?: number;
  height?: number;
  /** Frame relative de départ de la cascade. */
  startFrame?: number;
  staggerFrames?: number;
  /** Rayon des coins (px). 10 = petits rectangles arrondis comme la référence. */
  radius?: number;
}> = ({
  bars = [0.164, 0.192, 0.226, 0.288, 0.377, 0.5, 0.658, 0.808, 0.993],
  width = 492,
  height = 146,
  startFrame = 0,
  staggerFrames = 8,
  radius = 10,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const gap = 12;
  const bw = (width - gap * (bars.length - 1)) / bars.length;
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      <defs>
        <pattern id="hatchD4" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="10" stroke="#B8BCC4" strokeWidth="3" />
        </pattern>
      </defs>
      {bars.map((v, i) => {
        const local = frame - startFrame - i * staggerFrames;
        // Chaque barre monte depuis une petite hauteur (comme la référence) puis atteint sa taille finale.
        const p = spring({frame: Math.max(0, local), fps, config: {damping: 14, stiffness: 170, mass: 0.6}, durationInFrames: 12});
        const grow = interpolate(local, [0, 8], [0.45, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        const h = Math.max(0, (height - 6) * v * p * grow);
        const x = i * (bw + gap);
        const y = height - h;
        return (
          <g key={i} opacity={local < 0 ? 0 : 1}>
            <rect x={x} y={y} width={bw} height={h} rx={Math.min(radius, h / 2)} fill="url(#hatchD4)" stroke={COLORS.d4.ink} strokeWidth={3} />
          </g>
        );
      })}
    </svg>
  );
};

/**
 * Anneau / jauge circulaire (Download 8 : 4 %, 5.9×…). Arc violet sur piste sombre.
 */
export const Gauge: React.FC<{
  value: number; // 0..100
  size?: number;
  stroke?: number;
  color?: string;
  track?: string;
  startFrame?: number;
  children?: React.ReactNode;
}> = ({value, size = 180, stroke = 14, color = COLORS.d8.violet, track = 'rgba(255,255,255,0.08)', startFrame = 0, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: Math.max(0, frame - startFrame), fps, config: {damping: 20, stiffness: 90}});
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  const dash = c * (Math.max(0, Math.min(100, value)) / 100) * p;
  return (
    <div style={{position: 'relative', width: size, height: size}}>
      <svg width={size} height={size} style={{transform: 'rotate(-90deg)'}}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={track} strokeWidth={stroke} />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeDasharray={`${dash} ${c}`} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTS.sans, fontWeight: 800}}>
        {children}
      </div>
    </div>
  );
};

/** Barre horizontale comparative (Download 8 : GLM-5.1, Kimi K2.6, Nemotron 3 Ultra). */
export const HBar: React.FC<{
  label: string;
  value: number;
  max: number;
  color?: string;
  delayFrames?: number;
  suffix?: string;
  dark?: boolean;
}> = ({label, value, max, color = COLORS.d8.violet, delayFrames = 0, suffix = '×', dark = true}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: Math.max(0, frame - delayFrames), fps, config: {damping: 18, stiffness: 110, mass: 0.7}});
  const pct = (value / max) * 100 * p;
  return (
    <div style={{display: 'flex', flexDirection: 'column', gap: 6, width: '100%', fontFamily: FONTS.sans}}>
      <div style={{display: 'flex', justifyContent: 'space-between', color: dark ? COLORS.d8.gris : COLORS.d4.inkSoft, fontSize: 18, fontWeight: 600}}>
        <span>{label}</span>
        <span style={{color: dark ? COLORS.d8.blanc : COLORS.d4.ink, fontWeight: 800}}>{value.toFixed(1)}{suffix}</span>
      </div>
      <div style={{height: 18, borderRadius: 999, background: dark ? 'rgba(255,255,255,0.07)' : '#EEF1F5', overflow: 'hidden'}}>
        <div style={{height: '100%', width: `${pct}%`, borderRadius: 999, background: color}} />
      </div>
    </div>
  );
};

/** Petit trait / flèche de validation qui « pop ». */
export const CheckPop: React.FC<{atFrame: number; color?: string; size?: number}> = ({atFrame, color = COLORS.d4.check, size = 26}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: Math.max(0, frame - atFrame), fps, config: {damping: 9, stiffness: 220, mass: 0.5}});
  if (frame < atFrame) return null;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{transform: `scale(${interpolate(p, [0, 1], [0.4, 1])})`}}>
      <circle cx={12} cy={12} r={11} fill={color} />
      <path d="M7 12.5l3.2 3.2L17 8.8" fill="none" stroke="#fff" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
};

export const fadeIn = (frame: number, at: number, dur = 8) =>
  interpolate(frame, [at, at + dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
