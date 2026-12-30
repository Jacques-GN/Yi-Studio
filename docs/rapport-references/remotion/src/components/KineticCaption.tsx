import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONTS} from '../theme';

export type CaptionWordStyle = 'normal' | 'box' | 'serif' | 'highlight';

export interface CaptionWord {
  /** Texte affiché (respecter la casse et la ponctuation). */
  text: string;
  /** Début de la prononciation, en secondes depuis le début de la vidéo. */
  start: number;
  /** Fin optionnelle ; sinon le mot reste jusqu'à la fin de la séquence. */
  end?: number;
  /** 'box' = boîte bleue encadrée ; 'serif' = serif italique bleu ; 'highlight' = surlignage couleur. */
  style?: CaptionWordStyle;
  /** Couleur personnalisée pour 'highlight' (défaut : bleu). */
  color?: string;
}

interface Props {
  words: CaptionWord[];
  /** Décalage de la séquence parente, en secondes (par défaut : début de la Sequence). */
  sequenceStart?: number;
  /** Position verticale du bloc (px, haut du texte). */
  top?: number;
  /** Taille de police à 720 px de large. */
  size?: number;
  /** Couleur des mots déjà prononcés. */
  pastColor?: string;
  /** Couleur des mots à venir (par défaut : transparents). */
  futureColor?: string;
  /** Couleur du mot courant. */
  activeColor?: string;
  /** Couleur d'accent (boîte, serif italique). */
  accent?: string;
  /** Fond de la boîte. */
  boxBackground?: string;
  /** Variante sombre (pour les plans sur fond #0E0F12). */
  dark?: boolean;
  align?: 'center' | 'left';
  maxWidth?: number;
}

/**
 * Sous-titre « mot à mot » de Download 4 :
 * - les mots non encore prononcés sont invisibles ;
 * - le mot courant est noir gras (ou blanc sur fond sombre) ;
 * - les mots déjà prononcés passent en gris ;
 * - un mot `box` est entouré d'une boîte arrondie bleue (fond #EEF5FF, bord 2 px #3283FE) ;
 * - un mot `serif` est rendu en serif italique bleu sans boîte (« gaffe. », « simple »…).
 *
 * Le composant se place DANS une <Sequence from={...}> ; il calcule le temps
 * écoulé depuis le début de la séquence et compare aux timestamps absolus.
 */
export const KineticCaption: React.FC<Props> = ({
  words,
  sequenceStart = 0,
  top = 170,
  size = 44,
  pastColor,
  futureColor = 'transparent',
  activeColor,
  accent = COLORS.d4.blue,
  boxBackground = COLORS.d4.blueBox,
  dark = false,
  align = 'center',
  maxWidth = 600,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = sequenceStart + frame / fps;

  const past = pastColor ?? (dark ? '#6F757E' : COLORS.d4.inkMuted);
  const active = activeColor ?? (dark ? '#FFFFFF' : COLORS.d4.ink);

  // Léger pop (1,06 -> 1) sur le mot qui vient de changer, 5 frames.
  const newest = [...words]
    .filter((w) => w.start <= t)
    .sort((a, b) => b.start - a.start)[0];
  const newestAge = newest ? (t - newest.start) * fps : 999;

  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: (720 - maxWidth) / 2,
        width: maxWidth,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: align === 'center' ? 'center' : 'flex-start',
        alignItems: 'center',
        columnGap: 10,
        rowGap: 6,
        fontFamily: FONTS.sans,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.08,
        letterSpacing: '-0.02em',
        textAlign: align,
      }}
    >
      {words.map((w, i) => {
        if (t < w.start) return null;
        if (w.end !== undefined && t >= w.end) return null;
        const isActive = newest === w;
        const styleKind = w.style ?? 'normal';
        const color = isActive ? active : past;
        const pop =
          isActive && newestAge < 5
            ? interpolate(newestAge, [0, 5], [1.07, 1], {extrapolateRight: 'clamp'})
            : 1;

        if (styleKind === 'box') {
          return (
            <span
              key={i}
              style={{
                display: 'inline-block',
                color: active,
                background: boxBackground,
                border: `2px solid ${accent}`,
                borderRadius: 10,
                padding: '1px 9px 3px',
                transform: `scale(${pop})`,
                transformOrigin: 'center',
              }}
            >
              {w.text}
            </span>
          );
        }
        if (styleKind === 'serif') {
          return (
            <span
              key={i}
              style={{
                display: 'inline-block',
                fontFamily: FONTS.serif,
                fontStyle: 'italic',
                fontWeight: 700,
                color: accent,
                fontSize: '1.06em',
                transform: `scale(${pop})`,
                transformOrigin: 'center',
              }}
            >
              {w.text}
            </span>
          );
        }
        if (styleKind === 'highlight') {
          return (
            <span
              key={i}
              style={{
                display: 'inline-block',
                background: w.color ?? accent,
                color: dark ? '#0B0B0C' : '#FFFFFF',
                padding: '1px 10px 3px',
                borderRadius: 8,
                transform: `scale(${pop})`,
                transformOrigin: 'center',
              }}
            >
              {w.text}
            </span>
          );
        }
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              color,
              transform: `scale(${pop})`,
              transformOrigin: 'center',
              opacity: futureColor === 'transparent' ? 1 : 1,
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
