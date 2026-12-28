import React from 'react';
import {COLORS, FONTS} from '../theme';

export const Pill: React.FC<{
  children: React.ReactNode;
  background?: string;
  color?: string;
  border?: string;
  size?: number;
  style?: React.CSSProperties;
}> = ({children, background = COLORS.d4.blue, color = '#FFFFFF', border, size = 22, style}) => (
  <span
    style={{
      display: 'inline-flex',
      alignItems: 'center',
      gap: 8,
      padding: '8px 18px',
      borderRadius: 999,
      background,
      color,
      border,
      fontFamily: FONTS.sans,
      fontWeight: 600,
      fontSize: size,
      lineHeight: 1,
      whiteSpace: 'nowrap',
      ...style,
    }}
  >
    {children}
  </span>
);

/** Tampon / badge incliné (GRATUIT 0 €, DANGER, 100 % GRATUIT…). */
export const Stamp: React.FC<{
  children: React.ReactNode;
  color?: string;
  rotate?: number;
  size?: number;
  style?: React.CSSProperties;
}> = ({children, color = COLORS.d1.rouge, rotate = -8, size = 26, style}) => (
  <span
    style={{
      display: 'inline-block',
      padding: '8px 16px',
      border: `4px solid ${color}`,
      borderRadius: 8,
      color,
      fontFamily: FONTS.sans,
      fontWeight: 900,
      fontSize: size,
      letterSpacing: '0.02em',
      textTransform: 'uppercase',
      transform: `rotate(${rotate}deg)`,
      background: 'rgba(255,255,255,0.06)',
      ...style,
    }}
  >
    {children}
  </span>
);
