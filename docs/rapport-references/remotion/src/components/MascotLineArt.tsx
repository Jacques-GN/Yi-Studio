import React from 'react';

/**
 * Mascotte « line-art » de Download 4 : portrait d'homme bouclé barbu,
 * contours noirs, fond transparent. En SVG pur pour rester vectoriel.
 * Passe `color="#FFFFFF"` pour la version inversée sur fond sombre.
 *
 * NOTE : ce tracé est une approximation géométrique propre (cheveux bouclés,
 * barbe, oreilles, épaules). Pour une fidélité au pixel, remplacer par le SVG
 * original du créateur (non fourni dans les références).
 */
export const MascotLineArt: React.FC<{
  width?: number;
  height?: number;
  color?: string;
  strokeWidth?: number;
  style?: React.CSSProperties;
}> = ({width = 103, height = 121, color = '#0B0C0E', strokeWidth = 3.2, style}) => {
  return (
    <svg width={width} height={height} viewBox="0 0 103 121" fill="none" style={style}>
      <g stroke={color} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round">
        {/* cheveux bouclés */}
        <path d="M19 34c-3-9 3-18 12-19 2-6 10-8 15-5 6-4 15-2 18 4 8 0 14 6 15 13 5 3 6 10 3 15" />
        <path d="M23 28c4-1 6 3 4 6" />
        <path d="M43 12c2 3 6 4 9 2" />
        <path d="M68 18c-2 4 0 8 4 9" />
        {/* visage */}
        <path d="M25 40c0 20 6 38 16 46 5 4 15 4 20 0 10-9 16-26 16-46" />
        {/* oreilles */}
        <path d="M25 46c-5-1-8 3-7 8 1 4 4 6 8 5" />
        <path d="M77 46c5-1 8 3 7 8-1 4-4 6-8 5" />
        {/* sourcils + yeux */}
        <path d="M35 46c3-2 6-2 9 0" />
        <path d="M59 46c3-2 6-2 9 0" />
        <circle cx={40} cy={53} r={2} fill={color} stroke="none" />
        <circle cx={64} cy={53} r={2} fill={color} stroke="none" />
        {/* nez */}
        <path d="M51 54c-1 4-2 7 1 9" />
        {/* barbe + bouche */}
        <path d="M31 68c2 13 8 24 17 27 8 3 15-1 19-9 3-6 4-12 4-18" />
        <path d="M43 80c4 2 9 2 13 0" />
        {/* épaules / col */}
        <path d="M30 104c-8 2-16 8-19 17h80c-3-9-11-15-19-17" />
        <path d="M40 96c3 5 6 7 11 7s8-2 11-7" />
      </g>
    </svg>
  );
};
