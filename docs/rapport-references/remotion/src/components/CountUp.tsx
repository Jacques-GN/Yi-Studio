import React from 'react';
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

interface CountUpProps {
  /** Frame relative de début du comptage. */
  fromFrame?: number;
  /** Durée du comptage en frames. */
  durationInFrames?: number;
  /** Palier de départ et palier final. */
  start: number;
  end: number;
  /** Palier intermédiaire (facultatif) pour un effet « qui grimpe » par paliers. */
  mid?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  /** Espace insécable comme séparateur de milliers (format FR). */
  localeSeparator?: string;
  style?: React.CSSProperties;
}

/** Nombre animé (chiffres tabulaires) — 96 280$, 650 000, 100 000, 44,1… */
export const CountUp: React.FC<CountUpProps> = ({
  fromFrame = 0,
  durationInFrames = 45,
  start,
  end,
  mid,
  decimals = 0,
  prefix = '',
  suffix = '',
  localeSeparator = '\u202F',
  style,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const linear = interpolate(frame, [fromFrame, fromFrame + durationInFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // ease-out cubic, avec un plateau au milieu si `mid` est fourni (2 paliers)
  const eased = Easing.out(Easing.cubic)(linear);
  let value: number;
  if (mid !== undefined) {
    value = linear < 0.55 ? start + (mid - start) * Easing.out(Easing.cubic)(linear / 0.55) : mid + (end - mid) * Easing.out(Easing.cubic)((linear - 0.55) / 0.45);
  } else {
    value = start + (end - start) * eased;
  }
  const fixed = value.toFixed(decimals);
  const [intPart, decPart] = fixed.split('.');
  const grouped = intPart.replace(/\B(?=(\d{3})+(?!\d))/g, localeSeparator);
  void fps;
  return (
    <span style={{fontVariantNumeric: 'tabular-nums', ...style}}>
      {prefix}
      {grouped}
      {decPart ? `,${decPart}` : ''}
      {suffix}
    </span>
  );
};
