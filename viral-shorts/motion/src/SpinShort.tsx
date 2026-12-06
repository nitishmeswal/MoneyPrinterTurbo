/* Perfect Frame: a meme picture in 4 rings that never stop spinning; the speed steps up every 5 s.
 * One frame per speed level is perfect (all rings line up). No pauses, no reveals: it just runs.
 * Uses the Stop Green ("play") look that went viral. Ring angles come from spin.py per frame. */
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { Backdrop, Handle, Short, Spec, Title, lookOf, spr, useData } from './kit';

type D = { id: string; spec: Spec; frames: number; image: string; character: string; levelFrames: number; angles: number[][] };

const CX = 540, CY = 960, RAD = 430;
const RINGS = [0, 0.3, 0.55, 0.78, 1.0];

export const SpinShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  if (!d) return null;
  return <Short id={id} render={(f) => <Scene d={d} f={f} />} />;
};

const Scene: React.FC<{ d: D; f: number }> = ({ d, f }) => {
  const look = lookOf(d.spec);
  const ang = d.angles[Math.min(d.angles.length - 1, f)];
  const L = Math.floor(f / d.levelFrames);
  const since = f - L * d.levelFrames;
  const pop = spr(f, L * d.levelFrames, 9, 0.6);
  const hot = L >= 4;
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <Backdrop look={look} f={f} />
      <Title look={look} text={String(d.spec.title)} f={f} day={d.spec.day as number} size={84} />
      <div style={{ position: 'absolute', left: 60, width: 858, top: 380, textAlign: 'center', fontFamily: look.body, fontWeight: 700, fontSize: 32, letterSpacing: '0.08em', color: look.sub }}>
        PAUSE ON THE PERFECT FRAME
      </div>
      {/* speed level chip, pops on every change */}
      <div style={{ position: 'absolute', left: 60, width: 858, top: 432, textAlign: 'center' }}>
        <span style={{ display: 'inline-block', padding: '8px 28px', borderRadius: 16, background: hot ? '#FF4D6D' : look.accent, color: '#06131E',
          fontFamily: look.body, fontWeight: 800, fontSize: 40, letterSpacing: '0.1em', transform: `scale(${(0.7 + 0.3 * pop) * (since < 20 ? 1 + 0.12 * Math.sin((since / 20) * Math.PI) : 1)})`,
          boxShadow: `0 0 ${since < 30 ? 50 : 20}px ${hot ? '#FF4D6D' : look.accent}88` }}>{`SPEED ${L + 1}`}</span>
      </div>

      <div style={{ position: 'absolute', left: CX - RAD - 14, top: CY - RAD - 14, width: (RAD + 14) * 2, height: (RAD + 14) * 2, borderRadius: '50%', background: '#04101A',
        boxShadow: `0 0 0 6px ${hot ? '#FF4D6D' : look.accent}, 0 0 60px ${hot ? 'rgba(255,77,109,0.35)' : 'rgba(56,239,125,0.25)'}` }} />
      {RINGS.slice(1).map((ro, i) => {
        const ri = RINGS[i];
        const mask = `radial-gradient(circle at center, transparent ${ri * RAD}px, black ${ri * RAD + 0.5}px, black ${ro * RAD - 0.5}px, transparent ${ro * RAD}px)`;
        return (
          <div key={i} style={{ position: 'absolute', left: CX - RAD, top: CY - RAD, width: RAD * 2, height: RAD * 2, transform: `rotate(${ang[i]}deg)`, WebkitMaskImage: mask, maskImage: mask }}>
            <Img src={staticFile(`brainrot/${d.image}.png`)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </div>
        );
      })}
      {RINGS.slice(1, 4).map((q, i) => (
        <div key={i} style={{ position: 'absolute', left: CX - q * RAD, top: CY - q * RAD, width: q * RAD * 2, height: q * RAD * 2, borderRadius: '50%', border: '4px solid rgba(7,19,31,0.9)', boxSizing: 'border-box' }} />
      ))}
      <Handle look={look} />
    </AbsoluteFill>
  );
};
