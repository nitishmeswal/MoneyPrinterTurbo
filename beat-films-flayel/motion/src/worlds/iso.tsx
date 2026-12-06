/* 06 · ISO — Hendrix Flow. A groovy isometric toy world: an equaliser city whose towers are the song's spectrum, a
 * staircase a block hops up on every beat, a shoebox whose lid pops per state, a floor of tiles that ripples from
 * the kick, a cube that splits and turns. Syne + Space Grotesk, cream / terracotta / sage. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, fitW, lerpC, range, rnd } from '../kit';
import type { World } from './types';

const C30 = Math.cos(Math.PI / 6), S30 = 0.5;
type Pt = [number, number];
const iso = (x: number, y: number, z: number, s: number, cx: number, cy: number): Pt => [cx + (x - y) * C30 * s, cy + (x + y) * S30 * s - z * s];
const poly = (pts: Pt[]) => pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ');
/** an iso box: x,y,z = min corner, w,d,h = size; returns 3 visible faces */
const Box: React.FC<{ x: number; y: number; z: number; w: number; d: number; h: number; s: number; cx: number; cy: number; col: string; line?: string }> = ({ x, y, z, w, d, h, s, cx, cy, col, line = 'rgba(0,0,0,0.25)' }) => {
  const P = (a: number, b: number, cc: number) => iso(a, b, cc, s, cx, cy);
  const top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)];
  const left = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)];
  const right = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)];
  return (
    <g stroke={line} strokeWidth={1.5} strokeLinejoin="round">
      <polygon points={poly(left)} fill={lerpC(col, '#000000', 0.18)} />
      <polygon points={poly(right)} fill={lerpC(col, '#000000', 0.34)} />
      <polygon points={poly(top)} fill={lerpC(col, '#ffffff', 0.12)} />
    </g>
  );
};
const Title: React.FC<{ c: Ctx; y?: number; size?: number }> = ({ c, y = 200, size = 210 }) => {
  const w = cp(at(c.copy, c.step));
  const fs = fitW(w.s, c.F.d, 900, size, 20, 800);
  return (
    <AbsoluteFill style={{ ...center, top: y, bottom: 'auto', justifyContent: 'flex-start' }}>
      <div style={{ display: 'flex' }}>
        {w.s.split('').map((ch, i) => (
          <span key={i} style={{ display: 'inline-block', transform: `translateY(${(1 - sp(c.stepT - i * 0.035, { z: 0.3, f: 2.4 })) * 120}px) scaleY(${1 + 0.15 * Math.sin((c.ph + i * 0.1) * Math.PI * 2) * c.kick})`, fontFamily: c.F.d, fontWeight: 800, fontSize: fs, color: w.acc ? c.P.acc : c.P.ink, opacity: prog(c.stepT - i * 0.035, 0, 0.08) }}>{ch === ' ' ? ' ' : ch}</span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- city: towers = spectrum bands, the beat bounces the block
const city: World['modes'][string] = ({ c }) => {
  const n = 6, s = 72, cx = W / 2, cy = 1020;
  const cols = [c.P.acc, c.P.sub, c.P.ink === '#2b1d16' ? '#f2a93b' : c.P.ink];
  const cells = range(n * n).map((i) => ({ x: i % n, y: Math.floor(i / n) })).sort((a, b) => a.x + a.y - (b.x + b.y));
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        {cells.map(({ x, y }) => {
          const band = Math.min(11, Math.floor(((x + y) / (2 * n - 2)) * 11.99));
          const h = 0.25 + c.specF(band, c.f - (x + y)) * 5.2 + (x === y ? c.kick * 0.8 : 0);
          return <Box key={`${x}-${y}`} x={x * 1.15 - 3.4} y={y * 1.15 - 3.4} z={0} w={1} d={1} h={h} s={s} cx={cx} cy={cy} col={cols[(x * 3 + y + c.step) % 3]} />;
        })}
      </svg>
      <Title c={c} y={170} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stairs: a block hops one step up on every beat
const stairs: World['modes'][string] = ({ c }) => {
  const s = 95, cx = W / 2 - 60, cy = 1450, N = 8;
  const beat = Math.max(0, Math.floor(c.k)) % N;
  const hop = Math.min(1, c.ph / 0.6);
  const bx = beat + EIO(hop), bz = beat + EIO(hop) + Math.sin(hop * Math.PI) * 1.1;
  const sq = 1 - 0.25 * (c.ph < 0.1 ? 1 - c.ph / 0.1 : 0);
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        {range(N + 1).map((i) => <Box key={i} x={i - 4} y={-1} z={0} w={1} d={2.4} h={i * 1 + 0.05} s={s} cx={cx} cy={cy} col={i % 2 ? c.P.sub : c.P.acc} />)}
        <Box x={bx - 4 + 0.15} y={-0.2} z={bz + 0.05} w={0.7} d={0.7} h={0.7 * sq} s={s} cx={cx} cy={cy} col={c.P.ink} />
      </svg>
      <Title c={c} y={200} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- box: the shoebox, the lid pops each state, a spec per state
const box: World['modes'][string] = ({ c }) => {
  const s = 120, cx = W / 2, cy = 1100;
  const pop = sp(c.stepT, { z: 0.4, f: 2 });
  const lid = Math.max(0, 1.6 * (1 - pop) + 0.35 * Math.sin(Math.min(1, c.stepT * 2) * Math.PI));
  const spec = cp(at(c.copy, c.step)).s;
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        <Box x={-2} y={-1.2} z={0} w={4} d={2.4} h={1.7} s={s} cx={cx} cy={cy} col={c.P.acc} />
        <Box x={-2.08} y={-1.28} z={1.6 + lid} w={4.16} d={2.56} h={0.35} s={s} cx={cx} cy={cy} col={lerpC(c.P.acc, '#ffffff', 0.15)} />
        {range(5).map((i) => { const pp = iso(-2 + i * 0.9 + 0.2, 1.2, 0.85, s, cx, cy); return <circle key={i} cx={pp[0]} cy={pp[1]} r={6} fill={c.P.ink} opacity={0.6} />; })}
      </svg>
      <AbsoluteFill style={{ ...center, top: 220, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ fontFamily: c.F.m, fontSize: 30, color: c.P.acc, letterSpacing: '0.3em' }}>{c.brand} · {String(c.step + 1).padStart(2, '0')}</div>
        <div style={{ transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 60}px)`, opacity: prog(c.stepT, 0, 0.12), marginTop: 16 }}><Txt s={spec} fam={c.F.d} weight={800} width={940} max={130} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- dominos: a floor of tiles ripples outward from every kick
const dominos: World['modes'][string] = ({ c }) => {
  const n = 9, s = 62, cx = W / 2, cy = 1180;
  const cells = range(n * n).map((i) => ({ x: i % n, y: Math.floor(i / n) })).sort((a, b) => a.x + a.y - (b.x + b.y));
  const ripple = (x: number, y: number) => {
    const d = Math.hypot(x - (n - 1) / 2, y - (n - 1) / 2);
    const tau = c.ph * c.spb - d * 0.035;
    return tau > 0 ? Math.exp(-tau * 5) * Math.sin(tau * 22) * 1.4 : 0;
  };
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        {cells.map(({ x, y }) => {
          const z = Math.max(0, ripple(x, y));
          return <Box key={`${x}-${y}`} x={x - n / 2} y={y - n / 2} z={z} w={0.92} d={0.92} h={0.25} s={s} cx={cx} cy={cy} col={(x + y + c.step) % 2 ? c.P.acc : c.P.sub} />;
        })}
      </svg>
      <Title c={c} y={250} size={260} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- cubes: one cube splits into 8 on the beat and turns per state
const cubes: World['modes'][string] = ({ c }) => {
  const s = 150, cx = W / 2, cy = 1120;
  const split = 0.45 * Math.exp(-Math.max(0, c.ph) * c.spb * 5) * (c.tier >= 2 ? 1 : 0.6);
  const rot = c.step % 4;
  const cols = [c.P.acc, c.P.sub, c.P.ink, lerpC(c.P.acc, c.P.sub, 0.5)];
  const parts = range(8).map((i) => ({ x: i & 1, y: (i >> 1) & 1, z: (i >> 2) & 1 })).sort((a, b) => a.x + a.y - (b.x + b.y) || a.z - b.z);
  const w = cp(at(c.copy, c.step)).s;
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        {parts.map((p, i) => <Box key={i} x={(p.x - 1) * (1 + split) - (p.x ? 0 : 0)} y={(p.y - 1) * (1 + split)} z={p.z * (1 + split) + 0.05} w={1} d={1} h={1} s={s} cx={cx} cy={cy} col={cols[(p.x + p.y * 2 + p.z + rot) % 4]} />)}
      </svg>
      <div style={{ position: 'absolute', left: 0, top: 260, width: W, overflow: 'hidden', whiteSpace: 'nowrap' }}>
        <div style={{ transform: `translateX(${-((c.t * 260) % 1400)}px)`, fontFamily: c.F.d, fontWeight: 800, fontSize: 170, color: c.P.ink }}>{range(6).map(() => `${w} ✦ `).join('')}</div>
      </div>
      <div style={{ position: 'absolute', left: 0, top: 1560, width: W, overflow: 'hidden', whiteSpace: 'nowrap' }}>
        <div style={{ transform: `translateX(${-1400 + ((c.t * 260) % 1400)}px)`, fontFamily: c.F.d, fontWeight: 800, fontSize: 120, color: c.P.acc }}>{range(8).map(() => `${w} ✦ `).join('')}</div>
      </div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  const s = 110, cx = W / 2, cy = 900;
  const lid = 1.8 * (1 - sp(c.lt, { z: 0.5, f: 1.6 }));
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        <Box x={-2} y={-1.2} z={0} w={4} d={2.4} h={1.7} s={s} cx={cx} cy={cy} col={c.P.acc} />
        <Box x={-2.08} y={-1.28} z={1.6 + lid} w={4.16} d={2.56} h={0.35} s={s} cx={cx} cy={cy} col={lerpC(c.P.acc, '#ffffff', 0.15)} />
      </svg>
      <AbsoluteFill style={{ ...center, top: 1150, bottom: 'auto', justifyContent: 'flex-start', gap: 26 }}>
        <Txt s={c.brand} fam={c.F.d} weight={800} width={820} max={140} color={c.P.ink} />
        <div style={{ opacity: prog(c.lt, 0.7, 1.1) }}><Txt s={a} fam={c.F.t} weight={700} width={760} max={56} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 1.1, 1.5), background: c.P.ink, padding: '18px 48px', borderRadius: 60 }}><Txt s={b} fam={c.F.d} weight={800} width={400} max={44} color={c.P.bg} /></div>
        <div style={{ opacity: prog(c.lt, 1.5, 1.9) * 0.6 }}><Txt s={d} fam={c.F.m} width={360} max={30} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const isoW: World = { modes: { city, stairs, box, dominos, cubes, end }, punch: 0.8 };
void EXPO; void SLAM; void mix; void rnd;
