import React from 'react';
import { Composition } from 'remotion';
import { FPS, H, W, framesOf } from './kit';
import { STYLES } from './styles';

export const Root: React.FC = () => (
  <>
    {STYLES.map(([id, C, film]) => (
      <Composition key={id} id={id} component={C} width={W} height={H} fps={FPS} durationInFrames={framesOf(film)} />
    ))}
  </>
);
