import React from 'react';
import {COLORS, FONTS} from '../theme';

/** Triangle Vercel (noir) — le logo peut être posé dans un carré blanc arrondi. */
export const VercelMark: React.FC<{size?: number; color?: string; style?: React.CSSProperties}> = ({
  size = 120,
  color = COLORS.d4.vercel,
  style,
}) => (
  <svg width={size} height={size * 0.87} viewBox="0 0 100 87" style={style}>
    <path d="M50 0 100 87H0Z" fill={color} />
  </svg>
);

export const VercelLogo: React.FC<{height?: number; color?: string; style?: React.CSSProperties}> = ({
  height = 92,
  color = COLORS.d4.vercel,
  style,
}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: height * 0.2, ...style}}>
    <VercelMark size={height * 0.9} color={color} />
    <span
      style={{
        fontFamily: FONTS.sans,
        fontWeight: 800,
        fontSize: height,
        letterSpacing: '-0.055em',
        color,
        lineHeight: 1,
      }}
    >
      Vercel
    </span>
  </div>
);

/** Nuage Cloudflare en dégradé orange. */
export const CloudflareMark: React.FC<{size?: number; style?: React.CSSProperties}> = ({size = 110, style}) => (
  <svg width={size} height={size * 0.62} viewBox="0 0 120 74" style={style}>
    <defs>
      <linearGradient id="cfA" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stopColor={COLORS.d4.cloudflareA} />
        <stop offset="1" stopColor={COLORS.d4.cloudflareB} />
      </linearGradient>
      <linearGradient id="cfB" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stopColor="#F7A33B" />
        <stop offset="1" stopColor="#F48120" />
      </linearGradient>
    </defs>
    <path
      d="M92 58H30c-13 0-23-8-23-20 0-11 8-19 19-20 4-11 14-17 25-17 13 0 23 8 26 20h8c10 0 18 7 18 18 0 11-5 19-11 19Z"
      fill="url(#cfA)"
    />
    <path d="M106 44c8 1 11 6 11 12 0 2 0 2-1 2H70c1-8 9-14 19-14h17Z" fill="url(#cfB)" />
  </svg>
);

export const CloudflareLogo: React.FC<{height?: number; color?: string; style?: React.CSSProperties}> = ({
  height = 64,
  color = COLORS.d4.ink,
  style,
}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: height * 0.25, ...style}}>
    <CloudflareMark size={height * 1.7} />
    <span
      style={{
        fontFamily: FONTS.sans,
        fontWeight: 700,
        fontSize: height,
        letterSpacing: '-0.03em',
        color,
        lineHeight: 1,
      }}
    >
      Cloudflare
    </span>
  </div>
);

/** Étoile Claude à 12 branches (orange terracotta). */
export const ClaudeStar: React.FC<{size?: number; color?: string; style?: React.CSSProperties}> = ({
  size = 56,
  color = COLORS.d4.claude,
  style,
}) => {
  const rays = Array.from({length: 12}, (_, i) => i * 30);
  return (
    <svg width={size} height={size} viewBox="-50 -50 100 100" style={style}>
      {rays.map((deg) => (
        <rect key={deg} x={-4.5} y={-48} width={9} height={40} rx={4.5} fill={color} transform={`rotate(${deg})`} />
      ))}
      <circle r={12} fill={color} />
    </svg>
  );
};

export const ClaudeLogo: React.FC<{height?: number; color?: string; style?: React.CSSProperties}> = ({
  height = 48,
  color = COLORS.d4.ink,
  style,
}) => (
  <div style={{display: 'inline-flex', alignItems: 'center', gap: height * 0.3, ...style}}>
    <ClaudeStar size={height * 1.15} />
    <span style={{fontFamily: FONTS.sans, fontWeight: 600, fontSize: height, letterSpacing: '-0.03em', color, lineHeight: 1}}>
      Claude
    </span>
  </div>
);
