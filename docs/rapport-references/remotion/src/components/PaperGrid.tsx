import React from 'react';
import {AbsoluteFill} from 'remotion';
import {COLORS} from '../theme';

export type GridVariant = 'light' | 'dark' | 'blueFade';

/**
 * Fond « papier quadrillé » de Download 4.
 * Maille 48 px à 720x1280 (72 px à 1080x1920), trait 1,5 px.
 * - light  : #FFFFFF + grille #DDDDDD
 * - dark   : #0E0F12 + grille #1C1D20
 * - blueFade : dégradé #FFFFFF -> #C7DAFC sur la grille claire (plan CTA final)
 */
export const PaperGrid: React.FC<{
  variant?: GridVariant;
  size?: number;
  gradientStartY?: number;
  children?: React.ReactNode;
}> = ({variant = 'light', size = 48, gradientStartY = 520, children}) => {
  const stroke =
    variant === 'dark'
      ? COLORS.d4.gridNight
      : variant === 'blueFade'
        ? '#D5E0F5'
        : COLORS.d4.grid;
  const bg =
    variant === 'dark'
      ? COLORS.d4.night
      : variant === 'blueFade'
        ? `linear-gradient(180deg, ${COLORS.d4.paper} 0px, ${COLORS.d4.paper} ${gradientStartY}px, ${COLORS.d4.blueFadeBottom} 100%)`
        : COLORS.d4.paper;

  return (
    <AbsoluteFill style={{background: bg}}>
      <svg width={720} height={1280} viewBox="0 0 720 1280" style={{position: 'absolute', inset: 0}}>
        <defs>
          <pattern id={`grid-${variant}`} width={size} height={size} patternUnits="userSpaceOnUse">
            <path d={`M ${size} 0 L 0 0 0 ${size}`} fill="none" stroke={stroke} strokeWidth={1.5} />
          </pattern>
        </defs>
        <rect width={720} height={1280} fill={`url(#grid-${variant})`} />
      </svg>
      {children}
    </AbsoluteFill>
  );
};
