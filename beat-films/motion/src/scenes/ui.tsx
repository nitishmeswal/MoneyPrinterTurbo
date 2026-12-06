// Shared bits for scenes: copy picking, line breaks, masked reveals, the small HUD.
import React from 'react';
import { ASPECT, Ctx, EXPO, fitF, isIndic, prog } from '../core';

export type SceneFC = React.FC<{ c: Ctx }>;
export const up = (c: Ctx, s: string) => (c.upper ? s.toUpperCase() : s);
export const pick = (c: Ctx, i: number) => (c.copy.length ? c.copy[((i % c.copy.length) + c.copy.length) % c.copy.length] : c.title);
export const asp = (c: Ctx) => ASPECT[c.dk] ?? 0.55;
export const tf = (c: Ctx) => [0.35, 0.6, 0.85, 1][c.tier];
/** measured fit in the film's display face */
export const fitD = (c: Ctx, text: string, width: number, max: number, min = 40) => fitF(text, c.F.d, width, max, min);

export const Lines: React.FC<{ s: string }> = ({ s }) => (
  <>
    {s.split('|').map((l, i, a) => (
      <React.Fragment key={i}>
        {l}
        {i < a.length - 1 ? <br /> : null}
      </React.Fragment>
    ))}
  </>
);

/** letters (or words) rise out of a mask starting at local time `at` */
export const Reveal: React.FC<{ lt: number; at: number; text: string; step?: number; dur?: number; by?: 'char' | 'word'; style?: React.CSSProperties; out?: number }> = ({ lt, at, text, step = 0.028, dur = 0.5, by: by0 = 'char', style, out }) => {
  const by = isIndic(text) ? 'word' : by0;
  const parts = by === 'char' ? [...text] : text.split(' ');
  return (
    <span style={{ display: 'inline-flex', flexWrap: by === 'word' ? 'wrap' : 'nowrap', justifyContent: 'inherit', ...style }}>
      {parts.map((ch, i) => {
        const p = prog(lt, at + i * step, at + i * step + dur, EXPO);
        const q = out === undefined ? 0 : prog(lt, out + i * step * 0.5, out + i * step * 0.5 + 0.3);
        return (
          <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: '0.1em', marginBottom: '-0.1em' }}>
            <span style={{ display: 'inline-block', transform: `translateY(${(1 - p) * 110 - q * 110}%)`, whiteSpace: 'pre' }}>
              {ch === ' ' ? ' ' : ch}
              {by === 'word' && i < parts.length - 1 ? ' ' : ''}
            </span>
          </span>
        );
      })}
    </span>
  );
};

/** brand + state counter, small and quiet, inside the vertical safe zone */
export const Hud: React.FC<{ c: Ctx; color: string; right?: string }> = ({ c, color, right }) => (
  <>
    <div style={{ position: 'absolute', left: 72, top: 176, fontFamily: c.F.m, fontSize: 26, letterSpacing: 5, color, opacity: 0.7 }}>{c.brand.toUpperCase()}</div>
    <div style={{ position: 'absolute', right: 72, top: 176, fontFamily: c.F.m, fontSize: 26, letterSpacing: 5, color, opacity: 0.7 }}>
      {right ?? `${String(c.step + 1).padStart(2, '0')} / ${String(c.nSteps).padStart(2, '0')}`}
    </div>
  </>
);

export const pad2 = (n: number) => String(n).padStart(2, '0');
