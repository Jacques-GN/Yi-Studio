import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {COLORS, FONTS} from '../theme';

export type CaptionWordStyle = 'normal' | 'box' | 'serif' | 'highlight';

export interface CaptionWord {
  /** Texte affiché (respecter la casse et la ponctuation). */
  text: string;
  /** Début de la prononciation, en secondes depuis le début de la vidéo. */
  start: number;
  /** Fin optionnelle ; sinon le mot reste jusqu'à la fin du groupe / de la séquence. */
  end?: number;
  /** 'box' = boîte encadrée ; 'serif' = serif italique ; 'highlight' = surlignage couleur. */
  style?: CaptionWordStyle;
  /** Couleur personnalisée pour 'highlight' (défaut : bleu). */
  color?: string;
}

/** Groupe de mots affiché pendant [start, end), en secondes absolues. */
export interface CaptionGroup {
  start: number;
  end: number;
  words: CaptionWord[];
  /** Longueur max de morceau propre à ce groupe (0 = ne pas découper). Sinon `chunkChars`. */
  chunk?: number;
}

interface Props {
  /** Mode plat (rétrocompatible) : les mots s'accumulent jusqu'à la fin de la séquence. */
  words?: CaptionWord[];
  /** Mode recommandé : un seul groupe est affiché à la fois (pas de pile de texte). */
  groups?: CaptionGroup[];
  /**
   * Mode groupes : longueur max (en caractères) d'un morceau de groupe affiché
   * d'un bloc. Un groupe plus long est découpé en morceaux successifs qui se
   * remplacent (une ligne à l'écran, comme dans Download 4). 0 = groupe entier.
   */
  chunkChars?: number;
  /** Décalage de la séquence parente, en secondes (début de la <Sequence>). */
  sequenceStart?: number;
  /** Position verticale du bloc (px, haut du texte). */
  top?: number;
  /** Taille de police à 720 px de large. */
  size?: number;
  /** Couleur des mots déjà prononcés. */
  pastColor?: string;
  /** Couleur des mots à venir (par défaut : invisibles). */
  futureColor?: string;
  /** Couleur du mot courant. */
  activeColor?: string;
  /** Couleur d'accent (boîte, serif italique). */
  accent?: string;
  /** Fond de la boîte. Défaut : #EEF5FF sur fond clair, #1A2842 sur fond sombre. */
  boxBackground?: string;
  /** Variante sombre (pour les plans sur fond #0E0F12). */
  dark?: boolean;
  align?: 'center' | 'left';
  maxWidth?: number;
}

/** Découpe les mots d'un groupe en morceaux tenant sur une ligne (~chunkChars). */
const chunkWords = (words: CaptionWord[], maxChars: number): CaptionWord[][] => {
  if (maxChars <= 0) return [words];
  const chunks: CaptionWord[][] = [];
  let cur: CaptionWord[] = [];
  let len = 0;
  for (const w of words) {
    const add = (cur.length ? 1 : 0) + w.text.length;
    if (cur.length && len + add > maxChars) {
      chunks.push(cur);
      cur = [];
      len = 0;
    }
    len += (cur.length ? 1 : 0) + w.text.length;
    cur.push(w);
  }
  if (cur.length) chunks.push(cur);
  return chunks;
};

/**
 * Sous-titre « mot à mot » de Download 4 :
 * - les mots non encore prononcés sont invisibles ;
 * - le mot courant est noir gras (ou blanc sur fond sombre) ;
 * - les mots déjà prononcés passent en gris ;
 * - un mot `box` est entouré d'une boîte arrondie bleue : fond #EEF5FF + texte encre
 *   sur fond clair, fond #1A2842 + texte blanc sur fond sombre (mesuré sur la référence) ;
 * - un mot `serif` est rendu en serif italique bleu (grisé quand il est déjà prononcé) ;
 * - en mode `groups`, seul le groupe actif est affiché, découpé en morceaux d'une ligne.
 *
 * Le composant se place DANS une <Sequence from={...}> ; il calcule le temps
 * écoulé depuis le début de la séquence et compare aux timestamps absolus.
 */
export const KineticCaption: React.FC<Props> = ({
  words,
  groups,
  chunkChars = 22,
  sequenceStart = 0,
  top = 170,
  size = 44,
  pastColor,
  activeColor,
  accent = COLORS.d4.blue,
  boxBackground,
  dark = false,
  align = 'center',
  maxWidth = 600,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = sequenceStart + frame / fps;

  const past = pastColor ?? (dark ? '#6F757E' : COLORS.d4.inkMuted);
  const active = activeColor ?? (dark ? '#FFFFFF' : COLORS.d4.ink);
  const boxBg = boxBackground ?? (dark ? '#1A2842' : COLORS.d4.blueBox);

  // Sélection du morceau visible : groupe actif -> morceau dont le 1er mot est prononcé.
  let visible: CaptionWord[] = [];
  if (groups) {
    const group = groups.find((g) => t >= g.start && t < g.end);
    if (group) {
      const chunks = chunkWords(group.words, group.chunk ?? chunkChars);
      let activeChunk = -1;
      chunks.forEach((c, i) => {
        if (c.length && t >= c[0].start) activeChunk = i;
      });
      if (activeChunk >= 0) visible = chunks[activeChunk];
    }
  } else {
    visible = words ?? [];
  }

  const shown = visible.filter((w) => w.start <= t && (w.end === undefined || t < w.end));
  const newest = shown.reduce<CaptionWord | undefined>(
    (acc, w) => (!acc || w.start >= acc.start ? w : acc),
    undefined,
  );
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
      {shown.map((w, i) => {
        const isActive = w === newest;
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
                color: dark ? active : COLORS.d4.ink,
                background: boxBg,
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
          // En mode groupes, un mot serif déjà prononcé est grisé (comme « virale » ou « Pourquoi ? »).
          const serifColor = groups && !isActive ? (dark ? '#8291A8' : '#8FA2C0') : accent;
          return (
            <span
              key={i}
              style={{
                display: 'inline-block',
                fontFamily: FONTS.serif,
                fontStyle: 'italic',
                fontWeight: 700,
                color: serifColor,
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
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
