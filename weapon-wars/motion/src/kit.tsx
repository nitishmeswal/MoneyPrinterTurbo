/* Shared bits: data loading, sprite loading, the loop wrapper. */
import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

const cache = new Map<string, unknown>();
export function useData<T>(id: string): T | null {
  const [data, setData] = useState<T | null>((cache.get(id) as T) ?? null);
  const [handle] = useState(() => (cache.has(id) ? null : delayRender(`data ${id}`)));
  useEffect(() => {
    if (cache.has(id)) return;
    fetch(staticFile(`data/${id}.json`))
      .then((r) => r.json())
      .then((j) => {
        cache.set(id, j);
        setData(j as T);
        if (handle !== null) continueRender(handle);
      });
  }, [id, handle]);
  return data;
}

export const ALL_WEAPONS = ['viking-axe', 'war-mallet', 'katana', 'morning-star', 'trident', 'reaper-scythe', 'chainsaw', 'flintlock',
  'frost-spear', 'thunder-hammer', 'plasma-saber', 'alien-dagger', 'glitch-sword', 'railgun'];
const sprites = new Map<string, HTMLImageElement>();
/** Loads every public/weapons/<id>.png once for canvas drawing (the render waits until all are decoded). */
export function useSprites(): Map<string, HTMLImageElement> | null {
  const [ready, setReady] = useState(() => ALL_WEAPONS.every((i) => sprites.has(i)));
  const [handle] = useState(() => (ready ? null : delayRender('weapon sprites')));
  useEffect(() => {
    if (ready) return;
    Promise.all(ALL_WEAPONS.map((i) => new Promise<void>((res, rej) => {
      if (sprites.has(i)) return res();
      const im = new Image();
      im.onload = () => { sprites.set(i, im); res(); };
      im.onerror = () => rej(new Error(`sprite ${i} failed to load`));
      im.src = staticFile(`weapons/${i}.png`);
    }))).then(() => {
      setReady(true);
      if (handle !== null) continueRender(handle);
    });
  }, [ready, handle]);
  return ready ? sprites : null;
}

/** Plays the sound track and crossfades the last 0.35 s into frame 0 so the video loops. */
export const Short: React.FC<{ id: string; render: (f: number) => React.ReactNode }> = ({ id, render }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const fade = 21;
  const loopAt = durationInFrames - fade;
  return (
    <AbsoluteFill>
      {render(f)}
      {f >= loopAt ? <AbsoluteFill style={{ opacity: (f - loopAt) / fade }}>{render(0)}</AbsoluteFill> : null}
      <Audio src={staticFile(`audio/${id}.wav`)} />
    </AbsoluteFill>
  );
};
