import React from 'react';
import {Composition} from 'remotion';
import {Download4, DOWNLOAD4_DURATION_IN_FRAMES} from './scenes/Download4';
import {StyleShowcase} from './scenes/StyleShowcase';
import {FPS, HEIGHT, WIDTH} from './theme';

/**
 * Compositions livrées :
 * - Download4    : 44,1 s (1323 frames), reproduction complète de Download 4 (famille V2).
 * - StyleShowcase: 9 s, planche des briques V2 / V3 / V4 / V5.
 *
 * Pour reproduire une autre référence, dupliquer scenes/Download4.tsx et
 * adapter les scènes, les mots (data) et les couleurs (theme.ts).
 */
export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Download4"
        component={Download4}
        durationInFrames={DOWNLOAD4_DURATION_IN_FRAMES}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
      <Composition
        id="StyleShowcase"
        component={StyleShowcase}
        durationInFrames={270}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
    </>
  );
};
