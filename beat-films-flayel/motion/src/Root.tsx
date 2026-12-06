import React from 'react';
import { Composition } from 'remotion';
import { FPS, H, W } from './core';
import { PLANS } from './plans';
import { WorldFilm } from './WorldFilm';

const ById: React.FC<{ id: string }> = ({ id }) => <WorldFilm plan={PLANS.find((p) => p.id === id)!} />;

// composition id = the film id (A01-noir ...)
export const Root: React.FC = () => (
  <>
    {PLANS.map((p) => (
      <Composition key={p.id} id={p.id} component={ById} width={W} height={H} fps={FPS} durationInFrames={Math.max(1, p.frames)} defaultProps={{ id: p.id }} />
    ))}
  </>
);
