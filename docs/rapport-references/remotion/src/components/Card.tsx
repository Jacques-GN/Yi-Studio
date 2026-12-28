import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS} from '../theme';

interface CardProps {
  /** Frame (relative à la séquence) de l'entrée ; <0 = déjà présent. */
  enterAt?: number;
  /** Frame (relative) de la sortie ; undefined = reste. */
  exitAt?: number;
  /** Décalage d'entrée en px (depuis la direction `from`). */
  distance?: number;
  from?: 'bottom' | 'left' | 'right' | 'scale';
  style?: React.CSSProperties;
  children?: React.ReactNode;
}

/**
 * Carte blanche arrondie (rayon 20 px à 720p, ombre diffuse, sans bordure)
 * avec entrée ressort + sortie fondu/flou. Brique de base de Download 4,
 * réutilisable pour Download 8 (fond sombre, bord violet) via `style`.
 */
export const Card: React.FC<CardProps> = ({
  enterAt = -30,
  exitAt,
  distance = 30,
  from = 'bottom',
  style,
  children,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const since = frame - enterAt;
  const p = spring({
    frame: Math.max(0, since),
    fps,
    config: {damping: 18, stiffness: 140, mass: 0.7},
    durationInFrames: 18,
  });
  const enterOpacity = interpolate(since, [0, 7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const exit = exitAt === undefined ? 0 : interpolate(frame, [exitAt, exitAt + 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

  const dx = from === 'left' ? -distance * (1 - p) : from === 'right' ? distance * (1 - p) : 0;
  const dy = from === 'bottom' ? distance * (1 - p) : from === 'scale' ? 0 : 0;
  const sc = (from === 'scale' ? 0.94 + 0.06 * p : 1) * (1 - 0.03 * exit);

  return (
    <div
      style={{
        position: 'absolute',
        background: COLORS.d4.card,
        borderRadius: 20,
        boxShadow: COLORS.d4.cardShadow,
        opacity: enterOpacity * (1 - exit),
        filter: exit > 0 ? `blur(${exit * 8}px)` : undefined,
        transform: `translate(${dx}px, ${dy - exit * 12}px) scale(${sc})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
